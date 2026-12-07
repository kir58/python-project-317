from contextlib import asynccontextmanager
from os import getenv
from pathlib import Path
from secrets import token_urlsafe
from typing import Annotated, NamedTuple
from urllib.parse import urlparse

import httpx
from bs4 import BeautifulSoup
from dotenv import dotenv_values
from fastapi import Depends, FastAPI, Form, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import HttpUrl, TypeAdapter, ValidationError
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import create_async_engine
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from starlette.middleware.sessions import SessionMiddleware
from starlette.responses import RedirectResponse

from page_analyzer.db import ENV_FILE, get_database_url, get_session_db
from page_analyzer.flash import flash, get_flashed_messages
from page_analyzer.models import Url, UrlCheck

BASE_DIR = Path(__file__).resolve().parent
url_adapter = TypeAdapter(HttpUrl)

@asynccontextmanager
async def lifespan(app: FastAPI):
    engine = create_async_engine(get_database_url(), pool_pre_ping=True)
    app.state.db_engine = engine
    try:
        yield
    finally:
        await engine.dispose()


app = FastAPI(lifespan=lifespan)
on_render = getenv("RENDER") == "true"
secret_key = getenv("SECRET_KEY") or dotenv_values(ENV_FILE).get("SECRET_KEY")
if on_render and not secret_key:
    raise RuntimeError("SECRET_KEY is required on Render")
app.add_middleware(
    SessionMiddleware,
    secret_key=secret_key or token_urlsafe(32),
    https_only=on_render,
)

app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "templates")



@app.get("/", response_class=HTMLResponse)
async def index(
    request: Request,
):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"messages": get_flashed_messages(request)},
    )


@app.get("/urls/{url_id}", response_class=HTMLResponse)
async def url_detail(
    request: Request,
    url_id:int,
    session: Annotated[AsyncSession, Depends(get_session_db)],
):
    result = await  session.exec(select(Url).where(Url.id == url_id))
    url = result.first()
    if not url:
        raise HTTPException(status_code=404, detail="URL not found")

    result_checks = await session.exec(select(UrlCheck).where(UrlCheck.url_id == url_id).order_by(UrlCheck.id))
    checks_list = result_checks.all()

    return templates.TemplateResponse(
        request, "show.html", {"url": url, "messages": get_flashed_messages(request), "checks": checks_list }
    )

class CheckResult(NamedTuple):
    url_id: int
    created_at: str | None
    status_code: int | None

@app.get("/urls", response_class=HTMLResponse)
async def list_urls(
    request: Request,
    session: Annotated[AsyncSession, Depends(get_session_db)],
):
    urls = (await session.exec(select(Url).order_by(Url.id.desc()))).all()
    stmt = select(UrlCheck.url_id, UrlCheck.created_at, UrlCheck.status_code).distinct(UrlCheck.url_id).order_by(UrlCheck.url_id, UrlCheck.created_at.desc(), UrlCheck.id.desc())
    rows = (await session.exec(stmt)).all()

    last_checks = { row[0] : CheckResult(*row) for row in rows }

    return templates.TemplateResponse(
        request=request,
        name="list.html",
        context={"urls": urls, "messages": get_flashed_messages(request), "last_checks": last_checks  },
    )

@app.post("/urls", response_class=RedirectResponse)
async def add_url(
    request: Request,
    session: Annotated[AsyncSession, Depends(get_session_db)],
    url: Annotated[str, Form()] = "",
):
    raw_url = url.strip()
    error_message = None
    if not raw_url:
        error_message = "No URL provided"
    elif len(url) > 255:
        error_message = "URL too long"
    else:
        try:
            validated_url = url_adapter.validate_python(raw_url)
        except ValidationError:
            error_message = "Введите корректный HTTP или HTTPS URL (например, https://example.com)."

    if error_message:
        flash(request, error_message, "error")
        return templates.TemplateResponse(
            request=request,
            name="index.html",
            status_code=422,
            context={"messages": get_flashed_messages(request), "submitted_url": url},
        )

    parsed = urlparse(str(validated_url))
    normalized_url = f"{parsed.scheme}://{parsed.netloc}"
    existing = await session.exec(select(Url).where(Url.name == normalized_url))
    existing_url = existing.first()

    if  existing_url:
        flash(request, f"{existing_url} уже добавлена", "error")
        return RedirectResponse(f"/urls/{existing_url.id}", status_code=303)

    new_url = Url(name=normalized_url)
    session.add(new_url)

    try:
        await session.commit()
        await session.refresh(new_url)
    except IntegrityError:
        await session.rollback()
        result = await session.execute(select(Url).where(Url.name == normalized_url))
        existing_url = result.scalar_one()
        flash(request, f"{existing_url} уже добавлена", "error")
        return RedirectResponse(f"/urls/{existing_url.id}", status_code=303)

    flash(request, "Страница успешно добавлена", "success")
    return RedirectResponse(f"/urls/{new_url.id}", status_code=303)

@app.post("/urls/{id}/checks", response_class=HTMLResponse)
async def check_url(request: Request, id: int, session: Annotated[AsyncSession, Depends(get_session_db)]):
    result = await  session.exec(select(Url).where(Url.id == id))
    url = result.first()
    if not url:
        raise HTTPException(status_code=404, detail="URL not found")

    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(5.0, connect=10.0)) as client:
            r = await client.get(url.name)
            r.raise_for_status()
            soup = BeautifulSoup(r.text, 'html.parser')
            h1_tag = soup.find("h1")
            title_tag = soup.find("title")
            description_tag = soup.find("meta", attrs={"name": "description"})

            h1 = h1_tag.get_text(" ", strip=True) if h1_tag else None
            title = title_tag.get_text(" ", strip=True) if title_tag else None
            description = description_tag.get("content") if description_tag else None
    except httpx.ConnectTimeout:
        flash(request, "Не удалось подключиться к сайту вовремя", "error")
        return RedirectResponse(f"/urls/{id}", status_code=303)
    except httpx.HTTPError:
        flash(request, "Сайт недоступен", "error")
        return RedirectResponse(f"/urls/{id}", status_code=303)


    url_check = UrlCheck(url_id=url.id, status_code=r.status_code, title=title, description=description, h1=h1)
    session.add(url_check)



    url_id = url.id
    url_name = url.name
    try:
        await session.commit()
        flash(request, "Страница успешно проверена", "success")
    except IntegrityError:
        await session.rollback()
        flash(request, f"{url_name} уже добавлена на проверку", "error")

    return RedirectResponse(f"/urls/{url_id}", status_code=303)

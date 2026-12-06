import os
from collections.abc import AsyncIterator
from pathlib import Path

from dotenv import dotenv_values
from fastapi import Request
from sqlalchemy.engine import URL, make_url
from sqlmodel.ext.asyncio.session import AsyncSession

ENV_FILE = Path(__file__).resolve().parents[1] / ".env"


def get_database_url() -> URL:
    value = os.environ.get("DATABASE_URL")
    if value is None:
        value = dotenv_values(ENV_FILE).get("DATABASE_URL")

    if not value:
        raise RuntimeError("DATABASE_URL is not set")

    url = make_url(value)
    if url.drivername in {"postgres", "postgresql"}:
        url = url.set(drivername="postgresql+psycopg")
    return url


async def get_session_db(request: Request) -> AsyncIterator[AsyncSession]:
    engine = request.app.state.db_engine
    async with AsyncSession(engine) as session:
        yield session
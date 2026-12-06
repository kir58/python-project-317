from datetime import datetime

from sqlalchemy import Column, DateTime, func
from sqlmodel import Field, SQLModel


class Url(SQLModel, table=True):
    __tablename__ = "urls"

    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(max_length=255, unique=True, nullable=False)
    created_at: datetime | None = Field(
        default=None,
        sa_column=Column(
            DateTime(timezone=True),
            server_default=func.now(),
            nullable=False,
        ),
    )


class UrlCheck(SQLModel, table=True):
    __tablename__ = "url_checks"

    id: int | None = Field(default=None, primary_key=True)
    url_id: int = Field(foreign_key="urls.id", nullable=False)
    status_code: int | None = None
    h1: str | None = None
    title: str | None = None
    description: str | None = None
    created_at: datetime | None = Field(
        default=None,
        sa_column=Column(
            DateTime(timezone=True),
            server_default=func.now(),
            nullable=False,
        ),
    )

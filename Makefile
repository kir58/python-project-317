PORT ?= 8000

.PHONY: setup install build styles dev start render-start lint test

install:
	uv sync


# образ на render собирается этой целью
build: install build-css

build-css:
	npm ci
	npm run build:css

dev:
	uv run fastapi dev --port $(PORT)

start:
	uv run fastapi run --port $(PORT) --workers 4

lint:
	uv run ruff check .

test:
	uv run python -m pytest -vv

setup: install build-css migrate

migrate:
	uv run alembic upgrade head

reset-db:
	uv run alembic downgrade base
	uv run alembic upgrade head

render-start: migrate
	uv run fastapi run --port $(PORT)

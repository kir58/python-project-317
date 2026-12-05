PORT ?= 8000

.PHONY: setup install build dev start render-start lint test

setup: install

install:
	uv sync

build:
	uv sync --no-dev

dev:
	uv run fastapi dev --port $(PORT)

start:
	uv run fastapi run --port $(PORT) --workers 4

render-start:
	uv run --no-sync fastapi run --host 0.0.0.0 --port $(PORT)

lint:
	uv run ruff check .

test:
	uv run python -m pytest -vv

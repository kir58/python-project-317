PORT ?= 8000

.PHONY: setup install build styles dev start render-start lint test

setup: install styles

install:
	uv sync

setup: install build-css

# образ на render собирается этой целью
build: install build-css

build-css:
	npm run build:css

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

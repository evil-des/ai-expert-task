.PHONY: build up down logs test lint

build:
	docker compose build

up:
	./scripts/up.sh

down:
	docker compose down

logs:
	docker compose logs -f

test:
	docker compose run --rm --no-deps --entrypoint "uv run --group dev pytest" web

lint:
	docker compose run --rm --no-deps --entrypoint "uv run --group dev ruff check ." web

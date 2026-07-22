# Repository guidelines

## Project layout

- `app/core` contains shared technical infrastructure only: settings, database primitives,
  Telegram Mini App verification, and Taskiq setup. It must not contain funnel business logic.
- `app/funnel` owns the registration-funnel bounded context. Keep its models, repositories,
  services, FastAPI routes, Telegram adapters, and task adapters inside this module.
- `app/presentation` contains the static Mini App assets. Keep browser code dependency-free.
- Database changes require an Alembic migration in `migrations/versions` as well as matching
  SQLAlchemy model changes.

## Development workflow

- Install and run project commands through `uv`; dependencies are locked in `uv.lock`.
- Run `uv run --group dev pytest` and `uv run --group dev ruff check .` before handing off
  Python changes.
- Use `make up` for the full local Docker stack. Do not commit `.env`, `.runtime.env`,
  generated caches, or local database data.
- Keep commits atomic: one independently understandable change per commit, with its tests
  included in the same commit when practical.

## Conventions

- Use async SQLAlchemy and keep database queries inside `app/funnel/repositories`.
- Put use-case orchestration in services; HTTP, Telegram, and Taskiq adapters should be thin.
- Preserve the idempotency of contact submission and message delivery. Delivery state is stored
  in PostgreSQL; Taskiq/Redis only schedules and executes work.
- Dashboard endpoints must validate Telegram `initData` and restrict access to configured admins.
- Do not expose full phone numbers in dashboard responses or UI.

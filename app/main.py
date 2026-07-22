from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

from app.core.configs.settings import get_settings
from app.core.db.session import create_session_factory
from app.funnel.routers import router_v1

ROOT = Path(__file__).parent


@asynccontextmanager
async def lifespan(app: FastAPI):
    engine, sessions = create_session_factory(get_settings().database_url)
    app.state.sessions = sessions
    yield
    await engine.dispose()


app = FastAPI(title="Telegram Funnel Dashboard", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=ROOT / "presentation" / "static"), name="static")
app.include_router(router_v1, prefix="/api/v1")


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/", response_class=HTMLResponse)
async def dashboard_page() -> HTMLResponse:
    return HTMLResponse((ROOT / "presentation" / "templates" / "dashboard.html").read_text(encoding="utf-8"))

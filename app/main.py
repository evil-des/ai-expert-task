from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.core.configs.settings import get_settings
from app.core.db.session import create_session_factory
from app.dashboard.presentation import STATIC_DIR
from app.dashboard.routers import router as dashboard_router
from app.dashboard.routers import router_v1 as dashboard_router_v1


@asynccontextmanager
async def lifespan(app: FastAPI):
    engine, sessions = create_session_factory(get_settings().database_url)
    app.state.sessions = sessions
    yield
    await engine.dispose()


app = FastAPI(title="Telegram Funnel Dashboard", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
app.include_router(dashboard_router)
app.include_router(dashboard_router_v1, prefix="/api/v1")


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}

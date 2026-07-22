from fastapi import APIRouter
from fastapi.responses import HTMLResponse

from app.dashboard.presentation import TEMPLATES_DIR

router = APIRouter()


@router.get("/", response_class=HTMLResponse)
async def dashboard_page() -> HTMLResponse:
    return HTMLResponse((TEMPLATES_DIR / "dashboard.html").read_text(encoding="utf-8"))

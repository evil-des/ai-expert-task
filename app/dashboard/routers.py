from fastapi import APIRouter

from app.dashboard.routes import page
from app.dashboard.routes.v1 import dashboard

router = APIRouter()
router_v1 = APIRouter()

router.include_router(page.router)
router_v1.include_router(dashboard.router, tags=["dashboard"])

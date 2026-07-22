from fastapi import APIRouter

from app.dashboard.routes.v1 import dashboard

router_v1 = APIRouter()
router_v1.include_router(dashboard.router, tags=["dashboard"])

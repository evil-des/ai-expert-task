from fastapi import APIRouter

from app.funnel.routes.v1 import dashboard

router_v1 = APIRouter()
router_v1.include_router(dashboard.router, prefix="/funnel", tags=["funnel-dashboard"])

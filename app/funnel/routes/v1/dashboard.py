from fastapi import APIRouter, Depends

from app.core.security.telegram import require_admin
from app.funnel.dependencies.services import DashboardServiceDep

router = APIRouter()


@router.get("/dashboard")
async def dashboard(service: DashboardServiceDep, _user: dict = Depends(require_admin)) -> dict:
    return await service.snapshot()

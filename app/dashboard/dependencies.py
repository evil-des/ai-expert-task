from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.dashboard.repositories.dashboard import DashboardRepository
from app.dashboard.services.dashboard import DashboardService


async def get_session(request: Request):
    factory: async_sessionmaker[AsyncSession] = request.app.state.sessions
    async with factory() as session:
        yield session


def get_dashboard_repository(session: Annotated[AsyncSession, Depends(get_session)]) -> DashboardRepository:
    return DashboardRepository(session)


def get_dashboard_service(
    repository: Annotated[DashboardRepository, Depends(get_dashboard_repository)],
) -> DashboardService:
    return DashboardService(repository)


DashboardServiceDep = Annotated[DashboardService, Depends(get_dashboard_service)]

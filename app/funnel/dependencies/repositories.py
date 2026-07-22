from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.funnel.repositories.funnel import FunnelRepository


async def get_session(request: Request):
    factory: async_sessionmaker[AsyncSession] = request.app.state.sessions
    async with factory() as session:
        yield session


async def get_repository(session: Annotated[AsyncSession, Depends(get_session)]) -> FunnelRepository:
    return FunnelRepository(session)


FunnelRepositoryDep = Annotated[FunnelRepository, Depends(get_repository)]

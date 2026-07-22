from app.dashboard.repositories.dashboard import DashboardRepository


class DashboardService:
    def __init__(self, repository: DashboardRepository) -> None:
        self._repository = repository

    async def snapshot(self) -> dict:
        return await self._repository.snapshot()

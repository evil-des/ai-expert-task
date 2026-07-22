from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.funnel.models import FunnelUser, ScheduledMessage


class DashboardRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def snapshot(self) -> dict:
        unique_users = await self._session.scalar(select(func.count()).select_from(FunnelUser))
        starts = await self._session.scalar(select(func.coalesce(func.sum(FunnelUser.start_count), 0)))
        phones = await self._session.scalar(
            select(func.count()).select_from(FunnelUser).where(FunnelUser.phone_submitted_at.is_not(None))
        )
        statuses = await self._session.execute(
            select(ScheduledMessage.status, func.count())
            .group_by(ScheduledMessage.status)
            .order_by(ScheduledMessage.status)
        )
        registrations = await self._session.execute(
            select(FunnelUser)
            .where(FunnelUser.phone_submitted_at.is_not(None))
            .order_by(FunnelUser.phone_submitted_at.desc())
            .limit(10)
        )
        return {
            "totals": {"unique_users": unique_users or 0, "starts": starts or 0, "phones": phones or 0},
            "deliveries": dict(statuses.all()),
            "recent_registrations": [
                {
                    "telegram_id": user.telegram_id,
                    "username": user.username,
                    "first_name": user.first_name,
                    "phone": mask_phone(user.phone),
                    "registered_at": user.phone_submitted_at.isoformat() if user.phone_submitted_at else None,
                }
                for user in registrations.scalars()
            ],
        }


def mask_phone(phone: str | None) -> str | None:
    if not phone:
        return None
    return f"{'*' * max(0, len(phone) - 2)}{phone[-2:]}"

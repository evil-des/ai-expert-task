from datetime import datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.funnel.models import FunnelUser, ScheduledMessage


class FunnelRepository:
    """Persistence boundary for the registration funnel module."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_user_for_update(self, telegram_id: int) -> FunnelUser | None:
        return await self._session.get(FunnelUser, telegram_id, with_for_update=True)

    def add_user(self, user: FunnelUser) -> None:
        self._session.add(user)

    def add_scheduled_messages(self, messages: list[ScheduledMessage]) -> None:
        self._session.add_all(messages)

    async def commit(self) -> None:
        await self._session.commit()

    async def claim_due_messages(self, now: datetime, limit: int) -> list[ScheduledMessage]:
        query = (
            select(ScheduledMessage)
            .where(ScheduledMessage.status == "pending", ScheduledMessage.scheduled_at <= now)
            .order_by(ScheduledMessage.scheduled_at)
            .limit(limit)
            .with_for_update(skip_locked=True)
        )
        messages = list((await self._session.scalars(query)).all())
        for message in messages:
            message.status = "processing"
            message.attempts += 1
            message.lease_until = now + timedelta(minutes=2)
        await self._session.commit()
        return messages

    async def recover_expired_leases(self, now: datetime) -> list[int]:
        query = (
            select(ScheduledMessage)
            .where(ScheduledMessage.status == "processing", ScheduledMessage.lease_until < now)
            .with_for_update(skip_locked=True)
        )
        recovered = list((await self._session.scalars(query)).all())
        for message in recovered:
            message.status, message.lease_until = "pending", None
        await self._session.commit()
        return [message.id for message in recovered]

    async def claim_message(self, message_id: int, now: datetime) -> ScheduledMessage | None:
        query = (
            select(ScheduledMessage)
            .where(
                ScheduledMessage.id == message_id,
                ScheduledMessage.status == "pending",
                ScheduledMessage.scheduled_at <= now,
            )
            .with_for_update(skip_locked=True)
        )
        message = await self._session.scalar(query)
        if message is None:
            return None
        message.status = "processing"
        message.attempts += 1
        message.lease_until = now + timedelta(minutes=2)
        await self._session.commit()
        return message

    async def get_message_for_update(self, message_id: int) -> ScheduledMessage | None:
        return await self._session.get(ScheduledMessage, message_id, with_for_update=True)

    async def dashboard_snapshot(self) -> dict:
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
                    "phone": _mask_phone(user.phone),
                    "registered_at": user.phone_submitted_at.isoformat() if user.phone_submitted_at else None,
                }
                for user in registrations.scalars()
            ],
        }


def _mask_phone(phone: str | None) -> str | None:
    if not phone:
        return None
    return f"{'*' * max(0, len(phone) - 2)}{phone[-2:]}"

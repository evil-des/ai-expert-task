from datetime import UTC, datetime, timedelta

from app.funnel.config import FollowUpConfig
from app.funnel.models import FunnelUser, ScheduledMessage
from app.funnel.repositories.funnel import FunnelRepository


def utc_now() -> datetime:
    return datetime.now(UTC)


class RegistrationService:
    def __init__(self, repository: FunnelRepository) -> None:
        self._repository = repository

    async def record_start(self, telegram_id: int, username: str | None, first_name: str) -> None:
        user = await self._repository.get_user_for_update(telegram_id)
        if user is None:
            self._repository.add_user(
                FunnelUser(telegram_id=telegram_id, username=username, first_name=first_name, start_count=1)
            )
        else:
            user.username, user.first_name, user.start_count = username, first_name, user.start_count + 1
        await self._repository.commit()

    async def submit_phone(
        self, telegram_id: int, phone: str, follow_ups: list[FollowUpConfig]
    ) -> list[ScheduledMessage]:
        now = utc_now()
        user = await self._repository.get_user_for_update(telegram_id)
        if user is None:
            user = FunnelUser(telegram_id=telegram_id, first_name="", start_count=0)
            self._repository.add_user(user)
        if user.phone_submitted_at is not None:
            user.phone = phone
            await self._repository.commit()
            return []
        user.phone, user.phone_submitted_at = phone, now
        messages = [
            ScheduledMessage(
                user_id=telegram_id,
                sequence=index,
                text=item.text,
                scheduled_at=now + timedelta(seconds=item.delay_seconds),
                status="pending",
            )
            for index, item in enumerate(follow_ups, start=1)
        ]
        self._repository.add_scheduled_messages(messages)
        await self._repository.commit()
        return messages


class DeliveryService:
    def __init__(self, repository: FunnelRepository) -> None:
        self._repository = repository

    async def claim_due(self, limit: int = 20) -> list[ScheduledMessage]:
        return await self._repository.claim_due_messages(utc_now(), limit)

    async def recover_expired_leases(self) -> list[int]:
        return await self._repository.recover_expired_leases(utc_now())

    async def claim_message(self, message_id: int) -> ScheduledMessage | None:
        return await self._repository.claim_message(message_id, utc_now())

    async def complete(self, message_id: int, error: str | None = None) -> bool:
        message = await self._repository.get_message_for_update(message_id)
        if message is None:
            return False
        message.lease_until = None
        if error is None:
            message.status, message.sent_at, message.error = "sent", utc_now(), None
        elif message.attempts >= 3:
            message.status, message.error = "failed", error[:1000]
        else:
            message.status, message.error = "pending", error[:1000]
        await self._repository.commit()
        return error is not None and message.status == "pending"


class DashboardService:
    def __init__(self, repository: FunnelRepository) -> None:
        self._repository = repository

    async def snapshot(self) -> dict:
        return await self._repository.dashboard_snapshot()

from app.funnel.models import ScheduledMessage
from app.funnel.repositories.funnel import FunnelRepository
from app.funnel.services.time import utc_now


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

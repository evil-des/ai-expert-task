from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.core.db.base import Base
from app.funnel.config import FollowUpConfig
from app.funnel.models import ScheduledMessage
from app.funnel.repositories.funnel import FunnelRepository
from app.funnel.services.delivery import DeliveryService
from app.funnel.services.registration import RegistrationService


@pytest.fixture
async def sessions() -> async_sessionmaker:
    engine = create_async_engine("sqlite+aiosqlite://")
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    factory = async_sessionmaker(engine, expire_on_commit=False)
    yield factory
    await engine.dispose()


@pytest.mark.asyncio
async def test_phone_schedules_once_and_due_message_is_completed(sessions: async_sessionmaker) -> None:
    follow_ups = [
        FollowUpConfig(delay_seconds=10, text="First"),
        FollowUpConfig(delay_seconds=60, text="Second"),
    ]
    async with sessions() as session:
        repository = FunnelRepository(session)
        registration = RegistrationService(repository)
        delivery = DeliveryService(repository)
        await registration.record_start(42, "alice", "Alice")
        scheduled = await registration.submit_phone(42, "+79991234567", follow_ups)
        assert [(item.sequence, item.text) for item in scheduled] == [(1, "First"), (2, "Second")]
        assert await registration.submit_phone(42, "+79991234567", follow_ups) == []

        first = await session.get(ScheduledMessage, 1)
        assert first is not None
        first.scheduled_at = datetime.now(UTC) - timedelta(seconds=1)
        await session.commit()

        claimed = await delivery.claim_due()
        assert [item.id for item in claimed] == [1]
        await delivery.complete(claimed[0].id)

        saved = await session.get(ScheduledMessage, 1)
        assert saved is not None
        assert saved.status == "sent"

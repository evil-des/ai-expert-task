from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.core.db.base import Base
from app.funnel.models import FunnelUser, ScheduledMessage
from app.funnel.repositories.funnel import FunnelRepository
from app.funnel.services.delivery import DeliveryService


@pytest.fixture
async def delivery_service() -> DeliveryService:
    engine = create_async_engine("sqlite+aiosqlite://")
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    factory = async_sessionmaker(engine, expire_on_commit=False)
    async with factory() as session:
        session.add(FunnelUser(telegram_id=7, first_name="User", start_count=1))
        session.add(
            ScheduledMessage(
                user_id=7,
                sequence=1,
                text="Hello",
                scheduled_at=datetime.now(UTC) - timedelta(seconds=1),
                status="pending",
            )
        )
        await session.commit()
        yield DeliveryService(FunnelRepository(session))
    await engine.dispose()


async def test_delivery_claim_is_idempotent_and_retries_before_failure(
    delivery_service: DeliveryService,
) -> None:
    claimed = await delivery_service.claim_message(1)
    assert claimed is not None
    assert await delivery_service.claim_message(1) is None
    assert await delivery_service.complete(1, "temporary error")

    for _ in range(2):
        assert await delivery_service.claim_message(1) is not None
        await delivery_service.complete(1, "temporary error")

    assert not await delivery_service.complete(1, "not found")

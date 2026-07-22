from datetime import UTC, datetime

import pytest
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.core.db.base import Base
from app.funnel.models import FunnelUser, ScheduledMessage


@pytest.mark.asyncio
async def test_every_funnel_table_inherits_timestamps() -> None:
    engine = create_async_engine("sqlite+aiosqlite://")
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    sessions = async_sessionmaker(engine, expire_on_commit=False)
    async with sessions() as session:
        user = FunnelUser(telegram_id=100, first_name="Test", start_count=1)
        message = ScheduledMessage(
            user_id=100,
            sequence=1,
            text="Hello",
            scheduled_at=datetime.now(UTC),
            status="pending",
        )
        session.add_all([user, message])
        await session.commit()
        await session.refresh(user)
        await session.refresh(message)

        assert user.created_at is not None and user.updated_at is not None
        assert message.created_at is not None and message.updated_at is not None
    await engine.dispose()

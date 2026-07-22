from datetime import UTC, datetime

import pytest


@pytest.mark.asyncio
async def test_delivery_scheduler_delegates_one_shot_schedule(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("BOT_TOKEN", "test")
    from app.funnel.tasks import scheduler as scheduler_module

    calls: list[tuple[object, datetime, int]] = []

    async def schedule_by_time(source: object, scheduled_at: datetime, message_id: int) -> None:
        calls.append((source, scheduled_at, message_id))

    monkeypatch.setattr(scheduler_module.deliver_scheduled_message, "schedule_by_time", schedule_by_time)
    scheduled_at = datetime.now(UTC)
    await scheduler_module.TaskiqDeliveryScheduler().schedule(42, scheduled_at)

    assert calls == [(scheduler_module.schedule_source, scheduled_at, 42)]

from datetime import datetime

from app.core.tasks.broker import schedule_source
from app.funnel.tasks.delivery import deliver_scheduled_message


class TaskiqDeliveryScheduler:
    """Adapter that persists one-shot deliveries in Taskiq's Redis schedule source."""

    async def schedule(self, message_id: int, scheduled_at: datetime) -> None:
        await deliver_scheduled_message.schedule_by_time(schedule_source, scheduled_at, message_id)

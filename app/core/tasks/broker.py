from taskiq import TaskiqScheduler
from taskiq.schedule_sources import LabelScheduleSource
from taskiq_redis import ListQueueBroker, ListRedisScheduleSource

from app.core.configs.settings import get_settings

settings = get_settings()
broker = ListQueueBroker(settings.redis_url)
schedule_source = ListRedisScheduleSource(settings.redis_url)
scheduler = TaskiqScheduler(broker, sources=[schedule_source, LabelScheduleSource(broker)])

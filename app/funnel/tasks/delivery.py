import logging

from aiogram import Bot

from app.core.configs.settings import get_settings
from app.core.db.session import create_session_factory
from app.core.tasks.broker import broker
from app.funnel.repositories.funnel import FunnelRepository
from app.funnel.services.delivery import DeliveryService


@broker.task
async def deliver_scheduled_message(message_id: int) -> None:
    settings = get_settings()
    _, sessions = create_session_factory(settings.database_url)
    async with sessions() as session:
        service = DeliveryService(FunnelRepository(session))
        scheduled = await service.claim_message(message_id)
        if scheduled is None:
            return
        bot = Bot(settings.bot_token)
        try:
            await bot.send_message(scheduled.user_id, scheduled.text)
        except Exception as error:  # Persist the error before requesting Taskiq retry.
            logging.exception("Could not deliver scheduled message %s", message_id)
            retry = await service.complete(message_id, str(error))
            if retry:
                await deliver_scheduled_message.kiq(message_id)
        else:
            await service.complete(message_id)
        finally:
            await bot.session.close()


@broker.task(schedule=[{"interval": 30}])
async def recover_stuck_deliveries() -> None:
    settings = get_settings()
    _, sessions = create_session_factory(settings.database_url)
    async with sessions() as session:
        service = DeliveryService(FunnelRepository(session))
        for message_id in await service.recover_expired_leases():
            await deliver_scheduled_message.kiq(message_id)

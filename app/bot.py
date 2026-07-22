import asyncio
import logging

from aiogram import Bot, Dispatcher

from app.core.configs.settings import get_settings
from app.core.db.session import create_session_factory
from app.core.tasks.broker import broker, schedule_source
from app.funnel.config import get_funnel_config
from app.funnel.repositories.funnel import FunnelRepository
from app.funnel.services.registration import RegistrationService
from app.funnel.tasks.scheduler import TaskiqDeliveryScheduler
from app.funnel.telegram.router import router as funnel_router


async def main() -> None:
    logging.basicConfig(level=logging.INFO)
    settings = get_settings()
    _, sessions = create_session_factory(settings.database_url)
    bot = Bot(settings.bot_token)
    dispatcher = Dispatcher()
    await broker.startup()
    await schedule_source.startup()
    async with sessions() as session:
        registration_service = RegistrationService(FunnelRepository(session))
        dispatcher.workflow_data.update(
            settings=settings,
            funnel_config=get_funnel_config(),
            registration_service=registration_service,
            task_scheduler=TaskiqDeliveryScheduler(),
        )
        dispatcher.include_router(funnel_router)
        try:
            await dispatcher.start_polling(bot)
        finally:
            await bot.session.close()
            await schedule_source.shutdown()
            await broker.shutdown()


if __name__ == "__main__":
    asyncio.run(main())

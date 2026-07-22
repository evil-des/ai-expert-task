from aiogram import F, Router
from aiogram.filters import Command, CommandStart
from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    Message,
    ReplyKeyboardMarkup,
    ReplyKeyboardRemove,
    WebAppInfo,
)

from app.core.configs.settings import Settings
from app.funnel.config import FunnelConfig
from app.funnel.services.registration import RegistrationService
from app.funnel.tasks.scheduler import TaskiqDeliveryScheduler

router = Router(name="funnel")


@router.message(CommandStart())
async def start(
    message: Message,
    registration_service: RegistrationService,
    funnel_config: FunnelConfig,
) -> None:
    if not message.from_user:
        return
    await registration_service.record_start(
        message.from_user.id, message.from_user.username, message.from_user.first_name
    )
    keyboard = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="Поделиться номером", request_contact=True)]],
        resize_keyboard=True,
        one_time_keyboard=True,
    )
    await message.answer(funnel_config.messages.welcome)
    await message.answer(funnel_config.messages.request_phone, reply_markup=keyboard)


@router.message(F.contact)
async def contact(
    message: Message,
    registration_service: RegistrationService,
    funnel_config: FunnelConfig,
    task_scheduler: TaskiqDeliveryScheduler,
) -> None:
    if not message.from_user or not message.contact:
        return
    if message.contact.user_id != message.from_user.id:
        await message.answer("Пожалуйста, отправьте свой контакт через кнопку ниже.")
        return
    scheduled_messages = await registration_service.submit_phone(
        message.from_user.id, message.contact.phone_number, funnel_config.messages.follow_ups
    )
    for scheduled in scheduled_messages:
        await task_scheduler.schedule(scheduled.id, scheduled.scheduled_at)
    text = "Регистрация завершена. Скоро напишем вам!" if scheduled_messages else "Ваш номер уже сохранён."
    await message.answer(text, reply_markup=ReplyKeyboardRemove())


@router.message(Command("dashboard"))
async def dashboard(message: Message, settings: Settings) -> None:
    if not message.from_user:
        return
    if message.from_user.id not in settings.admin_ids:
        await message.answer("У вас нет доступа к дашборду.")
        return
    if not settings.webapp_url:
        await message.answer("Дашборд ещё запускается. Повторите команду через несколько секунд.")
        return
    await message.answer(
        "Открыть статистику:",
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="Открыть дашборд", web_app=WebAppInfo(url=settings.webapp_url))]
            ],
        ),
    )

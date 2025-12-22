from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message

router = Router()


@router.message(CommandStart())
async def start_cmd(message: Message):
    user_name = message.from_user.first_name or "друг"
    welcome_message = (
        f"👋 Привет, {user_name}!\n\n"
        "Отправь голосовое сообщение, и я отвечу кружочком с видео."
    )
    await message.answer(welcome_message)

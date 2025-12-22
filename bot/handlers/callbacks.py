from aiogram import F, Router
from aiogram.types import CallbackQuery

router = Router()


@router.callback_query(F.data == "about")
async def about_callback(callback: CallbackQuery):
    about_text = (
        "Это демо-бот с видео-ответами.\n"
        "Отправьте голосовое сообщение, чтобы получить ответ кружочком."
    )
    await callback.message.answer(about_text)
    await callback.answer()


@router.callback_query(F.data == "support")
async def support_callback(callback: CallbackQuery):
    support_text = "Напишите @support, если нужна помощь."
    await callback.message.answer(support_text)
    await callback.answer()

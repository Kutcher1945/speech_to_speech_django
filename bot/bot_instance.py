import logging
import os

from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.client.default import DefaultBotProperties

from bot.handlers import router

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN") or "8393550647:AAFrh6sw8tHTX2aNsJ0YLI3J5MMQzrt-wVM"

if not BOT_TOKEN:
    raise ValueError("❌ TELEGRAM_BOT_TOKEN not set and no fallback available")

bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode="HTML"))
dp = Dispatcher(storage=MemoryStorage())
dp.include_router(router)


async def run_polling():
    try:
        logger.info("🚀 Starting Aiogram polling (handle_signals=False)...")
        await dp.start_polling(bot, handle_signals=False)
    except Exception as e:
        logger.error(f"❌ Bot polling error: {e}")
        raise

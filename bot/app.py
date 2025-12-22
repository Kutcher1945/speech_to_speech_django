import logging
from aiohttp import web
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_application

from .config import load_config
from .handlers import router


logging.basicConfig(level=logging.INFO)


def build_app() -> web.Application:
    config = load_config()
    if not config.bot_token or not config.webhook_url or not config.webhook_secret:
        raise RuntimeError("BOT_TOKEN, WEBHOOK_URL, and WEBHOOK_SECRET must be set")

    bot = Bot(config.bot_token)
    dp = Dispatcher(storage=MemoryStorage())
    dp.include_router(router)

    async def on_startup(bot: Bot) -> None:
        await bot.set_webhook(
            url=config.webhook_url,
            secret_token=config.webhook_secret,
        )

    async def on_shutdown(bot: Bot) -> None:
        await bot.delete_webhook(drop_pending_updates=True)

    dp.startup.register(on_startup)
    dp.shutdown.register(on_shutdown)

    app = web.Application()
    request_handler = SimpleRequestHandler(
        dispatcher=dp,
        bot=bot,
        secret_token=config.webhook_secret,
    )
    request_handler.register(app, path=config.webhook_path)
    setup_application(app, dp, bot=bot)
    return app


def main() -> None:
    config = load_config()
    app = build_app()
    web.run_app(app, host=config.webapp_host, port=config.webapp_port)


if __name__ == "__main__":
    main()

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class BotConfig:
    bot_token: str
    webhook_url: str
    webhook_path: str
    webhook_secret: str
    webapp_host: str
    webapp_port: int
    media_root: str
    video_dir: str


def load_config() -> BotConfig:
    bot_token = os.getenv("BOT_TOKEN", "")
    webhook_path = os.getenv("WEBHOOK_PATH", "/bot/webhook")
    webhook_secret = os.getenv("WEBHOOK_SECRET", "")
    webhook_url = os.getenv("WEBHOOK_URL", "")
    webapp_host = os.getenv("WEBAPP_HOST", "0.0.0.0")
    webapp_port = int(os.getenv("WEBAPP_PORT", "8080"))
    media_root = os.getenv("BOT_MEDIA_ROOT", "media/bot_jobs")
    video_dir = os.getenv("BOT_VIDEO_DIR", "bot/video")

    return BotConfig(
        bot_token=bot_token,
        webhook_url=webhook_url,
        webhook_path=webhook_path,
        webhook_secret=webhook_secret,
        webapp_host=webapp_host,
        webapp_port=webapp_port,
        media_root=media_root,
        video_dir=video_dir,
    )

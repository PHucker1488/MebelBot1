import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


@dataclass
class Config:
    bot_token: str
    admin_ids: list[int]
    database_url: str
    whatsapp_url: str
    telegram_manager_url: str
    instagram_url: str


def load_config() -> Config:
    raw_admins = os.getenv("ADMIN_IDS", "")
    admin_ids = [int(x.strip()) for x in raw_admins.split(",") if x.strip().isdigit()]
    return Config(
        bot_token=os.getenv("BOT_TOKEN", ""),
        admin_ids=admin_ids,
        database_url=os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./furniture.db"),
        whatsapp_url=os.getenv("WHATSAPP_URL", "https://wa.me"),
        telegram_manager_url=os.getenv("TELEGRAM_MANAGER_URL", "https://t.me"),
        instagram_url=os.getenv("INSTAGRAM_URL", "https://instagram.com"),
    )


config = load_config()
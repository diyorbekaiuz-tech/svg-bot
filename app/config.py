from pathlib import Path
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    bot_token: str = "YOUR_BOT_TOKEN_HERE"
    database_url: str = "postgresql+asyncpg://bot:password@localhost:5432/svg_bot"
    redis_url: str = "redis://localhost:6379/0"
    admin_ids: list[int] = []
    daily_free_limit: int = 5
    premium_price_stars: int = 50
    media_dir: Path = Path("media")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

settings = Settings()

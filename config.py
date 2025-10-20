# bot_project/config.py
from functools import lru_cache
from pathlib import Path
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

ENV_PATH = Path(__file__).resolve().parent.parent / ".env"

class Settings(BaseSettings):
    BOT_TOKEN: str = Field(..., description="Telegram Bot Token")
    DATABASE_URL: str = Field(..., description="SQLAlchemy async URL, e.g. postgresql+asyncpg://...")
    MODERATOR_PASSWORD: str = Field(..., description="Password to elevate to moderator")
    APPLICATIONS_PER_24H: int = 3
    QUESTIONS_PER_24H: int = 5

    model_config = SettingsConfigDict(
        env_file=str(ENV_PATH),
        case_sensitive=True,
        extra="ignore",
    )

@lru_cache
def get_settings() -> Settings:
    return Settings()

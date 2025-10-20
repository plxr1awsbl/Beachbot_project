# bot_project/database/db.py
from __future__ import annotations
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from bot_project.config import get_settings
from bot_project.database.models import Base

_settings = get_settings()

# Для SQLite строка вида "sqlite+aiosqlite:///./dev.db"
engine = create_async_engine(
    _settings.DATABASE_URL,
    echo=False,
    pool_pre_ping=True,
)

SessionLocal = async_sessionmaker(bind=engine, expire_on_commit=False, class_=AsyncSession)

async def init_models() -> None:
    """Создает таблицы при первом запуске (без Alembic)."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

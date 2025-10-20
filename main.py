# bot_project/main.py
import asyncio
from aiogram import Bot, Dispatcher
from loguru import logger

from bot_project.config import get_settings
from bot_project.database.db import init_models
from bot_project.middleware.language_middleware import LanguageMiddleware
from bot_project.middleware.idle_timeout import IdleTimeoutMiddleware
from bot_project.handlers import start as start_handlers
from bot_project.handlers import send_flow as send_handlers
from bot_project.handlers import question_flow as question_handlers
from bot_project.handlers import moderators as moderator_handlers
from bot_project.handlers import common as common_handlers



async def main():
    settings = get_settings()
    logger.remove()
    logger.add(lambda msg: print(msg, end=""))

    await init_models()
    logger.info("DB initialized")

    bot = Bot(token=settings.BOT_TOKEN)
    dp = Dispatcher()

    # Middleware для языка
    dp.update.outer_middleware(LanguageMiddleware())
    dp.update.outer_middleware(IdleTimeoutMiddleware())

    # Роутеры
    dp.include_router(start_handlers.router)
    dp.include_router(send_handlers.router)
    dp.include_router(question_handlers.router)
    dp.include_router(moderator_handlers.router)
    dp.include_router(common_handlers.router)

    logger.info("Starting polling…")
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        pass

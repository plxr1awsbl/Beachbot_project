# bot_project/middlewares/language_middleware.py
from __future__ import annotations
from typing import Any, Callable, Dict, Awaitable
from aiogram import BaseMiddleware
from aiogram.types import TelegramObject

from bot_project.database.db import SessionLocal
from bot_project.database.models import User

class LanguageMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        # default lang if user not known yet
        lang = "en"
        from_user = getattr(event, "from_user", None)
        if from_user:
            user_id = from_user.id
            async with SessionLocal() as session:
                u = await session.get(User, user_id)
                if u and u.language:
                    lang = u.language
        data["lang"] = lang
        return await handler(event, data)

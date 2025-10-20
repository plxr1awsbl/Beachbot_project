# bot_project/middlewares/idle_timeout.py
from __future__ import annotations
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Awaitable, Callable
from aiogram import BaseMiddleware
from aiogram.types import TelegramObject

from aiogram.fsm.context import FSMContext
from bot_project.config import get_settings
from bot_project.utils.i18n import t
from bot_project.keyboards.main_menu import main_menu

settings = get_settings()

def _now():
    return datetime.now(timezone.utc)

class IdleTimeoutMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        # получаем FSMContext если есть
        state: FSMContext | None = data.get("state")
        lang: str = data.get("lang", "ru")
        if state:
            st = await state.get_state()
            if st:
                d = await state.get_data()
                last = d.get("_updated_at")
                if isinstance(last, str):
                    try:
                        last = datetime.fromisoformat(last)
                    except Exception:
                        last = None
                if last:
                    delta = _now() - last
                    if delta > timedelta(minutes=settings.IDLE_TIMEOUT_MIN):
                        await state.clear()
                        # мягко сообщим и покажем меню
                        if hasattr(event, "message") and event.message:
                            await event.message.answer(t("done", lang), reply_markup=main_menu(t, lang))
                        elif hasattr(event, "callback_query") and event.callback_query and event.callback_query.message:
                            await event.callback_query.message.answer(t("done", lang), reply_markup=main_menu(t, lang))

        # перед вызовом хендлера отметим «текущую активность»
        if state:
            await state.update_data(_updated_at=_now().isoformat())

        return await handler(event, data)

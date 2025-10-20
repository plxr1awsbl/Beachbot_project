from __future__ import annotations
from typing import Iterable, Optional, List, Dict, Any
from aiogram import Bot
from sqlalchemy import select
from bot_project.database.db import SessionLocal
from bot_project.database.models import User, Application, Question
from bot_project.utils.i18n import t
from bot_project.config import get_settings

settings = get_settings()

async def _moderator_ids(session) -> List[int]:
    if settings.SUPER_MOD_CHAT_ID and settings.SUPER_MOD_CHAT_ID != 0:
        return [int(settings.SUPER_MOD_CHAT_ID)]
    rows = (await session.execute(select(User.user_id).where(User.is_moderator.is_(True)))).scalars().all()
    return list(map(int, rows))

async def notify_application(bot: Bot, app: Application, author: Optional[User], lang: str = "ru"):
    async with SessionLocal() as s:
        targets = await _moderator_ids(s)

    who = t("mod.ping.app.anonymous", lang) if app.is_anonymous else (f"@{author.username}" if (author and author.username) else str(app.user_id))
    title = t("mod.ping.app.title", lang).format(id=app.id)
    head = f"{title}\n{t('mod.ping.app.user', lang).format(who=who)}"
    if app.text:
        head += f"\n{t('mod.ping.app.text', lang).format(text=app.text)}"

    for chat_id in targets:
        # Шлём заголовок
        await bot.send_message(chat_id, head)
        # Шлём медиа по очереди (без альбомов, чтобы просто и надёжно)
        for item in app.media:
            if item.get("type") == "photo":
                await bot.send_photo(chat_id, item["file_id"])
            elif item.get("type") == "video":
                await bot.send_video(chat_id, item["file_id"])

async def notify_question(bot: Bot, q: Question, author: Optional[User], lang: str = "ru"):
    async with SessionLocal() as s:
        targets = await _moderator_ids(s)

    uname = author.username if author and author.username else ""
    title = t("mod.ping.q.title", lang).format(id=q.id)
    body = f"{title}\n{t('mod.ping.q.user', lang).format(u=uname)}\n{t('mod.ping.q.text', lang).format(text=q.question_text)}"

    for chat_id in targets:
        await bot.send_message(chat_id, body)

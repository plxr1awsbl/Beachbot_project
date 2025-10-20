from __future__ import annotations
from aiogram import Router
from aiogram.filters import CommandObject, Command
from aiogram.types import Message

from bot_project.database.db import SessionLocal
from bot_project.database.models import User
from bot_project.config import get_settings
from bot_project.utils.i18n import t

router = Router()
settings = get_settings()

@router.message(Command("moderator"))
async def become_moderator(msg: Message, command: CommandObject, lang: str):
    # /moderator <password>
    if not command.args:
        await msg.answer(t("mod.add.hint", lang))
        return

    if command.args.strip() != settings.MODERATOR_PASSWORD:
        await msg.answer(t("mod.add.fail", lang))
        return

    async with SessionLocal() as s:
        u = await s.get(User, msg.from_user.id)
        if u is None:
            u = User(user_id=msg.from_user.id, username=msg.from_user.username, language=lang, is_moderator=True)
            s.add(u)
        else:
            u.is_moderator = True
            u.username = msg.from_user.username
            u.language = lang
        await s.commit()

    await msg.answer(t("mod.add.ok", lang))

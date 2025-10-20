# bot_project/handlers/start.py
from __future__ import annotations
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command

from bot_project.database.db import SessionLocal
from bot_project.database.models import User
from bot_project.keyboards.main_menu import main_menu
from bot_project.utils.i18n import t

router = Router()

def language_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🇷🇺 Русский", callback_data="set_lang:ru")],
        [InlineKeyboardButton(text="🇬🇧 English", callback_data="set_lang:en")],
        [InlineKeyboardButton(text="🇹🇭 ไทย", callback_data="set_lang:th")],
    ])

async def _user_exists(user_id: int) -> bool:
    async with SessionLocal() as s:
        return await s.get(User, user_id) is not None

@router.message(Command("start"))
async def cmd_start(msg: Message, lang: str):
    # Если пользователя ещё нет — сначала выбор языка
    if not await _user_exists(msg.from_user.id):
        await msg.answer(t("start.choose_language", lang), reply_markup=language_keyboard())
        return
    # Иначе — приветствие и главное меню
    await msg.answer(t("start.greeting", lang), reply_markup=main_menu(t, lang))

@router.message(Command("language"))
async def cmd_language(msg: Message, lang: str):
    await msg.answer(t("start.choose_language", lang), reply_markup=language_keyboard())

@router.callback_query(F.data.startswith("set_lang:"))
async def on_set_language(cb: CallbackQuery, lang: str):
    _, chosen = cb.data.split(":", 1)
    user_id = cb.from_user.id
    username = cb.from_user.username

    async with SessionLocal() as s:
        u = await s.get(User, user_id)
        if u is None:
            u = User(user_id=user_id, username=username, language=chosen, is_moderator=False)
            s.add(u)
        else:
            u.language = chosen
            u.username = username
        await s.commit()

    await cb.message.edit_text(t("language.changed", chosen))
    await cb.message.answer(t("start.greeting", chosen), reply_markup=main_menu(t, chosen))
    await cb.answer()

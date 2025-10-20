# bot_project/handlers/common.py
from __future__ import annotations
from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message
from aiogram.fsm.context import FSMContext

from bot_project.utils.i18n import t
from bot_project.keyboards.main_menu import main_menu

router = Router()

@router.message(Command("cancel"))
async def cancel_cmd(msg: Message, state: FSMContext, lang: str):
    await state.clear()
    await msg.answer(t("start.greeting", lang), reply_markup=main_menu(t, lang))

# Если пользователь пришлет текст "Отмена/Cancel/ยกเลิก"
@router.message(F.text.func(lambda x: x and x.lower() in {"отмена","cancel","ยกเลิก"}))
async def cancel_text(msg: Message, state: FSMContext, lang: str):
    await state.clear()
    await msg.answer(t("start.greeting", lang), reply_markup=main_menu(t, lang))

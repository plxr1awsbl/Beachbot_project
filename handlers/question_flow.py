# bot_project/handlers/question_flow.py
from __future__ import annotations
import contextlib
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.context import FSMContext

from bot_project.database.db import SessionLocal
from bot_project.database.models import User, Question
from bot_project.utils.i18n import t
from bot_project.utils.spam_control import can_submit_question
from bot_project.keyboards.question_menu import ik_question_controls
from bot_project.keyboards.main_menu import main_menu
from bot_project.utils.cb import AskCB

router = Router()

class QStates(StatesGroup):
    WAIT_TEXT = State()

# Вход из главного меню (Reply-кнопка)
@router.message(F.text.regexp(r"^❓"))
async def ask_entry(msg: Message, state: FSMContext, lang: str):
    await state.set_state(QStates.WAIT_TEXT)
    sent = await msg.answer(t("ask.inline.hint", lang), reply_markup=ik_question_controls(t, lang))
    await state.update_data(card_msg_id=sent.message_id, question_text=None)

# Пользователь прислал текст вопроса
@router.message(QStates.WAIT_TEXT, F.text)
async def ask_text(msg: Message, state: FSMContext, lang: str):
    await state.update_data(question_text=msg.text)

# Callback: отправить/отмена
@router.callback_query(AskCB.filter())
async def ask_controls(cb: CallbackQuery, state: FSMContext, lang: str, callback_data: AskCB):
    await cb.answer()
    act = callback_data.action

    if act == "cancel":
        # удаляем карточку, шлём "done" и главное меню
        try:
            await cb.message.delete()
        except Exception:
            # если удалить не получилось (старое/нет прав) — fallback на edit
            with contextlib.suppress(Exception):
                await cb.message.edit_text(t("done", lang))
        await state.clear()
        await cb.message.answer(t("done", lang))
        await cb.message.answer(t("start.greeting", lang), reply_markup=main_menu(t, lang))
        return

    if act == "submit":
        # лимит?
        if not await can_submit_question(cb.from_user.id):
            try:
                await cb.message.delete()
            except Exception:
                with contextlib.suppress(Exception):
                    await cb.message.edit_text(t("limits.hit", lang))
            await state.clear()
            await cb.message.answer(t("limits.hit", lang))
            await cb.message.answer(t("start.greeting", lang), reply_markup=main_menu(t, lang))
            return

        data = await state.get_data()
        qtext = data.get("question_text")
        if not qtext:
            # нет текста — оставим карточку, просто подсветим хинт
            await cb.message.edit_text(t("ask.inline.hint", lang), reply_markup=ik_question_controls(t, lang))
            return

        # сохраняем вопрос
        async with SessionLocal() as s:
            u = await s.get(User, cb.from_user.id)
            if u is None:
                u = User(user_id=cb.from_user.id, username=cb.from_user.username, language=lang)
                s.add(u); await s.flush()
            q = Question(user_id=u.user_id, question_text=qtext)
            s.add(Question(user_id=u.user_id, question_text=qtext))
            await s.commit()
            
        from bot_project.utils.notify import notify_question
        await notify_question(cb.bot, q, u, lang)

        await state.clear()

        # удаляем карточку и присылаем два новых сообщения: подтверждение и меню
        try:
            await cb.message.delete()
        except Exception:
            with contextlib.suppress(Exception):
                await cb.message.edit_text(t("ask.submitted", lang))

        await cb.message.answer(t("ask.submitted", lang))
        await cb.message.answer(t("start.greeting", lang), reply_markup=main_menu(t, lang))
        return
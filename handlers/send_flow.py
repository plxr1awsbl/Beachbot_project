# bot_project/handlers/send_flow.py
from __future__ import annotations
import contextlib
from typing import List, Dict, Any

from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.context import FSMContext

from bot_project.database.db import SessionLocal
from bot_project.database.models import Application, User
from bot_project.keyboards.send_menu import ik_media_stage, ik_text_decision, ik_anon_decision, ik_confirm
from bot_project.keyboards.main_menu import main_menu
from bot_project.utils.i18n import t
from bot_project.utils.media_validation import normalize_message_media
from bot_project.utils.spam_control import can_submit_application
from bot_project.utils.cb import SendCB

router = Router()

class SendStates(StatesGroup):
    MEDIA = State()
    TEXT_DECISION = State()
    TEXT_INPUT = State()
    ANON = State()
    CONFIRM = State()

# Старт из главного меню (Reply-кнопка)
@router.message(F.text.regexp(r"^📤"))
async def start_send_flow(msg: Message, state: FSMContext, lang: str):
    await state.set_state(SendStates.MEDIA)
    sent = await msg.answer(t("send.step1.ask_media", lang), reply_markup=ik_media_stage(t, lang))
    await state.update_data(media=[], text=None, is_anonymous=False, card_msg_id=sent.message_id)

# Приём медиа (несколько подряд). Карточку не меняем.
@router.message(SendStates.MEDIA, F.content_type.in_({"photo", "video"}))
async def collect_media(msg: Message, state: FSMContext, lang: str):
    norm = normalize_message_media(msg)
    if not norm:
        await msg.answer(t("error.format", lang))
        return
    data = await state.get_data()
    media: List[Dict[str, Any]] = data.get("media", [])
    media.extend(norm)
    await state.update_data(media=media)
    await msg.answer(t("send.media.added", lang).format(n=len(media), done=t("send.media.done", lang)))

# Callback «Готово» с медиа-этапа
@router.callback_query(SendCB.filter(F.action == "done"))
async def cb_done(cb: CallbackQuery, state: FSMContext, lang: str):
    await cb.answer()
    data = await state.get_data()
    if not data.get("media"):
        # нет медиа — оставляем карточку на том же шаге
        with contextlib.suppress(Exception):
            await cb.message.edit_text(t("send.need_media_first", lang), reply_markup=ik_media_stage(t, lang))
        return

    # есть медиа → удаляем карточку и отправляем НОВОЕ сообщение со следующим этапом
    with contextlib.suppress(Exception):
        await cb.message.delete()

    await state.set_state(SendStates.TEXT_DECISION)
    sent = await cb.message.answer(t("send.step2.ask_text", lang), reply_markup=ik_text_decision(t, lang))
    # обновим "активную карточку" на новый message_id (на случай дальнейших back/reset)
    await state.update_data(card_msg_id=sent.message_id)

# Callback: выбор «ввести текст» / «пропустить»
@router.callback_query(SendCB.filter(F.action.in_({"text_write", "text_skip"})))
async def cb_text_choice(cb: CallbackQuery, state: FSMContext, lang: str, callback_data: SendCB):
    await cb.answer()
    if callback_data.action == "text_write":
        await state.set_state(SendStates.TEXT_INPUT)
        await cb.message.edit_text(t("send.step2.enter_text", lang))  # дальше ждём обычное текст-сообщение
    else:
        await state.update_data(text=None)
        await state.set_state(SendStates.ANON)
        await cb.message.edit_text(t("send.step3.anon", lang), reply_markup=ik_anon_decision(t, lang))

# Ввод текста описания — обычным сообщением
@router.message(SendStates.TEXT_INPUT, F.text)
async def text_input(msg: Message, state: FSMContext, lang: str):
    # поддержим "Отмена" и "Назад" текстом, если пользователь их напишет
    if msg.text == t("cancel", lang):
        await state.clear()
        await msg.answer(t("start.greeting", lang), reply_markup=main_menu(t, lang))
        return
    if msg.text == t("back", lang):
        await state.set_state(SendStates.TEXT_DECISION)
        sent = await msg.answer(t("send.step2.ask_text", lang), reply_markup=ik_text_decision(t, lang))
        await state.update_data(card_msg_id=sent.message_id)
        return

    # обычный ввод описания
    await state.update_data(text=msg.text)
    await state.set_state(SendStates.ANON)

    # показываем следующий этап НОВЫМ сообщением (а не редактируем старое)
    data = await state.get_data()
    mid = data.get("card_msg_id")
    # удалим старую карточку, если была
    if mid:
        with contextlib.suppress(Exception):
            await msg.bot.delete_message(chat_id=msg.chat.id, message_id=mid)

    sent = await msg.answer(t("send.step3.anon", lang), reply_markup=ik_anon_decision(t, lang))
    await state.update_data(card_msg_id=sent.message_id)


# Callback: анонимность да/нет
@router.callback_query(SendCB.filter(F.action.in_({"anon_yes", "anon_no"})))
async def cb_anon(cb: CallbackQuery, state: FSMContext, lang: str, callback_data: SendCB):
    await cb.answer()
    await state.update_data(is_anonymous=(callback_data.action == "anon_yes"))
    await state.set_state(SendStates.CONFIRM)
    await cb.message.edit_text(t("send.step4.confirm", lang), reply_markup=ik_confirm(t, lang))

# Общий обработчик back/cancel/reset/submit
@router.callback_query(SendCB.filter())
async def cb_generic(cb: CallbackQuery, state: FSMContext, lang: str, callback_data: SendCB):
    act = callback_data.action
    await cb.answer()

    if act == "submit":
        if not await can_submit_application(cb.from_user.id):
            await state.clear()
            with contextlib.suppress(Exception):
                await cb.message.delete()
            await cb.message.answer(t("limits.hit", lang))
            await cb.message.answer(t("start.greeting", lang), reply_markup=main_menu(t, lang))
            return

        data = await state.get_data()
        async with SessionLocal() as s:
            u = await s.get(User, cb.from_user.id)
            if u is None:
                u = User(user_id=cb.from_user.id, username=cb.from_user.username, language=lang)
                s.add(u)
                await s.flush()

            app = Application(
                user_id=u.user_id,
                media=data["media"],
                text=data.get("text"),
                is_anonymous=bool(data.get("is_anonymous", False)),
            )
            s.add(app)
            await s.commit()

            # ⚠️ ВАЖНО: уведомляем модераторов здесь, пока app/u "живые"
            from bot_project.utils.notify import notify_application
            await notify_application(cb.bot, app, u, lang)

        await state.clear()
        with contextlib.suppress(Exception):
            await cb.message.delete()
        await cb.message.answer(t("send.submitted", lang))
        await cb.message.answer(t("start.greeting", lang), reply_markup=main_menu(t, lang))
        return

    if act == "reset":
        await state.set_state(SendStates.MEDIA)
        await state.update_data(media=[], text=None, is_anonymous=False)
        with contextlib.suppress(Exception):
            await cb.message.delete()
        sent = await cb.message.answer(t("send.step1.ask_media", lang), reply_markup=ik_media_stage(t, lang))
        await state.update_data(card_msg_id=sent.message_id)
        return

    if act == "back":
        current = await state.get_state()
        with contextlib.suppress(Exception):
            await cb.message.delete()

        if current == SendStates.CONFIRM:
            await state.set_state(SendStates.ANON)
            sent = await cb.message.answer(t("send.step3.anon", lang), reply_markup=ik_anon_decision(t, lang))
        elif current == SendStates.ANON:
            await state.set_state(SendStates.TEXT_DECISION)
            sent = await cb.message.answer(t("send.step2.ask_text", lang), reply_markup=ik_text_decision(t, lang))
        else:
            await state.set_state(SendStates.MEDIA)
            sent = await cb.message.answer(t("send.step1.ask_media", lang), reply_markup=ik_media_stage(t, lang))

        await state.update_data(card_msg_id=sent.message_id)
        return

    if act == "cancel":
        await state.clear()
        with contextlib.suppress(Exception):
            await cb.message.delete()
        # сразу показываем главное меню, как ты просил
        await cb.message.answer(t("start.greeting", lang), reply_markup=main_menu(t, lang))
        return

# bot_project/keyboards/send_menu.py
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from bot_project.utils.cb import SendCB

def ik_media_stage(t, lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t("send.media.done", lang), callback_data=SendCB(action="done").pack())],
        [InlineKeyboardButton(text=t("back", lang), callback_data=SendCB(action="back").pack()),
         InlineKeyboardButton(text=t("cancel", lang), callback_data=SendCB(action="cancel").pack())],
    ])

def ik_text_decision(t, lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t("send.step2.write_text", lang), callback_data=SendCB(action="text_write").pack()),
         InlineKeyboardButton(text=t("send.step2.skip", lang), callback_data=SendCB(action="text_skip").pack())],
        [InlineKeyboardButton(text=t("back", lang), callback_data=SendCB(action="back").pack()),
         InlineKeyboardButton(text=t("cancel", lang), callback_data=SendCB(action="cancel").pack())],
    ])

def ik_anon_decision(t, lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t("yes", lang), callback_data=SendCB(action="anon_yes").pack()),
         InlineKeyboardButton(text=t("no", lang), callback_data=SendCB(action="anon_no").pack())],
        [InlineKeyboardButton(text=t("back", lang), callback_data=SendCB(action="back").pack()),
         InlineKeyboardButton(text=t("cancel", lang), callback_data=SendCB(action="cancel").pack())],
    ])

def ik_confirm(t, lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t("send.submit", lang), callback_data=SendCB(action="submit").pack()),
         InlineKeyboardButton(text=t("send.reset", lang), callback_data=SendCB(action="reset").pack())],
        [InlineKeyboardButton(text=t("back", lang), callback_data=SendCB(action="back").pack()),
         InlineKeyboardButton(text=t("cancel", lang), callback_data=SendCB(action="cancel").pack())],
    ])

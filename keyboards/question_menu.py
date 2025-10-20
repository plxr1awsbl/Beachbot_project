# bot_project/keyboards/question_menu.py
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from bot_project.utils.cb import AskCB

def ik_question_controls(t, lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t("ask.submit", lang), callback_data=AskCB(action="submit").pack()),
         InlineKeyboardButton(text=t("ask.cancel", lang), callback_data=AskCB(action="cancel").pack())]
    ])

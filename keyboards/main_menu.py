# bot_project/keyboards/main_menu.py
from __future__ import annotations
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

def main_menu(t, lang: str) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=t("menu.send", lang)), KeyboardButton(text=t("menu.ask", lang))]
        ],
        resize_keyboard=True,
        input_field_placeholder=t("start.greeting", lang),
    )

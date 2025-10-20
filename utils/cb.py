# bot_project/utils/cb.py
from aiogram.filters.callback_data import CallbackData

class SendCB(CallbackData, prefix="send"):
    action: str  # done|text_write|text_skip|anon_yes|anon_no|submit|reset|back|cancel

class AskCB(CallbackData, prefix="ask"):
    action: str  # submit|cancel

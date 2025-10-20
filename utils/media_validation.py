# bot_project/utils/media_validation.py
from __future__ import annotations
from aiogram.types import Message

ALLOWED = {"photo", "video"}

def normalize_message_media(msg: Message):
    """
    Возвращает список элементов [{file_id, type}], либо None если медиа нет/неподдерживаемое.
    Для photo берём max-size вариант.
    """
    items = []
    if msg.photo:
        file_id = msg.photo[-1].file_id
        items.append({"file_id": file_id, "type": "photo"})
    elif msg.video:
        items.append({"file_id": msg.video.file_id, "type": "video"})
    else:
        return None
    return items

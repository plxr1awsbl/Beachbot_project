# bot_project/utils/media_validation.py
from __future__ import annotations
from aiogram.types import Message

# ~50MB — под хостинги/мобильных пользователей; при необходимости поправишь
MAX_VIDEO_SIZE = 50 * 1024 * 1024  # 50 MB
MAX_VIDEO_DURATION = 180  # 3 minutes

def normalize_message_media(msg: Message):
    """
    Возвращает список [{file_id, type}] или None если неподдерживаемое.
    """
    items = []
    if msg.photo:
        file_id = msg.photo[-1].file_id
        items.append({"file_id": file_id, "type": "photo"})
    elif msg.video:
        v = msg.video
        if v.file_size and v.file_size > MAX_VIDEO_SIZE:
            return None
        if v.duration and v.duration > MAX_VIDEO_DURATION:
            return None
        items.append({"file_id": v.file_id, "type": "video"})
    else:
        return None
    return items

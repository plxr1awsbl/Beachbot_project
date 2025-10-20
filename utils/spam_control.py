# bot_project/utils/spam_control.py
from __future__ import annotations
from datetime import datetime, timedelta, timezone
from sqlalchemy import select, func
from bot_project.database.db import SessionLocal
from bot_project.database.models import Application, Question
from bot_project.config import get_settings

settings = get_settings()

def _utcnow() -> datetime:
    return datetime.now(timezone.utc)

async def can_submit_application(user_id: int) -> bool:
    since = _utcnow() - timedelta(hours=24)
    async with SessionLocal() as s:
        q = select(func.count()).select_from(Application).where(
            Application.user_id == user_id,
            Application.created_at >= since
        )
        total = (await s.execute(q)).scalar_one()
    return total < settings.APPLICATIONS_PER_24H

async def can_submit_question(user_id: int) -> bool:
    since = _utcnow() - timedelta(hours=24)
    async with SessionLocal() as s:
        q = select(func.count()).select_from(Question).where(
            Question.user_id == user_id,
            Question.created_at >= since
        )
        total = (await s.execute(q)).scalar_one()
    return total < settings.QUESTIONS_PER_24H

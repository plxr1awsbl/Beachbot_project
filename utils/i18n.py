# bot_project/utils/i18n.py
from __future__ import annotations
import json
from functools import lru_cache
from pathlib import Path

LOCALES_DIR = Path(__file__).resolve().parent.parent / "locales"

@lru_cache
def _load(lang: str) -> dict:
    path = LOCALES_DIR / f"{lang}.json"
    if not path.exists():
        # graceful fallback
        path = LOCALES_DIR / "en.json"
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def t(key: str, lang: str) -> str:
    data = _load(lang)
    return data.get(key, key)

C_BG = "#080E12"
C_SIDEBAR = "#0F171E"
C_CARD = "#121C26"
C_ACCENT = "#00F5D4"
C_VIOLET = "#8B5CF6"
C_TEXT = "#F5F8F8"
C_TEXT_DIM = "#94A3B8"
C_BORDER = "#1E293B"
C_SUCCESS = "#22C55E"
C_WARN = "#F59E0B"
C_DANGER = "#EF4444"

import json
import os

T = {}
try:
    _base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    with open(os.path.join(_base, "data", "ui_locales.json"), "r", encoding="utf-8") as f:
        T = json.load(f)
except Exception as e:
    print(f"Error loading UI locales: {e}")

from core.system_state import SYSTEM_STATE

def t(key):
    lang = SYSTEM_STATE.get("language", "PT")
    entry = T.get(key, {})
    return entry.get(lang, entry.get("PT", key))

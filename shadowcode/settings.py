"""Persistent settings for ShadowCode."""

import json
import os

CONFIG_DIR = os.path.expanduser("~/.config/ShadowCode")
CONFIG_FILE = os.path.join(CONFIG_DIR, "settings.json")

DEFAULTS = {
    "editor_font_size": 12,
    "editor_font_family": "DejaVu Sans Mono",
    "word_wrap": False,
    "line_numbers": True,
    "interface_font_size": 12,
    "auto_indent": True,
    "auto_close_brackets": True,
}


def load_settings():
    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception:
        data = {}
    merged = dict(DEFAULTS)
    merged.update({k: v for k, v in data.items() if k in DEFAULTS})
    return merged


def save_settings(settings):
    os.makedirs(CONFIG_DIR, exist_ok=True)
    try:
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(settings, f, indent=2)
    except Exception:
        pass

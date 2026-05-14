import json
import os
import sys

_strings = {}
_lang = "en"
_callbacks = []


def resource_path(relative):
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.dirname(__file__)))
    return os.path.join(base, relative)


def load_language(lang: str):
    global _strings, _lang
    _lang = lang
    path = resource_path(os.path.join("i18n", f"{lang}.json"))
    with open(path, "r", encoding="utf-8") as f:
        _strings = json.load(f)
    for cb in _callbacks:
        cb()


def t(key: str) -> str:
    return _strings.get(key, key)


def get_lang() -> str:
    return _lang


def register_refresh(callback):
    """Register a callback to be called when language changes."""
    _callbacks.append(callback)


def unregister_refresh(callback):
    if callback in _callbacks:
        _callbacks.remove(callback)

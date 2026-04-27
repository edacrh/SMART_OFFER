# -*- coding: utf-8 -*-
"""Lightweight bilingual helpers for UI and user-facing messages."""

from __future__ import annotations

from typing import Any

SUPPORTED_LANGUAGES = ("en", "tr")


def get_language(source: Any = None) -> str:
    if isinstance(source, dict):
        language = str(source.get("language", "tr")).lower()
    elif isinstance(source, str):
        language = source.lower()
    else:
        language = "tr"
    return language if language in SUPPORTED_LANGUAGES else "tr"


def txt(source: Any, en_text: str, tr_text: str) -> str:
    return tr_text if get_language(source) == "tr" else en_text


def translate_confidence(value: str | None, source: Any = None) -> str:
    mapping = {
        "High": txt(source, "High", "Yüksek"),
        "Medium": txt(source, "Medium", "Orta"),
        "Low": txt(source, "Low", "Düşük"),
        "Requires Review": txt(source, "Requires Review", "İnceleme Gerekli"),
        "Unknown": txt(source, "Unknown", "Bilinmiyor"),
        None: "",
    }
    return mapping.get(value, value or "")


def translate_risk_level(value: str | None, source: Any = None) -> str:
    mapping = {
        "Low": txt(source, "Low", "Düşük"),
        "Medium": txt(source, "Medium", "Orta"),
        "High": txt(source, "High", "Yüksek"),
        "Review": txt(source, "Review", "İnceleme"),
        "Unknown": txt(source, "Unknown", "Bilinmiyor"),
        None: "",
    }
    return mapping.get(value, value or "")

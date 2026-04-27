# -*- coding: utf-8 -*-
"""Rating parser with business guardrails aligned to the current sales policy."""

from __future__ import annotations

import re
from dataclasses import dataclass

from app.i18n import get_language, txt

SUSPICIOUS_VALUES = {"27", "22", "0", "99", ""}
VALID_LETTERS = {"A", "O"}
MAX_RATING_NUMBER = 14
CREDIT_CUTOFF = 4
NEW_PRODUCT_MAX = 6
HIGH_RISK_THRESHOLD = 7


@dataclass
class ParsedRating:
    raw: str
    rating_letter: str | None
    rating_number: int | None
    is_valid_format: bool
    is_valid: bool
    is_credit_eligible: bool
    is_risk_alert: bool
    is_manual_review_required: bool
    warning_code: str
    warning_message: str


def parse_rating(raw_value) -> ParsedRating:
    if raw_value is None or (isinstance(raw_value, float) and str(raw_value) == "nan"):
        return ParsedRating(
            raw="",
            rating_letter=None,
            rating_number=None,
            is_valid_format=False,
            is_valid=False,
            is_credit_eligible=False,
            is_risk_alert=False,
            is_manual_review_required=False,
            warning_code="missing",
            warning_message="Rating missing.",
        )

    raw_str = str(raw_value).strip().upper()

    if raw_str in SUSPICIOUS_VALUES or re.fullmatch(r"\d+", raw_str):
        return ParsedRating(
            raw=raw_str,
            rating_letter=None,
            rating_number=None,
            is_valid_format=False,
            is_valid=False,
            is_credit_eligible=False,
            is_risk_alert=False,
            is_manual_review_required=False,
            warning_code="placeholder",
            warning_message=f"Rating '{raw_str}' appears to be a placeholder value.",
        )

    match = re.fullmatch(r"([A-Z]+)(\d+)", raw_str)
    if not match:
        return ParsedRating(
            raw=raw_str,
            rating_letter=None,
            rating_number=None,
            is_valid_format=False,
            is_valid=False,
            is_credit_eligible=False,
            is_risk_alert=False,
            is_manual_review_required=False,
            warning_code="format",
            warning_message=f"Rating '{raw_str}' is not in a recognized format (expected A1 or O3).",
        )

    letter = match.group(1)
    number = int(match.group(2))

    if letter not in VALID_LETTERS:
        return ParsedRating(
            raw=raw_str,
            rating_letter=letter,
            rating_number=number,
            is_valid_format=False,
            is_valid=False,
            is_credit_eligible=False,
            is_risk_alert=False,
            is_manual_review_required=False,
            warning_code="letter",
            warning_message=f"Rating letter '{letter}' is not recognized. Expected A or O.",
        )

    if number < 1 or number > MAX_RATING_NUMBER:
        return ParsedRating(
            raw=raw_str,
            rating_letter=letter,
            rating_number=number,
            is_valid_format=False,
            is_valid=False,
            is_credit_eligible=False,
            is_risk_alert=False,
            is_manual_review_required=False,
            warning_code="range",
            warning_message=f"Rating number {number} is outside the supported range.",
        )

    is_credit_eligible = number <= CREDIT_CUTOFF
    is_high_risk = number >= HIGH_RISK_THRESHOLD

    warning_code = "ok"
    warning_message = ""

    if is_high_risk:
        warning_code = "manual_review_high_risk"
        warning_message = (
            f"Rating {raw_str} is in the A7+/O7+ band. Manual review is required and risk should be treated as high."
        )
    elif not is_credit_eligible:
        warning_code = "credit_restricted"
        warning_message = f"Rating {raw_str}: credit products should not be offered."

    return ParsedRating(
        raw=raw_str,
        rating_letter=letter,
        rating_number=number,
        is_valid_format=True,
        is_valid=True,
        is_credit_eligible=is_credit_eligible,
        is_risk_alert=is_high_risk,
        is_manual_review_required=is_high_risk,
        warning_code=warning_code,
        warning_message=warning_message,
    )


def format_rating_warning(parsed: ParsedRating, language="en") -> str:
    lang = get_language(language)
    code = parsed.warning_code

    if code == "missing":
        return txt(lang, "Rating missing.", "Rating bilgisi eksik.")
    if code == "placeholder":
        return txt(
            lang,
            f"Rating '{parsed.raw}' appears to be a placeholder value.",
            f"Rating '{parsed.raw}' placeholder değer gibi görünüyor.",
        )
    if code == "format":
        return txt(
            lang,
            f"Rating '{parsed.raw}' is not in a recognized format (expected A1 or O3).",
            f"Rating '{parsed.raw}' beklenen formatta değil (A1 veya O3 olmalı).",
        )
    if code == "letter":
        return txt(
            lang,
            f"Rating letter '{parsed.rating_letter}' is not recognized. Expected A or O.",
            f"Rating harfi '{parsed.rating_letter}' tanımlı değil. A veya O olmalı.",
        )
    if code == "range":
        return txt(
            lang,
            f"Rating number {parsed.rating_number} is outside the supported range.",
            f"Rating numarası {parsed.rating_number} desteklenen aralığın dışında.",
        )
    if code == "manual_review_high_risk":
        return txt(
            lang,
            f"Rating {parsed.raw} is in the A7+/O7+ band. Manual review is required and risk is high.",
            f"Rating {parsed.raw} A7+/O7+ bandında. Manuel inceleme gereklidir ve risk seviyesi yüksektir.",
        )
    if code == "credit_restricted":
        return txt(
            lang,
            f"Rating {parsed.raw}: credit products should not be offered.",
            f"Rating {parsed.raw}: kredi ürünleri önerilmemelidir.",
        )
    return ""

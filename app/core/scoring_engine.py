# -*- coding: utf-8 -*-
"""Tier-based recommendation engine (replaces numeric scoring)."""

from __future__ import annotations

import logging

import pandas as pd

from app.core.rating_parser import parse_rating
from app.core.rule_engine import RULE_FUNCTIONS

logger = logging.getLogger(__name__)

# Tier ordering: T1 > T2 > T3 (lower number = higher priority)
TIER_ORDER = {"T1": 1, "T2": 2, "T3": 3}


def _is_product_active(row: pd.Series, product: str) -> bool:
    value = pd.to_numeric(pd.Series([row.get(product, 0)]), errors="coerce").iloc[0]
    return bool(pd.notna(value) and float(value) >= 1)


def _is_product_allowed(product: str, row: pd.Series, parsed_rating) -> bool:
    if _is_product_active(row, product):
        return False

    if product == "KANALDAN_KREDI":
        return bool(
            parsed_rating.is_valid
            and parsed_rating.rating_number is not None
            and parsed_rating.rating_number <= 4
        )

    if product == "KK_HARCAMA":
        return bool(
            parsed_rating.is_valid
            and parsed_rating.rating_letter == "A"
            and parsed_rating.rating_number is not None
            and parsed_rating.rating_number <= 4
        )

    if product in {"POS", "MAAS"} and parsed_rating.is_valid and parsed_rating.rating_number is not None and parsed_rating.rating_number > 6:
        return False

    return True


def _rating_number(parsed_rating) -> int | None:
    return getattr(parsed_rating, "rating_number", None)


def _is_credit_restricted(parsed_rating) -> bool:
    """Returns True for ratings A5+ / O5+ (credit products blocked)."""
    return bool(
        parsed_rating.is_valid
        and parsed_rating.rating_number is not None
        and parsed_rating.rating_number >= 5
    )


def _is_high_risk(parsed_rating) -> bool:
    return bool(
        parsed_rating.is_valid
        and parsed_rating.rating_number is not None
        and parsed_rating.rating_number >= 7
    )


def _is_a1_to_a4_zero_criteria(parsed_rating, row: pd.Series) -> bool:
    kriter = pd.to_numeric(pd.Series([row.get("KRITER_SAYISI", 0)]), errors="coerce").iloc[0]
    return bool(
        parsed_rating.is_valid
        and parsed_rating.rating_letter == "A"
        and parsed_rating.rating_number is not None
        and parsed_rating.rating_number <= 4
        and pd.notna(kriter)
        and float(kriter) == 0
    )


def recommend_customer(row: pd.Series, language: str = "en") -> list[dict]:
    """Run all rules for a single customer row, return sorted recommendation list.

    Each item: {product, tier, rule_reasons, parsed_rating, sort_order}
    Tier T1 = highest priority, T3 = lowest.
    """
    parsed_rating = parse_rating(row.get("RATING"))
    recs: dict[str, dict] = {}

    for product, rule_fn in RULE_FUNCTIONS.items():
        if rule_fn is None:
            continue
        if not _is_product_allowed(product, row, parsed_rating):
            continue

        tier, reasons = rule_fn(row, parsed_rating, language=language)
        if tier is None:
            continue

        recs[product] = {
            "product": product,
            "tier": tier,
            "rule_reasons": reasons,
            "parsed_rating": parsed_rating,
            "sort_order": TIER_ORDER.get(tier, 99),
        }

    recs = _apply_business_overrides(recs, row, parsed_rating, language)

    result = list(recs.values())
    result.sort(key=lambda item: (item.get("sort_order", 99), item["product"]))
    return result


def _apply_business_overrides(
    recs: dict[str, dict],
    row: pd.Series,
    parsed_rating,
    language: str,
) -> dict[str, dict]:

    def _upsert(product: str, tier: str, sort_order: int, reasons: list[str]) -> None:
        existing = recs.get(product)
        if existing and existing.get("sort_order", 99) <= sort_order:
            return
        recs[product] = {
            "product": product,
            "tier": tier,
            "rule_reasons": reasons,
            "parsed_rating": parsed_rating,
            "sort_order": sort_order,
        }

    # R-05: KRITER_SAYISI=0 AND rating A5-A6 → GELEN_PARA T1, GIDEN_PARA T2
    rn = _rating_number(parsed_rating)
    kriter = pd.to_numeric(pd.Series([row.get("KRITER_SAYISI", 0)]), errors="coerce").iloc[0]
    if (
        parsed_rating.is_valid
        and rn is not None
        and 5 <= rn <= 6
        and pd.notna(kriter)
        and float(kriter) == 0
    ):
        for product, tier, so in [("GELEN_PARA", "T1", 0), ("GIDEN_PARA", "T2", 1)]:
            if not _is_product_active(row, product):
                _upsert(
                    product,
                    tier,
                    so,
                    [_t(language,
                        f"R-05: Zero-criteria A5-A6 customer — {product} is the safest starting product.",
                        f"R-05: Kriter sayısı 0, A5-A6 müşteri — {product} en güvenli başlangıç ürünüdür.")],
                )

    # A1-A4 with zero criteria → KK_HARCAMA mandatory T1
    if _is_a1_to_a4_zero_criteria(parsed_rating, row):
        _upsert(
            "KK_HARCAMA",
            "T1",
            0,
            [_t(language, "A1-A4 customer with zero criteria: Credit Card is mandatory first recommendation.",
                "A1-A4 ratingli ve kriter sayısı 0 olan müşteride Kredi Kartı zorunlu ilk öneridır.")],
        )
        for product, so in [("GELEN_PARA", 1), ("GIDEN_PARA", 2), ("OFO", 3)]:
            if not _is_product_active(row, product):
                _upsert(
                    product,
                    "T1",
                    so,
                    [_t(language, f"{product} prioritised for A1-A4 zero-criteria customer.",
                        f"{product} ürünü, kriter sayısı 0 olan A1-A4 müşteri için önceliklendirildi.")],
                )

    # High-risk band: block POS/MAAS, prioritise operational products
    if _is_high_risk(parsed_rating):
        recs.pop("POS", None)
        recs.pop("MAAS", None)
        for product, so in [("GELEN_PARA", 0), ("GIDEN_PARA", 1), ("OFO", 2)]:
            if not _is_product_active(row, product):
                _upsert(
                    product,
                    "T1",
                    so,
                    [_t(language, f"{product} missing — prioritised for A7+/O7+ profile.",
                        f"{product} eksik — A7+/O7+ profil için önceliklendirildi.")],
                )

    return recs


def _t(language: str, en: str, tr: str) -> str:
    return tr if str(language).lower() == "tr" else en


def score_dataframe(df: pd.DataFrame, weights=None, language: str = "en") -> pd.DataFrame:
    """Main entry point called by pipeline. `weights` param kept for signature compat but ignored."""
    results = []
    for _, row in df.iterrows():
        recs = recommend_customer(row, language=language)
        top3 = recs[:3]
        result = {}

        for rank, rec in enumerate(top3, start=1):
            result[f"TOP_{rank}_PRODUCT"] = rec["product"]
            result[f"TOP_{rank}_TIER"] = rec["tier"]

        for rank in range(len(top3) + 1, 4):
            result[f"TOP_{rank}_PRODUCT"] = None
            result[f"TOP_{rank}_TIER"] = None

        parsed = parse_rating(row.get("RATING"))
        result["RISK_WARNING"] = parsed.warning_message
        result["DATA_QUALITY_WARNING"] = row.get("DATA_QUALITY_LEVEL", "Good")
        result["_ALL_SCORED"] = recs
        results.append(result)

    output_cols = [
        "TOP_1_PRODUCT", "TOP_1_TIER", "TOP_2_PRODUCT", "TOP_2_TIER",
        "TOP_3_PRODUCT", "TOP_3_TIER", "RISK_WARNING", "DATA_QUALITY_WARNING", "_ALL_SCORED",
    ]
    base = df.drop(columns=[c for c in output_cols if c in df.columns], errors="ignore").reset_index(drop=True)
    merged = pd.concat([base, pd.DataFrame(results)], axis=1)
    logger.info("Tier-based recommendation complete for %s customers.", len(merged))
    return merged


def load_weights(config_path=None) -> dict:
    """Kept for pipeline compatibility. Returns empty dict (weights removed)."""
    return {}

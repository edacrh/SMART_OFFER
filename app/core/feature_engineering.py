# -*- coding: utf-8 -*-
"""
Feature engineering - derives behavioral and risk features from the mapped DataFrame.
"""
import pandas as pd
import logging
from app.core.column_mapper import PRODUCT_COLUMNS
from app.core.rating_parser import parse_rating

logger = logging.getLogger(__name__)


def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Add derived columns to the DataFrame. Input must already be column-mapped.
    Returns a new DataFrame with additional feature columns.
    """
    df = df.copy()

    # --- LIMIT_BOSLUGU (remaining credit room) ---
    if "KREDI_LIMIT" in df.columns and "KREDI_RISK" in df.columns:
        limit = pd.to_numeric(df["KREDI_LIMIT"], errors="coerce")
        risk  = pd.to_numeric(df["KREDI_RISK"],  errors="coerce")
        df["LIMIT_BOSLUGU"] = (limit - risk).where(limit.notna() & risk.notna(), other=None)
    else:
        df["LIMIT_BOSLUGU"] = None

    # --- PRODUCT_COUNT_CALCULATED (sum of binary product columns) ---
    available = [c for c in PRODUCT_COLUMNS if c in df.columns]
    df["PRODUCT_COUNT_CALCULATED"] = (
        df[available].apply(pd.to_numeric, errors="coerce").sum(axis=1).astype(int)
    )

    # --- CRITERIA_COUNT_MATCH ---
    if "KRITER_SAYISI" in df.columns:
        kriter = pd.to_numeric(df["KRITER_SAYISI"], errors="coerce")
        df["CRITERIA_COUNT_MATCH"] = (df["PRODUCT_COUNT_CALCULATED"] == kriter)
    else:
        df["CRITERIA_COUNT_MATCH"] = None

    # --- HAS_CASH_FLOW_ACTIVITY ---
    cash_cols = [c for c in ["GELEN_PARA", "GIDEN_PARA", "MAAS", "POS"] if c in df.columns]
    df["HAS_CASH_FLOW_ACTIVITY"] = (
        df[cash_cols].apply(pd.to_numeric, errors="coerce").max(axis=1) >= 1
        if cash_cols else False
    )

    # --- HAS_DIGITAL_ACTIVITY ---
    digital_cols = [c for c in ["DK_AKTIF", "KANALDAN_KREDI", "E_DEFTER", "OFO"] if c in df.columns]
    df["HAS_DIGITAL_ACTIVITY"] = (
        df[digital_cols].apply(pd.to_numeric, errors="coerce").max(axis=1) >= 1
        if digital_cols else False
    )

    # --- HAS_CREDIT_ACTIVITY ---
    credit_cols = [c for c in ["KK_HARCAMA", "KANALDAN_KREDI"] if c in df.columns]
    df["HAS_CREDIT_ACTIVITY"] = (
        df[credit_cols].apply(pd.to_numeric, errors="coerce").max(axis=1) >= 1
        if credit_cols else False
    )

    # --- RELATIONSHIP_DEPTH_LEVEL ---
    kriter_col = pd.to_numeric(df.get("KRITER_SAYISI", pd.Series(dtype=float)), errors="coerce")

    def _depth(val):
        if pd.isna(val):
            return "Unknown"
        if val >= 6:
            return "Deep"
        if val >= 4:
            return "Moderate"
        if val >= 2:
            return "Shallow"
        return "Minimal"

    df["RELATIONSHIP_DEPTH_LEVEL"] = kriter_col.map(_depth)

    # --- RISK_LEVEL (from parsed rating) ---
    def _risk_level(raw):
        p = parse_rating(raw)
        if not p.is_valid:
            return "Unknown"
        if p.is_risk_alert or p.is_manual_review_required:
            return "High"
        if not p.is_credit_eligible:
            return "Medium"
        return "Low"

    if "RATING" in df.columns:
        df["RISK_LEVEL"] = df["RATING"].map(_risk_level)
    else:
        df["RISK_LEVEL"] = "Unknown"

    # --- DATA_QUALITY_LEVEL ---
    def _dq_level(row):
        issues = 0
        if pd.isna(row.get("RATING")):
            issues += 2
        else:
            p = parse_rating(row.get("RATING"))
            if p.is_manual_review_required:
                issues += 2
            elif not p.is_valid:
                issues += 1
        if pd.isna(row.get("KREDI_LIMIT")):
            issues += 1
        if pd.isna(row.get("KREDI_RISK")):
            issues += 1
        if issues == 0:
            return "Good"
        if issues == 1:
            return "Fair"
        return "Poor"

    df["DATA_QUALITY_LEVEL"] = df.apply(_dq_level, axis=1)

    logger.info("Feature engineering complete.")
    return df

# -*- coding: utf-8 -*-
"""
Column mapper - normalizes Turkish column names, maps SIRA -> CUSTOMER_ID,
handles uppercase/lowercase/whitespace/accent variants.
"""
import pandas as pd
import logging
import unicodedata

logger = logging.getLogger(__name__)

# Canonical internal column name -> list of accepted variants (normalized to ASCII-upper for matching)
COLUMN_ALIASES: dict[str, list[str]] = {
    "CUSTOMER_ID":        ["SIRA", "SIRA", "NO", "ID"],
    "KAZANIM_TURU":       ["KAZANIM_TURU", "KAZANIM TURU", "KAZANIMTURU"],
    "RATING":             ["RATING", "REYTING"],
    "KITLE":              ["KITLE", "KİTLE", "SEGMENT"],
    "NA_ADET":            ["NA_ADET", "NA ADET", "NAADET"],
    "KREDI_LIMIT":        ["KREDI_LIMIT", "KREDİ_LİMİT", "KREDI LIMIT", "KREDİ LİMİT"],
    "KREDI_RISK":         ["KREDI_RISK", "KREDİ_RİSK", "KREDI RISK", "KREDİ RİSK"],
    "KRITER_SAYISI":      ["KRITER SAYISI", "KRİTER SAYISI", "KRITERSAYISI", "KRİTERSAYISI"],
    "DB_CEK":             ["DB CEK", "DB ÇEK", "DBCEK"],
    "FB_CEK":             ["FB CEK", "FB ÇEK", "FBCEK"],
    "POS":                ["POS"],
    "DK_AKTIF":           ["DK AKTIF", "DK AKTİF", "DKAKTIF", "DKAKTİF"],
    "DIS_TICARET_AKTIF":  ["DIS TICARET AKTIF", "DIŞ TİCARET AKTİF", "DISTICARETAKTIF", "DIŞTICARETAKTIF"],
    "GELEN_PARA":         ["GELEN PARA", "GELENPARA"],
    "GIDEN_PARA":         ["GIDEN PARA", "GİDEN PARA", "GIDENPARA", "GİDENPARA"],
    "KANALDAN_KREDI":     ["KANALDAN KREDI", "KANALDAN KREDİ", "KANALDANKREDI"],
    "KK_HARCAMA":         ["KK HARCAMA", "KKHARCAMA"],
    "MAAS":               ["MAAS", "MAAŞ", "MAAS"],
    "OFO":                ["OFO", "OFÖ"],
    "SGK":                ["SGK"],
    "VADELI":             ["VADELI", "VADELİ"],
    "PAKET":              ["PAKET"],
    "E_DEFTER":           ["E-DEFTER", "EDEFTER", "E DEFTER"],
}

# Product columns (binary 0/1 indicators)
PRODUCT_COLUMNS = [
    "DB_CEK", "FB_CEK", "POS", "DK_AKTIF", "DIS_TICARET_AKTIF",
    "GELEN_PARA", "GIDEN_PARA", "KANALDAN_KREDI", "KK_HARCAMA",
    "MAAS", "OFO", "SGK", "VADELI", "PAKET", "E_DEFTER",
]

# Required columns — missing any of these triggers a critical warning
REQUIRED_COLUMNS = [
    "CUSTOMER_ID", "RATING", "KITLE", "KRITER_SAYISI",
    "KREDI_LIMIT", "KREDI_RISK",
] + PRODUCT_COLUMNS


def _normalize(text: str) -> str:
    """Strip, uppercase, remove accents for fuzzy matching."""
    if not isinstance(text, str):
        return ""
    # Remove extra whitespace
    text = " ".join(text.strip().split())
    # Uppercase
    text = text.upper()
    # Normalize unicode: decompose then drop combining characters
    nfkd = unicodedata.normalize("NFKD", text)
    ascii_text = "".join(c for c in nfkd if not unicodedata.combining(c))
    return ascii_text


def build_mapping(df_columns: list[str]) -> tuple[dict[str, str], list[str], list[str]]:
    """
    Build {original_col -> internal_name} mapping from a DataFrame's columns.
    Returns: (mapping, missing_required, warnings)
    """
    normalized_aliases: dict[str, str] = {}
    for internal_name, aliases in COLUMN_ALIASES.items():
        for alias in aliases:
            normalized_aliases[_normalize(alias)] = internal_name

    mapping: dict[str, str] = {}
    mapped_internals: set[str] = set()

    for col in df_columns:
        norm = _normalize(col)
        if norm in normalized_aliases:
            internal = normalized_aliases[norm]
            if internal not in mapped_internals:
                mapping[col] = internal
                mapped_internals.add(internal)

    missing_required = [r for r in REQUIRED_COLUMNS if r not in mapped_internals]

    warnings = []
    if missing_required:
        warnings.append(f"Missing required columns: {missing_required}")

    unmapped = [c for c in df_columns if c not in mapping]
    if unmapped:
        warnings.append(f"Unmapped columns (kept as-is): {unmapped}")

    return mapping, missing_required, warnings


def apply_mapping(df: pd.DataFrame) -> tuple[pd.DataFrame, list[str], list[str]]:
    """
    Rename DataFrame columns to internal names. Returns (mapped_df, missing_required, warnings).
    """
    mapping, missing_required, warnings = build_mapping(list(df.columns))
    df = df.rename(columns=mapping)
    logger.info(f"Column mapping applied. Mapped {len(mapping)} columns. Missing required: {missing_required}")
    return df, missing_required, warnings

# -*- coding: utf-8 -*-
"""Export helpers for recommendation outputs."""

from __future__ import annotations

import logging
import os
import unicodedata
from datetime import datetime
from tkinter import filedialog

import pandas as pd

from app.ui.product_labels import display_product_name, reverse_product_name

logger = logging.getLogger(__name__)

_DEFAULT_OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "outputs")

# Session-level export directory chosen by the user. None = use default.
_session_output_dir: str | None = None


def get_output_dir() -> str:
    """Return the active export directory (user-chosen or default)."""
    if _session_output_dir:
        return _session_output_dir
    path = os.path.abspath(_DEFAULT_OUTPUT_DIR)
    os.makedirs(path, exist_ok=True)
    return path


def set_output_dir(path: str) -> None:
    """Persist a user-chosen directory for the current session."""
    global _session_output_dir
    _session_output_dir = path
    os.makedirs(path, exist_ok=True)
    logger.info("Export directory set to: %s", path)


def ask_output_dir(parent=None) -> str | None:
    """Open a folder-picker dialog and update the session directory.

    Returns the chosen path, or None if the user cancelled.
    """
    chosen = filedialog.askdirectory(
        title="Çıktı Klasörü Seçin / Select Export Folder",
        initialdir=get_output_dir(),
        parent=parent,
        mustexist=False,
    )
    if chosen:
        set_output_dir(chosen)
        return chosen
    return None


def _timestamp() -> str:
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def _safe_filename(name: str) -> str:
    """Normalize to ASCII, replace spaces and slashes, strip remaining unsafe chars."""
    normalized = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode("ascii")
    normalized = normalized.replace(" ", "_").replace("/", "_")
    return "".join(c for c in normalized if c.isalnum() or c in ("_", "-"))


def _save_excel(df: pd.DataFrame, filename: str) -> str:
    path = os.path.join(get_output_dir(), filename)
    df.to_excel(path, index=False, engine="openpyxl")
    logger.info("Exported: %s", path)
    return path


def _save_csv(df: pd.DataFrame, filename: str) -> str:
    path = os.path.join(get_output_dir(), filename)
    df.to_csv(path, index=False, encoding="utf-8-sig")
    logger.info("Exported: %s", path)
    return path


def export_full_recommendations(df: pd.DataFrame) -> tuple[str, str]:
    timestamp = _timestamp()
    columns = [
        "CUSTOMER_ID",
        "KITLE",
        "RATING",
        "NA_ADET",
        "KREDI_LIMIT",
        "KREDI_RISK",
        "LIMIT_BOSLUGU",
        "KRITER_SAYISI",
        "TOP_1_PRODUCT",
        "TOP_1_TIER",
        "TOP_2_PRODUCT",
        "TOP_2_TIER",
        "TOP_3_PRODUCT",
        "TOP_3_TIER",
        "RISK_WARNING",
        "DATA_QUALITY_WARNING",
        "RISK_LEVEL",
        "RELATIONSHIP_DEPTH_LEVEL",
    ]
    available = [column for column in columns if column in df.columns]
    output = df[available].copy()

    for rank in range(1, 4):
        column = f"TOP_{rank}_PRODUCT"
        if column in output.columns:
            output[column] = output[column].map(lambda value: display_product_name(value, "en") if value else "")

    xlsx_path = _save_excel(output, f"full_recommendation_table_{timestamp}.xlsx")
    csv_path = _save_csv(output, f"full_recommendation_table_{timestamp}.csv")
    return xlsx_path, csv_path


def export_product_target_list(df: pd.DataFrame, product: str) -> tuple[str, str]:
    timestamp = _timestamp()
    product_internal = reverse_product_name(product)

    mask = (
        (df.get("TOP_1_PRODUCT") == product_internal)
        | (df.get("TOP_2_PRODUCT") == product_internal)
        | (df.get("TOP_3_PRODUCT") == product_internal)
    )
    cols = [
        "CUSTOMER_ID",
        "KITLE",
        "RATING",
        "KRITER_SAYISI",
        "TOP_1_PRODUCT",
        "TOP_1_TIER",
        "TOP_2_PRODUCT",
        "TOP_2_TIER",
        "TOP_3_PRODUCT",
        "TOP_3_TIER",
        "RISK_WARNING",
    ]
    available_cols = [c for c in cols if c in df.columns]
    target = df.loc[mask, available_cols].copy()

    if not target.empty:
        for rank in range(1, 4):
            product_col = f"TOP_{rank}_PRODUCT"
            if product_col in target.columns:
                target[product_col] = target[product_col].map(lambda value: display_product_name(value, "en") if value else "")

        matched_ranks = []
        for _, row in df.loc[mask].iterrows():
            ranks = []
            for rank in range(1, 4):
                if row.get(f"TOP_{rank}_PRODUCT") == product_internal:
                    ranks.append(f"TOP_{rank}")
            matched_ranks.append(", ".join(ranks))
        target["MATCHED_RANKS"] = matched_ranks

    display_name = display_product_name(product_internal, "en")
    safe_name = _safe_filename(display_name)
    xlsx_path = _save_excel(target, f"hedef_liste_{safe_name}_{timestamp}.xlsx")
    csv_path = _save_csv(target, f"hedef_liste_{safe_name}_{timestamp}.csv")
    return xlsx_path, csv_path


def export_data_quality_report(issues: list) -> tuple[str, str]:
    timestamp = _timestamp()
    rows = [
        {
            "Severity": issue.severity,
            "Category": issue.category,
            "Message": issue.message,
            "Affected Count": issue.count,
            "Sample Row IDs": str(issue.affected_rows[:10]),
        }
        for issue in issues
    ]
    output = pd.DataFrame(rows)
    xlsx_path = _save_excel(output, f"data_quality_report_{timestamp}.xlsx")
    csv_path = _save_csv(output, f"data_quality_report_{timestamp}.csv")
    return xlsx_path, csv_path


def export_database_template() -> tuple[str, str]:
    """Export an empty database template with the required column headers."""
    from app.core.column_mapper import PRODUCT_COLUMNS

    ordered_columns = [
        "SIRA",
        "KAZANIM_TURU",
        "RATING",
        "KITLE",
        "NA_ADET",
        "KREDI_LIMIT",
        "KREDI_RISK",
        "KRITER SAYISI",
        "DB CEK",
        "FB CEK",
        "POS",
        "DK AKTIF",
        "DIS TICARET AKTIF",
        "GELEN PARA",
        "GIDEN PARA",
        "KANALDAN KREDI",
        "KK HARCAMA",
        "MAAS",
        "OFO",
        "SGK",
        "VADELI",
        "PAKET",
        "E-DEFTER",
    ]

    template = pd.DataFrame(columns=ordered_columns)
    timestamp = _timestamp()
    xlsx_path = _save_excel(template, f"database_template_{timestamp}.xlsx")
    csv_path = _save_csv(template, f"database_template_{timestamp}.csv")
    return xlsx_path, csv_path


def export_customer_explanation(customer_id, cards: list[dict]) -> str:
    timestamp = _timestamp()
    output = pd.DataFrame(
        [
            {
                "Rank": card["rank"],
                "Product": card["display_name"],
                "Tier": card.get("tier", ""),
                "Reason": card["reason"],
                "Talking Point": card["talking_point"],
                "Suggested Action": card["action"],
                "Risk Note": card.get("risk_note", ""),
            }
            for card in cards
        ]
    )
    return _save_excel(output, f"customer_{customer_id}_explanation_{timestamp}.xlsx")

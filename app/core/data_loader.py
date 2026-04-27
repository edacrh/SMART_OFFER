# -*- coding: utf-8 -*-
"""
Data loader module - reads CSV and XLSX files, handles Turkish encoding issues.
"""
import pandas as pd
import os
import logging

logger = logging.getLogger(__name__)

SUPPORTED_EXTENSIONS = [".xlsx", ".xlsm", ".csv"]


def load_file(file_path: str) -> tuple[pd.DataFrame, list[str]]:
    """
    Load a CSV or XLSX file. Returns (DataFrame, list of warnings).
    """
    warnings = []
    ext = os.path.splitext(file_path)[1].lower()

    if ext not in SUPPORTED_EXTENSIONS:
        raise ValueError(f"Unsupported file format: {ext}. Supported: {SUPPORTED_EXTENSIONS}")

    try:
        if ext in [".xlsx", ".xlsm"]:
            df, warnings = _load_excel(file_path, warnings)
        else:
            df, warnings = _load_csv(file_path, warnings)

        logger.info(f"File loaded: {file_path} — {len(df)} rows, {len(df.columns)} columns")
        return df, warnings

    except Exception as e:
        logger.error(f"File load error: {e}")
        raise


def _load_excel(file_path: str, warnings: list) -> tuple[pd.DataFrame, list]:
    xl = pd.ExcelFile(file_path, engine="openpyxl")
    sheet_names = xl.sheet_names

    # Prefer sheet named 'Odev', fall back to first sheet
    target_sheet = sheet_names[0]
    for name in sheet_names:
        if name.lower() in ["odev", "ödev", "data", "sheet1"]:
            target_sheet = name
            break

    if len(sheet_names) > 1:
        warnings.append(f"Multiple sheets found: {sheet_names}. Using '{target_sheet}'.")

    df = pd.read_excel(file_path, sheet_name=target_sheet, engine="openpyxl")
    return df, warnings


def _load_csv(file_path: str, warnings: list) -> tuple[pd.DataFrame, list]:
    # Try encoding order: UTF-8-BOM → UTF-8 → cp1254 (Turkish Windows) → latin-1
    encodings = ["utf-8-sig", "utf-8", "cp1254", "latin-1"]
    delimiters = [",", ";", "\t"]

    df = None
    used_encoding = None
    used_delimiter = None

    for enc in encodings:
        for delim in delimiters:
            try:
                test = pd.read_csv(file_path, encoding=enc, sep=delim, nrows=5)
                if len(test.columns) > 3:
                    df = pd.read_csv(file_path, encoding=enc, sep=delim)
                    used_encoding = enc
                    used_delimiter = delim
                    break
            except Exception:
                continue
        if df is not None:
            break

    if df is None:
        raise ValueError("Could not read CSV file. Encoding or delimiter issue.")

    if used_encoding not in ("utf-8", "utf-8-sig"):
        warnings.append(f"CSV encoding used: {used_encoding}, delimiter: '{used_delimiter}'")

    return df, warnings

# -*- coding: utf-8 -*-
"""
Analysis pipeline - ties loader → mapper → validator → features → scoring into one call.
"""
import pandas as pd
import logging
from app.core.data_loader import load_file
from app.core.column_mapper import apply_mapping
from app.core.data_validator import validate
from app.core.feature_engineering import engineer_features
from app.core.scoring_engine import score_dataframe

logger = logging.getLogger(__name__)


def run_pipeline(file_path: str, on_progress=None, language: str = "en") -> dict:
    """
    Full analysis pipeline.

    Args:
        file_path:    Path to the CSV or XLSX file to process.
        on_progress:  Optional callable(step: str, fraction: float) invoked at
                      each pipeline stage so callers can update a progress bar.

    Returns a dict with keys:
        df              - final scored DataFrame
        pre_score_df    - feature-engineered DataFrame before scoring (for language-switch rescoring)
        issues          - list of ValidationIssue
        load_warnings   - warnings from file loading and column mapping
        row_count       - number of customer rows
        error           - error message string if pipeline failed, else None
    """

    def _progress(step: str, fraction: float) -> None:
        if callable(on_progress):
            on_progress(step, fraction)

    result = {
        "df": None,
        "pre_score_df": None,
        "issues": [],
        "load_warnings": [],
        "row_count": 0,
        "error": None,
    }

    try:
        _progress("Reading source file...", 0.10)
        df, load_warnings = load_file(file_path)
        result["load_warnings"].extend(load_warnings)

        _progress("Applying column mapping...", 0.25)
        df, missing_required, map_warnings = apply_mapping(df)
        result["load_warnings"].extend(map_warnings)

        if "CUSTOMER_ID" not in df.columns:
            result["error"] = (
                "SIRA/CUSTOMER_ID column could not be found. "
                "Please check that the file contains a 'SIRA' column."
            )
            return result

        _progress("Validating data quality...", 0.45)
        issues = validate(df, language=language)
        result["issues"] = issues

        _progress("Engineering features...", 0.60)
        df = engineer_features(df)

        _progress("Generating tier recommendations...", 0.78)
        result["pre_score_df"] = df.copy()
        df = score_dataframe(df, language=language)

        _progress("Finalising...", 0.95)
        result["df"] = df
        result["row_count"] = len(df)
        logger.info(f"Pipeline complete. {len(df)} customers processed.")

    except Exception as e:
        logger.exception("Pipeline error")
        result["error"] = str(e)

    return result

# -*- coding: utf-8 -*-
"""
Data validator - runs structured quality checks on the mapped DataFrame.
Returns a list of ValidationIssue objects (not just printed text).
"""
import pandas as pd
import logging
from dataclasses import dataclass
from app.core.column_mapper import PRODUCT_COLUMNS
from app.core.rating_parser import parse_rating
from app.i18n import txt

logger = logging.getLogger(__name__)

SEVERITY_ERROR   = "ERROR"
SEVERITY_WARNING = "WARNING"
SEVERITY_INFO    = "INFO"


@dataclass
class ValidationIssue:
    severity: str        # ERROR / WARNING / INFO
    category: str        # e.g. "Customer ID", "Rating", "Product Columns"
    message: str
    affected_rows: list  # list of CUSTOMER_ID values (or row indices)
    count: int


def _msg(language: str, en_text: str, tr_text: str) -> str:
    return txt(language, en_text, tr_text)


def _cat(language: str, en_text: str, tr_text: str) -> str:
    return txt(language, en_text, tr_text)


def validate(df: pd.DataFrame, language: str = "en") -> list[ValidationIssue]:
    """
    Run all validation checks. Returns a list of ValidationIssue objects.
    df must already have columns renamed via column_mapper.apply_mapping().
    """
    issues: list[ValidationIssue] = []

    issues += _check_customer_id(df, language)
    issues += _check_rating(df, language)
    issues += _check_product_columns(df, language)
    issues += _check_credit_fields(df, language)
    issues += _check_kriter_sayisi(df, language)
    issues += _check_segment(df, language)
    issues += _check_zero_only_products(df, language)

    logger.info(f"Validation complete. {len(issues)} issues found.")
    return issues


# ---------------------------------------------------------------------------
# Individual checks
# ---------------------------------------------------------------------------

def _check_customer_id(df: pd.DataFrame, language: str) -> list[ValidationIssue]:
    issues = []
    if "CUSTOMER_ID" not in df.columns:
        issues.append(ValidationIssue(
            severity=SEVERITY_ERROR, category=_cat(language, "Customer ID", "Müşteri Numarası"),
            message=_msg(language, "CUSTOMER_ID (SIRA) column is missing from the dataset.", "CUSTOMER_ID (SIRA) kolonu veri setinde bulunmuyor."),
            affected_rows=[], count=0,
        ))
        return issues

    missing_mask = df["CUSTOMER_ID"].isna()
    if missing_mask.any():
        issues.append(ValidationIssue(
            severity=SEVERITY_ERROR, category=_cat(language, "Customer ID", "Müşteri Numarası"),
            message=_msg(language, f"{missing_mask.sum()} rows are missing a CUSTOMER_ID (SIRA). These rows cannot be processed.", f"{missing_mask.sum()} satırda CUSTOMER_ID (SIRA) eksik. Bu satırlar işlenemez."),
            affected_rows=df.index[missing_mask].tolist(),
            count=int(missing_mask.sum()),
        ))

    dup_mask = df["CUSTOMER_ID"].duplicated(keep=False)
    if dup_mask.any():
        dup_ids = df.loc[dup_mask, "CUSTOMER_ID"].tolist()
        issues.append(ValidationIssue(
            severity=SEVERITY_ERROR, category=_cat(language, "Customer ID", "Müşteri Numarası"),
            message=_msg(language, f"{dup_mask.sum()} rows have duplicate CUSTOMER_ID (SIRA) values. Each SIRA must be unique.", f"{dup_mask.sum()} satırda mükerrer CUSTOMER_ID (SIRA) değeri var. Her SIRA benzersiz olmalıdır."),
            affected_rows=dup_ids,
            count=int(dup_mask.sum()),
        ))

    return issues


def _check_rating(df: pd.DataFrame, language: str) -> list[ValidationIssue]:
    issues = []
    if "RATING" not in df.columns:
        issues.append(ValidationIssue(
            severity=SEVERITY_ERROR, category="Rating",
            message=_msg(language, "RATING column is missing.", "RATING kolonu bulunmuyor."),
            affected_rows=[], count=0,
        ))
        return issues

    missing_rating = df["RATING"].isna()
    if missing_rating.any():
        ids = _get_ids(df, missing_rating)
        issues.append(ValidationIssue(
            severity=SEVERITY_WARNING, category="Rating",
            message=_msg(language, f"{missing_rating.sum()} customers have a missing rating. Credit eligibility cannot be determined.", f"{missing_rating.sum()} müşteride rating bilgisi eksik. Kredi uygunluğu belirlenemiyor."),
            affected_rows=ids, count=int(missing_rating.sum()),
        ))

    invalid_ids = []
    suspicious_ids = []
    manual_review_ids = []
    for idx, row in df.iterrows():
        parsed = parse_rating(row.get("RATING"))
        if not parsed.is_valid and parsed.raw != "":
            cid = row.get("CUSTOMER_ID", idx)
            if parsed.warning_code == "placeholder":
                suspicious_ids.append(cid)
            elif parsed.warning_code == "business_outlier":
                manual_review_ids.append(cid)
            else:
                invalid_ids.append(cid)

    if suspicious_ids:
        issues.append(ValidationIssue(
            severity=SEVERITY_WARNING, category="Rating",
            message=_msg(language, f"{len(suspicious_ids)} customers have suspicious placeholder ratings (e.g. '27', '22'). Please review.", f"{len(suspicious_ids)} müşteride şüpheli placeholder rating değeri var (ör. '27', '22'). Lütfen inceleyin."),
            affected_rows=suspicious_ids, count=len(suspicious_ids),
        ))

    if invalid_ids:
        issues.append(ValidationIssue(
            severity=SEVERITY_WARNING, category="Rating",
            message=_msg(language, f"{len(invalid_ids)} customers have invalid/unrecognized rating values.", f"{len(invalid_ids)} müşteride geçersiz veya tanımsız rating değeri var."),
            affected_rows=invalid_ids, count=len(invalid_ids),
        ))

    if manual_review_ids:
        issues.append(ValidationIssue(
            severity=SEVERITY_WARNING, category="Rating",
            message=_msg(
                language,
                f"{len(manual_review_ids)} customers have ratings outside the automated policy range (for example A11, A12, O13, O14) and require manual review.",
                f"{len(manual_review_ids)} müşteride otomatik politika aralığı dışındaki rating değerleri bulunuyor (ör. A11, A12, O13, O14) ve manuel inceleme gerekiyor.",
            ),
            affected_rows=manual_review_ids, count=len(manual_review_ids),
        ))

    return issues


def _check_product_columns(df: pd.DataFrame, language: str) -> list[ValidationIssue]:
    issues = []
    for col in PRODUCT_COLUMNS:
        if col not in df.columns:
            issues.append(ValidationIssue(
                severity=SEVERITY_WARNING, category=_cat(language, "Product Columns", "Ürün Kolonları"),
                message=_msg(language, f"Product column '{col}' is missing from the dataset.", f"'{col}' ürün kolonu veri setinde bulunmuyor."),
                affected_rows=[], count=0,
            ))
            continue

        non_binary_mask = ~df[col].isin([0, 1, 0.0, 1.0]) & df[col].notna()
        if non_binary_mask.any():
            ids = _get_ids(df, non_binary_mask)
            issues.append(ValidationIssue(
                severity=SEVERITY_WARNING, category=_cat(language, "Product Columns", "Ürün Kolonları"),
                message=_msg(language, f"Column '{col}' contains non-binary values (expected 0 or 1). Found {non_binary_mask.sum()} rows.", f"'{col}' kolonu ikili olmayan değerler içeriyor (beklenen 0 veya 1). Tespit edilen satır sayısı: {non_binary_mask.sum()}."),
                affected_rows=ids, count=int(non_binary_mask.sum()),
            ))

    return issues


def _check_credit_fields(df: pd.DataFrame, language: str) -> list[ValidationIssue]:
    issues = []
    for col in ["KREDI_LIMIT", "KREDI_RISK"]:
        if col not in df.columns:
            issues.append(ValidationIssue(
                severity=SEVERITY_WARNING, category=_cat(language, "Credit Fields", "Kredi Alanları"),
                message=_msg(language, f"'{col}' column is missing.", f"'{col}' kolonu bulunmuyor."),
                affected_rows=[], count=0,
            ))

    if "KREDI_LIMIT" not in df.columns or "KREDI_RISK" not in df.columns:
        return issues

    both_missing = df["KREDI_LIMIT"].isna() & df["KREDI_RISK"].isna()
    if both_missing.any():
        ids = _get_ids(df, both_missing)
        issues.append(ValidationIssue(
            severity=SEVERITY_WARNING, category=_cat(language, "Credit Fields", "Kredi Alanları"),
            message=_msg(language, f"{both_missing.sum()} customers have no credit limit or risk data. LIMIT_BOSLUGU cannot be calculated.", f"{both_missing.sum()} müşteride kredi limiti veya kredi riski verisi bulunmuyor. LIMIT_BOSLUGU hesaplanamıyor."),
            affected_rows=ids, count=int(both_missing.sum()),
        ))

    valid_both = df["KREDI_LIMIT"].notna() & df["KREDI_RISK"].notna()
    if valid_both.any():
        impossible = valid_both & (df["KREDI_RISK"] > df["KREDI_LIMIT"])
        if impossible.any():
            ids = _get_ids(df, impossible)
            issues.append(ValidationIssue(
                severity=SEVERITY_ERROR, category=_cat(language, "Credit Fields", "Kredi Alanları"),
                message=_msg(language, f"{impossible.sum()} customers have KREDI_RISK > KREDI_LIMIT, which is not a valid state.", f"{impossible.sum()} müşteride KREDI_RISK > KREDI_LIMIT durumu tespit edildi. Bu geçerli bir durum değildir."),
                affected_rows=ids, count=int(impossible.sum()),
            ))

    return issues


def _check_kriter_sayisi(df: pd.DataFrame, language: str) -> list[ValidationIssue]:
    issues = []
    if "KRITER_SAYISI" not in df.columns:
        issues.append(ValidationIssue(
            severity=SEVERITY_WARNING, category="Kriter Sayısı",
            message=_msg(language, "KRITER_SAYISI column is missing.", "KRITER_SAYISI kolonu bulunmuyor."),
            affected_rows=[], count=0,
        ))
        return issues

    # Check if KRITER_SAYISI matches the sum of available product columns
    available_products = [c for c in PRODUCT_COLUMNS if c in df.columns]
    if not available_products:
        return issues

    calc_sum = df[available_products].apply(pd.to_numeric, errors="coerce").sum(axis=1)
    kriter = pd.to_numeric(df["KRITER_SAYISI"], errors="coerce")

    mismatch_mask = (kriter.notna()) & (calc_sum != kriter)
    if mismatch_mask.any():
        ids = _get_ids(df, mismatch_mask)
        issues.append(ValidationIssue(
            severity=SEVERITY_INFO, category="Kriter Sayısı",
            message=_msg(language, f"{mismatch_mask.sum()} customers have a KRITER_SAYISI value that does not match the sum of their product columns. This may indicate additional products outside this dataset.", f"{mismatch_mask.sum()} müşteride KRITER_SAYISI değeri, ürün kolonları toplamıyla eşleşmiyor. Bu durum veri seti dışında ek ürünler bulunduğunu gösterebilir."),
            affected_rows=ids, count=int(mismatch_mask.sum()),
        ))

    return issues


def _check_segment(df: pd.DataFrame, language: str) -> list[ValidationIssue]:
    issues = []
    if "KITLE" not in df.columns:
        issues.append(ValidationIssue(
            severity=SEVERITY_WARNING, category=_cat(language, "Segment", "Segment"),
            message=_msg(language, "KITLE (segment) column is missing.", "KITLE (segment) kolonu bulunmuyor."),
            affected_rows=[], count=0,
        ))
        return issues

    missing_mask = df["KITLE"].isna() | (df["KITLE"].astype(str).str.strip() == "")
    if missing_mask.any():
        ids = _get_ids(df, missing_mask)
        issues.append(ValidationIssue(
            severity=SEVERITY_WARNING, category=_cat(language, "Segment", "Segment"),
            message=_msg(language, f"{missing_mask.sum()} customers are missing a segment (KITLE) value.", f"{missing_mask.sum()} müşteride segment (KITLE) bilgisi eksik."),
            affected_rows=ids, count=int(missing_mask.sum()),
        ))

    return issues


def _check_zero_only_products(df: pd.DataFrame, language: str) -> list[ValidationIssue]:
    """Flag product columns where every customer has 0 (could indicate a loading issue)."""
    issues = []
    for col in PRODUCT_COLUMNS:
        if col not in df.columns:
            continue
        col_sum = pd.to_numeric(df[col], errors="coerce").sum()
        if col_sum == 0:
            issues.append(ValidationIssue(
                severity=SEVERITY_INFO, category=_cat(language, "Product Columns", "Ürün Kolonları"),
                message=_msg(language, f"Product column '{col}' has zero active customers in this dataset. Verify the column is populated correctly — this does not necessarily mean the product is inactive.", f"'{col}' ürün kolonunda bu veri setinde aktif müşteri görünmüyor. Kolonun doğru beslendiğini kontrol edin; bu durum ürünün gerçekten pasif olduğu anlamına gelmeyebilir."),
                affected_rows=[], count=0,
            ))

    return issues


def _get_ids(df: pd.DataFrame, mask: pd.Series) -> list:
    if "CUSTOMER_ID" in df.columns:
        return df.loc[mask, "CUSTOMER_ID"].tolist()
    return df.index[mask].tolist()

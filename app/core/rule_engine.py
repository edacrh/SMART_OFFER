# -*- coding: utf-8 -*-
"""Rule engine — tier-based next-best-product recommendations.

Each rule function returns (tier, reasons):
  tier    : "T1" | "T2" | "T3" | None   (None = no recommendation)
  reasons : list of human-readable explanation strings

Business rules R-01 through R-08 are applied inside the relevant product
functions. Cross-product gate rules (rating eligibility, existing ownership)
are enforced by scoring_engine._is_product_allowed before these functions
are ever called.
"""

from __future__ import annotations

import pandas as pd

from app.i18n import txt


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _get(row: pd.Series, col: str, default=0):
    value = row.get(col, default)
    if pd.isna(value):
        return default
    return value


def _int(row: pd.Series, col: str) -> int:
    return int(_get(row, col, 0))


def _msg(language: str, en_text: str, tr_text: str) -> str:
    return txt(language, en_text, tr_text)


def _rating_number(parsed_rating) -> int | None:
    return getattr(parsed_rating, "rating_number", None)


def _rating_lte(parsed_rating, n: int) -> bool:
    rn = _rating_number(parsed_rating)
    return rn is not None and rn <= n


# ---------------------------------------------------------------------------
# POS
# R-04 integration: GELEN+GIDEN+no POS+rating<=A6 → recommend OFO/KK instead
#   (handled at OFO level; POS rule suppresses itself for that profile)
# ---------------------------------------------------------------------------

def rules_POS(row: pd.Series, parsed_rating, language: str = "en") -> tuple[str | None, list[str]]:
    if _int(row, "POS") == 1:
        return None, []

    # R-04: do NOT push POS to customers with transfer activity but weak relationship
    rn = _rating_number(parsed_rating)
    if (
        _int(row, "GELEN_PARA") == 1
        and _int(row, "GIDEN_PARA") == 1
        and rn is not None
        and rn >= 5
    ):
        # These customers need OFO/KK first; POS should wait until relationship deepens
        return None, []

    reasons: list[str] = []
    kriter = _get(row, "KRITER_SAYISI", 0)

    # R-02: KRITER_SAYISI >= 5 → PAKET T1, but POS can still be T1 here
    if kriter >= 4:
        reasons.append(
            _msg(
                language,
                f"Customer has {int(kriter)} criteria (>=4) but no POS — strong cross-sell signal.",
                f"Müşterinin {int(kriter)} kriteri var (>=4) ancak POS'u yok — güçlü çapraz satış sinyali.",
            )
        )
        return "T1", reasons

    if _int(row, "GELEN_PARA") == 1 and _int(row, "GIDEN_PARA") == 1:
        reasons.append(
            _msg(
                language,
                "Both incoming and outgoing transfers are active — POS is the primary deepening product.",
                "Gelen ve giden para birlikte aktif — POS birincil ilişki derinleştirme ürünüdür.",
            )
        )
        return "T2", reasons

    if _int(row, "GELEN_PARA") == 1 or _int(row, "GIDEN_PARA") == 1:
        reasons.append(
            _msg(
                language,
                "Incoming/outgoing transfers are active — POS would deepen the banking relationship.",
                "Gelen/giden para aktif — POS bankayla ilişki derinliğini artırır.",
            )
        )
        return "T2", reasons

    if _int(row, "PAKET") == 1 or _int(row, "KK_HARCAMA") == 1:
        reasons.append(
            _msg(
                language,
                "Existing product relationship supports POS fit.",
                "Mevcut ürün ilişkisi POS uygunluğunu destekliyor.",
            )
        )
        return "T3", reasons

    return None, []


# ---------------------------------------------------------------------------
# MAAS
# ---------------------------------------------------------------------------

def rules_MAAS(row: pd.Series, parsed_rating, language: str = "en") -> tuple[str | None, list[str]]:
    if _int(row, "MAAS") == 1:
        return None, []

    reasons: list[str] = []
    kriter = _get(row, "KRITER_SAYISI", 0)

    if kriter >= 4:
        reasons.append(
            _msg(
                language,
                f"Customer has {int(kriter)} criteria (>=4) but no payroll product — high priority.",
                f"Müşterinin {int(kriter)} kriteri var (>=4) ancak maaş ürünü yok — yüksek öncelik.",
            )
        )
        return "T1", reasons

    if _int(row, "POS") == 1:
        reasons.append(
            _msg(
                language,
                "POS is active — relationship depth makes payroll cross-sell realistic.",
                "POS aktif — mevcut ilişki derinliği maaş ürünü çapraz satışını güçlendiriyor.",
            )
        )
        return "T2", reasons

    if _int(row, "GELEN_PARA") == 1:
        reasons.append(
            _msg(
                language,
                "Incoming transfers suggest payroll-related cash flow potential.",
                "Gelen para hareketi maaş bağlantılı nakit akış potansiyeline işaret ediyor.",
            )
        )
        return "T2", reasons

    return None, []


# ---------------------------------------------------------------------------
# KK_HARCAMA (Credit Card)
# ---------------------------------------------------------------------------

def rules_KK_HARCAMA(row: pd.Series, parsed_rating, language: str = "en") -> tuple[str | None, list[str]]:
    if _int(row, "KK_HARCAMA") == 1:
        return None, []
    if parsed_rating.is_manual_review_required or parsed_rating.is_risk_alert or not parsed_rating.is_credit_eligible:
        return None, []

    reasons: list[str] = []

    # R-04: transfer-heavy, no POS, rating A5-A6 → KK is the right first product
    rn = _rating_number(parsed_rating)
    if (
        _int(row, "GELEN_PARA") == 1
        and _int(row, "GIDEN_PARA") == 1
        and _int(row, "POS") == 0
        and rn is not None
        and rn <= 4
    ):
        reasons.append(
            _msg(
                language,
                "R-04: High transfer volume, no POS — Credit Card is the safer deepening product.",
                "R-04: Yoğun transfer aktivitesi, POS yok — Kredi Kartı daha güvenli derinleştirme ürünüdür.",
            )
        )
        return "T1", reasons

    if _int(row, "GELEN_PARA") == 1 and _int(row, "GIDEN_PARA") == 1:
        reasons.append(
            _msg(
                language,
                "Both incoming and outgoing transfers are active — credit card is a natural next product.",
                "Gelen ve giden para birlikte aktif — kredi kartı doğal bir sonraki üründür.",
            )
        )
        return "T2", reasons

    if _int(row, "KANALDAN_KREDI") == 1:
        reasons.append(
            _msg(
                language,
                "Digital channel loan usage shows digital familiarity.",
                "Dijital kanal kredisi kullanımı dijital ürün yatkınlığını gösteriyor.",
            )
        )
        return "T2", reasons

    if _int(row, "DIS_TICARET_AKTIF") == 1:
        reasons.append(
            _msg(
                language,
                "Foreign trade activity supports business credit-card usage.",
                "Dış ticaret aktivitesi ticari kredi kartı kullanımına uygunluk gösteriyor.",
            )
        )
        return "T2", reasons

    return None, []


# ---------------------------------------------------------------------------
# OFO (Otomatik Fatura Ödeme)
# R-04: GELEN+GIDEN+no POS+rating<=A6 → OFO T1
# ---------------------------------------------------------------------------

def rules_OFO(row: pd.Series, parsed_rating, language: str = "en") -> tuple[str | None, list[str]]:
    if _int(row, "OFO") == 1:
        return None, []

    reasons: list[str] = []
    rn = _rating_number(parsed_rating)

    # R-04: transfer volume present but POS not yet established and rating moderate-good
    if (
        _int(row, "GELEN_PARA") == 1
        and _int(row, "GIDEN_PARA") == 1
        and _int(row, "POS") == 0
        and rn is not None
        and rn >= 5
    ):
        reasons.append(
            _msg(
                language,
                "R-04: Strong transfer volume, no POS, moderate risk — OFO is the recommended deepening product.",
                "R-04: Güçlü transfer aktivitesi, POS yok, orta risk — OFO önerilen derinleştirme ürünüdür.",
            )
        )
        return "T1", reasons

    if _int(row, "KK_HARCAMA") == 1:
        reasons.append(
            _msg(
                language,
                "Credit-card usage is active — automatic bill payment is a logical next step.",
                "Kredi kartı kullanımı aktif — otomatik fatura ödemesi mantıklı bir sonraki adımdır.",
            )
        )
        return "T1", reasons

    if _int(row, "GELEN_PARA") == 1 and _int(row, "GIDEN_PARA") == 1:
        reasons.append(
            _msg(
                language,
                "Both transfer directions active — strong recurring payment pattern.",
                "Her iki yön transfer aktif — güçlü düzenli ödeme alışkanlığına işaret ediyor.",
            )
        )
        return "T2", reasons

    if _int(row, "MAAS") == 1:
        reasons.append(
            _msg(
                language,
                "Payroll product is active — regular income flow makes standing orders natural.",
                "Maaş ürünü aktif — düzenli gelir akışı otomatik fatura ödemesini doğallaştırır.",
            )
        )
        return "T2", reasons

    if _int(row, "GELEN_PARA") == 1 or _int(row, "GIDEN_PARA") == 1:
        reasons.append(
            _msg(
                language,
                "Transfer behaviour suggests recurring payment patterns.",
                "Para transfer davranışı düzenli ödeme alışkanlığına işaret ediyor.",
            )
        )
        return "T3", reasons

    return None, []


# ---------------------------------------------------------------------------
# PAKET
# R-02: KRITER_SAYISI >= 5 → PAKET T1
# ---------------------------------------------------------------------------

def rules_PAKET(row: pd.Series, parsed_rating, language: str = "en") -> tuple[str | None, list[str]]:
    if _int(row, "PAKET") == 1:
        return None, []

    reasons: list[str] = []
    kriter = _get(row, "KRITER_SAYISI", 0)

    # R-02
    if kriter >= 5:
        reasons.append(
            _msg(
                language,
                f"R-02: Customer has {int(kriter)} criteria (>=5) — PAKET offers definite fee advantage.",
                f"R-02: Müşterinin {int(kriter)} kriteri var (>=5) — PAKET komisyon yükünü kesin avantajla düşürür.",
            )
        )
        return "T1", reasons

    if _int(row, "GELEN_PARA") == 1 and _int(row, "GIDEN_PARA") == 1:
        reasons.append(
            _msg(
                language,
                "Both transfer directions are active — Rahat Package can improve fee efficiency.",
                "Gelen ve giden para birlikte aktif — Rahat Paket komisyon verimliliği sağlayabilir.",
            )
        )
        return "T2", reasons

    if kriter >= 4:
        reasons.append(
            _msg(
                language,
                "Strong relationship depth (>=4 criteria) supports package adoption.",
                "Güçlü ilişki derinliği (>=4 kriter) paket kullanımı için uygun görünüyor.",
            )
        )
        return "T2", reasons

    return None, []


# ---------------------------------------------------------------------------
# E_DEFTER
# R-01: DK_AKTIF = 1 → E_DEFTER T2
# ---------------------------------------------------------------------------

def rules_E_DEFTER(row: pd.Series, parsed_rating, language: str = "en") -> tuple[str | None, list[str]]:
    if _int(row, "E_DEFTER") == 1:
        return None, []

    reasons: list[str] = []

    # R-01
    if _int(row, "DK_AKTIF") == 1:
        reasons.append(
            _msg(
                language,
                "R-01: Digital Bridge is active — E-Ledger is a compatible digital accounting product.",
                "R-01: Dijital Köprü aktif — E-Defter uyumlu bir dijital muhasebe ürünüdür.",
            )
        )
        return "T2", reasons

    if _int(row, "KANALDAN_KREDI") == 1:
        reasons.append(
            _msg(
                language,
                "Digital channel loan usage shows readiness for digital back-office products.",
                "Dijital kanal kredisi kullanımı dijital arka ofis ürünlerine hazırlık göstergesidir.",
            )
        )
        return "T3", reasons

    return None, []


# ---------------------------------------------------------------------------
# KANALDAN_KREDI
# R-01: DK_AKTIF = 1 → KANALDAN_KREDI T2
# ---------------------------------------------------------------------------

def rules_KANALDAN_KREDI(row: pd.Series, parsed_rating, language: str = "en") -> tuple[str | None, list[str]]:
    if _int(row, "KANALDAN_KREDI") == 1:
        return None, []
    if not parsed_rating.is_valid or parsed_rating.is_manual_review_required:
        return None, []
    if parsed_rating.is_risk_alert or not parsed_rating.is_credit_eligible:
        return None, []

    kredi_limit = row.get("KREDI_LIMIT")
    if kredi_limit is None or (isinstance(kredi_limit, float) and pd.isna(kredi_limit)) or kredi_limit <= 0:
        return None, []

    limit_gap = _get(row, "LIMIT_BOSLUGU", None)
    if limit_gap is None or limit_gap <= 0:
        return None, []

    reasons: list[str] = []

    # R-01
    if _int(row, "DK_AKTIF") == 1:
        reasons.append(
            _msg(
                language,
                "R-01: Digital Bridge is active — customer is digitally ready for channel loan.",
                "R-01: Dijital Köprü aktif — müşteri dijital kanal kredisi için dijital olarak hazır.",
            )
        )
        return "T2", reasons

    reasons.append(
        _msg(
            language,
            f"Customer has remaining credit room (limit gap = {limit_gap:,.0f}).",
            f"Müşterinin kullanılabilir limit boşluğu var (limit boşluğu = {limit_gap:,.0f}).",
        )
    )
    return "T3", reasons


# ---------------------------------------------------------------------------
# SGK
# R-03: MAAS=1 AND SGK=0 → SGK T2
# ---------------------------------------------------------------------------

def rules_SGK(row: pd.Series, parsed_rating, language: str = "en") -> tuple[str | None, list[str]]:
    if _int(row, "SGK") == 1:
        return None, []

    reasons: list[str] = []

    # R-03
    if _int(row, "MAAS") == 1:
        reasons.append(
            _msg(
                language,
                "R-03: Payroll product is active — SGK payment through the bank is mandatory for paying employers.",
                "R-03: Maaş ürünü aktif — SGK ödemesinin bankadan yapılması maaş ödeyen işletme için zorunlu kalemdir.",
            )
        )
        return "T2", reasons

    if _int(row, "POS") == 1:
        reasons.append(
            _msg(
                language,
                "POS activity indicates commercial operations where SGK obligations are common.",
                "POS aktivitesi SGK yükümlülüklerinin yaygın olduğu ticari faaliyete işaret ediyor.",
            )
        )
        return "T3", reasons

    if _int(row, "GELEN_PARA") == 1 or _int(row, "GIDEN_PARA") == 1:
        reasons.append(
            _msg(
                language,
                "Transfer activity suggests business cash flow consistent with SGK payments.",
                "Para transfer aktivitesi SGK ödemesiyle tutarlı ticari nakit akışına işaret ediyor.",
            )
        )
        return "T3", reasons

    return None, []


# ---------------------------------------------------------------------------
# VADELI (Term Deposit)
# R-06: GELEN_PARA=1 AND KRITER>=3 AND VADELI=0 → VADELI T2
# R-08: GIDEN_PARA=1 AND VADELI=0 → DB_CEK T3  (handled in DB_CEK)
#        GELEN_PARA=1 AND VADELI=0 → FB_CEK T3  (handled in FB_CEK)
# ---------------------------------------------------------------------------

def rules_VADELI(row: pd.Series, parsed_rating, language: str = "en") -> tuple[str | None, list[str]]:
    if _int(row, "VADELI") == 1:
        return None, []

    reasons: list[str] = []
    kriter = _get(row, "KRITER_SAYISI", 0)

    # R-06
    if _int(row, "GELEN_PARA") == 1 and kriter >= 3:
        reasons.append(
            _msg(
                language,
                "R-06: Regular incoming transfers + deep relationship — savings capacity confirmed.",
                "R-06: Düzenli gelen para + ilişki derinliği — birikim kapasitesi mevcut.",
            )
        )
        return "T2", reasons

    if _int(row, "GELEN_PARA") == 1 and _int(row, "GIDEN_PARA") == 1:
        reasons.append(
            _msg(
                language,
                "Both transfer directions are active — term deposit is a strong savings option.",
                "Her iki yön transfer aktif — vadeli mevduat güçlü bir birikim seçeneğidir.",
            )
        )
        return "T2", reasons

    if _int(row, "GELEN_PARA") == 1 or _int(row, "GIDEN_PARA") == 1:
        reasons.append(
            _msg(
                language,
                "Regular transfers suggest term-deposit potential.",
                "Düzenli para transferleri vadeli mevduat potansiyeline işaret ediyor.",
            )
        )
        return "T3", reasons

    return None, []


# ---------------------------------------------------------------------------
# DB_CEK (Diğer Banka Çeki / Other-Bank Cheque)
# R-08: GIDEN_PARA=1 AND VADELI=0 → DB_CEK T3
# ---------------------------------------------------------------------------

def rules_DB_CEK(row: pd.Series, parsed_rating, language: str = "en") -> tuple[str | None, list[str]]:
    if _int(row, "DB_CEK") == 1:
        return None, []

    reasons: list[str] = []

    # R-08
    if _int(row, "GIDEN_PARA") == 1 and _int(row, "VADELI") == 0:
        reasons.append(
            _msg(
                language,
                "R-08: Payment-heavy customer with no term deposit — other-bank cheque supports outgoing flow.",
                "R-08: Ödeme ağırlıklı müşteri, vadeli yok — diğer banka çeki giden para akışını destekler.",
            )
        )
        return "T3", reasons

    # General signal fallback
    active_signals = (
        _int(row, "GELEN_PARA")
        + _int(row, "POS")
        + _int(row, "MAAS")
        + _int(row, "KK_HARCAMA")
        + _int(row, "DIS_TICARET_AKTIF")
    )
    if active_signals >= 2:
        reasons.append(
            _msg(
                language,
                "Other-bank cheque may be relevant given existing transaction activity.",
                "Mevcut işlem aktivitesi göz önüne alındığında diğer banka çeki ilgili olabilir.",
            )
        )
        return "T3", reasons

    return None, []


# ---------------------------------------------------------------------------
# FB_CEK (Fon Banka Çeki / Bank Cheque)
# R-08: GELEN_PARA=1 AND VADELI=0 → FB_CEK T3
# ---------------------------------------------------------------------------

def rules_FB_CEK(row: pd.Series, parsed_rating, language: str = "en") -> tuple[str | None, list[str]]:
    if _int(row, "FB_CEK") == 1:
        return None, []

    reasons: list[str] = []

    # R-08
    if _int(row, "GELEN_PARA") == 1 and _int(row, "VADELI") == 0:
        reasons.append(
            _msg(
                language,
                "R-08: Collection-heavy customer with no term deposit — bank cheque supports incoming flow.",
                "R-08: Tahsilat ağırlıklı müşteri, vadeli yok — banka çeki gelen para akışını destekler.",
            )
        )
        return "T3", reasons

    active_signals = (
        _int(row, "GIDEN_PARA")
        + _int(row, "POS")
        + _int(row, "MAAS")
        + _int(row, "KK_HARCAMA")
        + _int(row, "DIS_TICARET_AKTIF")
    )
    if active_signals >= 2:
        reasons.append(
            _msg(
                language,
                "Bank cheque may be relevant given existing transaction activity.",
                "Mevcut işlem aktivitesi göz önüne alındığında banka içi çek ilgili olabilir.",
            )
        )
        return "T3", reasons

    return None, []


# ---------------------------------------------------------------------------
# DIS_TICARET_AKTIF (Foreign Trade)
# R-07: KK_HARCAMA=1 AND (FB_CEK=1 OR DB_CEK=1) AND DIS_TICARET_AKTIF=0 → T3
# ---------------------------------------------------------------------------

def rules_DIS_TICARET_AKTIF(row: pd.Series, parsed_rating, language: str = "en") -> tuple[str | None, list[str]]:
    if _int(row, "DIS_TICARET_AKTIF") == 1:
        return None, []

    reasons: list[str] = []

    # R-07
    if _int(row, "KK_HARCAMA") == 1 and (_int(row, "FB_CEK") == 1 or _int(row, "DB_CEK") == 1):
        reasons.append(
            _msg(
                language,
                "R-07: Credit card active with cheque usage — foreign trade is a natural expansion.",
                "R-07: Kredi kartı ve çek kullanan müşteri için dış ticaret doğal genişleme ürünüdür.",
            )
        )
        return "T3", reasons

    # General signal
    if _int(row, "KK_HARCAMA") == 1 or _int(row, "GELEN_PARA") == 1:
        reasons.append(
            _msg(
                language,
                "Cash-flow and card usage suggest foreign-trade potential worth exploring.",
                "Nakit akışı ve kart kullanımı dış ticaret potansiyelinin değerlendirilebileceğini gösteriyor.",
            )
        )
        return "T3", reasons

    return None, []


# ---------------------------------------------------------------------------
# R-05: KRITER_SAYISI=0 AND rating A5-A6 → GELEN_PARA T1, GIDEN_PARA T2
# These products don't have their own DB columns (they are binary flags that
# already exist), so we handle R-05 as overrides in scoring_engine. However
# we expose dummy functions here so the engine loop can call them when needed.
# The actual R-05 injection is done in scoring_engine._apply_business_overrides.
# ---------------------------------------------------------------------------

RULE_FUNCTIONS: dict[str, object] = {
    "POS": rules_POS,
    "MAAS": rules_MAAS,
    "KK_HARCAMA": rules_KK_HARCAMA,
    "OFO": rules_OFO,
    "PAKET": rules_PAKET,
    "E_DEFTER": rules_E_DEFTER,
    "KANALDAN_KREDI": rules_KANALDAN_KREDI,
    "SGK": rules_SGK,
    "VADELI": rules_VADELI,
    "DB_CEK": rules_DB_CEK,
    "FB_CEK": rules_FB_CEK,
    "DIS_TICARET_AKTIF": rules_DIS_TICARET_AKTIF,
    "DK_AKTIF": None,  # source signal only, not a recommendation target
}

# -*- coding: utf-8 -*-
"""Language-aware product labels used across Smart Offer screens."""

from __future__ import annotations

from app.i18n import get_language

DISPLAY_PRODUCT_NAMES_EN: dict[str, str] = {
    "POS": "POS Device",
    "MAAS": "Payroll Product",
    "KK_HARCAMA": "Credit Card",
    "OFO": "Automatic Bill Payment",
    "PAKET": "Rahat Package",
    "E_DEFTER": "E-Ledger",
    "KANALDAN_KREDI": "Digital Channel Loan",
    "SGK": "SGK Payment",
    "VADELI": "Term Deposit",
    "DB_CEK": "DB Cheque",
    "FB_CEK": "FB Cheque",
    "DIS_TICARET_AKTIF": "Foreign Trade",
    "DK_AKTIF": "Digital Bridge",
    "GELEN_PARA": "Incoming Transfer",
    "GIDEN_PARA": "Outgoing Transfer",
}

DISPLAY_PRODUCT_NAMES_TR: dict[str, str] = {
    "POS": "POS Cihazı",
    "MAAS": "Maaş Ürünü",
    "KK_HARCAMA": "Kredi Kartı",
    "OFO": "Otomatik Fatura Ödemesi",
    "PAKET": "Rahat Paket",
    "E_DEFTER": "E-Defter",
    "KANALDAN_KREDI": "Dijital Kanal Kredisi",
    "SGK": "SGK Ödemesi",
    "VADELI": "Vadeli Mevduat",
    "DB_CEK": "DB Çek",
    "FB_CEK": "FB Çek",
    "DIS_TICARET_AKTIF": "Dış Ticaret",
    "DK_AKTIF": "Dijital Köprü",
    "GELEN_PARA": "Gelen Para",
    "GIDEN_PARA": "Giden Para",
}

DISPLAY_PRODUCT_NAMES = DISPLAY_PRODUCT_NAMES_EN


def _name_map(language=None) -> dict[str, str]:
    return DISPLAY_PRODUCT_NAMES_TR if get_language(language) == "tr" else DISPLAY_PRODUCT_NAMES_EN


def display_product_name(product_key: str, language=None) -> str:
    return _name_map(language).get(product_key, product_key)


def reverse_product_name(display_or_internal: str) -> str:
    for name_map in (DISPLAY_PRODUCT_NAMES_EN, DISPLAY_PRODUCT_NAMES_TR):
        reverse = {value: key for key, value in name_map.items()}
        if display_or_internal in reverse:
            return reverse[display_or_internal]
    return display_or_internal

# -*- coding: utf-8 -*-
"""Explainability helpers for advisor-facing recommendation cards."""

from __future__ import annotations

from app.core.rating_parser import format_rating_warning
from app.i18n import txt
from app.ui.product_labels import display_product_name

TALKING_POINTS = {
    "POS": (
        "POS can anchor the customer's transaction flow more deeply into the bank.",
        "POS ürünü müşterinin tahsilat akışlarını bankaya daha güçlü şekilde bağlayabilir.",
    ),
    "MAAS": (
        "Payroll can deepen the operational relationship and expand cash-flow stickiness.",
        "Maaş ürünü operasyonel ilişkiyi derinleştirir ve nakit akışı bağlılığını artırır.",
    ),
    "KK_HARCAMA": (
        "Card usage can be positioned as a practical next step after active transfer behavior.",
        "Kredi kartı, aktif para transfer davranışından sonra doğal bir sonraki adım olarak konumlanabilir.",
    ),
    "OFO": (
        "Automatic bill payment can simplify recurring payments and raise day-to-day engagement.",
        "Otomatik fatura ödemesi düzenli ödemeleri kolaylaştırır ve günlük kullanım bağlılığını artırır.",
    ),
    "PAKET": (
        "Package pricing can reduce friction on routine transactions and support retention.",
        "Paket yapısı rutin işlemlerde sürtünmeyi azaltır ve müşteri tutulumunu destekler.",
    ),
    "E_DEFTER": (
        "E-Ledger is a good fit for customers already showing digital readiness.",
        "E-Defter dijital yatkınlık gösteren müşteriler için güçlü bir uyum ürünüdür.",
    ),
    "KANALDAN_KREDI": (
        "Channel loan can be positioned as a fast self-service credit option.",
        "Dijital kanal kredisi hızlı ve self-servis bir kredi seçeneği olarak konumlanabilir.",
    ),
    "SGK": (
        "SGK payments can consolidate operational banking flows under one relationship.",
        "SGK ödemeleri operasyonel bankacılık akışlarını tek ilişki altında toplayabilir.",
    ),
    "VADELI": (
        "Term deposit can be introduced as a safe way to keep balances inside the bank.",
        "Vadeli mevduat bakiyeleri bankada tutmak için güvenli bir birikim seçeneği olarak sunulabilir.",
    ),
    "DB_CEK": (
        "Cheque discussions should stay exploratory unless stronger commercial evidence exists.",
        "Çek ürünleri daha güçlü ticari sinyal olmadıkça keşif amaçlı ele alınmalıdır.",
    ),
    "FB_CEK": (
        "Cheque discussions should stay exploratory unless stronger commercial evidence exists.",
        "Çek ürünleri daha güçlü ticari sinyal olmadıkça keşif amaçlı ele alınmalıdır.",
    ),
    "DIS_TICARET_AKTIF": (
        "Foreign-trade capability can be introduced as a specialist-value conversation.",
        "Dış ticaret ürünleri uzmanlık değeri olan bir görüşme başlığı olarak açılabilir.",
    ),
}

SUGGESTED_ACTIONS = {
    "POS": ("Prepare a POS proposal and confirm transaction-flow needs.", "POS teklifini hazırlayın ve tahsilat ihtiyacını netleştirin."),
    "MAAS": ("Discuss payroll migration and employee-account setup steps.", "Maaş taşıma ve çalışan hesap açılış adımlarını görüşün."),
    "KK_HARCAMA": ("Position a business card offer and check card eligibility.", "Ticari kart teklifini sunun ve kart uygunluğunu teyit edin."),
    "OFO": ("Offer automatic payment setup during the next interaction.", "Bir sonraki temas sırasında otomatik ödeme kurulumunu teklif edin."),
    "PAKET": ("Show package-fee savings using the customer's transaction profile.", "Müşterinin işlem profiline göre paket tasarrufunu gösterin."),
    "E_DEFTER": ("Position E-Ledger as a digital-efficiency upgrade.", "E-Defter ürününü dijital verimlilik kazanımı olarak konumlayın."),
    "KANALDAN_KREDI": ("Guide the customer to the digital credit flow if policy allows.", "Politika uygunsa müşteriyi dijital kredi akışına yönlendirin."),
    "SGK": ("Discuss SGK payment migration to strengthen main-bank usage.", "Ana banka kullanımını güçlendirmek için SGK ödeme taşımasını görüşün."),
    "VADELI": ("Introduce term-deposit options around idle balances.", "Atıl bakiyeler için vadeli mevduat seçeneklerini tanıtın."),
    "DB_CEK": ("Keep the conversation exploratory and validate real cheque need.", "Görüşmeyi keşif seviyesinde tutun ve gerçek çek ihtiyacını doğrulayın."),
    "FB_CEK": ("Keep the conversation exploratory and validate real cheque need.", "Görüşmeyi keşif seviyesinde tutun ve gerçek çek ihtiyacını doğrulayın."),
    "DIS_TICARET_AKTIF": ("Assess whether foreign-trade services should be introduced.", "Dış ticaret hizmetlerinin tanıtılması gerekip gerekmediğini değerlendirin."),
}


def build_recommendation_card(rank: int, rec_dict: dict, language: str = "en") -> dict:
    product = rec_dict.get("product", "")
    reasons = rec_dict.get("rule_reasons", [])
    parsed = rec_dict.get("parsed_rating")

    reason_text = " ".join(reasons) if reasons else txt(language, "Recommended based on overall product fit.", "Genel ürün uygunluğuna göre önerildi.")
    talking_point = TALKING_POINTS.get(product, ("Discuss the product with the customer.", "Ürünü müşteriyle değerlendirin."))[0 if language == "en" else 1]
    action = SUGGESTED_ACTIONS.get(product, ("Start the related product workflow.", "İlgili ürün sürecini başlatın."))[0 if language == "en" else 1]

    return {
        "rank": rank,
        "product": product,
        "display_name": display_product_name(product, language),
        "tier": rec_dict.get("tier", ""),
        "reason": reason_text,
        "talking_point": talking_point,
        "action": action,
        "risk_note": format_rating_warning(parsed, language) if parsed and parsed.warning_message else "",
    }


def build_customer_explanation(customer_id, all_recs: list[dict], language: str = "en") -> list[dict]:
    return [build_recommendation_card(index + 1, rec, language) for index, rec in enumerate(all_recs[:3])]


def format_card_for_display(card: dict, language: str = "en") -> str:
    lines = [
        f"#{card['rank']} - {card['display_name']}  [{card.get('tier', '')}]",
        f"{txt(language, 'Reason', 'Neden')}: {card['reason']}",
        f"{txt(language, 'Talking Point', 'Konuşma Noktası')}: {card['talking_point']}",
        f"{txt(language, 'Suggested Action', 'Önerilen Aksiyon')}: {card['action']}",
    ]
    if card.get("risk_note"):
        lines.append(card["risk_note"])
    return "\n".join(lines)

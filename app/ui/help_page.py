# -*- coding: utf-8 -*-
"""Help and methodology page - reflects current Smart Offer feature set."""

from __future__ import annotations

import customtkinter as ctk

from app.i18n import txt
from app.ui.theme import F, GRAY_BG, LIGHT_BLUE, NAVY, TEXT_DARK, TEXT_MUTED, make_card, make_page_header


class HelpPage(ctk.CTkFrame):
    def __init__(self, parent, app_state: dict | None = None, **kwargs):
        super().__init__(parent, fg_color=GRAY_BG, **kwargs)
        self.app_state = app_state or {"language": "tr"}
        self._build()

    def _t(self, en_text: str, tr_text: str) -> str:
        return txt(self.app_state, en_text, tr_text)

    def _sections(self) -> list[tuple[str, list[str]]]:
        return [
            (
                self._t("What Smart Offer does", "Smart Offer ne yapar"),
                [
                    self._t(
                        "Smart Offer is an offline Next Best Product advisor for portfolio teams at QNB.",
                        "Smart Offer, QNB portföy ekipleri için çevrimdışı çalışan bir Next Best Product danışmanlık aracıdır.",
                    ),
                    self._t(
                        "It reads customer datasets, standardises columns, validates data quality, and generates tier-based product recommendations using a rule engine.",
                        "Müşteri veri setlerini okur, kolonları standartlaştırır, veri kalitesini denetler ve kural motoru kullanarak katman tabanlı ürün önerileri üretir.",
                    ),
                    self._t(
                        "The engine supports portfolio-wide batch review, one-to-one advisor conversations, opportunity pool analysis, and campaign list exports.",
                        "Motor; portföy genelinde toplu inceleme, bire bir danışman görüşmeleri, fırsat havuzu analizi ve kampanya listesi dışa aktarımını destekler.",
                    ),
                ],
            ),
            (
                self._t("Recommended workflow", "Önerilen kullanım akışı"),
                [
                    self._t(
                        "1  Data Intake — Load a CSV or Excel file. The pipeline maps columns, validates data quality, and scores all customers automatically.",
                        "1  Veri Yükleme — CSV veya Excel dosyası yükleyin. Pipeline; sütunları eşler, veri kalitesini denetler ve tüm müşterileri otomatik skorlar.",
                    ),
                    self._t(
                        "2  Data Quality — Review validation findings. Errors block confident use; warnings flag fields to review before a campaign.",
                        "2  Veri Kalitesi — Doğrulama bulgularını inceleyin. Hatalar güvenli kullanımı engeller; uyarılar kampanya öncesi gözden geçirilecek alanları işaretler.",
                    ),
                    self._t(
                        "3  Batch Recommendations — Filter and explore the scored portfolio. Double-click any row to open that customer in the Advisor.",
                        "3  Toplu Öneriler — Skorlanmış portföyü filtreleyin ve inceleyin. Herhangi bir satıra çift tıklayarak müşteriyi Danışman ekranında açın.",
                    ),
                    self._t(
                        "4  Customer Advisor — Select or manually enter a customer to see a detailed recommendation card with talking points and next actions.",
                        "4  Müşteri Danışmanı — Detaylı öneri kartını, konuşma noktalarını ve sonraki aksiyonları görmek için müşteri seçin ya da manuel girin.",
                    ),
                    self._t(
                        "5  Opportunity Pool — Identify which products have the highest campaign reach. Export a targeted customer list for any product.",
                        "5  Fırsat Havuzu — Hangi ürünlerin en yüksek kampanya erişimine sahip olduğunu bulun. Herhangi bir ürün için hedefli müşteri listesi aktarın.",
                    ),
                    self._t(
                        "6  Export Center — Download the full scored portfolio or segment-specific extracts as Excel and CSV.",
                        "6  Dışa Aktarma Merkezi — Tam skorlanmış portföyü veya segmente özgü çıktıları Excel ve CSV olarak indirin.",
                    ),
                    self._t(
                        "7  Manual Customer Input — Score a single customer by entering fields manually, without loading a file.",
                        "7  Manuel Müşteri Girişi — Dosya yüklemeden, alanları manuel girerek tek bir müşteriyi skorlayın.",
                    ),
                ],
            ),
            (
                self._t("Data intake and column mapping", "Veri alımı ve sütun eşleme"),
                [
                    self._t(
                        "Accepted file types: CSV (auto-detected encoding and delimiter) and Excel (.xlsx, .xls).",
                        "Kabul edilen dosya türleri: CSV (otomatik kodlama ve ayırıcı algılama) ve Excel (.xlsx, .xls).",
                    ),
                    self._t(
                        "The column mapper handles Turkish characters, spaces, and common spelling variants (e.g. 'KRİTER SAYISI', 'KRITER SAYISI', 'KRITERSAYISI' all map to KRITER_SAYISI).",
                        "Sütun eşleyici Türkçe karakterleri, boşlukları ve yaygın yazım çeşitlerini işler (örn. 'KRİTER SAYISI', 'KRITER SAYISI', 'KRITERSAYISI' hepsi KRITER_SAYISI'na eşlenir).",
                    ),
                    self._t(
                        "SIRA is mapped to CUSTOMER_ID. The pipeline stops with an error if SIRA/CUSTOMER_ID cannot be found.",
                        "SIRA, CUSTOMER_ID'ye eşlenir. SIRA/CUSTOMER_ID bulunamazsa pipeline hata vererek durur.",
                    ),
                    self._t(
                        "Unmapped columns are kept as-is and appear in the output — they do not affect scoring.",
                        "Eşlenemeyen sütunlar olduğu gibi tutulur ve çıktıda görünür — skorlamayı etkilemezler.",
                    ),
                ],
            ),
            (
                self._t("Exports", "Dışa aktarmalar"),
                [
                    self._t(
                        "Full recommendation table: all customers with TOP_1/2/3 products, tiers, risk level, and risk warning. Available from Batch Recommendations and Export Center.",
                        "Tam öneri tablosu: TOP_1/2/3 ürünler, tierlar, risk seviyesi ve risk uyarısı ile tüm müşteriler. Toplu Öneriler ve Dışa Aktarma Merkezi'nden erişilebilir.",
                    ),
                    self._t(
                        "Product target list: all customers where a chosen product appears in Top 1, 2, or 3. Includes MATCHED_RANKS column. Available from Opportunity Pool.",
                        "Ürün hedef listesi: seçilen ürünün Top 1, 2 veya 3'te yer aldığı tüm müşteriler. MATCHED_RANKS kolonu dahildir. Fırsat Havuzu'ndan erişilebilir.",
                    ),
                    self._t(
                        "Data quality report: all validation findings with severity, category, count, and sample affected customer IDs. Available from Data Quality.",
                        "Veri kalitesi raporu: önem, kategori, adet ve örnek etkilenen müşteri kimlikleri ile tüm doğrulama bulguları. Veri Kalitesi ekranından erişilebilir.",
                    ),
                    self._t(
                        "Customer explanation sheet: one-page advisor briefing for a single customer, exported from Customer Advisor.",
                        "Müşteri açıklama sayfası: tek bir müşteri için tek sayfa danışman özeti, Müşteri Danışmanı ekranından dışa aktarılır.",
                    ),
                    self._t(
                        "All exports are timestamped, ASCII-safe filenames saved to the /outputs folder.",
                        "Tüm dışa aktarımlar zaman damgalı, ASCII-güvenli dosya adlarıyla /outputs klasörüne kaydedilir.",
                    ),
                ],
            ),
            (
                self._t("Navigation guide", "Navigasyon rehberi"),
                [
                    self._t("Executive Dashboard — KPI overview cards and top-product bar chart for the loaded portfolio.", "Yönetici Gösterge Paneli — Yüklenen portföy için KPI özet kartları ve en iyi ürün çubuğu grafiği."),
                    self._t("Data Intake — File loader with progress indicator and load summary.", "Veri Yükleme — İlerleme göstergeli ve yükleme özeti sunan dosya yükleyici."),
                    self._t("Data Quality — Validation findings table with severity colour coding and detail panel.", "Veri Kalitesi — Önem renk kodlamalı ve detay panelli doğrulama bulguları tablosu."),
                    self._t("Batch Recommendations — Sortable, filterable portfolio table with inline filter snapshot.", "Toplu Öneriler — Satır içi filtre özeti ile sıralanabilir, filtrelenebilir portföy tablosu."),
                    self._t("Customer Advisor — Left panel for profile inputs; right panel for recommendation cards.", "Müşteri Danışmanı — Sol panel profil girişleri için; sağ panel öneri kartları için."),
                    self._t("Opportunity Pool — Bar chart of campaign reach per product with segment filter and target list export.", "Fırsat Havuzu — Segment filtreli ve hedef liste dışa aktarmalı ürün bazında kampanya erişim çubuğu grafiği."),
                    self._t("Export Center — One-click full portfolio export and per-segment exports.", "Dışa Aktarma Merkezi — Tek tıkla tam portföy ve segment bazlı dışa aktarım."),
                    self._t("Manual Customer Input — Score a single customer without loading a file.", "Manuel Müşteri Girişi — Dosya yüklemeden tek müşteri skorlama."),
                ],
            ),
        ]

    def _build(self) -> None:
        for widget in self.winfo_children():
            widget.destroy()

        make_page_header(
            self,
            title=self._t("Help and Methodology", "Yardım ve Metodoloji"),
            subtitle=self._t(
                "Operating guide, tier-based scoring logic, and risk guardrails for Smart Offer",
                "Smart Offer için kullanım rehberi, katman tabanlı skorlama mantığı ve risk koruma kuralları",
            ),
        )

        body = ctk.CTkScrollableFrame(self, fg_color=GRAY_BG)
        body.pack(fill="both", expand=True, padx=24, pady=16)

        hero = make_card(body)
        hero.pack(fill="x", padx=4, pady=(0, 10))
        ctk.CTkLabel(
            hero,
            text=self._t("How To Use Smart Offer", "Smart Offer Nasıl Kullanılır"),
            font=F(20, "bold"),
            text_color=NAVY,
        ).pack(anchor="w", padx=18, pady=(18, 6))
        ctk.CTkLabel(
            hero,
            text=self._t(
                "This page covers the recommended workflow, the tier-based recommendation engine, risk guardrails, data intake, exports, and navigation for each screen.",
                "Bu sayfa; önerilen kullanım akışını, katman tabanlı öneri motorunu, risk koruma kurallarını, veri alımını, dışa aktarmaları ve her ekranın navigasyonunu kapsamaktadır.",
            ),
            font=F(11),
            text_color=TEXT_MUTED,
            justify="left",
            wraplength=900,
        ).pack(anchor="w", padx=18, pady=(0, 18))

        for index, (title, points) in enumerate(self._sections(), start=1):
            card = make_card(body)
            card.pack(fill="x", padx=4, pady=8)

            top_row = ctk.CTkFrame(card, fg_color="transparent")
            top_row.pack(fill="x", padx=18, pady=(16, 8))

            badge = ctk.CTkFrame(top_row, fg_color=LIGHT_BLUE, corner_radius=14, width=34, height=34)
            badge.pack(side="left")
            badge.pack_propagate(False)
            ctk.CTkLabel(badge, text=str(index), font=F(12, "bold"), text_color=NAVY).pack(expand=True)

            ctk.CTkLabel(top_row, text=title, font=F(15, "bold"), text_color=NAVY).pack(side="left", padx=12)

            content = ctk.CTkFrame(card, fg_color="transparent")
            content.pack(fill="x", padx=18, pady=(0, 16))

            for point in points:
                row = ctk.CTkFrame(content, fg_color="transparent")
                row.pack(fill="x", pady=4)

                bullet = ctk.CTkFrame(row, fg_color=LIGHT_BLUE, corner_radius=6, width=12, height=12)
                bullet.pack(side="left", anchor="n", padx=(0, 10), pady=(4, 0))
                bullet.pack_propagate(False)

                ctk.CTkLabel(
                    row,
                    text=point,
                    font=F(11),
                    text_color=TEXT_DARK,
                    justify="left",
                    wraplength=880,
                    anchor="w",
                ).pack(side="left", fill="x", expand=True)

    def refresh(self) -> None:
        self._build()

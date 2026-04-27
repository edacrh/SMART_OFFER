# -*- coding: utf-8 -*-
"""Manual customer input page."""

from __future__ import annotations

from tkinter import messagebox

import customtkinter as ctk
import pandas as pd

from app.core.explainability_engine import build_customer_explanation
from app.core.export_service import ask_output_dir, export_customer_explanation
from app.core.feature_engineering import engineer_features
from app.core.rating_parser import format_rating_warning, parse_rating
from app.core.scoring_engine import recommend_customer
from app.i18n import txt
from app.ui.product_labels import display_product_name
from app.ui.theme import (
    F,
    GRAY_BG,
    GREEN_OK,
    MAGENTA,
    NAVY,
    ORANGE_WARN,
    TEXT_DARK,
    TEXT_MUTED,
    WHITE,
    make_card,
    make_empty_state,
    make_ghost_button,
    make_insight_panel,
    make_page_header,
    make_pink_button,
    make_stat_card,
    make_status_banner,
    set_textbox_text,
)

PRODUCT_KEYS = [
    "DB_CEK",
    "FB_CEK",
    "POS",
    "DK_AKTIF",
    "DIS_TICARET_AKTIF",
    "GELEN_PARA",
    "GIDEN_PARA",
    "KANALDAN_KREDI",
    "KK_HARCAMA",
    "MAAS",
    "OFO",
    "SGK",
    "VADELI",
    "PAKET",
    "E_DEFTER",
]

SEGMENT_OPTIONS = ["KOBİ", "TİCARİ", "KURUMSAL"]
RATING_OPTIONS = [f"A{index}" for index in range(1, 15)] + [f"O{index}" for index in range(1, 15)]


class ManualInputPage(ctk.CTkFrame):
    def __init__(self, parent, app_state: dict, **kwargs):
        super().__init__(parent, fg_color=GRAY_BG, **kwargs)
        self.app_state = app_state
        self._last_cards: list[dict] = []
        self._last_row: pd.Series | None = None
        self._build()

    def _t(self, en_text: str, tr_text: str) -> str:
        return txt(self.app_state, en_text, tr_text)

    def _language(self) -> str:
        return self.app_state.get("language", "en")

    def _select_label(self) -> str:
        return self._t("(select)", "(seçin)")

    def _build(self) -> None:
        for widget in self.winfo_children():
            widget.destroy()

        _, actions = make_page_header(
            self,
            title=self._t("Manual Customer Input", "Manuel Müşteri Girişi"),
            subtitle=self._t(
                "Enter customer data manually and run the full scoring and recommendation analysis",
                "Müşteri verilerini manuel olarak girin ve tam skorlama ile öneri analizini çalıştırın",
            ),
        )
        make_pink_button(
            actions,
            self._t("Run Analysis", "Analizi Çalıştır"),
            command=self._run_analysis,
            width=150,
        ).pack(side="right")
        make_ghost_button(
            actions,
            self._t("Clear Inputs", "Temizle"),
            command=self._clear_inputs,
            width=120,
        ).pack(side="right", padx=(0, 10))
        make_ghost_button(
            actions,
            self._t("Export Explanation", "Açıklamayı Aktar"),
            command=self._export_explanation,
            width=160,
        ).pack(side="right", padx=(0, 10))

        body = ctk.CTkFrame(self, fg_color=GRAY_BG)
        body.pack(fill="both", expand=True, padx=24, pady=18)
        body.grid_columnconfigure(0, weight=3)
        body.grid_columnconfigure(1, weight=5)
        body.grid_rowconfigure(0, weight=1)

        self._build_input_panel(body)
        self._build_result_panel(body)

    def _build_input_panel(self, parent) -> None:
        left = make_card(parent)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        scroll = ctk.CTkScrollableFrame(left, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=8, pady=8)

        ctk.CTkLabel(
            scroll,
            text=self._t("Customer Metadata", "Müşteri Metaverisi"),
            font=F(13, "bold"),
            text_color=NAVY,
        ).pack(anchor="w", padx=8, pady=(8, 6))

        meta_card = make_card(scroll, border_color="#E7ECF5")
        meta_card.pack(fill="x", padx=8, pady=(0, 12))

        self._meta_vars: dict[str, ctk.StringVar] = {}

        customer_var = ctk.StringVar()
        self._meta_vars["CUSTOMER_ID"] = customer_var
        self._add_text_field(
            meta_card,
            self._t("Customer ID", "Müşteri No"),
            customer_var,
            self._t("e.g. C00123", "örn. C00123"),
        )

        segment_var = ctk.StringVar(value=self._select_label())
        self._meta_vars["KITLE"] = segment_var
        self._add_option_field(
            meta_card,
            self._t("Segment", "Segment"),
            segment_var,
            [self._select_label()] + SEGMENT_OPTIONS,
        )

        rating_var = ctk.StringVar(value=self._select_label())
        self._meta_vars["RATING"] = rating_var
        self._add_option_field(
            meta_card,
            self._t("Rating", "Rating"),
            rating_var,
            [self._select_label()] + RATING_OPTIONS,
        )

        numeric_fields = [
            ("NA_ADET", self._t("NA Count", "NA Adedi"), "0"),
            ("KREDI_LIMIT", self._t("Credit Limit", "Kredi Limiti"), "0"),
            ("KREDI_RISK", self._t("Credit Risk", "Kredi Riski"), "0"),
            ("KRITER_SAYISI", self._t("Criteria Count", "Kriter Sayısı"), "0"),
        ]
        for key, label, placeholder in numeric_fields:
            var = ctk.StringVar()
            self._meta_vars[key] = var
            self._add_text_field(meta_card, label, var, placeholder)

        ctk.CTkFrame(meta_card, height=8, fg_color="transparent").pack()

        ctk.CTkLabel(
            scroll,
            text=self._t("Current Product Ownership", "Mevcut Ürün Sahipliği"),
            font=F(13, "bold"),
            text_color=NAVY,
        ).pack(anchor="w", padx=8, pady=(4, 6))

        ctk.CTkLabel(
            scroll,
            text=self._t(
                "Check products the customer already has. Active products are excluded from recommendations.",
                "Müşterinin sahip olduğu ürünleri işaretleyin. Aktif ürünler öneri dışı bırakılır.",
            ),
            font=F(10),
            text_color=TEXT_MUTED,
            justify="left",
            wraplength=340,
        ).pack(anchor="w", padx=8, pady=(0, 6))

        product_card = make_card(scroll, border_color="#E7ECF5")
        product_card.pack(fill="x", padx=8, pady=(0, 12))

        self._product_vars: dict[str, ctk.IntVar] = {}
        for key in PRODUCT_KEYS:
            var = ctk.IntVar(value=0)
            self._product_vars[key] = var
            ctk.CTkCheckBox(
                product_card,
                text=display_product_name(key, self._language()),
                variable=var,
                font=F(11),
                fg_color=MAGENTA,
                hover_color="#C2006A",
                checkbox_width=18,
                checkbox_height=18,
            ).pack(anchor="w", padx=14, pady=3)

        ctk.CTkFrame(product_card, height=8, fg_color="transparent").pack()

        make_pink_button(
            scroll,
            self._t("Run Analysis", "Analizi Çalıştır"),
            command=self._run_analysis,
            width=200,
            height=44,
        ).pack(anchor="w", padx=8, pady=(4, 16))

    def _add_text_field(self, parent, label: str, var: ctk.StringVar, placeholder: str = "") -> None:
        wrapper = ctk.CTkFrame(parent, fg_color="transparent")
        wrapper.pack(fill="x", padx=14, pady=(6, 0))
        ctk.CTkLabel(wrapper, text=label, font=F(11, "bold"), text_color=NAVY).pack(anchor="w")
        entry = ctk.CTkEntry(wrapper, textvariable=var, placeholder_text=placeholder, height=34)
        entry.pack(fill="x", pady=(4, 0))

    def _add_option_field(self, parent, label: str, var: ctk.StringVar, values: list[str]) -> None:
        wrapper = ctk.CTkFrame(parent, fg_color="transparent")
        wrapper.pack(fill="x", padx=14, pady=(6, 0))
        ctk.CTkLabel(wrapper, text=label, font=F(11, "bold"), text_color=NAVY).pack(anchor="w")
        menu = ctk.CTkOptionMenu(wrapper, variable=var, values=values, width=220, height=34)
        menu.pack(anchor="w", pady=(4, 6))
        menu.set(values[0])

    def _build_result_panel(self, parent) -> None:
        self.result_panel = ctk.CTkFrame(parent, fg_color=GRAY_BG)
        self.result_panel.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        self._show_placeholder()

    def _show_placeholder(self) -> None:
        for widget in self.result_panel.winfo_children():
            widget.destroy()
        make_empty_state(
            self.result_panel,
            self._t("Enter customer data and press Run Analysis", "Müşteri verilerini girin ve Analizi Çalıştır'a basın"),
            self._t(
                "Fill in the customer metadata and current product ownership on the left, then run the full scoring analysis.",
                "Soldaki panelde müşteri bilgilerini ve mevcut ürün sahipliğini doldurun, ardından tam skorlama analizini çalıştırın.",
            ),
        )

    def _build_row_from_inputs(self) -> pd.Series:
        data: dict[str, object] = {}

        customer_id = self._meta_vars["CUSTOMER_ID"].get().strip()
        data["CUSTOMER_ID"] = customer_id or "MANUAL_INPUT"

        rating_raw = self._meta_vars["RATING"].get().strip().upper()
        select_placeholder = self._select_label()
        data["RATING"] = None if (not rating_raw or rating_raw == select_placeholder.upper()) else rating_raw

        segment_value = self._meta_vars["KITLE"].get().strip()
        data["KITLE"] = None if (not segment_value or segment_value == select_placeholder) else segment_value

        for key in {"NA_ADET", "KREDI_LIMIT", "KREDI_RISK", "KRITER_SAYISI"}:
            raw_value = self._meta_vars[key].get().strip()
            try:
                data[key] = float(raw_value) if raw_value else None
            except ValueError:
                data[key] = None

        for key, var in self._product_vars.items():
            data[key] = int(var.get())

        engineered = engineer_features(pd.DataFrame([data]))
        return engineered.iloc[0]

    def _run_analysis(self) -> None:
        try:
            row = self._build_row_from_inputs()
            all_recs = recommend_customer(row, language=self._language())
            cards = build_customer_explanation(
                row.get("CUSTOMER_ID", "MANUAL_INPUT"),
                all_recs,
                language=self._language(),
            )
            self._last_cards = cards
            self._last_row = row
            self._render_results(row, cards, all_recs)
        except Exception as exc:
            messagebox.showerror(self._t("Analysis error", "Analiz hatası"), str(exc))

    def _render_results(self, row: pd.Series, cards: list[dict], all_recs: list[dict]) -> None:
        for widget in self.result_panel.winfo_children():
            widget.destroy()

        summary = make_card(self.result_panel)
        summary.pack(fill="x", padx=0, pady=(0, 12))
        ctk.CTkLabel(
            summary,
            text=f"{self._t('Analysis Result', 'Analiz Sonucu')}: {row.get('CUSTOMER_ID', '-')}",
            font=F(20, "bold"),
            text_color=NAVY,
        ).pack(anchor="w", padx=18, pady=(18, 4))

        meta = ctk.CTkFrame(summary, fg_color="transparent")
        meta.pack(fill="x", padx=18, pady=(0, 16))
        for column in range(4):
            meta.grid_columnconfigure(column, weight=1)

        summary_cards = [
            (self._t("Segment", "Segment"), str(row.get("KITLE", "-") or "-"), MAGENTA),
            (self._t("Rating", "Rating"), str(row.get("RATING", "-") or "-"), NAVY),
            (self._t("Criteria", "Kriter"), str(row.get("KRITER_SAYISI", "-") or "-"), GREEN_OK),
            (self._t("Credit Gap", "Limit Boşluğu"), self._format_gap(row), ORANGE_WARN),
        ]
        for index, (label, value, color) in enumerate(summary_cards):
            make_stat_card(meta, label, value, color=color).grid(row=0, column=index, padx=4, sticky="nsew")

        parsed_rating = parse_rating(row.get("RATING"))
        warning_text = format_rating_warning(parsed_rating, self._language())
        if warning_text:
            make_status_banner(summary, warning_text, tone="warning").pack(fill="x", padx=18, pady=(0, 12))

        dq_level = str(row.get("DATA_QUALITY_LEVEL", "Good"))
        if dq_level in {"Poor", "Fair"}:
            make_status_banner(
                summary,
                self._t(
                    f"Data quality is {dq_level}. Recommendation confidence may be lower than usual.",
                    f"Veri kalitesi {dq_level}. Öneri güveni normalden daha düşük olabilir.",
                ),
                tone="info",
            ).pack(fill="x", padx=18, pady=(0, 12))

        if not cards:
            make_empty_state(
                self.result_panel,
                self._t("No eligible recommendation", "Uygun öneri bulunamadı"),
                self._t(
                    "All products may already be active or the profile may be restricted by risk and data-quality rules.",
                    "Tüm ürünler zaten aktif olabilir veya profil risk ve veri kalitesi kuralları nedeniyle kısıtlı olabilir.",
                ),
            )
            return

        rec_host = ctk.CTkScrollableFrame(self.result_panel, fg_color=GRAY_BG)
        rec_host.pack(fill="both", expand=True)

        for card in cards:
            self._render_card(rec_host, card)

        breakdown_card, breakdown_box = make_insight_panel(
            rec_host,
            title=f"  {self._t('ALL RECOMMENDATIONS', 'TÜM ÖNERİLER')}",
            body_height=140,
        )
        breakdown_card.pack(fill="x", padx=0, pady=(6, 18))
        lines = []
        for item in all_recs:
            lines.append(
                f"{display_product_name(item['product'], self._language()):<24}  "
                f"{self._t('Tier', 'Tier')}={item.get('tier', '-')}"
            )
        set_textbox_text(
            breakdown_box,
            "\n".join(lines) if lines else self._t("No recommended products.", "Önerilen ürün yok."),
        )

    def _render_card(self, parent, card: dict) -> None:
        color = {1: MAGENTA, 2: NAVY, 3: "#6B48FF"}.get(card["rank"], NAVY)
        frame = ctk.CTkFrame(parent, fg_color=WHITE, corner_radius=14, border_width=1, border_color=color)
        frame.pack(fill="x", padx=0, pady=6)

        title_bar = ctk.CTkFrame(frame, fg_color=color, corner_radius=12)
        title_bar.pack(fill="x", padx=2, pady=(2, 0))
        ctk.CTkLabel(
            title_bar,
            text=f"#{card['rank']}  {card['display_name']}",
            font=F(13, "bold"),
            text_color=WHITE,
        ).pack(side="left", padx=12, pady=10)
        ctk.CTkLabel(
            title_bar,
            text=card.get("tier", ""),
            font=F(11, "bold"),
            text_color=WHITE,
        ).pack(side="right", padx=12)

        body = ctk.CTkFrame(frame, fg_color="transparent")
        body.pack(fill="x", padx=14, pady=12)
        self._info_row(body, self._t("Why now", "Neden şimdi"), card.get("reason", "-"))
        self._info_row(body, self._t("Talking point", "Konuşma noktası"), card.get("talking_point", "-"))
        self._info_row(body, self._t("Next action", "Sonraki aksiyon"), card.get("action", "-"))
        if card.get("risk_note"):
            self._info_row(body, self._t("Risk note", "Risk notu"), card["risk_note"])

    def _info_row(self, parent, label: str, value: str) -> None:
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", pady=4)
        ctk.CTkLabel(row, text=label, font=F(11, "bold"), text_color=NAVY, width=120, anchor="w").pack(side="left")
        ctk.CTkLabel(
            row,
            text=value,
            font=F(11),
            text_color=TEXT_DARK,
            justify="left",
            wraplength=520,
            anchor="w",
        ).pack(side="left", fill="x", expand=True)

    def _format_gap(self, row: pd.Series) -> str:
        limit_value = pd.to_numeric(row.get("KREDI_LIMIT"), errors="coerce")
        risk_value = pd.to_numeric(row.get("KREDI_RISK"), errors="coerce")
        if pd.notna(limit_value) and pd.notna(risk_value):
            return f"{limit_value - risk_value:,.0f}"
        return "-"

    def _clear_inputs(self) -> None:
        select_placeholder = self._select_label()
        for key, var in self._meta_vars.items():
            if key in {"KITLE", "RATING"}:
                var.set(select_placeholder)
            else:
                var.set("")
        for var in self._product_vars.values():
            var.set(0)
        self._last_cards = []
        self._last_row = None
        self._show_placeholder()

    def _export_explanation(self) -> None:
        if not self._last_cards:
            messagebox.showinfo(
                self._t("Nothing to export", "Aktarılacak veri yok"),
                self._t("Run an analysis first.", "Önce analiz çalıştırın."),
            )
            return
        ask_output_dir(parent=self)
        customer_id = self._meta_vars.get("CUSTOMER_ID", ctk.StringVar()).get().strip() or "MANUAL_INPUT"
        path = export_customer_explanation(customer_id, self._last_cards)
        messagebox.showinfo(
            self._t("Export complete", "Aktarım tamamlandı"),
            f"{self._t('Explanation sheet saved', 'Açıklama dosyası kaydedildi')}:\n{path}",
        )

    def refresh(self) -> None:
        self._build()

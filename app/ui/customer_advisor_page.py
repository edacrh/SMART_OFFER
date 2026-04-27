# -*- coding: utf-8 -*-
"""Customer advisor page with auto-refresh analysis."""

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
    WHITE,
    make_card,
    make_empty_state,
    make_insight_panel,
    make_page_header,
    make_pink_button,
    make_stat_card,
    make_status_banner,
    set_textbox_text,
)

PRODUCT_KEYS = [
    "POS",
    "MAAS",
    "KK_HARCAMA",
    "OFO",
    "PAKET",
    "E_DEFTER",
    "KANALDAN_KREDI",
    "SGK",
    "VADELI",
    "DB_CEK",
    "FB_CEK",
    "DIS_TICARET_AKTIF",
    "DK_AKTIF",
    "GELEN_PARA",
    "GIDEN_PARA",
]


class CustomerAdvisorPage(ctk.CTkFrame):
    def __init__(self, parent, app_state: dict, **kwargs):
        super().__init__(parent, fg_color=GRAY_BG, **kwargs)
        self.app_state = app_state
        self._current_customer_id = None
        self._last_cards: list[dict] = []
        self._analysis_after_id: str | None = None
        self._is_loading_customer = False
        self._build()

    def _t(self, en_text: str, tr_text: str) -> str:
        return txt(self.app_state, en_text, tr_text)

    def _language(self) -> str:
        return self.app_state.get("language", "en")

    def _build(self) -> None:
        for widget in self.winfo_children():
            widget.destroy()

        _, actions = make_page_header(
            self,
            title=self._t("Customer Advisor", "Müşteri Danışmanı"),
            subtitle=self._t(
                "Review one customer in depth, adjust the profile, and export the explanation sheet",
                "Tekil müşteri bazında inceleme yapın, profili güncelleyin ve açıklama dosyasını dışa aktarın",
            ),
        )
        make_pink_button(
            actions,
            self._t("Export Explanation", "Açıklamayı Aktar"),
            command=self._export_explanation,
            width=170,
        ).pack(side="right")

        body = ctk.CTkFrame(self, fg_color=GRAY_BG)
        body.pack(fill="both", expand=True, padx=24, pady=18)
        body.grid_columnconfigure(0, weight=3)
        body.grid_columnconfigure(1, weight=5)
        body.grid_rowconfigure(0, weight=1)

        self._build_left_panel(body)
        self._build_right_panel(body)

    def _build_left_panel(self, parent) -> None:
        left = make_card(parent)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        scroll = ctk.CTkScrollableFrame(left, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=8, pady=8)

        selector_card = ctk.CTkFrame(scroll, fg_color="#F0F4FA", corner_radius=12)
        selector_card.pack(fill="x", padx=8, pady=(8, 10))
        ctk.CTkLabel(
            selector_card,
            text=self._t("Customer Selector", "Müşteri Seçici"),
            font=F(13, "bold"),
            text_color=NAVY,
        ).pack(anchor="w", padx=14, pady=(14, 4))

        df = self.app_state.get("df")
        values: list[str] = []
        if df is not None and "CUSTOMER_ID" in df.columns:
            values = [str(value) for value in df["CUSTOMER_ID"].dropna().to_list()]

        self.customer_id_var = ctk.StringVar(value="")
        self.customer_combo = ctk.CTkComboBox(
            selector_card,
            variable=self.customer_id_var,
            values=values or [""],
            width=220,
            state="normal",
            command=self._on_customer_select,
        )
        self.customer_combo.pack(anchor="w", padx=14, pady=(0, 8))
        self.customer_combo.set("")
        self._bind_selector_events()

        ctk.CTkLabel(
            selector_card,
            text=self._t(
                "Type a customer number and press Enter, or pick one from the list.",
                "Müşteri numarasını yazıp Enter'a basın veya listeden seçim yapın.",
            ),
            font=F(10),
            text_color=TEXT_DARK,
            wraplength=300,
            justify="left",
        ).pack(anchor="w", padx=14, pady=(0, 12))

        ctk.CTkLabel(
            scroll,
            text=self._t("Customer Profile Inputs", "Müşteri Profil Girdileri"),
            font=F(13, "bold"),
            text_color=NAVY,
        ).pack(anchor="w", padx=14, pady=(6, 6))

        self.manual_customer_id_var = ctk.StringVar(value="" if self._current_customer_id is None else str(self._current_customer_id))
        self._meta_vars: dict[str, ctk.StringVar] = {"CUSTOMER_ID": self.manual_customer_id_var}

        fields = [
            ("CUSTOMER_ID", self._t("Customer ID", "Müşteri No")),
            ("KITLE", self._t("Segment", "Segment")),
            ("RATING", self._t("Rating", "Rating")),
            ("NA_ADET", self._t("NA Count", "NA Adedi")),
            ("KREDI_LIMIT", self._t("Credit Limit", "Kredi Limiti")),
            ("KREDI_RISK", self._t("Credit Risk", "Kredi Riski")),
            ("KRITER_SAYISI", self._t("Criteria Count", "Kriter Sayısı")),
        ]

        field_card = make_card(scroll, border_color="#E7ECF5")
        field_card.pack(fill="x", padx=8, pady=(0, 12))
        for index, (key, label) in enumerate(fields):
            if key != "CUSTOMER_ID":
                self._meta_vars[key] = ctk.StringVar()

            wrapper = ctk.CTkFrame(field_card, fg_color="transparent")
            wrapper.pack(fill="x", padx=14, pady=(12 if index == 0 else 6, 0))
            ctk.CTkLabel(wrapper, text=label, font=F(11, "bold"), text_color=NAVY).pack(anchor="w")
            entry = ctk.CTkEntry(wrapper, textvariable=self._meta_vars[key], height=34)
            entry.pack(fill="x", pady=(4, 0))
            if key != "CUSTOMER_ID":
                self._bind_analysis_events(entry)

        for key, var in self._meta_vars.items():
            if key != "CUSTOMER_ID":
                var.trace_add("write", lambda *_args: self._schedule_analysis())

        product_card = make_card(scroll, border_color="#E7ECF5")
        product_card.pack(fill="both", expand=True, padx=8, pady=(0, 12))
        ctk.CTkLabel(
            product_card,
            text=self._t("Current Product Ownership", "Mevcut Ürün Sahipliği"),
            font=F(13, "bold"),
            text_color=NAVY,
        ).pack(anchor="w", padx=14, pady=(14, 8))

        product_scroll = ctk.CTkScrollableFrame(product_card, fg_color="transparent", height=250)
        product_scroll.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        self._product_vars: dict[str, ctk.IntVar] = {}
        for key in PRODUCT_KEYS:
            var = ctk.IntVar(value=0)
            self._product_vars[key] = var
            ctk.CTkCheckBox(
                product_scroll,
                text=display_product_name(key, self._language()),
                variable=var,
                font=F(11),
                fg_color=MAGENTA,
                hover_color="#C2006A",
                checkbox_width=18,
                checkbox_height=18,
                command=self._schedule_analysis,
            ).pack(anchor="w", pady=2)

    def _build_right_panel(self, parent) -> None:
        self.result_panel = ctk.CTkFrame(parent, fg_color=GRAY_BG)
        self.result_panel.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        self._show_placeholder()

    def _show_placeholder(self) -> None:
        for widget in self.result_panel.winfo_children():
            widget.destroy()
        make_empty_state(
            self.result_panel,
            self._t("Pick a customer or enter details manually", "Bir müşteri seçin veya bilgileri manuel girin"),
            self._t(
                "Use the left panel to select a portfolio customer and adjust product ownership. Analysis refreshes automatically.",
                "Soldaki panelden müşteri seçin ve ürün sahipliğini güncelleyin. Analiz otomatik olarak yenilenir.",
            ),
        )

    def _bind_selector_events(self) -> None:
        entry = getattr(self.customer_combo, "_entry", None)
        if entry is None:
            return
        entry.bind("<Return>", lambda _event: self._try_load_selected_customer())
        entry.bind("<KP_Enter>", lambda _event: self._try_load_selected_customer())
        entry.bind("<FocusOut>", lambda _event: self._try_load_selected_customer())

    def _bind_analysis_events(self, entry: ctk.CTkEntry) -> None:
        entry.bind("<Return>", lambda _event: self._schedule_analysis())
        entry.bind("<KP_Enter>", lambda _event: self._schedule_analysis())
        entry.bind("<FocusOut>", lambda _event: self._schedule_analysis())

    def _on_customer_select(self, selection: str) -> None:
        self._try_load_selected_customer(selection)

    def _try_load_selected_customer(self, selection: str | None = None) -> None:
        value = (selection if selection is not None else self.customer_id_var.get()).strip()
        if value:
            self.load_customer(value)

    def _schedule_analysis(self) -> None:
        if self._is_loading_customer or not self.winfo_exists():
            return
        if self._analysis_after_id:
            try:
                self.after_cancel(self._analysis_after_id)
            except Exception:
                pass
        self._analysis_after_id = self.after(180, self._run_manual_analysis)

    def load_customer(self, customer_id) -> None:
        df = self.app_state.get("df")
        self._current_customer_id = customer_id
        if df is None or "CUSTOMER_ID" not in df.columns:
            self.manual_customer_id_var.set(str(customer_id))
            return

        row_match = df.loc[df["CUSTOMER_ID"].astype(str) == str(customer_id)]
        if row_match.empty:
            self.manual_customer_id_var.set(str(customer_id))
            return

        row = row_match.iloc[0]
        self._is_loading_customer = True
        try:
            self.customer_id_var.set(str(row.get("CUSTOMER_ID", "")))
            self.manual_customer_id_var.set(str(row.get("CUSTOMER_ID", "")))

            for key in ("KITLE", "RATING", "NA_ADET", "KREDI_LIMIT", "KREDI_RISK", "KRITER_SAYISI"):
                value = row.get(key, "")
                self._meta_vars[key].set("" if pd.isna(value) else str(value))

            for key, var in self._product_vars.items():
                value = row.get(key, 0)
                try:
                    var.set(int(float(value)))
                except (TypeError, ValueError):
                    var.set(0)
        finally:
            self._is_loading_customer = False

        self._schedule_analysis()

    def _build_row_from_inputs(self) -> pd.Series:
        data: dict[str, object] = {}
        data["CUSTOMER_ID"] = self.manual_customer_id_var.get().strip() or str(self._current_customer_id or "manual")

        numeric_fields = {"NA_ADET", "KREDI_LIMIT", "KREDI_RISK", "KRITER_SAYISI"}
        for key, var in self._meta_vars.items():
            if key == "CUSTOMER_ID":
                continue
            raw_value = var.get().strip()
            if key in numeric_fields:
                try:
                    data[key] = float(raw_value) if raw_value else None
                except ValueError:
                    data[key] = None
            else:
                data[key] = raw_value or None

        for key, var in self._product_vars.items():
            data[key] = int(var.get())

        engineered = engineer_features(pd.DataFrame([data]))
        return engineered.iloc[0]

    def _run_manual_analysis(self) -> None:
        self._analysis_after_id = None
        try:
            row = self._build_row_from_inputs()
            all_recs = recommend_customer(row, language=self._language())
            cards = build_customer_explanation(row.get("CUSTOMER_ID", "?"), all_recs, language=self._language())
            self._last_cards = cards
            self._render_results(row, cards, all_recs)
        except Exception as exc:
            messagebox.showerror(self._t("Analysis error", "Analiz hatası"), str(exc))

    def _render_results(self, row: pd.Series, cards: list[dict], all_scored: list[dict]) -> None:
        for widget in self.result_panel.winfo_children():
            widget.destroy()

        summary = make_card(self.result_panel)
        summary.pack(fill="x", padx=0, pady=(0, 12))
        ctk.CTkLabel(
            summary,
            text=f"{self._t('Customer', 'Müşteri')} {row.get('CUSTOMER_ID', '-')}",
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
                    f"Veri kalitesi {dq_level}. Öneri güveni normalden düşük olabilir.",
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
        for item in all_scored:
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

    def _export_explanation(self) -> None:
        if not self._last_cards:
            messagebox.showinfo(
                self._t("Nothing to export", "Aktarılacak veri yok"),
                self._t("Select or edit a customer first.", "Önce bir müşteri seçin veya düzenleyin."),
            )
            return
        ask_output_dir(parent=self)
        customer_id = self.manual_customer_id_var.get().strip() or str(self._current_customer_id or "manual")
        path = export_customer_explanation(customer_id, self._last_cards)
        messagebox.showinfo(
            self._t("Export complete", "Aktarım tamamlandı"),
            f"{self._t('Explanation sheet saved', 'Açıklama dosyası kaydedildi')}:\n{path}",
        )

    def refresh(self) -> None:
        self._build()

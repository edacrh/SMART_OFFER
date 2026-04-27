# -*- coding: utf-8 -*-
"""Data quality page with bilingual Smart Offer messaging."""

from __future__ import annotations

from tkinter import messagebox, ttk

import customtkinter as ctk

from app.core.export_service import export_data_quality_report
from app.i18n import txt
from app.ui.theme import (
    ERROR_BG,
    F,
    GRAY_BG,
    INFO_BLUE,
    INFO_TEXT,
    LIGHT_BLUE,
    NAVY,
    ORANGE_WARN,
    RED_ALERT,
    TEXT_MUTED,
    WARNING_BG,
    WARNING_TEXT,
    apply_table_style,
    make_card,
    make_empty_state,
    make_insight_panel,
    make_page_header,
    make_pink_button,
    make_stat_card,
    set_textbox_text,
)


class DataQualityPage(ctk.CTkFrame):
    def __init__(self, parent, app_state: dict, **kwargs):
        super().__init__(parent, fg_color=GRAY_BG, **kwargs)
        self.app_state = app_state
        self._issues = []
        self._build()

    def _t(self, en_text: str, tr_text: str) -> str:
        return txt(self.app_state, en_text, tr_text)

    def _build(self) -> None:
        for widget in self.winfo_children():
            widget.destroy()

        issues = list(self.app_state.get("issues", []))
        self._issues = issues

        _, actions = make_page_header(
            self,
            title=self._t("Data Quality", "Veri Kalitesi"),
            subtitle=self._t(
                "Validation findings, impacted customers, and exportable remediation view",
                "Doğrulama bulguları, etkilenen müşteriler ve dışa aktarılabilir aksiyon görünümü",
            ),
        )

        if issues:
            make_pink_button(
                actions,
                self._t("Export Quality Report", "Kalite Raporunu Aktar"),
                command=self._export,
                width=180,
            ).pack(side="right")

        df = self.app_state.get("df")
        if df is None and not issues:
            make_empty_state(
                self,
                self._t("No validation results yet", "Henüz doğrulama sonucu yok"),
                self._t(
                    "Load a dataset first to see mapping warnings, validation findings, and impacted customer rows.",
                    "Eşleme uyarılarını, doğrulama bulgularını ve etkilenen müşteri satırlarını görmek için önce veri yükleyin.",
                ),
            )
            return

        if df is not None and not issues:
            make_empty_state(
                self,
                self._t("Validation passed cleanly", "Doğrulama temiz geçti"),
                self._t(
                    "The current dataset did not generate any validation issues.",
                    "Mevcut veri seti herhangi bir doğrulama bulgusu üretmedi.",
                ),
            )
            return

        self._build_kpis(issues)
        self._build_content(issues)

    def _build_kpis(self, issues: list) -> None:
        row = ctk.CTkFrame(self, fg_color=GRAY_BG)
        row.pack(fill="x", padx=24, pady=(16, 0))
        for column in range(4):
            row.grid_columnconfigure(column, weight=1)

        error_count = sum(1 for issue in issues if issue.severity == "ERROR")
        warning_count = sum(1 for issue in issues if issue.severity == "WARNING")
        impacted_customers = self._unique_impacted_customer_count(issues)

        cards = [
            (self._t("Total Findings", "Toplam Bulgu"), str(len(issues)), LIGHT_BLUE, True),
            (self._t("Errors", "Hata"), str(error_count), RED_ALERT, False),
            (self._t("Warnings", "Uyarı"), str(warning_count), ORANGE_WARN, False),
            (self._t("Impacted Customers", "Etkilenen Müşteri"), str(impacted_customers), NAVY, True),
        ]

        for index, (label, value, color, good) in enumerate(cards):
            card = make_stat_card(row, label, value, color=color, delta_good=good)
            card.grid(row=0, column=index, padx=5, pady=6, sticky="nsew")

    def _build_content(self, issues: list) -> None:
        body = ctk.CTkFrame(self, fg_color=GRAY_BG)
        body.pack(fill="both", expand=True, padx=24, pady=12)
        body.grid_columnconfigure(0, weight=7)
        body.grid_columnconfigure(1, weight=3)
        body.grid_rowconfigure(0, weight=1)

        table_card = make_card(body)
        table_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        ctk.CTkLabel(
            table_card,
            text=self._t("Validation Findings", "Doğrulama Bulguları"),
            font=F(13, "bold"),
            text_color=NAVY,
        ).pack(anchor="w", padx=16, pady=(14, 4))
        ctk.CTkLabel(
            table_card,
            text=self._t(
                "Click a row to inspect details and sample impacted customer identifiers.",
                "Detayları ve örnek etkilenen müşteri kimliklerini incelemek için bir satıra tıklayın.",
            ),
            font=F(11),
            text_color=TEXT_MUTED,
        ).pack(anchor="w", padx=16)

        table_wrap = ctk.CTkFrame(table_card, fg_color="transparent")
        table_wrap.pack(fill="both", expand=True, padx=12, pady=(12, 12))

        columns = ("severity", "category", "count", "message")
        style_name = apply_table_style("SmartOffer.QualityTree")
        self.tree = ttk.Treeview(
            table_wrap,
            columns=columns,
            show="headings",
            style=style_name,
            selectmode="browse",
        )

        self.tree.heading("severity", text=self._t("Severity", "Önem"))
        self.tree.heading("category", text=self._t("Category", "Kategori"))
        self.tree.heading("count", text=self._t("Count", "Adet"))
        self.tree.heading("message", text=self._t("Message", "Mesaj"))

        self.tree.column("severity", width=110, anchor="center")
        self.tree.column("category", width=150, anchor="w")
        self.tree.column("count", width=90, anchor="center")
        self.tree.column("message", width=640, anchor="w")

        self.tree.tag_configure("ERROR", background=ERROR_BG)
        self.tree.tag_configure("WARNING", background=WARNING_BG)
        self.tree.tag_configure("INFO", background=INFO_BLUE)

        for index, issue in enumerate(issues):
            self.tree.insert(
                "",
                "end",
                iid=str(index),
                values=(issue.severity, issue.category, issue.count, issue.message),
                tags=(issue.severity,),
            )

        y_scroll = ttk.Scrollbar(table_wrap, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=y_scroll.set)
        y_scroll.pack(side="right", fill="y")
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self._on_select)

        side = ctk.CTkFrame(body, fg_color=GRAY_BG)
        side.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        side.grid_rowconfigure(1, weight=1)
        side.grid_columnconfigure(0, weight=1)

        legend_card = make_card(side)
        legend_card.grid(row=0, column=0, sticky="ew")
        ctk.CTkLabel(
            legend_card,
            text=self._t("Severity Guide", "Önem Rehberi"),
            font=F(13, "bold"),
            text_color=NAVY,
        ).pack(anchor="w", padx=16, pady=(14, 8))
        legend_rows = [
            (
                self._t("ERROR  - blocks confident use until fixed", "ERROR  - düzeltilene kadar güvenli kullanım engellenir"),
                ERROR_BG,
                RED_ALERT,
            ),
            (
                self._t("WARNING - proceed carefully and review affected fields", "WARNING - dikkatli ilerleyin ve etkilenen alanları gözden geçirin"),
                WARNING_BG,
                WARNING_TEXT,
            ),
            (
                self._t("INFO    - informational notes for auditability", "INFO    - izlenebilirlik için bilgilendirici notlar"),
                INFO_BLUE,
                INFO_TEXT,
            ),
        ]
        for label, bg, fg in legend_rows:
            pill = ctk.CTkFrame(legend_card, fg_color=bg, corner_radius=10)
            pill.pack(fill="x", padx=14, pady=4)
            ctk.CTkLabel(
                pill,
                text=label,
                font=F(11),
                text_color=fg,
                anchor="w",
                justify="left",
                wraplength=280,
            ).pack(fill="x", padx=10, pady=7)

        detail_card, self.detail_box = make_insight_panel(
            side,
            title=f"  {self._t('FINDING DETAIL', 'BULGU DETAYI')}",
            body_height=250,
        )
        detail_card.grid(row=1, column=0, sticky="nsew", pady=(12, 0))
        set_textbox_text(
            self.detail_box,
            self._t(
                "Select a validation row to inspect the issue, affected count, and sample customer identifiers.",
                "Sorunu, etkilenen adedi ve örnek müşteri kimliklerini görmek için bir doğrulama satırı seçin.",
            ),
        )

    def _on_select(self, _event=None) -> None:
        selection = self.tree.selection()
        if not selection:
            return

        index = int(selection[0])
        issue = self._issues[index]
        affected_rows = getattr(issue, "affected_rows", []) or []
        preview = ", ".join(str(value) for value in affected_rows[:20]) if affected_rows else self._t(
            "No sample rows provided.",
            "Örnek satır bilgisi yok.",
        )

        lines = [
            f"{self._t('Severity', 'Önem'):<18}: {issue.severity}",
            f"{self._t('Category', 'Kategori'):<18}: {issue.category}",
            f"{self._t('Affected count', 'Etkilenen adet'):<18}: {issue.count}",
            "",
            f"{self._t('Message', 'Mesaj')}:",
            f"{issue.message}",
            "",
            f"{self._t('Sample row ids', 'Örnek satır kimlikleri')}:",
            preview,
        ]
        set_textbox_text(self.detail_box, "\n".join(lines))

    def _unique_impacted_customer_count(self, issues: list) -> int:
        impacted: set[str] = set()
        for issue in issues:
            if issue.severity not in {"ERROR", "WARNING"}:
                continue
            for value in getattr(issue, "affected_rows", []) or []:
                if value is None:
                    continue
                value_str = str(value).strip()
                if value_str:
                    impacted.add(value_str)
        return len(impacted)

    def _export(self) -> None:
        issues = self.app_state.get("issues", [])
        if not issues:
            messagebox.showinfo(
                self._t("Nothing to export", "Aktarılacak veri yok"),
                self._t("There are no validation findings to export.", "Aktarılacak doğrulama bulgusu yok."),
            )
            return
        xlsx_path, csv_path = export_data_quality_report(issues)
        messagebox.showinfo(
            self._t("Export complete", "Aktarım tamamlandı"),
            f"{self._t('Quality report saved', 'Kalite raporu kaydedildi')}:\n{xlsx_path}\n{csv_path}",
        )

    def refresh(self) -> None:
        self._build()


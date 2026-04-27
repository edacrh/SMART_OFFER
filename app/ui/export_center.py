# -*- coding: utf-8 -*-
"""Export center with bilingual UI and clearer target-list behavior."""

from __future__ import annotations

from tkinter import messagebox

import customtkinter as ctk

from app.core.export_service import (
    ask_output_dir,
    export_data_quality_report,
    export_full_recommendations,
    export_product_target_list,
    get_output_dir,
)
from app.i18n import txt
from app.ui.product_labels import DISPLAY_PRODUCT_NAMES_EN, display_product_name, reverse_product_name
from app.ui.theme import (
    F,
    GRAY_BG,
    GREEN_OK,
    MAGENTA,
    NAVY,
    ORANGE_WARN,
    TEXT_MUTED,
    make_card,
    make_insight_panel,
    make_page_header,
    make_pink_button,
    make_stat_card,
    set_textbox_text,
)


class ExportCenter(ctk.CTkFrame):
    def __init__(self, parent, app_state: dict, **kwargs):
        super().__init__(parent, fg_color=GRAY_BG, **kwargs)
        self.app_state = app_state
        self._build()

    def _t(self, en_text: str, tr_text: str) -> str:
        return txt(self.app_state, en_text, tr_text)

    def _build(self) -> None:
        for widget in self.winfo_children():
            widget.destroy()

        make_page_header(
            self,
            title=self._t("Export Center", "Dışa Aktarma Merkezi"),
            subtitle=self._t(
                "Package campaign outputs, quality reports, and product-specific target lists from one place",
                "Kampanya çıktısı, kalite raporu ve ürün bazlı hedef listelerini tek merkezden oluşturun",
            ),
        )

        self._build_kpis()
        body = ctk.CTkScrollableFrame(self, fg_color=GRAY_BG)
        body.pack(fill="both", expand=True, padx=24, pady=16)

        self._build_folder_section(body)
        self._build_section(
            body,
            self._t("Full Recommendation Table", "Tam Öneri Tablosu"),
            self._t(
                "Exports the current portfolio table with top recommendations, scores, confidence levels, and risk notes.",
                "Portföy tablosunu en iyi öneriler, skorlar, güven seviyeleri ve risk notlarıyla birlikte dışa aktarır.",
            ),
            self._t("Export Excel + CSV", "Excel + CSV Aktar"),
            self._export_full,
        )
        self._build_section(
            body,
            self._t("Data Quality Report", "Veri Kalitesi Raporu"),
            self._t(
                "Exports validation findings with severity, affected counts, and sample impacted customer rows.",
                "Doğrulama bulgularını önem seviyesi, etkilenen adet ve örnek müşteri satırları ile dışa aktarır.",
            ),
            self._t("Export Quality Report", "Kalite Raporunu Aktar"),
            self._export_quality,
        )
        self._build_product_section(body)
        self._build_info_panel(body)

    def _build_kpis(self) -> None:
        df = self.app_state.get("df")
        issues = self.app_state.get("issues", [])

        row = ctk.CTkFrame(self, fg_color=GRAY_BG)
        row.pack(fill="x", padx=24, pady=(16, 0))
        for column in range(4):
            row.grid_columnconfigure(column, weight=1)

        cards = [
            (self._t("Active Customers", "Aktif Müşteri"), str(len(df) if df is not None else 0), MAGENTA),
            (self._t("Errors", "Hata"), str(sum(1 for issue in issues if issue.severity == "ERROR")), "#D62828"),
            (self._t("Warnings", "Uyarı"), str(sum(1 for issue in issues if issue.severity == "WARNING")), ORANGE_WARN),
            (self._t("Export Formats", "Format"), "XLSX + CSV", GREEN_OK),
        ]

        for index, (label, value, color) in enumerate(cards):
            make_stat_card(row, label, value, color=color).grid(row=0, column=index, padx=5, pady=6, sticky="nsew")

    def _build_section(self, parent, title: str, description: str, button_text: str, command) -> None:
        card = make_card(parent)
        card.pack(fill="x", padx=4, pady=8)

        text_col = ctk.CTkFrame(card, fg_color="transparent")
        text_col.pack(side="left", fill="x", expand=True, padx=16, pady=14)

        ctk.CTkLabel(text_col, text=title, font=F(14, "bold"), text_color=NAVY).pack(anchor="w")
        ctk.CTkLabel(text_col, text=description, font=F(11), text_color=TEXT_MUTED, justify="left", wraplength=540).pack(anchor="w", pady=(4, 0))
        make_pink_button(card, button_text, command=command, width=200).pack(side="right", padx=16, pady=16)

    def _build_folder_section(self, parent) -> None:
        card = make_card(parent)
        card.pack(fill="x", padx=4, pady=8)

        text_col = ctk.CTkFrame(card, fg_color="transparent")
        text_col.pack(side="left", fill="x", expand=True, padx=16, pady=14)

        ctk.CTkLabel(
            text_col,
            text=self._t("Export Folder", "Çıktı Klasörü"),
            font=F(14, "bold"),
            text_color=NAVY,
        ).pack(anchor="w")

        self._folder_label = ctk.CTkLabel(
            text_col,
            text=get_output_dir(),
            font=F(11),
            text_color=TEXT_MUTED,
            justify="left",
            wraplength=540,
        )
        self._folder_label.pack(anchor="w", pady=(4, 0))

        make_pink_button(
            card,
            self._t("Select Folder", "Klasör Seç"),
            command=self._select_folder,
            width=200,
        ).pack(side="right", padx=16, pady=16)

    def _select_folder(self) -> None:
        chosen = ask_output_dir(parent=self)
        if chosen and hasattr(self, "_folder_label"):
            self._folder_label.configure(text=chosen)
        self._build_info_panel_refresh()

    def _build_product_section(self, parent) -> None:
        card = make_card(parent)
        card.pack(fill="x", padx=4, pady=8)

        text_col = ctk.CTkFrame(card, fg_color="transparent")
        text_col.pack(side="left", fill="x", expand=True, padx=16, pady=14)

        ctk.CTkLabel(text_col, text=self._t("Product Target List", "Ürün Hedef Listesi"), font=F(14, "bold"), text_color=NAVY).pack(anchor="w")
        ctk.CTkLabel(
            text_col,
            text=self._t(
                "Exports customers where the selected product appears in Top 1, Top 2, or Top 3. The file also shows MATCHED_RANKS.",
                "Seçilen ürünün Top 1, Top 2 veya Top 3'te yer aldığı müşterileri dışa aktarır. Dosyada MATCHED_RANKS alanı da bulunur.",
            ),
            font=F(11),
            text_color=TEXT_MUTED,
            justify="left",
            wraplength=540,
        ).pack(anchor="w", pady=(4, 10))

        values = [display_product_name(key, self.app_state) for key in DISPLAY_PRODUCT_NAMES_EN]
        self.export_product_var = ctk.StringVar(value=values[0])
        ctk.CTkOptionMenu(text_col, variable=self.export_product_var, values=values, width=240).pack(anchor="w")

        make_pink_button(card, self._t("Export Target List", "Hedef Listeyi Aktar"), command=self._export_product, width=200).pack(side="right", padx=16, pady=16)

    def _build_info_panel(self, parent) -> None:
        info_card, self._info_box = make_insight_panel(parent, title=f"  {self._t('OUTPUT LOCATION', 'ÇIKTI KONUMU')}", body_height=140)
        info_card.pack(fill="x", padx=4, pady=(8, 20))
        self._build_info_panel_refresh()

    def _build_info_panel_refresh(self) -> None:
        if not hasattr(self, "_info_box"):
            return
        df = self.app_state.get("df")
        issues = self.app_state.get("issues", [])
        lines = [
            f"{self._t('Output folder', 'Çıktı klasörü'):<18}: {get_output_dir()}",
            f"{self._t('Active dataset', 'Aktif veri seti'):<18}: {self._t('Loaded', 'Yüklü') if df is not None else self._t('Not loaded', 'Yüklü değil')}",
            f"{self._t('Quality findings', 'Kalite bulgusu'):<18}: {len(issues)}",
            "",
            self._t("All exports are timestamped and written into the selected folder.", "Tüm dışa aktarma dosyaları zaman damgalı olarak seçilen klasöre yazılır."),
        ]
        set_textbox_text(self._info_box, "\n".join(lines))

    def _export_full(self) -> None:
        df = self.app_state.get("df")
        if df is None:
            messagebox.showinfo(
                self._t("Nothing to export", "Aktarılacak veri yok"),
                self._t("Load a dataset before exporting the recommendation table.", "Öneri tablosunu dışa aktarmadan önce veri yükleyin."),
            )
            return
        ask_output_dir(parent=self)
        self._build_info_panel_refresh()
        xlsx_path, csv_path = export_full_recommendations(df)
        messagebox.showinfo(
            self._t("Export complete", "Aktarım tamamlandı"),
            f"{self._t('Recommendation table saved', 'Öneri tablosu kaydedildi')}:\n{xlsx_path}\n{csv_path}",
        )

    def _export_quality(self) -> None:
        issues = self.app_state.get("issues", [])
        if not issues:
            messagebox.showinfo(
                self._t("Nothing to export", "Aktarılacak veri yok"),
                self._t("There are no validation findings to export.", "Dışa aktarılacak doğrulama bulgusu yok."),
            )
            return
        ask_output_dir(parent=self)
        self._build_info_panel_refresh()
        xlsx_path, csv_path = export_data_quality_report(issues)
        messagebox.showinfo(
            self._t("Export complete", "Aktarım tamamlandı"),
            f"{self._t('Quality report saved', 'Kalite raporu kaydedildi')}:\n{xlsx_path}\n{csv_path}",
        )

    def _export_product(self) -> None:
        df = self.app_state.get("df")
        if df is None:
            messagebox.showinfo(
                self._t("Nothing to export", "Aktarılacak veri yok"),
                self._t("Load a dataset before exporting a target list.", "Hedef listeyi dışa aktarmadan önce veri yükleyin."),
            )
            return
        ask_output_dir(parent=self)
        self._build_info_panel_refresh()
        xlsx_path, csv_path = export_product_target_list(df, reverse_product_name(self.export_product_var.get()))
        messagebox.showinfo(
            self._t("Export complete", "Aktarım tamamlandı"),
            f"{self._t('Target list saved', 'Hedef liste kaydedildi')}:\n{xlsx_path}\n{csv_path}",
        )

    def refresh(self) -> None:
        self._build()

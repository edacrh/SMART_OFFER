# -*- coding: utf-8 -*-
"""Opportunity dashboard with scrollable layout and clear export controls."""

from __future__ import annotations

from tkinter import messagebox

import customtkinter as ctk
import matplotlib
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from app.core.export_service import ask_output_dir, export_product_target_list
from app.i18n import txt
from app.ui.product_labels import DISPLAY_PRODUCT_NAMES_EN, display_product_name, reverse_product_name
from app.ui.theme import (
    DIVIDER,
    F,
    FONT_FAMILY,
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
    make_insight_panel,
    make_page_header,
    make_pink_button,
    make_stat_card,
    set_textbox_text,
)

matplotlib.use("TkAgg")


class ProductOpportunityPage(ctk.CTkFrame):
    def __init__(self, parent, app_state: dict, **kwargs):
        super().__init__(parent, fg_color=GRAY_BG, **kwargs)
        self.app_state = app_state
        self._figures: list[plt.Figure] = []
        self._segment_var: ctk.StringVar | None = None
        self._build()

    def _t(self, en_text: str, tr_text: str) -> str:
        return txt(self.app_state, en_text, tr_text)

    def _active_df(self) -> pd.DataFrame | None:
        df: pd.DataFrame | None = self.app_state.get("df")
        if df is None or df.empty:
            return None
        if self._segment_var is None:
            return df
        selected = self._segment_var.get()
        all_label = self._t("All Segments", "Tüm Segmentler")
        if selected == all_label or "KITLE" not in df.columns:
            return df
        return df.loc[df["KITLE"].astype(str) == selected]

    def _build(self) -> None:
        for widget in self.winfo_children():
            widget.destroy()
        self._close_figures()

        make_page_header(
            self,
            title=self._t("Opportunity Pool", "Fırsat Havuzu"),
            subtitle=self._t(
                "Find the products with the largest reachable audience and export campaign target lists",
                "En geniş erişilebilir kitleye sahip ürünleri bulun ve kampanya hedef listelerini dışa aktarın",
            ),
        )

        df: pd.DataFrame | None = self.app_state.get("df")
        if df is None or df.empty:
            make_empty_state(
                self,
                self._t("No opportunity map available", "Fırsat haritası yok"),
                self._t(
                    "Load a scored dataset to see which products have the strongest campaign volume.",
                    "Hangi ürünlerin daha güçlü kampanya hacmi sunduğunu görmek için skorlanmış veri yükleyin.",
                ),
            )
            return

        self._build_segment_filter(df)

        # Scrollable container for all content below the segment filter
        self._scroll = ctk.CTkScrollableFrame(self, fg_color=GRAY_BG)
        self._scroll.pack(fill="both", expand=True)

        self._refresh_content()

    def _build_segment_filter(self, df: pd.DataFrame) -> None:
        all_label = self._t("All Segments", "Tüm Segmentler")
        segments = [all_label]
        if "KITLE" in df.columns:
            segments += sorted(str(v) for v in df["KITLE"].dropna().unique())

        current = self._segment_var.get() if self._segment_var is not None else all_label
        self._segment_var = ctk.StringVar(value=current if current in segments else all_label)

        filter_bar = ctk.CTkFrame(self, fg_color="transparent")
        filter_bar.pack(fill="x", padx=24, pady=(10, 0))

        ctk.CTkLabel(filter_bar, text=self._t("Segment", "Segment"), font=F(11, "bold"), text_color=NAVY).pack(side="left")
        ctk.CTkOptionMenu(
            filter_bar,
            variable=self._segment_var,
            values=segments,
            width=200,
            command=lambda _: self._on_segment_change(),
        ).pack(side="left", padx=(8, 0))

    def _on_segment_change(self) -> None:
        self._refresh_content()

    def _refresh_content(self) -> None:
        self._close_figures()

        # Clear only the scrollable frame contents
        for widget in self._scroll.winfo_children():
            widget.destroy()

        df = self._active_df()
        if df is None or df.empty:
            ctk.CTkLabel(
                self._scroll,
                text=self._t("No customers in this segment.", "Bu segmentte müşteri yok."),
                font=F(13),
                text_color=NAVY,
            ).pack(pady=40)
            return

        opportunities = self._build_opportunity_counts(df)
        self._build_kpis(opportunities)
        self._build_body(df, opportunities)
        self._build_export_bar(df, opportunities)

    def _build_opportunity_counts(self, df: pd.DataFrame) -> dict[str, int]:
        counts: dict[str, int] = {}
        for product in DISPLAY_PRODUCT_NAMES_EN:
            mask = False
            for column in ("TOP_1_PRODUCT", "TOP_2_PRODUCT", "TOP_3_PRODUCT"):
                if column in df.columns:
                    mask = mask | (df[column] == product)
            count = int(mask.sum()) if hasattr(mask, "sum") else 0
            if count > 0:
                counts[product] = count
        return dict(sorted(counts.items(), key=lambda item: item[1], reverse=True))

    def _build_kpis(self, opportunities: dict[str, int]) -> None:
        row = ctk.CTkFrame(self._scroll, fg_color=GRAY_BG)
        row.pack(fill="x", padx=24, pady=(16, 0))
        for column in range(4):
            row.grid_columnconfigure(column, weight=1)

        top_items = list(opportunities.items())[:4]
        colors = [MAGENTA, NAVY, GREEN_OK, ORANGE_WARN]
        if not top_items:
            top_items = [("-", 0)] * 4

        for index in range(4):
            product, value = top_items[index] if index < len(top_items) else ("-", 0)
            card = make_stat_card(row, display_product_name(product, self.app_state), str(value), color=colors[index])
            card.grid(row=0, column=index, padx=5, pady=6, sticky="nsew")

    def _build_body(self, df: pd.DataFrame, opportunities: dict[str, int]) -> None:
        body = ctk.CTkFrame(self._scroll, fg_color=GRAY_BG)
        body.pack(fill="x", padx=24, pady=12)
        body.grid_columnconfigure(0, weight=6)
        body.grid_columnconfigure(1, weight=4)
        body.grid_rowconfigure(0, weight=1)

        chart_card = make_card(body)
        chart_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        ctk.CTkLabel(
            chart_card,
            text=self._t("Campaign Reach by Product", "Ürün Bazında Kampanya Erişimi"),
            font=F(13, "bold"),
            text_color=NAVY,
        ).pack(anchor="w", padx=16, pady=(14, 4))
        self._render_chart(chart_card, opportunities)

        side = ctk.CTkFrame(body, fg_color=GRAY_BG)
        side.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        side.grid_rowconfigure(1, weight=1)
        side.grid_columnconfigure(0, weight=1)

        segment_card, segment_box = make_insight_panel(
            side,
            title=f"  {self._t('SEGMENT BREAKDOWN', 'SEGMENT DAĞILIMI')}",
            body_height=170,
        )
        segment_card.grid(row=0, column=0, sticky="ew")
        set_textbox_text(segment_box, self._build_segment_summary(df, opportunities))

        notes_card, notes_box = make_insight_panel(
            side,
            title=f"  {self._t('CAMPAIGN NOTES', 'KAMPANYA NOTLARI')}",
            body_height=170,
        )
        notes_card.grid(row=1, column=0, sticky="nsew", pady=(12, 0))
        set_textbox_text(notes_box, self._build_notes(df, opportunities))

    def _render_chart(self, parent, opportunities: dict[str, int]) -> None:
        fig, ax = plt.subplots(figsize=(7.2, 4.0), dpi=100)
        fig.patch.set_facecolor(WHITE)

        labels = [display_product_name(key, self.app_state) for key in list(opportunities.keys())[:8]]
        values = list(opportunities.values())[:8]

        if not labels:
            ax.text(
                0.5,
                0.5,
                self._t("No opportunity volume", "Fırsat hacmi yok"),
                ha="center",
                va="center",
                fontsize=12,
                color=TEXT_MUTED,
                fontfamily=FONT_FAMILY,
            )
            ax.axis("off")
        else:
            colors = [MAGENTA] + [NAVY] * max(len(labels) - 1, 0)
            bars = ax.bar(labels, values, color=colors, width=0.62)
            for bar, value in zip(bars, values):
                ax.text(
                    bar.get_x() + bar.get_width() / 2,
                    bar.get_height() + 0.5,
                    str(value),
                    ha="center",
                    va="bottom",
                    fontsize=8,
                    fontweight="bold",
                    color=TEXT_DARK,
                    fontfamily=FONT_FAMILY,
                )
            ax.set_ylabel(self._t("Customers", "Müşteri"), fontsize=9, color=TEXT_MUTED, fontfamily=FONT_FAMILY)
            ax.tick_params(axis="x", labelsize=8, rotation=28, colors=TEXT_MUTED)
            ax.tick_params(axis="y", labelsize=8, colors=TEXT_MUTED)
            ax.spines["top"].set_visible(False)
            ax.spines["right"].set_visible(False)
            ax.spines["left"].set_color(DIVIDER)
            ax.spines["bottom"].set_color(DIVIDER)
            ax.grid(axis="y", color=DIVIDER, linewidth=0.6)

        fig.tight_layout(pad=1.0)
        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=(8, 12))
        self._figures.append(fig)

    def _build_segment_summary(self, df: pd.DataFrame, opportunities: dict[str, int]) -> str:
        if "KITLE" not in df.columns or "TOP_1_PRODUCT" not in df.columns:
            return self._t(
                "Segment detail is unavailable because either segment or top-1 recommendation fields are missing.",
                "Segment detayı gösterilemiyor; segment veya top-1 öneri alanları eksik.",
            )

        lines: list[str] = []
        for product in list(opportunities.keys())[:5]:
            subset = df.loc[df["TOP_1_PRODUCT"] == product]
            if subset.empty:
                continue
            lines.append(display_product_name(product, self.app_state))
            counts = subset["KITLE"].fillna(self._t("Unknown", "Bilinmiyor")).value_counts()
            for segment, count in counts.items():
                lines.append(f"  - {segment}: {int(count)}")
            lines.append("")
        return "\n".join(lines).strip() or self._t("No top-1 segment detail is available.", "Top-1 segment detayı yok.")

    def _build_notes(self, df: pd.DataFrame, opportunities: dict[str, int]) -> str:
        lines = [f"{self._t('Reachable products', 'Erişilebilir ürün'):<20}: {len(opportunities)}"]
        if opportunities:
            lead_product, lead_count = next(iter(opportunities.items()))
            lines.append(
                f"{self._t('Lead opportunity', 'Lider fırsat'):<20}: "
                f"{display_product_name(lead_product, self.app_state)} ({lead_count} {self._t('customers', 'müşteri')})"
            )

        if "RISK_LEVEL" in df.columns:
            high_risk = int((df["RISK_LEVEL"].fillna("") == "High").sum())
            lines.append(f"{self._t('Flagged subset', 'İşaretli küme'):<20}: {high_risk}")

        if "TOP_1_TIER" in df.columns:
            t1_count = int(df["TOP_1_TIER"].eq("T1").sum())
            lines.append(f"{self._t('T1 recommendations', 'T1 Önerileri'):<20}: {t1_count}")

        lines.append("")
        lines.append(
            self._t(
                "Product Target List export includes customers where the selected product appears in Top 1, Top 2, or Top 3.",
                "Product Target List aktarımı, seçilen ürünün Top 1, Top 2 veya Top 3'te yer aldığı müşterileri içerir.",
            )
        )
        lines.append(
            self._t(
                "MATCHED_RANKS shows whether the product matched Top 1, Top 2, Top 3, or multiple ranks.",
                "MATCHED_RANKS alanı ürünün Top 1, Top 2, Top 3 veya birden fazla sırada eşleşip eşleşmediğini gösterir.",
            )
        )
        return "\n".join(lines)

    def _build_export_bar(self, df: pd.DataFrame, opportunities: dict[str, int]) -> None:
        del df
        card = make_card(self._scroll)
        card.pack(fill="x", padx=24, pady=(0, 24))

        # Title row
        title_row = ctk.CTkFrame(card, fg_color="transparent")
        title_row.pack(fill="x", padx=16, pady=(16, 6))

        ctk.CTkLabel(
            title_row,
            text=self._t("Target List Export", "Hedef Liste Aktarımı"),
            font=F(14, "bold"),
            text_color=NAVY,
        ).pack(side="left")

        # Description row
        desc_row = ctk.CTkFrame(card, fg_color="transparent")
        desc_row.pack(fill="x", padx=16, pady=(0, 8))

        ctk.CTkLabel(
            desc_row,
            text=self._t(
                "Select a product and export every customer where it appears in Top 1, Top 2, or Top 3.",
                "Bir ürün seçin ve Top 1, Top 2 veya Top 3 içinde geçen tüm müşterileri dışa aktarın.",
            ),
            font=F(11),
            text_color=TEXT_MUTED,
            wraplength=700,
            justify="left",
        ).pack(side="left")

        # Controls row
        action_row = ctk.CTkFrame(card, fg_color="transparent")
        action_row.pack(fill="x", padx=16, pady=(4, 18))

        ctk.CTkLabel(
            action_row,
            text=self._t("Product", "Ürün") + ":",
            font=F(11, "bold"),
            text_color=NAVY,
        ).pack(side="left")

        values = [display_product_name(key, self.app_state) for key in opportunities.keys()] or [
            display_product_name(key, self.app_state) for key in DISPLAY_PRODUCT_NAMES_EN
        ]
        self.export_product_var = ctk.StringVar(value=values[0])
        ctk.CTkOptionMenu(
            action_row,
            variable=self.export_product_var,
            values=values,
            width=260,
            height=38,
        ).pack(side="left", padx=(8, 16))

        make_pink_button(
            action_row,
            self._t("Export Target List", "Hedef Listeyi Aktar"),
            command=self._export_target_list,
            width=210,
            height=38,
        ).pack(side="left")

    def _export_target_list(self) -> None:
        df = self.app_state.get("df")
        if df is None or df.empty:
            messagebox.showinfo(
                self._t("Nothing to export", "Aktarılacak veri yok"),
                self._t("Load a dataset before exporting target lists.", "Hedef liste aktarmadan önce veri yükleyin."),
            )
            return

        chosen = ask_output_dir()
        if chosen is None:
            return

        product = reverse_product_name(self.export_product_var.get())
        xlsx_path, csv_path = export_product_target_list(df, product)
        messagebox.showinfo(
            self._t("Export complete", "Aktarım tamamlandı"),
            (
                f"{self._t('Target list saved', 'Hedef liste kaydedildi')}:\n{xlsx_path}\n{csv_path}\n\n"
                f"{self._t('Export rule', 'Aktarım kuralı')}: "
                f"{self._t('selected product is included when it appears in Top 1, Top 2, or Top 3.', 'seçilen ürün Top 1, Top 2 veya Top 3 içinde yer alıyorsa dahil edilir.')}"
            ),
        )

    def _close_figures(self) -> None:
        for fig in self._figures:
            plt.close(fig)
        self._figures.clear()

    def refresh(self) -> None:
        self._build()

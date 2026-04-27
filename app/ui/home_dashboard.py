# -*- coding: utf-8 -*-
"""Executive dashboard styled with the SmartOffer visual system."""

from __future__ import annotations

import warnings

import customtkinter as ctk
import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from app.core.column_mapper import PRODUCT_COLUMNS
from app.i18n import translate_risk_level, txt
from app.ui.product_labels import display_product_name
from app.ui.theme import (
    CARD_BORDER,
    DIVIDER,
    F,
    FONT_FAMILY,
    GRAY_BG,
    GREEN_OK,
    MAGENTA,
    NAVY,
    ORANGE_WARN,
    RED_ALERT,
    TEXT_DARK,
    TEXT_MUTED,
    WHITE,
    make_card,
    make_empty_state,
    make_insight_panel,
    make_page_header,
    make_stat_card,
    set_textbox_text,
)

matplotlib.use("TkAgg")
warnings.filterwarnings("ignore", message=".*tight_layout.*")


class HomeDashboard(ctk.CTkFrame):
    def __init__(self, parent, app_state: dict, **kwargs):
        super().__init__(parent, fg_color=GRAY_BG, **kwargs)
        self.app_state = app_state
        self._figures: list[plt.Figure] = []
        self._build()

    def _t(self, en_text: str, tr_text: str) -> str:
        return txt(self.app_state, en_text, tr_text)

    def _build(self) -> None:
        for widget in self.winfo_children():
            widget.destroy()
        self._close_figures()

        make_page_header(
            self,
            title=self._t("Executive Dashboard", "Yönetici Gösterge Paneli"),
            subtitle=self._t(
                "Portfolio pulse, segment mix, recommendation momentum, and data-readiness in one view",
                "Portföy nabzı, segment dağılımı, öneri ivmesi ve veri hazırlık seviyesi tek ekranda",
            ),
        )

        df: pd.DataFrame | None = self.app_state.get("df")
        if df is None or df.empty:
            make_empty_state(
                self,
                self._t("No portfolio loaded yet", "Henüz portföy yüklenmedi"),
                self._t(
                    "Load the default workbook or select a customer dataset to unlock the full dashboard.",
                    "Tam gösterge panelini kullanmak için varsayılan workbook'u veya müşteri veri setini yükleyin.",
                ),
            )
            return

        self._build_kpis(df)
        self._build_chart_row(df)
        self._build_insights(df)

    def _build_kpis(self, df: pd.DataFrame) -> None:
        kpi_row = ctk.CTkFrame(self, fg_color=GRAY_BG)
        kpi_row.pack(fill="x", padx=24, pady=(16, 0))
        for column in range(5):
            kpi_row.grid_columnconfigure(column, weight=1)

        total_customers = len(df)
        avg_criteria = pd.to_numeric(
            df.get("KRITER_SAYISI", pd.Series(dtype=float)),
            errors="coerce",
        ).mean()
        avg_criteria_text = f"{avg_criteria:.1f}" if pd.notna(avg_criteria) else "-"
        review_count = int((df["RISK_LEVEL"].fillna("") == "Review").sum()) if "RISK_LEVEL" in df.columns else 0
        high_risk = int((df["RISK_LEVEL"].fillna("") == "High").sum()) if "RISK_LEVEL" in df.columns else 0
        ready_for_action = int(df["TOP_1_PRODUCT"].notna().sum()) if "TOP_1_PRODUCT" in df.columns else 0
        t1_count = int(df["TOP_1_TIER"].eq("T1").sum()) if "TOP_1_TIER" in df.columns else 0

        cards = [
            (self._t("Customers", "Müşteri"), str(total_customers), "", True, MAGENTA),
            (self._t("Avg Criteria", "Ort. Kriter"), avg_criteria_text, "", True, NAVY),
            (self._t("Ready for Action", "Aksiyona Hazır"), str(ready_for_action), "", True, GREEN_OK),
            (self._t("T1 Recommendations", "T1 Önerileri"), str(t1_count), "", True, "#6B48FF"),
            (self._t("High Risk / Review", "Yüksek Risk / İnceleme"), str(high_risk + review_count), "", False, ORANGE_WARN),
        ]

        for index, (label, value, delta, good, accent) in enumerate(cards):
            card = make_stat_card(
                kpi_row,
                label=label,
                value=value,
                delta=delta,
                delta_good=good,
                color=accent,
            )
            card.grid(row=0, column=index, padx=5, pady=6, sticky="nsew")

    def _build_chart_row(self, df: pd.DataFrame) -> None:
        row = ctk.CTkFrame(self, fg_color=GRAY_BG)
        row.pack(fill="both", expand=True, padx=24, pady=12)
        row.grid_columnconfigure(0, weight=4)
        row.grid_columnconfigure(1, weight=4)
        row.grid_columnconfigure(2, weight=3)
        row.grid_rowconfigure(0, weight=1)

        overview_card = make_card(row)
        overview_card.grid(row=0, column=0, padx=(0, 6), sticky="nsew")
        ctk.CTkLabel(
            overview_card,
            text=self._t("Portfolio Overview", "Portföy Görünümü"),
            font=F(13, "bold"),
            text_color=NAVY,
        ).pack(anchor="w", padx=16, pady=(14, 4))
        ctk.CTkLabel(
            overview_card,
            text=self._t("Segment mix and risk concentration", "Segment dağılımı ve risk yoğunlaşması"),
            font=F(11),
            text_color=TEXT_MUTED,
        ).pack(anchor="w", padx=16)
        self._render_overview_chart(overview_card, df)

        recommendations_card = make_card(row)
        recommendations_card.grid(row=0, column=1, padx=6, sticky="nsew")
        ctk.CTkLabel(
            recommendations_card,
            text=self._t("Recommendation Momentum", "Öneri İvmesi"),
            font=F(13, "bold"),
            text_color=NAVY,
        ).pack(anchor="w", padx=16, pady=(14, 4))
        ctk.CTkLabel(
            recommendations_card,
            text=self._t(
                "Top opportunities ranked by current portfolio coverage",
                "Mevcut portföy kapsamına göre sıralanan en güçlü fırsatlar",
            ),
            font=F(11),
            text_color=TEXT_MUTED,
        ).pack(anchor="w", padx=16)
        self._render_recommendation_chart(recommendations_card, df)

        rating_card = make_card(row)
        rating_card.grid(row=0, column=2, padx=(6, 0), sticky="nsew")
        ctk.CTkLabel(
            rating_card,
            text=self._t("Rating Distribution", "Rating Dağılımı"),
            font=F(13, "bold"),
            text_color=NAVY,
        ).pack(anchor="w", padx=16, pady=(14, 4))
        ctk.CTkLabel(
            rating_card,
            text=self._t("Credit risk profile of the loaded portfolio", "Yüklenen portföyün kredi risk profili"),
            font=F(11),
            text_color=TEXT_MUTED,
        ).pack(anchor="w", padx=16)
        self._render_rating_chart(rating_card, df)

    def _render_overview_chart(self, parent, df: pd.DataFrame) -> None:
        fig, axes = plt.subplots(1, 2, figsize=(8.4, 3.6), dpi=100)
        fig.patch.set_facecolor(WHITE)

        segment_ax, risk_ax = axes

        if "KITLE" in df.columns and df["KITLE"].notna().any():
            segment_counts = df["KITLE"].fillna(self._t("Unknown", "Bilinmiyor")).value_counts().head(5)
            colors = [MAGENTA, NAVY, GREEN_OK, ORANGE_WARN, DIVIDER]
            wedges, _, autotexts = segment_ax.pie(
                segment_counts.values,
                labels=segment_counts.index,
                colors=colors[: len(segment_counts)],
                autopct="%1.0f%%",
                startangle=100,
                wedgeprops={"width": 0.5, "edgecolor": WHITE, "linewidth": 2},
                textprops={"fontsize": 8, "fontfamily": FONT_FAMILY},
            )
            for autotext in autotexts:
                autotext.set_color(WHITE)
                autotext.set_fontweight("bold")
            segment_ax.set_title(
                self._t("Segment Mix", "Segment Dağılımı"),
                fontsize=11,
                fontweight="bold",
                color=NAVY,
                fontfamily=FONT_FAMILY,
            )
        else:
            segment_ax.text(
                0.5,
                0.5,
                self._t("No segment data", "Segment verisi yok"),
                ha="center",
                va="center",
                fontsize=11,
                color=TEXT_MUTED,
                fontfamily=FONT_FAMILY,
            )
            segment_ax.axis("off")

        if "RISK_LEVEL" in df.columns and df["RISK_LEVEL"].notna().any():
            order = ["Low", "Medium", "High", "Review", "Unknown"]
            risk_counts = df["RISK_LEVEL"].fillna("Unknown").value_counts().reindex(order, fill_value=0)
            bars = risk_ax.bar(
                [translate_risk_level(label, self.app_state) for label in risk_counts.index],
                risk_counts.values,
                color=[GREEN_OK, ORANGE_WARN, RED_ALERT, MAGENTA, DIVIDER],
                width=0.58,
            )
            for bar, value in zip(bars, risk_counts.values):
                risk_ax.text(
                    bar.get_x() + bar.get_width() / 2,
                    bar.get_height() + 0.4,
                    str(int(value)),
                    ha="center",
                    va="bottom",
                    fontsize=8,
                    fontweight="bold",
                    color=TEXT_DARK,
                    fontfamily=FONT_FAMILY,
                )
            risk_ax.set_title(
                self._t("Risk Distribution", "Risk Dağılımı"),
                fontsize=11,
                fontweight="bold",
                color=NAVY,
                fontfamily=FONT_FAMILY,
            )
            self._style_axis(risk_ax, grid_axis="y")
        else:
            risk_ax.text(
                0.5,
                0.5,
                self._t("No risk scores", "Risk skoru yok"),
                ha="center",
                va="center",
                fontsize=11,
                color=TEXT_MUTED,
                fontfamily=FONT_FAMILY,
            )
            risk_ax.axis("off")

        fig.tight_layout(pad=1.0)
        self._embed_figure(parent, fig)

    def _render_recommendation_chart(self, parent, df: pd.DataFrame) -> None:
        fig, ax = plt.subplots(figsize=(6.3, 3.6), dpi=100)
        fig.patch.set_facecolor(WHITE)

        if "TOP_1_PRODUCT" in df.columns and df["TOP_1_PRODUCT"].notna().any():
            counts = df["TOP_1_PRODUCT"].dropna().value_counts().head(8)
            labels = [display_product_name(value, self.app_state) for value in counts.index]
            values = counts.values
        else:
            available_columns = [column for column in PRODUCT_COLUMNS if column in df.columns]
            counts = {
                display_product_name(column, self.app_state): int(pd.to_numeric(df[column], errors="coerce").fillna(0).sum())
                for column in available_columns
            }
            counts = dict(sorted(counts.items(), key=lambda item: item[1], reverse=True)[:8])
            labels = list(counts.keys())
            values = list(counts.values())

        if not labels:
            ax.text(
                0.5,
                0.5,
                self._t("No recommendation signals yet", "Henüz öneri sinyali yok"),
                ha="center",
                va="center",
                fontsize=11,
                color=TEXT_MUTED,
                fontfamily=FONT_FAMILY,
            )
            ax.axis("off")
        else:
            y_pos = np.arange(len(labels))
            bars = ax.barh(y_pos, values, color=[MAGENTA] + [NAVY] * max(len(labels) - 1, 0), height=0.56)
            ax.set_yticks(y_pos)
            ax.set_yticklabels(labels, fontsize=8, color=TEXT_MUTED, fontfamily=FONT_FAMILY)
            ax.invert_yaxis()
            for bar, value in zip(bars, values):
                ax.text(
                    bar.get_width() + 0.2,
                    bar.get_y() + bar.get_height() / 2,
                    str(int(value)),
                    va="center",
                    fontsize=8,
                    fontweight="bold",
                    color=TEXT_DARK,
                    fontfamily=FONT_FAMILY,
                )
            ax.set_title(
                self._t("Top Recommendation Count", "Top Öneri Adedi"),
                fontsize=11,
                fontweight="bold",
                color=NAVY,
                fontfamily=FONT_FAMILY,
            )
            self._style_axis(ax, grid_axis="x")

        fig.tight_layout(pad=1.0)
        self._embed_figure(parent, fig)

    def _render_rating_chart(self, parent, df: pd.DataFrame) -> None:
        fig, ax = plt.subplots(figsize=(4.4, 3.4), dpi=100)
        fig.patch.set_facecolor(WHITE)

        if "RATING" not in df.columns or df["RATING"].isna().all():
            ax.text(0.5, 0.5, self._t("No rating data", "Rating verisi yok"),
                    ha="center", va="center", fontsize=11, color=TEXT_MUTED, fontfamily=FONT_FAMILY)
            ax.axis("off")
            fig.tight_layout(pad=1.0)
            self._embed_figure(parent, fig)
            return

        counts = df["RATING"].fillna("Unknown").value_counts()
        # Sort by rating label: A1 < A2 < ... < A14 < O1 < ... Unknown last
        def _sort_key(label):
            import re
            m = re.match(r"([AO])(\d+)", str(label).upper())
            if m:
                return (0 if m.group(1) == "A" else 1, int(m.group(2)))
            return (2, 0)
        counts = counts.reindex(sorted(counts.index, key=_sort_key))

        # Color: green for A1-A4, orange for A5, red for A6+, grey for manual
        def _bar_color(label):
            import re
            m = re.match(r"([AO])(\d+)", str(label).upper())
            if not m:
                return "#CCCCCC"
            n = int(m.group(2))
            if n <= 4:
                return GREEN_OK
            if n == 5:
                return ORANGE_WARN
            if n <= 10:
                return "#D62828"
            return MAGENTA

        colors = [_bar_color(lbl) for lbl in counts.index]
        bars = ax.bar(counts.index, counts.values, color=colors, width=0.7)

        for bar, value in zip(bars, counts.values):
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height() + 0.3,
                str(int(value)),
                ha="center", va="bottom", fontsize=7, fontweight="bold",
                color=TEXT_DARK, fontfamily=FONT_FAMILY,
            )

        ax.tick_params(axis="x", labelsize=7, rotation=45, colors=TEXT_MUTED)
        ax.tick_params(axis="y", labelsize=7, colors=TEXT_MUTED)
        ax.set_ylabel(self._t("Customers", "Müşteri"), fontsize=8, color=TEXT_MUTED, fontfamily=FONT_FAMILY)
        self._style_axis(ax, grid_axis="y")
        fig.tight_layout(pad=1.0)
        self._embed_figure(parent, fig)

    def _build_insights(self, df: pd.DataFrame) -> None:
        card, textbox = make_insight_panel(self, title=f"  {self._t('EXECUTIVE INSIGHTS', 'YÖNETİCİ İÇGÖRÜLERİ')}")
        card.pack(fill="x", padx=24, pady=(0, 20))

        lines: list[str] = []
        total_customers = len(df)
        lines.append(f"{self._t('Portfolio size', 'Portföy büyüklüğü'):<20}: {total_customers:,}")

        if "KITLE" in df.columns and df["KITLE"].notna().any():
            top_segment = df["KITLE"].fillna(self._t("Unknown", "Bilinmiyor")).value_counts().idxmax()
            top_segment_count = int(df["KITLE"].fillna(self._t("Unknown", "Bilinmiyor")).value_counts().max())
            lines.append(
                f"{self._t('Top segment', 'En büyük segment'):<20}: {top_segment} "
                f"({top_segment_count:,} {self._t('customers', 'müşteri')})"
            )

        if "TOP_1_PRODUCT" in df.columns and df["TOP_1_PRODUCT"].notna().any():
            top_product = df["TOP_1_PRODUCT"].dropna().value_counts().idxmax()
            top_product_count = int(df["TOP_1_PRODUCT"].dropna().value_counts().max())
            lines.append(
                f"{self._t('Top opportunity', 'En güçlü fırsat'):<20}: "
                f"{display_product_name(top_product, self.app_state)} "
                f"({top_product_count:,} {self._t('customers', 'müşteri')})"
            )

        if "TOP_1_TIER" in df.columns:
            tier_counts = df["TOP_1_TIER"].fillna("-").value_counts()
            summary = ", ".join(f"{k}={int(v)}" for k, v in tier_counts.items())
            lines.append(f"{self._t('Tier split', 'Tier dağılımı'):<20}: {summary}")

        issues = self.app_state.get("issues", [])
        if issues:
            error_count = sum(1 for issue in issues if issue.severity == "ERROR")
            warning_count = sum(1 for issue in issues if issue.severity == "WARNING")
            info_count = sum(1 for issue in issues if issue.severity == "INFO")
            lines.append(
                f"{self._t('Data quality', 'Veri kalitesi'):<20}: "
                f"{error_count} {self._t('error', 'hata')}, "
                f"{warning_count} {self._t('warning', 'uyarı')}, "
                f"{info_count} {self._t('info', 'bilgi')}"
            )
        else:
            lines.append(
                f"{self._t('Data quality', 'Veri kalitesi'):<20}: "
                f"{self._t('No validation issues reported', 'Doğrulama bulgusu raporlanmadı')}"
            )

        load_warnings = self.app_state.get("load_warnings", [])
        if load_warnings:
            lines.append("")
            lines.append(f"{self._t('Loader notes', 'Yükleme notları')}:")
            for warning in load_warnings[:4]:
                lines.append(f"  - {warning}")

        set_textbox_text(textbox, "\n".join(lines))

    def _embed_figure(self, parent, fig: plt.Figure) -> None:
        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=(8, 12))
        self._figures.append(fig)

    def _style_axis(self, ax, grid_axis: str = "y") -> None:
        ax.set_facecolor(WHITE)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_color(DIVIDER)
        ax.spines["bottom"].set_color(DIVIDER)
        ax.tick_params(axis="x", labelsize=8, colors=TEXT_MUTED)
        ax.tick_params(axis="y", labelsize=8, colors=TEXT_MUTED)
        ax.grid(axis=grid_axis, color=DIVIDER, linewidth=0.6, zorder=0)

    def _close_figures(self) -> None:
        for fig in self._figures:
            plt.close(fig)
        self._figures.clear()

    def refresh(self) -> None:
        self._build()


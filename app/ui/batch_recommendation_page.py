# -*- coding: utf-8 -*-
"""Batch recommendation table with horizontal filter snapshot layout."""

from __future__ import annotations

from tkinter import messagebox, ttk

import customtkinter as ctk
import pandas as pd

from app.core.export_service import ask_output_dir, export_full_recommendations
from app.i18n import translate_risk_level, txt
from app.ui.product_labels import display_product_name, reverse_product_name
from app.ui.theme import (
    F,
    GRAY_BG,
    GREEN_OK,
    MAGENTA,
    NAVY,
    RED_ALERT,
    WHITE,
    apply_table_style,
    make_card,
    make_empty_state,
    make_ghost_button,
    make_insight_panel,
    make_page_header,
    make_pink_button,
    make_stat_card,
    set_textbox_text,
)


class BatchRecommendationPage(ctk.CTkFrame):
    def __init__(self, parent, app_state: dict, on_customer_select=None, **kwargs):
        super().__init__(parent, fg_color=GRAY_BG, **kwargs)
        self.app_state = app_state
        self.on_customer_select = on_customer_select
        self._filtered_df: pd.DataFrame | None = None
        self._sort_column = "TOP_1_TIER"
        self._sort_desc = True
        self._saved_search: str = ""
        self._saved_segment: str = ""
        self._saved_risk: str = ""
        self._saved_product: str = ""
        self._build()

    def _t(self, en_text: str, tr_text: str) -> str:
        return txt(self.app_state, en_text, tr_text)

    def _table_cols(self) -> list[tuple[str, str, int]]:
        return [
            ("CUSTOMER_ID", self._t("Customer ID", "Müşteri No"), 110),
            ("KITLE", self._t("Segment", "Segment"), 120),
            ("RATING", self._t("Rating", "Rating"), 90),
            ("KRITER_SAYISI", self._t("Criteria", "Kriter"), 80),
            ("TOP_1_PRODUCT", self._t("Top 1", "Top 1"), 170),
            ("TOP_1_TIER", self._t("Tier 1", "Tier 1"), 70),
            ("TOP_2_PRODUCT", self._t("Top 2", "Top 2"), 170),
            ("TOP_2_TIER", self._t("Tier 2", "Tier 2"), 70),
            ("TOP_3_PRODUCT", self._t("Top 3", "Top 3"), 170),
            ("TOP_3_TIER", self._t("Tier 3", "Tier 3"), 70),
            ("RISK_LEVEL", self._t("Risk", "Risk"), 95),
            ("RISK_WARNING", self._t("Risk Note", "Risk Notu"), 300),
        ]

    def _build(self) -> None:
        self._save_filter_state()
        for widget in self.winfo_children():
            widget.destroy()

        _, actions = make_page_header(
            self,
            title=self._t("Batch Recommendations", "Toplu Öneriler"),
            subtitle=self._t(
                "Portfolio-wide recommendation review with fast filtering and direct drill-down to a customer",
                "Portföy genelinde hızlı filtreleme ve müşteriye doğrudan iniş ile öneri inceleme ekranı",
            ),
        )

        make_ghost_button(
            actions,
            self._t("Reset Filters", "Filtreleri Sıfırla"),
            command=self._reset_filters,
            width=150,
        ).pack(side="right", padx=(0, 10))
        make_pink_button(
            actions,
            self._t("Export Table", "Tabloyu Aktar"),
            command=self._export,
            width=150,
        ).pack(side="right")

        df: pd.DataFrame | None = self.app_state.get("df")
        if df is None or df.empty:
            make_empty_state(
                self,
                self._t("No scored dataset available", "Skorlanmış veri seti yok"),
                self._t(
                    "Load a dataset first to review batch recommendations and export the portfolio table.",
                    "Toplu önerileri incelemek ve portföy tablosunu aktarmak için önce veri yükleyin.",
                ),
            )
            return

        self._ensure_filter_vars(df)
        self._filtered_df = df.copy()

        self._build_kpis(df)
        self._build_snapshot_bar()
        self._build_filters(df)
        self._build_table()
        self._apply_filters()

    def _save_filter_state(self) -> None:
        if hasattr(self, "search_var"):
            self._saved_search = self.search_var.get()
            self._saved_segment = self.segment_var.get()
            self._saved_risk = self.risk_var.get()
            self._saved_product = self.product_var.get()

    def _ensure_filter_vars(self, df: pd.DataFrame) -> None:
        all_label = self._t("All", "Tüm")

        def _restore(saved: str) -> str:
            return all_label if saved in ("All", "Tum", "Tüm", "", all_label) else saved

        self.search_var = ctk.StringVar(value=self._saved_search)
        self.segment_var = ctk.StringVar(value=_restore(self._saved_segment))
        self.risk_var = ctk.StringVar(value=_restore(self._saved_risk))
        self.product_var = ctk.StringVar(value=_restore(self._saved_product))

        segment_values = [all_label]
        if "KITLE" in df.columns:
            segment_values += sorted(str(value) for value in list(df["KITLE"].dropna().unique()))
        self._segment_values = segment_values

        product_values = [all_label]
        if "TOP_1_PRODUCT" in df.columns:
            product_keys = sorted(
                {
                    value
                    for column in ("TOP_1_PRODUCT", "TOP_2_PRODUCT", "TOP_3_PRODUCT")
                    if column in df.columns
                    for value in list(df[column].dropna())
                }
            )
            product_values += [display_product_name(key, self.app_state) for key in product_keys]
        self._product_values = product_values or [all_label]

        self._risk_display_to_internal = {
            self._t("All", "Tüm"): "All",
            translate_risk_level("Low", self.app_state): "Low",
            translate_risk_level("Medium", self.app_state): "Medium",
            translate_risk_level("High", self.app_state): "High",
            translate_risk_level("Unknown", self.app_state): "Unknown",
        }

    def _build_kpis(self, df: pd.DataFrame) -> None:
        row = ctk.CTkFrame(self, fg_color=GRAY_BG)
        row.pack(fill="x", padx=24, pady=(16, 0))
        for column in range(4):
            row.grid_columnconfigure(column, weight=1)

        t1_count = int(df["TOP_1_TIER"].eq("T1").sum()) if "TOP_1_TIER" in df.columns else 0
        flagged_risk = int((df["RISK_LEVEL"].fillna("") == "High").sum()) if "RISK_LEVEL" in df.columns else 0
        no_rec_count = int(df["TOP_1_PRODUCT"].isna().sum()) if "TOP_1_PRODUCT" in df.columns else 0

        cards = [
            (self._t("Customers", "Müşteri"), str(len(df)), MAGENTA),
            (self._t("T1 Recommendations", "T1 Önerileri"), str(t1_count), NAVY),
            (self._t("High Risk", "Yüksek Risk"), str(flagged_risk), RED_ALERT),
            (self._t("Unassigned Recommendations", "Atanmamış Öneriler"), str(no_rec_count), "#888888"),
        ]

        for index, (label, value, color) in enumerate(cards):
            card = make_stat_card(row, label, value, color=color)
            card.grid(row=0, column=index, padx=5, pady=6, sticky="nsew")

    def _build_snapshot_bar(self) -> None:
        insight_card, self.insight_box = make_insight_panel(
            self,
            title=f"  {self._t('FILTER SNAPSHOT', 'FİLTRE ÖZETİ')}",
            body_height=72,
        )
        insight_card.pack(fill="x", padx=24, pady=(8, 0))

    def _build_filters(self, df: pd.DataFrame) -> None:
        card = make_card(self)
        card.pack(fill="x", padx=24, pady=(12, 0))

        row = ctk.CTkFrame(card, fg_color="transparent")
        row.pack(fill="x", padx=16, pady=14)

        ctk.CTkLabel(row, text=self._t("Search", "Ara"), font=F(11, "bold"), text_color=NAVY).pack(side="left")
        search = ctk.CTkEntry(
            row,
            textvariable=self.search_var,
            placeholder_text=self._t("Customer ID or rating", "Müşteri No veya rating"),
            width=180,
            height=34,
        )
        search.pack(side="left", padx=(8, 16))
        self.search_var.trace_add("write", lambda *_: self._apply_filters())

        ctk.CTkLabel(row, text=self._t("Segment", "Segment"), font=F(11, "bold"), text_color=NAVY).pack(side="left")
        self.segment_menu = ctk.CTkOptionMenu(
            row,
            variable=self.segment_var,
            values=self._segment_values,
            width=150,
            command=lambda _value: self._apply_filters(),
        )
        self.segment_menu.pack(side="left", padx=(8, 16))

        ctk.CTkLabel(row, text=self._t("Risk", "Risk"), font=F(11, "bold"), text_color=NAVY).pack(side="left")
        self.risk_menu = ctk.CTkOptionMenu(
            row,
            variable=self.risk_var,
            values=list(self._risk_display_to_internal.keys()),
            width=130,
            command=lambda _value: self._apply_filters(),
        )
        self.risk_menu.pack(side="left", padx=(8, 16))

        ctk.CTkLabel(row, text=self._t("Product", "Ürün"), font=F(11, "bold"), text_color=NAVY).pack(side="left")
        self.product_menu = ctk.CTkOptionMenu(
            row,
            variable=self.product_var,
            values=self._product_values,
            width=180,
            command=lambda _value: self._apply_filters(),
        )
        self.product_menu.pack(side="left", padx=(8, 16))

        self.filtered_count_label = ctk.CTkLabel(
            row,
            text=f"{len(df):,} {self._t('rows', 'satır')}",
            font=F(12, "bold"),
            text_color=NAVY,
        )
        self.filtered_count_label.pack(side="right")

    def _build_table(self) -> None:
        body = ctk.CTkFrame(self, fg_color=GRAY_BG)
        body.pack(fill="both", expand=True, padx=24, pady=12)
        body.grid_columnconfigure(0, weight=1)
        body.grid_rowconfigure(0, weight=1)

        table_card = make_card(body)
        table_card.grid(row=0, column=0, sticky="nsew")

        wrap = ctk.CTkFrame(table_card, fg_color="transparent")
        wrap.pack(fill="both", expand=True, padx=12, pady=12)

        style_name = apply_table_style("SmartOffer.BatchTree")
        self.tree = ttk.Treeview(
            wrap,
            columns=[column[0] for column in self._table_cols()],
            show="headings",
            style=style_name,
            selectmode="browse",
        )

        for column_id, column_label, width in self._table_cols():
            self.tree.heading(column_id, text=column_label, command=lambda value=column_id: self._sort_by(value))
            self.tree.column(column_id, width=width, anchor="center")

        self.tree.tag_configure("high", background="#FFE2E2")
        self.tree.tag_configure("medium", background="#FFF4D6")
        self.tree.tag_configure("normal", background=WHITE)
        self.tree.tag_configure("no_rec", background="#F0F0F0")

        y_scroll = ttk.Scrollbar(wrap, orient="vertical", command=self.tree.yview)
        x_scroll = ttk.Scrollbar(wrap, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=y_scroll.set, xscrollcommand=x_scroll.set)
        y_scroll.pack(side="right", fill="y")
        x_scroll.pack(side="bottom", fill="x")
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<Double-1>", self._on_row_double_click)

    def _apply_filters(self) -> None:
        df: pd.DataFrame | None = self.app_state.get("df")
        if df is None:
            return

        filtered = df.copy()
        all_label = self._t("All", "Tüm")

        search = self.search_var.get().strip().lower()
        if search:
            mask = filtered.apply(
                lambda row: search in str(row.get("CUSTOMER_ID", "")).lower()
                or search in str(row.get("RATING", "")).lower()
                or search in str(row.get("TOP_1_PRODUCT", "")).lower()
                or search in str(row.get("TOP_2_PRODUCT", "")).lower()
                or search in str(row.get("TOP_3_PRODUCT", "")).lower(),
                axis=1,
            )
            filtered = filtered.loc[mask]

        if self.segment_var.get() != all_label and "KITLE" in filtered.columns:
            filtered = filtered.loc[filtered["KITLE"].astype(str) == self.segment_var.get()]

        risk_value = self._risk_display_to_internal.get(self.risk_var.get(), "All")
        if risk_value != "All" and "RISK_LEVEL" in filtered.columns:
            filtered = filtered.loc[filtered["RISK_LEVEL"].fillna("Unknown") == risk_value]

        selected_product = self.product_var.get()
        if selected_product != all_label:
            internal_product = reverse_product_name(selected_product)
            mask = pd.Series(False, index=filtered.index)
            for column in ("TOP_1_PRODUCT", "TOP_2_PRODUCT", "TOP_3_PRODUCT"):
                if column in filtered.columns:
                    mask = mask | (filtered[column] == internal_product)
            filtered = filtered.loc[mask]

        self._filtered_df = filtered
        self._sort_current()
        self.filtered_count_label.configure(text=f"{len(filtered):,} {self._t('rows', 'satır')}")
        self._populate_table()
        self._update_summary()

    def _populate_table(self) -> None:
        self.tree.delete(*self.tree.get_children())
        if self._filtered_df is None:
            return

        for _, row in self._filtered_df.iterrows():
            values = []
            for column_id, _, _ in self._table_cols():
                raw = row.get(column_id)
                if column_id == "TOP_1_PRODUCT" and (raw is None or (isinstance(raw, float) and pd.isna(raw))):
                    if str(row.get("RISK_LEVEL", "")) == "High":
                        values.append(self._t("— Manual Review —", "— Manuel İnceleme —"))
                    else:
                        values.append(self._t("— No Recommendation —", "— Öneri Yok —"))
                else:
                    values.append(self._format_value(column_id, raw))

            risk_level = str(row.get("RISK_LEVEL", ""))
            top1 = row.get("TOP_1_PRODUCT")
            no_rec = top1 is None or (isinstance(top1, float) and pd.isna(top1))

            if no_rec:
                tag = "no_rec"
            elif risk_level == "High":
                tag = "high"
            elif risk_level == "Medium":
                tag = "medium"
            else:
                tag = "normal"

            item_id = str(row.get("CUSTOMER_ID", len(self.tree.get_children())))
            self.tree.insert("", "end", iid=item_id, values=values, tags=(tag,))

    def _format_value(self, column_id: str, value) -> str:
        if value is None or (isinstance(value, float) and pd.isna(value)):
            return ""
        if column_id in {"TOP_1_PRODUCT", "TOP_2_PRODUCT", "TOP_3_PRODUCT"}:
            return display_product_name(str(value), self.app_state)
        if column_id == "RISK_LEVEL":
            return translate_risk_level(str(value), self.app_state)
        return str(value)

    def _sort_by(self, column_id: str) -> None:
        if self._sort_column == column_id:
            self._sort_desc = not self._sort_desc
        else:
            self._sort_column = column_id
            self._sort_desc = True
        self._sort_current()
        self._populate_table()

    def _sort_current(self) -> None:
        if self._filtered_df is None or self._sort_column not in self._filtered_df.columns:
            return
        try:
            self._filtered_df = self._filtered_df.sort_values(
                self._sort_column,
                ascending=not self._sort_desc,
                na_position="last",
                kind="mergesort",
            )
        except Exception:
            pass

    def _update_summary(self) -> None:
        df = self._filtered_df
        if df is None or df.empty:
            set_textbox_text(
                self.insight_box,
                self._t(
                    "No rows match the current filters.\nAdjust search, segment, risk, or product filters to widen the result set.",
                    "Mevcut filtrelerle eşleşen satır yok.\nSonuç kümesini genişletmek için arama, segment, risk veya ürün filtrelerini güncelleyin.",
                ),
            )
            return

        lines = [f"{self._t('Filtered customers', 'Filtrelenen müşteri')}: {len(df):,}"]

        if "TOP_1_PRODUCT" in df.columns and df["TOP_1_PRODUCT"].notna().any():
            top_product = df["TOP_1_PRODUCT"].dropna().value_counts().idxmax()
            top_count = int(df["TOP_1_PRODUCT"].dropna().value_counts().max())
            lines.append(
                f"{self._t('Leading top-1', 'Baskın top-1')}: "
                f"{display_product_name(top_product, self.app_state)} ({top_count:,})"
            )

        if "RISK_LEVEL" in df.columns:
            risk_counts = df["RISK_LEVEL"].fillna("Unknown").value_counts()
            lines.append(
                f"{self._t('Risk mix', 'Risk dağılımı')}: "
                + ", ".join(f"{translate_risk_level(key, self.app_state)}={int(value)}" for key, value in risk_counts.items())
            )

        lines.append(
            f"{self._t('Interaction', 'Etkileşim')}: "
            f"{self._t('Double-click a row to open that customer in the advisor screen.', 'Bir satıra çift tıklayarak müşteri ekranını açabilirsiniz.')}"
        )

        set_textbox_text(self.insight_box, "\n".join(lines))

    def _reset_filters(self) -> None:
        if not hasattr(self, "search_var"):
            return
        all_label = self._t("All", "Tüm")
        self.search_var.set("")
        self.segment_var.set(all_label)
        self.risk_var.set(all_label)
        self.product_var.set(all_label)
        self._apply_filters()

    def _on_row_double_click(self, _event=None) -> None:
        selection = self.tree.selection()
        if not selection:
            return
        customer_id = self.tree.item(selection[0], "values")[0]
        if self.on_customer_select:
            self.on_customer_select(customer_id)

    def _export(self) -> None:
        df = self._filtered_df if self._filtered_df is not None else self.app_state.get("df")
        if df is None or df.empty:
            messagebox.showinfo(
                self._t("Nothing to export", "Aktarılacak veri yok"),
                self._t("There is no recommendation data to export.", "Aktarılacak öneri verisi yok."),
            )
            return
        chosen = ask_output_dir()
        if chosen is None:
            return
        xlsx_path, csv_path = export_full_recommendations(df)
        messagebox.showinfo(
            self._t("Export complete", "Aktarım tamamlandı"),
            f"{self._t('Recommendation table saved', 'Öneri tablosu kaydedildi')}:\n{xlsx_path}\n{csv_path}",
        )

    def refresh(self) -> None:
        self._build()

# -*- coding: utf-8 -*-
"""Data intake page with stable refresh behavior."""

from __future__ import annotations

import threading
from tkinter import filedialog, messagebox

import customtkinter as ctk

from app.core.export_service import export_database_template
from app.core.pipeline import run_pipeline
from app.i18n import txt
from app.ui.product_labels import display_product_name
from app.ui.theme import (
    DIVIDER,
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
    make_ghost_button,
    make_insight_panel,
    make_page_header,
    make_pink_button,
    make_stat_card,
    set_textbox_text,
)


class UploadPage(ctk.CTkFrame):
    def __init__(self, parent, app_state: dict, on_load_complete=None, **kwargs):
        super().__init__(parent, fg_color=GRAY_BG, **kwargs)
        self.app_state = app_state
        self.on_load_complete = on_load_complete
        self.path_var = ctk.StringVar(value=self._t("No file selected.", "Dosya seçilmedi."))
        self.status_var = ctk.StringVar(value=self._t("Waiting for input", "Girdi bekleniyor"))
        self._build()

    def _t(self, en_text: str, tr_text: str) -> str:
        return txt(self.app_state, en_text, tr_text)

    def _build(self) -> None:
        for widget in self.winfo_children():
            widget.destroy()

        _, actions = make_page_header(
            self,
            title=self._t("Data Intake", "Veri Yükleme"),
            subtitle=self._t(
                "Load a customer dataset and run the full mapping, validation, and scoring pipeline",
                "Bir müşteri veri seti yükleyin ve tam eşleme, doğrulama ve skorlama sürecini başlatın",
            ),
        )
        make_ghost_button(
            actions,
            self._t("Refresh Status", "Durumu Yenile"),
            command=self.refresh,
            width=150,
        ).pack(side="right")

        body = ctk.CTkFrame(self, fg_color=GRAY_BG)
        body.pack(fill="both", expand=True, padx=24, pady=18)
        body.grid_columnconfigure(0, weight=3)
        body.grid_columnconfigure(1, weight=2)
        body.grid_rowconfigure(0, weight=1)

        self._build_control_panel(body)
        self._build_summary_panel(body)
        self._sync_loaded_state()

    def _build_control_panel(self, parent) -> None:
        card = make_card(parent)
        card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        ctk.CTkLabel(
            card,
            text=self._t("Customer Dataset Intake", "Müşteri Veri Seti Yükleme"),
            font=F(20, "bold"),
            text_color=NAVY,
        ).pack(anchor="w", padx=20, pady=(20, 6))

        ctk.CTkLabel(
            card,
            text=self._t(
                "Supported formats: .xlsx, .xlsm, .csv. Column mapping, validation, feature engineering, and scoring all run after load.",
                "Desteklenen formatlar: .xlsx, .xlsm, .csv. Kolon eşleme, doğrulama, özellik türetme ve skorlama yükleme sonrasında otomatik olarak çalışır.",
            ),
            font=F(11),
            text_color=TEXT_MUTED,
            justify="left",
            wraplength=560,
        ).pack(anchor="w", padx=20)

        path_card = ctk.CTkFrame(card, fg_color="#F0F4FA", corner_radius=12)
        path_card.pack(fill="x", padx=20, pady=(18, 14))
        ctk.CTkLabel(
            path_card,
            text=self._t("Selected source", "Seçilen kaynak"),
            font=F(10, "bold"),
            text_color=NAVY,
        ).pack(anchor="w", padx=14, pady=(12, 2))
        ctk.CTkLabel(
            path_card,
            textvariable=self.path_var,
            font=F(11),
            text_color=TEXT_DARK,
            justify="left",
            wraplength=540,
        ).pack(anchor="w", padx=14, pady=(0, 12))

        button_row = ctk.CTkFrame(card, fg_color="transparent")
        button_row.pack(anchor="w", padx=20)

        make_pink_button(
            button_row,
            self._t("Choose File", "Dosya Seç"),
            command=self._browse,
            width=180,
            height=42,
        ).pack(side="left", padx=(0, 10))
        make_ghost_button(
            button_row,
            self._t("Download DB Template", "Boş Şablon İndir"),
            command=self._download_template,
            width=190,
        ).pack(side="left")

        ctk.CTkLabel(
            card,
            text=self._t("Pipeline status", "Pipeline durumu"),
            font=F(11, "bold"),
            text_color=NAVY,
        ).pack(anchor="w", padx=20, pady=(24, 6))

        self.progress = ctk.CTkProgressBar(card, height=12, progress_color=GREEN_OK, fg_color=DIVIDER)
        self.progress.set(0)
        self.progress.pack(fill="x", padx=20)

        ctk.CTkLabel(
            card,
            textvariable=self.status_var,
            font=F(11),
            text_color=TEXT_MUTED,
        ).pack(anchor="w", padx=20, pady=(8, 18))

        guidance = make_card(card, fg_color=WHITE, border_color=DIVIDER)
        guidance.pack(fill="x", padx=20, pady=(0, 20))

        ctk.CTkLabel(
            guidance,
            text=self._t("What happens next", "Sonraki adımlar"),
            font=F(12, "bold"),
            text_color=NAVY,
        ).pack(anchor="w", padx=14, pady=(14, 8))

        steps = [
            self._t(
                "1. Loader reads the workbook or CSV and preserves source warnings.",
                "1. Loader, workbook veya CSV dosyasını okur ve kaynak uyarılarını korur.",
            ),
            self._t(
                "2. Column mapping standardizes field names to Smart Offer internal schema.",
                "2. Column mapping, alan adlarını Smart Offer iç şemasına standartlaştırır.",
            ),
            self._t(
                "3. Validation flags data-quality issues before scoring.",
                "3. Doğrulama, skorlama öncesinde veri kalitesi bulgularını işaretler.",
            ),
            self._t(
                "4. Feature engineering and recommendation scoring populate all downstream pages.",
                "4. Özellik türetme ve öneri skorlama, sonraki tüm ekranları besler.",
            ),
        ]
        for line in steps:
            ctk.CTkLabel(
                guidance,
                text=line,
                font=F(11),
                text_color=TEXT_MUTED,
                anchor="w",
                justify="left",
                wraplength=560,
            ).pack(anchor="w", padx=14, pady=2)

    def _build_summary_panel(self, parent) -> None:
        side = ctk.CTkFrame(parent, fg_color=GRAY_BG)
        side.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        side.grid_rowconfigure(1, weight=1)
        side.grid_columnconfigure(0, weight=1)

        metrics = ctk.CTkFrame(side, fg_color=GRAY_BG)
        metrics.grid(row=0, column=0, sticky="ew")
        for column in range(3):
            metrics.grid_columnconfigure(column, weight=1)

        self.metric_rows = make_stat_card(metrics, self._t("Rows", "Satır"), "-", color=MAGENTA)
        self.metric_rows.grid(row=0, column=0, padx=(0, 5), sticky="nsew")
        self.metric_columns = make_stat_card(metrics, self._t("Columns", "Kolon"), "-", color=NAVY)
        self.metric_columns.grid(row=0, column=1, padx=5, sticky="nsew")
        self.metric_issues = make_stat_card(metrics, self._t("Issues", "Bulgu"), "-", color=ORANGE_WARN)
        self.metric_issues.grid(row=0, column=2, padx=(5, 0), sticky="nsew")

        summary_card, self.summary_box = make_insight_panel(
            side,
            title=f"  {self._t('LOAD SUMMARY', 'YÜKLEME ÖZETİ')}",
            body_height=260,
        )
        summary_card.grid(row=1, column=0, sticky="nsew", pady=(12, 0))

    def _browse(self) -> None:
        path = filedialog.askopenfilename(
            title=self._t("Select customer dataset", "Müşteri veri setini seç"),
            filetypes=[
                ("Excel / CSV", "*.xlsx *.xlsm *.csv"),
                (self._t("All files", "Tüm dosyalar"), "*.*"),
            ],
        )
        if path:
            self.path_var.set(path)
            self._run_pipeline(path)

    def _download_template(self) -> None:
        try:
            xlsx_path, csv_path = export_database_template()
            messagebox.showinfo(
                self._t("Template saved", "Şablon kaydedildi"),
                f"{self._t('Empty database template exported', 'Boş veritabanı şablonu aktarıldı')}:\n\n{xlsx_path}\n{csv_path}",
            )
        except Exception as exc:
            messagebox.showerror(self._t("Export error", "Aktarım hatası"), str(exc))

    def _run_pipeline(self, path: str) -> None:
        self._set_status(self._t("Starting pipeline...", "Pipeline başlatılıyor..."), 0.05)
        threading.Thread(target=self._pipeline_thread, args=(path,), daemon=True).start()

    def _pipeline_thread(self, path: str) -> None:
        step_tr = {
            "Reading source file...": "Kaynak dosya okunuyor...",
            "Applying column mapping...": "Kolon eşleme uygulanıyor...",
            "Validating data quality...": "Veri kalitesi doğrulanıyor...",
            "Engineering features...": "Özellikler hesaplanıyor...",
            "Scoring recommendations...": "Öneriler skorlanıyor...",
            "Finalising...": "Tamamlanıyor...",
        }

        def _on_progress(step: str, fraction: float) -> None:
            label = self._t(step, step_tr.get(step, step))
            self.after(0, lambda l=label, f=fraction: self._set_status(l, f))

        try:
            result = run_pipeline(path, on_progress=_on_progress, language=self.app_state.get("language", "en"))
            self.after(0, lambda: self._pipeline_done(result))
        except Exception as exc:
            self.after(0, lambda: self._pipeline_error(str(exc)))

    def _pipeline_done(self, result: dict) -> None:
        if result["error"]:
            self._pipeline_error(result["error"])
            return

        self.progress.set(1.0)
        self.app_state["df"] = result["df"]
        self.app_state["_unscored_df"] = result.get("pre_score_df")
        self.app_state["issues"] = result["issues"]
        self.app_state["load_warnings"] = result["load_warnings"]

        df = result["df"]
        issues = result["issues"]
        error_count = sum(1 for issue in issues if issue.severity == "ERROR")
        warning_count = sum(1 for issue in issues if issue.severity == "WARNING")
        info_count = sum(1 for issue in issues if issue.severity == "INFO")

        self._update_stat_card(self.metric_rows, self._t("Rows", "Satır"), f"{len(df):,}", MAGENTA)
        self._update_stat_card(self.metric_columns, self._t("Columns", "Kolon"), str(len(df.columns)), NAVY)
        self._update_stat_card(
            self.metric_issues,
            self._t("Issues", "Bulgu"),
            str(error_count + warning_count + info_count),
            ORANGE_WARN if (error_count + warning_count + info_count) else GREEN_OK,
        )

        lines = [
            self._t("LOAD COMPLETE", "YÜKLEME TAMAMLANDI"),
            "",
            f"{self._t('Rows processed', 'İşlenen satır'):<20}: {len(df):,}",
            f"{self._t('Columns available', 'Kullanılabilir kolon'):<20}: {len(df.columns)}",
            (
                f"{self._t('Validation summary', 'Doğrulama özeti'):<20}: "
                f"{error_count} {self._t('error', 'hata')} / "
                f"{warning_count} {self._t('warning', 'uyarı')} / "
                f"{info_count} {self._t('info', 'bilgi')}"
            ),
        ]

        if result["load_warnings"]:
            lines.append("")
            lines.append(f"{self._t('Loader warnings', 'Yükleme uyarıları')}:")
            for warning in result["load_warnings"]:
                lines.append(f"  - {warning}")

        if "TOP_1_PRODUCT" in df.columns and df["TOP_1_PRODUCT"].notna().any():
            lines.append("")
            lines.append(f"{self._t('Top recommendation volume', 'En güçlü öneri hacmi')}:")
            top_counts = df["TOP_1_PRODUCT"].value_counts().head(5)
            for product, count in top_counts.items():
                lines.append(f"  - {display_product_name(str(product), self.app_state):<20} {int(count):>6}")

        set_textbox_text(self.summary_box, "\n".join(lines))
        self._set_status(self._t("Load completed successfully.", "Yükleme başarıyla tamamlandı."), 1.0)

        if self.on_load_complete:
            self.on_load_complete()

    def _pipeline_error(self, message: str) -> None:
        self._set_status(self._t("Load failed", "Yükleme başarısız"), 0.0)
        set_textbox_text(self.summary_box, f"{self._t('LOAD FAILED', 'YÜKLEME BAŞARISIZ')}\n\n{message}")
        messagebox.showerror(self._t("Pipeline error", "Pipeline hatası"), message)

    def _set_status(self, text: str, progress: float) -> None:
        self.status_var.set(text)
        self.progress.set(progress)

    def _sync_loaded_state(self) -> None:
        df = self.app_state.get("df")
        issues = self.app_state.get("issues", [])
        if df is None:
            set_textbox_text(
                self.summary_box,
                self._t(
                    "SYSTEM READY\n\nChoose a file to begin the pipeline.",
                    "SİSTEM HAZIR\n\nPipeline'ı başlatmak için bir dosya seçin.",
                ),
            )
            return

        error_count = sum(1 for issue in issues if issue.severity == "ERROR")
        warning_count = sum(1 for issue in issues if issue.severity == "WARNING")
        info_count = sum(1 for issue in issues if issue.severity == "INFO")

        self._update_stat_card(self.metric_rows, self._t("Rows", "Satır"), f"{len(df):,}", MAGENTA)
        self._update_stat_card(self.metric_columns, self._t("Columns", "Kolon"), str(len(df.columns)), NAVY)
        self._update_stat_card(
            self.metric_issues,
            self._t("Issues", "Bulgu"),
            str(error_count + warning_count + info_count),
            ORANGE_WARN if (error_count + warning_count + info_count) else GREEN_OK,
        )

        set_textbox_text(
            self.summary_box,
            "\n".join(
                [
                    self._t("ACTIVE DATASET", "AKTİF VERİ SETİ"),
                    "",
                    f"{self._t('Rows processed', 'İşlenen satır'):<20}: {len(df):,}",
                    f"{self._t('Columns available', 'Kullanılabilir kolon'):<20}: {len(df.columns)}",
                    (
                        f"{self._t('Validation summary', 'Doğrulama özeti'):<20}: "
                        f"{error_count} {self._t('error', 'hata')} / "
                        f"{warning_count} {self._t('warning', 'uyarı')} / "
                        f"{info_count} {self._t('info', 'bilgi')}"
                    ),
                ]
            ),
        )
        self._set_status(self._t("Latest dataset is active.", "Güncel veri seti aktif."), 1.0)

    def _update_stat_card(self, card, label: str, value: str, color: str) -> None:
        children = card.winfo_children()
        if len(children) < 2:
            return
        accent_bar = children[0]
        accent_bar.configure(fg_color=color)
        inner = children[1]
        inner_children = inner.winfo_children()
        if len(inner_children) < 2:
            return
        inner_children[0].configure(text=label.upper())
        value_row = inner_children[1]
        row_children = value_row.winfo_children()
        if row_children:
            row_children[0].configure(text=value)

    def refresh(self) -> None:
        self._sync_loaded_state()

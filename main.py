# -*- coding: utf-8 -*-
"""Main entry point for the Smart Offer desktop application."""

from __future__ import annotations

import logging
import os
import sys
import tkinter as tk

import customtkinter as ctk
from PIL import Image  # type: ignore[import-untyped]

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.i18n import txt  # noqa: E402
from app.ui.theme import (  # noqa: E402
    DIVIDER,
    F,
    GRAY_BG,
    GREEN_OK,
    NAVY,
    NAV_ACTIVE,
    NAV_HOVER,
    NAV_TEXT,
    SECTION_LABEL,
    SIDEBAR_DARK,
    SIDEBAR_LINE,
    WHITE,
)


log_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logs")
os.makedirs(log_dir, exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(name)s  %(message)s",
    handlers=[
        logging.FileHandler(os.path.join(log_dir, "smart_offer.log"), encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
)
logger = logging.getLogger("smart_offer.main")

ctk.set_appearance_mode("Light")
ctk.set_default_color_theme("blue")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOGO_PATH = os.path.join(BASE_DIR, "logo", "QNB_Logo.svg.png")
APP_ICON_ICO = os.path.join(BASE_DIR, "icon", "smartoffer.ico")
APP_ICON_PNG = os.path.join(BASE_DIR, "icon", "smartoffer.png")


class SidebarNavButton(ctk.CTkButton):
    """Slim sidebar button aligned to the Smart Offer visual shell."""

    def __init__(self, parent, text: str, command=None, **kwargs):
        super().__init__(
            parent,
            text=f"   {text}",
            anchor="w",
            fg_color="transparent",
            hover_color=NAV_HOVER,
            text_color=NAV_TEXT,
            font=F(13),
            height=44,
            corner_radius=0,
            border_width=0,
            command=command,
            **kwargs,
        )

    def set_active(self, active: bool) -> None:
        if active:
            self.configure(fg_color=NAV_ACTIVE, text_color=WHITE)
        else:
            self.configure(fg_color="transparent", text_color=NAV_TEXT)


class SmartOfferApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Smart Offer | Customer Behavior Analysis and Next Best Product Studio")
        self.geometry("1360x820")
        self.minsize(1160, 720)
        self.configure(fg_color=GRAY_BG)
        self._set_window_icon()

        self.app_state: dict = {
            "df": None,
            "issues": [],
            "load_warnings": [],
            "language": "tr",
        }

        self._pages: dict[str, ctk.CTkFrame] = {}
        self._page_factories: dict[str, object] = {}
        self._nav_buttons: dict[str, SidebarNavButton] = {}
        self._active_page: str | None = None
        self._is_closing = False

        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._build_sidebar()
        self._build_pages()
        self._show_page("home")
        self.protocol("WM_DELETE_WINDOW", self._handle_close)

        logger.info("Smart Offer application initialized.")

    def _build_sidebar(self) -> None:
        existing_sidebar = getattr(self, "_sidebar", None)
        if existing_sidebar is not None and existing_sidebar.winfo_exists():
            existing_sidebar.destroy()

        sidebar = ctk.CTkFrame(self, width=250, corner_radius=0, fg_color=NAVY)
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)
        self._sidebar = sidebar

        logo_zone = ctk.CTkFrame(sidebar, fg_color=WHITE, corner_radius=0)
        logo_zone.pack(fill="x")
        self._embed_logo(logo_zone)

        ctk.CTkFrame(logo_zone, height=1, fg_color=DIVIDER, corner_radius=0).pack(fill="x", padx=28, pady=(0, 16))

        ctk.CTkLabel(
            sidebar,
            text=txt(self.app_state, "NAVIGATION", "NAVİGASYON"),
            font=F(9, "bold"),
            text_color=SECTION_LABEL,
        ).pack(anchor="w", padx=22, pady=(16, 4))

        nav_items = [
            (txt(self.app_state, "Executive Dashboard", "Yönetici Gösterge Paneli"), "home"),
            (txt(self.app_state, "Data Intake", "Veri Yükleme"), "upload"),
            (txt(self.app_state, "Data Quality", "Veri Kalitesi"), "quality"),
            (txt(self.app_state, "Batch Recommendations", "Toplu Öneriler"), "batch"),
            (txt(self.app_state, "Customer Advisor", "Müşteri Danışmanı"), "advisor"),
            (txt(self.app_state, "Opportunity Pool", "Fırsat Havuzu"), "opportunity"),
            (txt(self.app_state, "Export Center", "Dışa Aktarma Merkezi"), "export"),
            (txt(self.app_state, "Manual Customer Input", "Manuel Müşteri Girişi"), "manual"),
            (txt(self.app_state, "Help", "Yardım"), "help"),
        ]

        self._nav_buttons = {}
        for label, key in nav_items:
            button = SidebarNavButton(sidebar, text=label, command=lambda target=key: self._show_page(target))
            button.pack(fill="x", padx=0, pady=1)
            self._nav_buttons[key] = button

        ctk.CTkFrame(sidebar, height=1, fg_color=SIDEBAR_LINE, corner_radius=0).pack(fill="x", padx=22, pady=(20, 0))

        footer = ctk.CTkFrame(sidebar, fg_color=SIDEBAR_DARK, corner_radius=0)
        footer.pack(side="bottom", fill="x")

        ctk.CTkFrame(footer, height=1, fg_color=SIDEBAR_LINE, corner_radius=0).pack(fill="x")

        lang_row = ctk.CTkFrame(footer, fg_color="transparent")
        lang_row.pack(fill="x", padx=18, pady=(10, 6))

        ctk.CTkLabel(
            lang_row,
            text=txt(self.app_state, "Language", "Dil"),
            font=F(10, "bold"),
            text_color=SECTION_LABEL,
        ).pack(side="left")

        self.language_var = ctk.StringVar(value=self.app_state.get("language", "tr").upper())
        ctk.CTkSegmentedButton(
            lang_row,
            values=["EN", "TR"],
            variable=self.language_var,
            command=self._on_language_change,
            width=90,
            height=28,
            font=F(11, "bold"),
            fg_color=NAVY,
            selected_color="#004080",
            selected_hover_color="#005599",
            unselected_color="#1A3A5C",
            unselected_hover_color="#1A4A7A",
            text_color=NAV_TEXT,
            text_color_disabled=NAV_TEXT,
        ).pack(side="right")

        ctk.CTkFrame(footer, height=1, fg_color=SIDEBAR_LINE, corner_radius=0).pack(fill="x")

        ctk.CTkLabel(
            footer,
            text=txt(self.app_state, "STATUS", "DURUM"),
            font=F(9, "bold"),
            text_color=SECTION_LABEL,
        ).pack(anchor="w", padx=22, pady=(10, 4))

        status_row = ctk.CTkFrame(footer, fg_color="transparent")
        status_row.pack(anchor="w", padx=22, pady=(0, 4))

        ctk.CTkFrame(status_row, width=8, height=8, fg_color=GREEN_OK, corner_radius=4).pack(side="left", pady=2)

        ctk.CTkLabel(
            status_row,
            text=txt(self.app_state, "   Platform Ready", "   Platform Hazır"),
            font=F(11),
            text_color="#7ABAAA",
        ).pack(side="left")

        ctk.CTkLabel(footer, text="Smart Offer", font=F(9), text_color="#3A5A7A").pack(pady=(0, 14))

    def _set_window_icon(self) -> None:
        try:
            if os.path.exists(APP_ICON_ICO):
                self.iconbitmap(APP_ICON_ICO)
        except Exception:
            pass

        try:
            if os.path.exists(APP_ICON_PNG):
                self._app_icon = tk.PhotoImage(file=APP_ICON_PNG)
                self.iconphoto(True, self._app_icon)
        except Exception:
            pass

    def _embed_logo(self, parent: ctk.CTkFrame) -> None:
        try:
            image = Image.open(LOGO_PATH)
            target_w = 188
            ratio = target_w / image.width
            target_h = int(image.height * ratio)
            image = image.resize((target_w, target_h), Image.LANCZOS)
            logo = ctk.CTkImage(light_image=image, dark_image=image, size=(target_w, target_h))
            label = ctk.CTkLabel(parent, image=logo, text="")
            label.pack(pady=(26, 14))
            self._logo_ref = logo
        except Exception:
            ctk.CTkLabel(parent, text="QNB", font=F(34, "bold"), text_color=NAVY).pack(pady=(30, 20))

    def _build_pages(self) -> None:
        existing_container = getattr(self, "_container", None)
        if existing_container is not None and existing_container.winfo_exists():
            existing_container.destroy()
        self._pages = {}
        self._page_factories = {}

        from app.ui.batch_recommendation_page import BatchRecommendationPage
        from app.ui.customer_advisor_page import CustomerAdvisorPage
        from app.ui.data_quality_page import DataQualityPage
        from app.ui.export_center import ExportCenter
        from app.ui.help_page import HelpPage
        from app.ui.home_dashboard import HomeDashboard
        from app.ui.manual_input_page import ManualInputPage
        from app.ui.product_opportunity_page import ProductOpportunityPage
        from app.ui.upload_page import UploadPage

        container = ctk.CTkFrame(self, fg_color=GRAY_BG, corner_radius=0)
        container.grid(row=0, column=1, sticky="nsew")
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)
        self._container = container

        self._page_factories = {
            "home": lambda: HomeDashboard(container, self.app_state),
            "upload": lambda: UploadPage(container, self.app_state, on_load_complete=self._on_data_loaded),
            "quality": lambda: DataQualityPage(container, self.app_state),
            "batch": lambda: BatchRecommendationPage(container, self.app_state, on_customer_select=self._navigate_to_customer),
            "advisor": lambda: CustomerAdvisorPage(container, self.app_state),
            "opportunity": lambda: ProductOpportunityPage(container, self.app_state),
            "export": lambda: ExportCenter(container, self.app_state),
            "manual": lambda: ManualInputPage(container, self.app_state),
            "help": lambda: HelpPage(container, self.app_state),
        }

    def _get_or_create_page(self, key: str) -> ctk.CTkFrame | None:
        page = self._pages.get(key)
        if page is not None:
            return page

        factory = self._page_factories.get(key)
        if factory is None:
            return None

        page = factory()
        page.grid(row=0, column=0, sticky="nsew")
        self._pages[key] = page
        return page

    def _show_page(self, key: str) -> None:
        page = self._get_or_create_page(key)
        if page is None:
            return

        page.tkraise()
        self._active_page = key

        for page_key, button in self._nav_buttons.items():
            button.set_active(page_key == key)

    def _on_language_change(self, selected_value: str) -> None:
        self.app_state["language"] = selected_value.lower()
        current_page = self._active_page or "home"

        raw_df = self.app_state.get("_unscored_df")
        if raw_df is not None:
            from app.core.data_validator import validate
            from app.core.scoring_engine import score_dataframe

            self.app_state["issues"] = validate(raw_df, language=self.app_state["language"])
            self.app_state["df"] = score_dataframe(raw_df, language=self.app_state["language"])

        self._build_sidebar()

        for page in self._pages.values():
            refresh = getattr(page, "refresh", None)
            if callable(refresh):
                refresh()

        self._show_page(current_page)

    def _on_data_loaded(self) -> None:
        logger.info("Dataset loaded; refreshing dependent pages.")
        for key in ("home", "quality", "batch", "opportunity", "export", "advisor"):
            page = self._pages.get(key)
            refresh = getattr(page, "refresh", None)
            if callable(refresh):
                refresh()
        self._show_page("home")

    def _navigate_to_customer(self, customer_id) -> None:
        advisor = self._get_or_create_page("advisor")
        if advisor is None:
            return
        load_customer = getattr(advisor, "load_customer", None)
        if callable(load_customer):
            load_customer(customer_id)
        self._show_page("advisor")

    def _handle_close(self) -> None:
        if self._is_closing:
            return
        self._is_closing = True
        self.withdraw()
        try:
            self.tk.eval("proc bgerror {msg} {return}")
        except Exception:
            pass
        try:
            for after_id in self.tk.splitlist(self.tk.call("after", "info")):
                try:
                    self.after_cancel(after_id)
                except Exception:
                    pass
        except Exception:
            pass
        try:
            self.quit()
        finally:
            if self.winfo_exists():
                self.destroy()


if __name__ == "__main__":
    app = SmartOfferApp()
    app.mainloop()


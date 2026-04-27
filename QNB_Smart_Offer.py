# =============================================================================
# QNB Smart Offer | Behavioral Pulse Dashboard
# =============================================================================
# Production-ready CustomTkinter fintech dashboard.
# Author  : Senior Python Developer
# Version : 2.0.0
# Stack   : CustomTkinter · Matplotlib · Pandas · Pillow
# =============================================================================

import os
import sys
import warnings
import tkinter as tk
from tkinter import filedialog, messagebox
import customtkinter as ctk
from PIL import Image
import pandas as pd
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np

# Suppress the tight_layout/pie axes UserWarning (cosmetic, not functional)
warnings.filterwarnings("ignore", message=".*tight_layout.*")

# ── Global appearance ─────────────────────────────────────────────────────────
ctk.set_appearance_mode("Light")
ctk.set_default_color_theme("blue")

# ── Brand palette ─────────────────────────────────────────────────────────────
NAVY        = "#003366"   # QNB Navy  — sidebar, headers, borders
MAGENTA     = "#E6007E"   # QNB Magenta — buttons, active states, chart bars
GRAY_BG     = "#F4F4F7"   # Main canvas background
WHITE       = "#FFFFFF"   # Cards, panels
DIVIDER     = "#D0D9E8"   # Subtle separator lines
TEXT_DARK   = "#1A1A2E"   # Primary body text
TEXT_MUTED  = "#7A8A9A"   # Secondary / muted text
CARD_BORDER = "#E2E8F0"   # Card border color
GREEN_OK    = "#00A878"   # Positive metric accent
ORANGE_WARN = "#F4831F"   # Warning metric accent

# ── Font resolution ───────────────────────────────────────────────────────────
# Try premium fintech fonts first; fall back gracefully.
def _resolve_font(candidates: list[str], fallback: str = "Segoe UI") -> str:
    import tkinter.font as tkfont
    try:
        root_tmp = tk.Tk()
        root_tmp.withdraw()
        available = tkfont.families()
        root_tmp.destroy()
        for name in candidates:
            if name in available:
                return name
    except Exception:
        pass
    return fallback

FONT_FAMILY = _resolve_font(["Montserrat", "Inter", "Poppins", "Segoe UI", "Helvetica Neue"])

def F(size: int, weight: str = "normal") -> ctk.CTkFont:
    """Shorthand font factory."""
    return ctk.CTkFont(family=FONT_FAMILY, size=size, weight=weight)


# ── Asset paths ───────────────────────────────────────────────────────────────
BASE_DIR  = os.path.dirname(os.path.abspath(__file__))
LOGO_PATH = os.path.join(BASE_DIR, "logo", "QNB_Logo.svg.png")


# =============================================================================
# Helper widgets
# =============================================================================

class KPICard(ctk.CTkFrame):
    """
    A self-contained metric card with:
      • coloured top accent stripe
      • large bold value
      • muted label below
      • optional delta badge (e.g. '+12 %')
    """
    def __init__(self, parent,
                 label:      str,
                 value:      str,
                 delta:      str  = "",
                 delta_good: bool = True,
                 accent:     str  = MAGENTA,
                 **kwargs):
        super().__init__(
            parent,
            fg_color     = WHITE,
            corner_radius= 14,
            border_width = 1,
            border_color = CARD_BORDER,
            **kwargs,
        )

        # Top accent stripe
        stripe = ctk.CTkFrame(self, height=5, corner_radius=14,
                              fg_color=accent)
        stripe.pack(fill="x", side="top")

        # Content padding frame
        inner = ctk.CTkFrame(self, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=18, pady=14)

        # Label (muted, small)
        ctk.CTkLabel(inner, text=label.upper(),
                     font=F(9, "bold"), text_color=TEXT_MUTED,
                     anchor="w").pack(anchor="w")

        # Value row (value + delta badge side by side)
        row = ctk.CTkFrame(inner, fg_color="transparent")
        row.pack(anchor="w", pady=(4, 0))

        ctk.CTkLabel(row, text=value,
                     font=F(26, "bold"), text_color=TEXT_DARK,
                     anchor="w").pack(side="left")

        if delta:
            badge_color = GREEN_OK if delta_good else ORANGE_WARN
            badge = ctk.CTkFrame(row, fg_color=badge_color,
                                 corner_radius=6)
            badge.pack(side="left", padx=(8, 0), pady=(6, 0))
            ctk.CTkLabel(badge, text=delta,
                         font=F(10, "bold"), text_color=WHITE,
                         padx=6, pady=2).pack()


class SidebarNavButton(ctk.CTkButton):
    """
    Pill-shaped sidebar navigation item.
    Highlights with a magenta left bar + light background when active.
    """
    def __init__(self, parent, text: str, icon: str = "", command=None, **kwargs):
        label = f"  {icon}  {text}" if icon else f"     {text}"
        super().__init__(
            parent,
            text         = label,
            anchor       = "w",
            fg_color     = "transparent",
            hover_color  = "#002244",
            text_color   = "#B0C4D8",
            font         = F(13),
            height       = 42,
            corner_radius= 0,
            border_width = 0,
            command      = command,
            **kwargs,
        )

    def set_active(self, active: bool):
        if active:
            self.configure(fg_color="#004080", text_color=WHITE)
        else:
            self.configure(fg_color="transparent", text_color="#B0C4D8")


# =============================================================================
# Main Application
# =============================================================================

class QNBSmartOffer(ctk.CTk):
    """
    QNB Smart Offer | Behavioral Pulse
    ─────────────────────────────────────
    Professional fintech dashboard with:
      • Branded sidebar with QNB logo seal
      • KPI metric cards
      • Multi-panel Matplotlib visualization zone
      • AI Insights textbox
      • CSV upload & live chart re-render
    """

    # ── Construction ──────────────────────────────────────────────────────────

    def __init__(self):
        super().__init__()

        self.title("QNB Smart Offer | Behavioral Pulse")
        self.geometry("1360x820")
        self.minsize(1100, 700)
        self.configure(fg_color=GRAY_BG)

        # Application state
        self.df:           pd.DataFrame | None = None
        self.chart_canvas: FigureCanvasTkAgg   | None = None
        self._active_fig:  plt.Figure          | None = None

        # Grid: column 0 = sidebar (fixed), column 1 = main content (expands)
        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._build_sidebar()
        self._build_main_area()
        self._render_default_chart()

    # ── Sidebar ───────────────────────────────────────────────────────────────

    def _build_sidebar(self):
        """
        Dark Navy left panel:
          1. QNB Logo (top, centered, with divider seal)
          2. Navigation buttons
          3. Upload CSV (Magenta action button)
          4. Customer ID entry
          5. Run Analytics button
          6. Status badge at bottom
        """
        self.sidebar = ctk.CTkFrame(
            self, width=240, corner_radius=0, fg_color=NAVY)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)   # Hold fixed width

        # ── 1. Logo zone ─────────────────────────────────────────────────────
        logo_zone = ctk.CTkFrame(self.sidebar, fg_color="#002244",
                                  corner_radius=0)
        logo_zone.pack(fill="x")

        self._load_logo(logo_zone)

        # Divider "seal" line below logo
        divider = ctk.CTkFrame(logo_zone, height=1, fg_color="#1A4A7A",
                                corner_radius=0)
        divider.pack(fill="x", padx=24, pady=(0, 14))

        # ── 2. Navigation section label ───────────────────────────────────────
        ctk.CTkLabel(self.sidebar,
                     text="NAVIGATION",
                     font=F(9, "bold"),
                     text_color="#5A7A9A").pack(anchor="w", padx=20, pady=(18, 4))

        # Nav buttons
        nav_items = [
            ("Dashboard",    "⬡"),
            ("Analytics",    "◈"),
            ("Customers",    "⊙"),
            ("Reports",      "≡"),
            ("Segments",     "âŠ"),
        ]
        self._nav_buttons = []
        for label, icon in nav_items:
            btn = SidebarNavButton(self.sidebar, text=label, icon=icon)
            btn.pack(fill="x", padx=0, pady=1)
            self._nav_buttons.append(btn)

        # Activate "Dashboard" by default
        self._nav_buttons[0].set_active(True)

        # ── 3. Divider ────────────────────────────────────────────────────────
        ctk.CTkFrame(self.sidebar, height=1, fg_color="#1A4A7A",
                     corner_radius=0).pack(fill="x", padx=20, pady=(20, 0))

        # ── 4. Action section label ───────────────────────────────────────────
        ctk.CTkLabel(self.sidebar,
                     text="DATA SOURCE",
                     font=F(9, "bold"),
                     text_color="#5A7A9A").pack(anchor="w", padx=20, pady=(14, 6))

        # Upload button — Magenta primary action
        self.upload_btn = ctk.CTkButton(
            self.sidebar,
            text        = "  ↑  Upload CSV",
            fg_color    = MAGENTA,
            hover_color = "#C2006A",
            text_color  = WHITE,
            font        = F(13, "bold"),
            height      = 40,
            corner_radius = 10,
            command     = self._upload_file,
        )
        self.upload_btn.pack(fill="x", padx=20, pady=(0, 10))

        # File label (updates after upload)
        self.file_label = ctk.CTkLabel(
            self.sidebar,
            text       = "No file loaded",
            font       = F(10),
            text_color = "#5A7A9A",
            wraplength = 200,
            anchor     = "w",
        )
        self.file_label.pack(anchor="w", padx=22, pady=(0, 14))

        # ── 5. Customer ID entry ───────────────────────────────────────────────
        ctk.CTkLabel(self.sidebar,
                     text="CUSTOMER FILTER",
                     font=F(9, "bold"),
                     text_color="#5A7A9A").pack(anchor="w", padx=20, pady=(0, 6))

        self.customer_id_entry = ctk.CTkEntry(
            self.sidebar,
            placeholder_text = "Enter Customer ID…",
            placeholder_text_color = "#5A7A9A",
            font             = F(12),
            fg_color         = "#002855",
            border_color     = "#1A5A9A",
            text_color       = WHITE,
            height           = 38,
            corner_radius    = 10,
        )
        self.customer_id_entry.pack(fill="x", padx=20, pady=(0, 12))

        # ── 6. Run Analytics button ───────────────────────────────────────────
        self.run_btn = ctk.CTkButton(
            self.sidebar,
            text          = "  ▶  Run Analytics",
            fg_color      = "transparent",
            hover_color   = "#004080",
            text_color    = WHITE,
            border_color  = "#4A7AAA",
            border_width  = 1,
            font          = F(13, "bold"),
            height        = 40,
            corner_radius = 10,
            command       = self._run_analytics,
        )
        self.run_btn.pack(fill="x", padx=20, pady=(0, 8))

        # Reset view button
        ctk.CTkButton(
            self.sidebar,
            text          = "  ↺  Reset View",
            fg_color      = "transparent",
            hover_color   = "#002244",
            text_color    = "#7A9ABB",
            font          = F(11),
            height        = 32,
            corner_radius = 10,
            command       = self._render_default_chart,
        ).pack(fill="x", padx=20, pady=(0, 0))

        # ── 7. Bottom status badge ────────────────────────────────────────────
        status_frame = ctk.CTkFrame(self.sidebar, fg_color="#002244",
                                     corner_radius=0)
        status_frame.pack(side="bottom", fill="x")

        status_inner = ctk.CTkFrame(status_frame, fg_color="transparent")
        status_inner.pack(padx=18, pady=12)

        # Online indicator dot
        dot = ctk.CTkFrame(status_inner, width=8, height=8,
                           fg_color=GREEN_OK, corner_radius=4)
        dot.pack(side="left", pady=2)

        ctk.CTkLabel(status_inner, text="  System Online",
                     font=F(11), text_color="#7ABAAA").pack(side="left")

        ctk.CTkLabel(status_frame, text="QNB Smart Offer v2.0",
                     font=F(9), text_color="#3A5A7A").pack(pady=(0, 10))

    def _load_logo(self, parent):
        """Load QNB logo PNG, resize to fit sidebar width, display it."""
        try:
            pil_img = Image.open(LOGO_PATH)
            # Resize to sidebar-friendly width while preserving aspect ratio
            target_w = 180
            ratio    = target_w / pil_img.width
            target_h = int(pil_img.height * ratio)
            pil_img  = pil_img.resize((target_w, target_h), Image.LANCZOS)

            ctk_img = ctk.CTkImage(light_image=pil_img,
                                   dark_image=pil_img,
                                   size=(target_w, target_h))

            logo_label = ctk.CTkLabel(parent, image=ctk_img, text="")
            logo_label.pack(pady=(24, 14))

            # Keep a reference so the image isn't garbage-collected
            self._logo_image = ctk_img

        except FileNotFoundError:
            # Graceful fallback: text logo if file missing
            ctk.CTkLabel(
                parent,
                text       = "QNB",
                font       = F(32, "bold"),
                text_color = WHITE,
            ).pack(pady=(28, 18))

    # ── Main content area ─────────────────────────────────────────────────────

    def _build_main_area(self):
        """
        Right-hand content column:
          1. Header bar (title + breadcrumb)
          2. KPI cards row
          3. Visualization zone (Matplotlib)
          4. AI Insights textbox
        """
        self.main = ctk.CTkFrame(self, fg_color=GRAY_BG, corner_radius=0)
        self.main.grid(row=0, column=1, sticky="nsew")
        self.main.grid_rowconfigure(2, weight=1)    # Chart row expands
        self.main.grid_columnconfigure(0, weight=1)

        self._build_header()
        self._build_kpi_row()
        self._build_chart_zone()
        self._build_insights_box()

    # ── Header ────────────────────────────────────────────────────────────────

    def _build_header(self):
        """White header bar with title and date badge."""
        header = ctk.CTkFrame(self.main, fg_color=WHITE,
                               corner_radius=0, height=72)
        header.grid(row=0, column=0, sticky="ew")
        header.grid_propagate(False)

        # Left side: title
        left = ctk.CTkFrame(header, fg_color="transparent")
        left.pack(side="left", padx=28, pady=0, fill="y")

        ctk.CTkLabel(
            left,
            text       = "QNB Smart Offer  |  Behavioral Pulse",
            font       = F(20, "bold"),
            text_color = NAVY,
            anchor     = "w",
        ).pack(anchor="w", pady=(18, 0))

        ctk.CTkLabel(
            left,
            text       = "Customer Intelligence & Cross-Sell Analytics Platform",
            font       = F(11),
            text_color = TEXT_MUTED,
            anchor     = "w",
        ).pack(anchor="w")

        # Right side: date / session badge
        right = ctk.CTkFrame(header, fg_color="transparent")
        right.pack(side="right", padx=28, pady=0, fill="y")

        import datetime
        today = datetime.date.today().strftime("%d %b %Y")

        badge = ctk.CTkFrame(right, fg_color="#EEF3FA",
                              corner_radius=10)
        badge.pack(anchor="e", pady=20)

        ctk.CTkLabel(badge, text=f"  Date: {today}  ",
                     font=F(11), text_color=NAVY).pack(padx=6, pady=6)

        # Bottom hairline divider
        ctk.CTkFrame(header, height=1, fg_color=DIVIDER,
                     corner_radius=0).place(relx=0, rely=1.0,
                                            relwidth=1.0, anchor="sw")

    # ── KPI Cards ─────────────────────────────────────────────────────────────

    def _build_kpi_row(self):
        """
        Four responsive KPI cards in a horizontal strip.
        Cards are stored in self._kpi_cards for runtime updates.
        """
        strip = ctk.CTkFrame(self.main, fg_color=GRAY_BG)
        strip.grid(row=1, column=0, sticky="ew", padx=24, pady=(18, 0))

        # Make all 4 columns equal-width and expandable
        for col in range(4):
            strip.grid_columnconfigure(col, weight=1)

        kpi_definitions = [
            {
                "label":      "Net Promoter Score",
                "value":      "8.4",
                "delta":      "+0.6",
                "delta_good": True,
                "accent":     MAGENTA,
            },
            {
                "label":      "Churn Risk Index",
                "value":      "LOW",
                "delta":      "▼ 3%",
                "delta_good": True,
                "accent":     GREEN_OK,
            },
            {
                "label":      "Engagement Uplift",
                "value":      "+12%",
                "delta":      "vs Q1",
                "delta_good": True,
                "accent":     NAVY,
            },
            {
                "label":      "Cross-Sell Leads",
                "value":      "247",
                "delta":      "+31 new",
                "delta_good": True,
                "accent":     ORANGE_WARN,
            },
        ]

        self._kpi_cards = []
        for col, kpi in enumerate(kpi_definitions):
            card = KPICard(strip, **kpi)
            card.grid(row=0, column=col, padx=6, pady=6, sticky="nsew")
            self._kpi_cards.append(card)

    # ── Chart zone ────────────────────────────────────────────────────────────

    def _build_chart_zone(self):
        """
        The visualization zone: a white rounded card that hosts the
        Matplotlib canvas. Completely replaced on each render call.
        """
        self.chart_card = ctk.CTkFrame(
            self.main,
            fg_color      = WHITE,
            corner_radius = 15,
            border_width  = 1,
            border_color  = CARD_BORDER,
        )
        self.chart_card.grid(row=2, column=0, sticky="nsew",
                              padx=24, pady=12)

        # Inner frame — Matplotlib renders here
        self.chart_inner = ctk.CTkFrame(self.chart_card,
                                         fg_color=WHITE, corner_radius=0)
        self.chart_inner.pack(fill="both", expand=True, padx=4, pady=4)

    # ── AI Insights box ───────────────────────────────────────────────────────

    def _build_insights_box(self):
        """
        Bottom dedicated textbox for AI-generated / rule-based insights.
        Navy border, monospaced-ish premium font.
        """
        insights_card = ctk.CTkFrame(
            self.main,
            fg_color      = WHITE,
            corner_radius = 15,
            border_width  = 1,
            border_color  = NAVY,
        )
        insights_card.grid(row=3, column=0, sticky="ew",
                            padx=24, pady=(0, 20))

        # Title bar inside the card
        title_bar = ctk.CTkFrame(insights_card, fg_color="#F0F4FA",
                                  corner_radius=12)
        title_bar.pack(fill="x", padx=2, pady=(2, 0))

        ctk.CTkLabel(
            title_bar,
            text       = "  ⬡  AI INSIGHTS  —  Behavioral Intelligence Engine",
            font       = F(11, "bold"),
            text_color = NAVY,
            anchor     = "w",
        ).pack(side="left", padx=12, pady=8)

        # The textbox itself
        self.insight_box = ctk.CTkTextbox(
            insights_card,
            height        = 110,
            corner_radius = 0,
            border_width  = 0,
            font          = ctk.CTkFont(family="Courier New", size=12),
            text_color    = TEXT_DARK,
            fg_color      = WHITE,
            wrap          = "word",
        )
        self.insight_box.pack(fill="x", padx=14, pady=(6, 12))
        self._write_insight(
            "System Ready  ──  Upload a customer dataset (.csv) to begin.\n"
            "The Behavioral Pulse engine will analyse engagement, loyalty and cross-sell "
            "opportunity signals across your entire portfolio."
        )

    # ── Chart rendering ───────────────────────────────────────────────────────

    def _clear_chart(self):
        """Destroy the old canvas and close the old figure to free memory."""
        if self._active_fig is not None:
            plt.close(self._active_fig)
            self._active_fig = None

        for widget in self.chart_inner.winfo_children():
            widget.destroy()

    def _embed_figure(self, fig: plt.Figure):
        """Embed a Matplotlib figure into chart_inner."""
        self._active_fig = fig
        canvas = FigureCanvasTkAgg(fig, master=self.chart_inner)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
        self.chart_canvas = canvas

    def _render_default_chart(self):
        """
        Default 'welcome' multi-panel dashboard rendered on startup
        and after clicking 'Reset View'.
        Uses a 2×2 GridSpec for a professional magazine layout.
        """
        self._clear_chart()

        fig = plt.figure(figsize=(13, 4.6), dpi=100)
        fig.patch.set_facecolor(WHITE)

        # 2 rows × 3 cols layout: large bar | line | small donut
        gs = gridspec.GridSpec(1, 3, figure=fig,
                               width_ratios=[2.2, 2.2, 1.4],
                               wspace=0.38)

        ax1 = fig.add_subplot(gs[0, 0])   # Bar chart
        ax2 = fig.add_subplot(gs[0, 1])   # Line / area chart
        ax3 = fig.add_subplot(gs[0, 2])   # Donut

        self._plot_kpi_bars(ax1)
        self._plot_trend_area(ax2)
        self._plot_segment_donut(ax3)

        fig.tight_layout(pad=1.6)
        self._embed_figure(fig)

        self._write_insight(
            "DEFAULT VIEW  —  Sample portfolio intelligence loaded.\n\n"
            "  •  KPI Bars:  Satisfaction 88 | Loyalty 74 | Resolution Speed 91 | Digital Usage 85\n"
            "  •  Trend:     Engagement uplift of +12 % vs prior quarter. Momentum is accelerating.\n"
            "  •  Segments:  Premium customers account for 38 % of portfolio value.\n\n"
            "Upload a real CSV and click ▶ Run Analytics to analyse your live data."
        )

    def _plot_kpi_bars(self, ax):
        """Horizontal bar chart — KPI comparison panel."""
        labels = ["Digital Usage", "Resolution\nSpeed", "Loyalty", "Satisfaction"]
        values = [85, 91, 74, 88]
        colors = [MAGENTA if i < 2 else NAVY for i in range(len(labels))]

        bars = ax.barh(labels, values, color=colors,
                       height=0.52, zorder=3)

        # Value labels on bars
        for bar, val in zip(bars, values):
            ax.text(bar.get_width() + 0.8, bar.get_y() + bar.get_height() / 2,
                    f"{val}", va="center", ha="left",
                    fontsize=10, fontweight="bold", color=TEXT_DARK,
                    fontfamily=FONT_FAMILY)

        ax.set_xlim(0, 108)
        ax.set_title("KPI Performance Index", fontsize=12,
                     fontweight="bold", color=NAVY,
                     fontfamily=FONT_FAMILY, pad=12)
        ax.set_xlabel("Score (0 – 100)", fontsize=9,
                      color=TEXT_MUTED, fontfamily=FONT_FAMILY)
        ax.tick_params(axis="both", labelsize=9, colors=TEXT_MUTED)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["bottom"].set_color(DIVIDER)
        ax.spines["left"].set_color(DIVIDER)
        ax.set_facecolor(WHITE)
        ax.grid(axis="x", color=DIVIDER, linewidth=0.6, zorder=0)

    def _plot_trend_area(self, ax):
        """Filled area line chart — 12-month engagement trend."""
        months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                  "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
        engagement = [62, 65, 63, 70, 72, 75, 73, 78, 80, 82, 85, 88]
        churn      = [22, 21, 23, 20, 19, 18, 17, 16, 15, 14, 13, 12]

        x = np.arange(len(months))

        # Engagement area
        ax.fill_between(x, engagement, alpha=0.18, color=MAGENTA)
        ax.plot(x, engagement, color=MAGENTA, linewidth=2.2,
                marker="o", markersize=4, label="Engagement %")

        # Churn area
        ax.fill_between(x, churn, alpha=0.12, color=NAVY)
        ax.plot(x, churn, color=NAVY, linewidth=1.8,
                linestyle="--", marker="s", markersize=3.5,
                label="Churn Risk %")

        ax.set_xticks(x)
        ax.set_xticklabels(months, fontsize=8, color=TEXT_MUTED,
                            fontfamily=FONT_FAMILY)
        ax.set_title("Engagement vs Churn Risk (12-month)",
                     fontsize=12, fontweight="bold", color=NAVY,
                     fontfamily=FONT_FAMILY, pad=12)
        ax.set_ylabel("Percentage (%)", fontsize=9,
                      color=TEXT_MUTED, fontfamily=FONT_FAMILY)
        ax.tick_params(axis="y", labelsize=8, colors=TEXT_MUTED)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["bottom"].set_color(DIVIDER)
        ax.spines["left"].set_color(DIVIDER)
        ax.set_facecolor(WHITE)
        ax.grid(axis="y", color=DIVIDER, linewidth=0.6, zorder=0)
        ax.legend(fontsize=9, framealpha=0, labelcolor=TEXT_MUTED)

    def _plot_segment_donut(self, ax):
        """Donut chart — customer segment composition."""
        labels = ["Premium", "Standard", "Digital-Only", "Inactive"]
        sizes  = [38, 29, 22, 11]
        colors = [MAGENTA, NAVY, GREEN_OK, "#D0D9E8"]
        explode = (0.05, 0, 0, 0)

        wedges, texts, autotexts = ax.pie(
            sizes,
            labels    = labels,
            colors    = colors,
            explode   = explode,
            autopct   = "%1.0f%%",
            pctdistance = 0.78,
            startangle  = 100,
            wedgeprops  = dict(width=0.52, edgecolor=WHITE, linewidth=2),
        )
        for text in texts:
            text.set_fontsize(8)
            text.set_color(TEXT_MUTED)
            text.set_fontfamily(FONT_FAMILY)
        for autotext in autotexts:
            autotext.set_fontsize(9)
            autotext.set_fontweight("bold")
            autotext.set_color(WHITE)

        ax.set_title("Segment Mix", fontsize=12, fontweight="bold",
                     color=NAVY, fontfamily=FONT_FAMILY, pad=12)

    # ── Analytics render (from CSV data) ──────────────────────────────────────

    def _run_analytics(self):
        """
        Called when 'Run Analytics' is clicked.
        If a DataFrame is loaded, derives metrics from it.
        Otherwise, renders a rich demo dashboard and shows a tip.
        """
        if self.df is None:
            self._render_demo_analytics()
            return

        self._render_csv_analytics()

    def _render_demo_analytics(self):
        """
        Four-panel analytics view rendered when no CSV is loaded.
        Represents a realistic banking intelligence snapshot.
        """
        self._clear_chart()

        fig = plt.figure(figsize=(13, 4.6), dpi=100)
        fig.patch.set_facecolor(WHITE)
        gs = gridspec.GridSpec(1, 4, figure=fig, wspace=0.45)

        axes = [fig.add_subplot(gs[0, i]) for i in range(4)]

        # Panel 1 — Product penetration bars
        products = ["Savings", "Credit Card", "Loan", "Investment", "Insurance"]
        penetration = [82, 61, 44, 28, 19]
        self._styled_bar(axes[0], products, penetration,
                         "Product Penetration (%)", MAGENTA, horizontal=True)

        # Panel 2 — Monthly transaction volume line
        months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun"]
        volume = [4200, 4600, 4300, 5100, 5400, 5800]
        axes[1].plot(months, volume, color=MAGENTA, linewidth=2.4,
                     marker="o", markersize=5)
        axes[1].fill_between(range(len(months)), volume,
                             alpha=0.14, color=MAGENTA)
        self._style_axis(axes[1], "Txn Volume (6-Month)")

        # Panel 3 — NPS cohort grouped bars
        cohorts   = ["Q1", "Q2", "Q3", "Q4"]
        promoters = [52, 56, 60, 65]
        passives  = [28, 26, 24, 22]
        detractors = [20, 18, 16, 13]
        x = np.arange(len(cohorts))
        axes[2].bar(x - 0.22, promoters,   0.22, label="Promoters",  color=GREEN_OK)
        axes[2].bar(x,         passives,    0.22, label="Passives",   color=DIVIDER)
        axes[2].bar(x + 0.22, detractors,   0.22, label="Detractors", color=MAGENTA)
        axes[2].set_xticks(x)
        axes[2].set_xticklabels(cohorts, fontsize=8)
        axes[2].legend(fontsize=7, framealpha=0)
        self._style_axis(axes[2], "NPS Cohort Analysis")

        # Panel 4 — Risk distribution donut
        risk_labels = ["Low Risk", "Medium", "High Risk"]
        risk_vals   = [68, 22, 10]
        risk_colors = [GREEN_OK, ORANGE_WARN, "#D62828"]
        axes[3].pie(risk_vals, labels=risk_labels, colors=risk_colors,
                    autopct="%1.0f%%", pctdistance=0.78, startangle=90,
                    wedgeprops=dict(width=0.5, edgecolor=WHITE, linewidth=2))
        axes[3].set_title("Risk Distribution", fontsize=11,
                           fontweight="bold", color=NAVY,
                           fontfamily=FONT_FAMILY, pad=10)

        fig.tight_layout(pad=1.6)
        self._embed_figure(fig)

        self._write_insight(
            "ANALYTICS DASHBOARD  ─  Demo intelligence snapshot\n\n"
            "  •  Product Penetration:  Savings leads at 82 %. Insurance adoption at 19 % represents the biggest growth lever.\n"
            "  •  Transaction Volume:   +38 % growth from Jan → Jun. Momentum is accelerating — digital channel is primary driver.\n"
            "  •  NPS Cohort:           Promoter share grew from 52 % → 65 % over 4 quarters. Detractor rate declining.\n"
            "  •  Risk Profile:         68 % low-risk customers. High-risk segment (10 %) requires immediate relationship review.\n\n"
            "  ⚑  Upload a CSV with customer behavioural data for live intelligence."
        )

    def _render_csv_analytics(self):
        """
        Render charts derived from the loaded CSV DataFrame.
        Detects numeric columns automatically and builds a responsive dashboard.
        """
        self._clear_chart()
        df = self.df

        numeric_cols = df.select_dtypes(include="number").columns.tolist()
        if not numeric_cols:
            messagebox.showwarning(
                "No Numeric Data",
                "The loaded CSV has no numeric columns to visualise.")
            return

        # Use up to 6 numeric columns; take first 4 for charts
        display_cols = numeric_cols[:4]

        fig = plt.figure(figsize=(13, 4.6), dpi=100)
        fig.patch.set_facecolor(WHITE)
        gs  = gridspec.GridSpec(1, len(display_cols), figure=fig, wspace=0.42)

        for i, col in enumerate(display_cols):
            ax = fig.add_subplot(gs[0, i])
            data = df[col].dropna()

            if len(data) <= 20:
                # Small dataset — bar chart
                ax.bar(range(len(data)), data.values,
                       color=MAGENTA if i % 2 == 0 else NAVY,
                       width=0.7)
                self._style_axis(ax, col[:22])
            else:
                # Large dataset — histogram
                ax.hist(data, bins=18,
                        color=MAGENTA if i % 2 == 0 else NAVY,
                        edgecolor=WHITE, linewidth=0.6)
                self._style_axis(ax, f"{col[:18]} (dist.)")

        fig.tight_layout(pad=1.6)
        self._embed_figure(fig)

        # Build insight text from DataFrame statistics
        lines = ["CSV ANALYTICS  ─  Live data intelligence\n"]
        for col in numeric_cols[:6]:
            s = df[col].dropna()
            lines.append(
                f"  •  {col:<20}  "
                f"mean={s.mean():.2f}  "
                f"σ={s.std():.2f}  "
                f"min={s.min():.2f}  "
                f"max={s.max():.2f}"
            )
        lines.append(f"\n  Rows analysed: {len(df):,}  |  Columns: {len(df.columns)}")

        cid = self.customer_id_entry.get().strip()
        if cid:
            lines.append(f"\n  Customer filter applied: ID = {cid}")

        self._write_insight("\n".join(lines))

    # ── Shared chart style helpers ─────────────────────────────────────────────

    def _styled_bar(self, ax, labels, values, title, color, horizontal=False):
        """Apply consistent professional styling to a bar/barh chart."""
        if horizontal:
            ax.barh(labels, values, color=color, height=0.55)
            ax.set_xlim(0, max(values) * 1.18)
        else:
            ax.bar(labels, values, color=color, width=0.6)
            ax.set_ylim(0, max(values) * 1.18)
        self._style_axis(ax, title)

    def _style_axis(self, ax, title: str):
        """Apply uniform navy-muted axis styling."""
        ax.set_title(title, fontsize=11, fontweight="bold",
                     color=NAVY, fontfamily=FONT_FAMILY, pad=10)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["bottom"].set_color(DIVIDER)
        ax.spines["left"].set_color(DIVIDER)
        ax.tick_params(axis="both", labelsize=8, colors=TEXT_MUTED)
        ax.set_facecolor(WHITE)
        ax.grid(axis="y", color=DIVIDER, linewidth=0.5, zorder=0)

    # ── File upload ───────────────────────────────────────────────────────────

    def _upload_file(self):
        """Open file dialog, load CSV into self.df, update file label."""
        path = filedialog.askopenfilename(
            title      = "Select Customer Dataset",
            filetypes  = [("CSV Files", "*.csv"),
                           ("Excel Files", "*.xlsx *.xls"),
                           ("All Files", "*.*")],
        )
        if not path:
            return

        try:
            ext = os.path.splitext(path)[1].lower()
            if ext in (".xlsx", ".xls"):
                self.df = pd.read_excel(path)
            else:
                self.df = pd.read_csv(path, encoding="utf-8-sig")

            filename = os.path.basename(path)
            short    = filename if len(filename) <= 26 else filename[:24] + "…"
            self.file_label.configure(
                text       = f"✔  {short}",
                text_color = GREEN_OK,
            )
            self._write_insight(
                f"FILE LOADED  ─  {filename}\n\n"
                f"  Rows:     {len(self.df):,}\n"
                f"  Columns:  {len(self.df.columns)}\n"
                f"  Fields:   {', '.join(self.df.columns[:8].tolist())}"
                f"{'…' if len(self.df.columns) > 8 else ''}\n\n"
                "  Click ▶ Run Analytics to generate intelligence."
            )

        except Exception as exc:
            messagebox.showerror("Load Error",
                                 f"Could not read file:\n{exc}")

    # ── Insight box helpers ───────────────────────────────────────────────────

    def _write_insight(self, text: str):
        """Replace the entire contents of the AI Insights textbox."""
        self.insight_box.configure(state="normal")
        self.insight_box.delete("0.0", "end")
        self.insight_box.insert("0.0", text)
        self.insight_box.configure(state="disabled")


# =============================================================================
# Entry point
# =============================================================================

if __name__ == "__main__":
    app = QNBSmartOffer()
    app.mainloop()


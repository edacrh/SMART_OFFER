# -*- coding: utf-8 -*-
"""
Shared SmartOffer design helpers for the Smart Offer UI.

The goal of this module is to keep every page on the same visual system:
navy shell, magenta primary actions, white cards, muted data-heavy layouts.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

import customtkinter as ctk

# ---------------------------------------------------------------------------
# Brand palette
# ---------------------------------------------------------------------------

NAVY = "#003366"
MAGENTA = "#E6007E"
GRAY_BG = "#F4F4F7"
WHITE = "#FFFFFF"
HEADER_BG = "#ECF2FA"
DIVIDER = "#D0D9E8"
TEXT_DARK = "#1A1A2E"
TEXT_MUTED = "#7A8A9A"
CARD_BORDER = "#E2E8F0"
GREEN_OK = "#00A878"
ORANGE_WARN = "#F4831F"
RED_ALERT = "#D62828"
LIGHT_BLUE = "#EBF2FA"
INFO_BLUE = "#D6EAF8"
INFO_TEXT = "#1565C0"
WARNING_BG = "#FFF3CD"
WARNING_TEXT = "#856404"
ERROR_BG = "#FFD6D6"

# Legacy aliases kept so older imports do not break.
PINK = MAGENTA
GRAY = GRAY_BG
GREEN = GREEN_OK
ORANGE = ORANGE_WARN
RED = RED_ALERT

# Sidebar tones.
SIDEBAR_DARK = "#002244"
SIDEBAR_LINE = "#1A4A7A"
NAV_ACTIVE = "#004080"
NAV_HOVER = "#002244"
NAV_TEXT = "#B0C4D8"
SECTION_LABEL = "#5A7A9A"

TONE_STYLES = {
    "success": (LIGHT_BLUE, NAVY),
    "info": (INFO_BLUE, INFO_TEXT),
    "warning": (WARNING_BG, WARNING_TEXT),
    "error": (ERROR_BG, RED_ALERT),
}


# ---------------------------------------------------------------------------
# Font system
# ---------------------------------------------------------------------------

def _resolve_font(candidates: list[str], fallback: str = "Segoe UI") -> str:
    """Return the first installed font in the candidate list."""

    import tkinter.font as tkfont

    root_tmp = None
    try:
        root_tmp = tk.Tk()
        root_tmp.withdraw()
        available = set(tkfont.families())
        for name in candidates:
            if name in available:
                return name
    except Exception:
        pass
    finally:
        if root_tmp is not None:
            try:
                root_tmp.destroy()
            except Exception:
                pass
    return fallback


FONT_FAMILY = _resolve_font(
    ["Montserrat", "Inter", "Poppins", "Segoe UI", "Helvetica Neue"]
)


def F(size: int, weight: str = "normal") -> ctk.CTkFont:
    return ctk.CTkFont(family=FONT_FAMILY, size=size, weight=weight)


def font_bold(size: int = 14) -> ctk.CTkFont:
    return F(size, "bold")


def font_normal(size: int = 13) -> ctk.CTkFont:
    return F(size)


def font_small(size: int = 11) -> ctk.CTkFont:
    return F(size)


# ---------------------------------------------------------------------------
# Base components
# ---------------------------------------------------------------------------

def make_card(parent, **kwargs) -> ctk.CTkFrame:
    defaults = {
        "fg_color": WHITE,
        "corner_radius": 14,
        "border_width": 1,
        "border_color": CARD_BORDER,
    }
    defaults.update(kwargs)
    return ctk.CTkFrame(parent, **defaults)


class StatCard(ctk.CTkFrame):
    """SmartOffer metric card with accent stripe and optional delta badge."""

    def __init__(
        self,
        parent,
        label: str,
        value: str,
        delta: str = "",
        delta_good: bool = True,
        accent: str = MAGENTA,
        **kwargs,
    ):
        super().__init__(
            parent,
            fg_color=WHITE,
            corner_radius=14,
            border_width=1,
            border_color=CARD_BORDER,
            **kwargs,
        )

        ctk.CTkFrame(self, height=5, corner_radius=14, fg_color=accent).pack(
            fill="x", side="top"
        )

        inner = ctk.CTkFrame(self, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=16, pady=12)

        ctk.CTkLabel(
            inner,
            text=label.upper(),
            font=F(9, "bold"),
            text_color=TEXT_MUTED,
            anchor="w",
        ).pack(anchor="w")

        row = ctk.CTkFrame(inner, fg_color="transparent")
        row.pack(anchor="w", pady=(4, 0))

        ctk.CTkLabel(
            row,
            text=value,
            font=F(26, "bold"),
            text_color=TEXT_DARK,
            anchor="w",
        ).pack(side="left")

        if delta:
            badge = ctk.CTkFrame(
                row,
                fg_color=GREEN_OK if delta_good else ORANGE_WARN,
                corner_radius=6,
            )
            badge.pack(side="left", padx=(8, 0), pady=(6, 0))
            ctk.CTkLabel(
                badge,
                text=delta,
                font=F(10, "bold"),
                text_color=WHITE,
                padx=6,
                pady=2,
            ).pack()


def make_stat_card(
    parent,
    label: str,
    value: str,
    color: str = NAVY,
    delta: str = "",
    delta_good: bool = True,
) -> StatCard:
    return StatCard(
        parent,
        label=label,
        value=value,
        delta=delta,
        delta_good=delta_good,
        accent=color,
    )


def make_button(
    parent,
    text: str,
    command=None,
    color: str = NAVY,
    hover: str = "#002244",
    text_color: str = WHITE,
    width: int = 160,
    height: int = 38,
    **kwargs,
) -> ctk.CTkButton:
    return ctk.CTkButton(
        parent,
        text=text,
        command=command,
        fg_color=color,
        hover_color=hover,
        text_color=text_color,
        width=width,
        height=height,
        corner_radius=10,
        font=F(13, "bold"),
        **kwargs,
    )


def make_pink_button(parent, text: str, command=None, **kwargs) -> ctk.CTkButton:
    return make_button(parent, text, command, color=MAGENTA, hover="#C2006A", **kwargs)


def make_ghost_button(
    parent,
    text: str,
    command=None,
    width: int = 150,
    height: int = 38,
    **kwargs,
) -> ctk.CTkButton:
    return ctk.CTkButton(
        parent,
        text=text,
        command=command,
        fg_color="transparent",
        hover_color=LIGHT_BLUE,
        text_color=NAVY,
        border_width=1,
        border_color=DIVIDER,
        width=width,
        height=height,
        corner_radius=10,
        font=F(13, "bold"),
        **kwargs,
    )


def make_label(
    parent,
    text: str,
    size: int = 13,
    bold: bool = False,
    color: str = TEXT_DARK,
    **kwargs,
) -> ctk.CTkLabel:
    return ctk.CTkLabel(
        parent,
        text=text,
        font=F(size, "bold") if bold else F(size),
        text_color=color,
        **kwargs,
    )


def make_page_header(
    parent,
    title: str,
    subtitle: str = "",
) -> tuple[ctk.CTkFrame, ctk.CTkFrame]:
    """Return `(header, actions_frame)` for page-specific action buttons."""

    header = ctk.CTkFrame(parent, fg_color=HEADER_BG, corner_radius=0, height=72)
    header.pack(fill="x")
    header.pack_propagate(False)

    inner = ctk.CTkFrame(header, fg_color="transparent")
    inner.pack(fill="both", expand=True, padx=26)

    text_col = ctk.CTkFrame(inner, fg_color="transparent")
    text_col.pack(side="left", fill="y")

    ctk.CTkLabel(
        text_col,
        text=title,
        font=F(18, "bold"),
        text_color=NAVY,
        anchor="w",
    ).pack(anchor="w", pady=(16, 0))

    if subtitle:
        ctk.CTkLabel(
            text_col,
            text=subtitle,
            font=F(11),
            text_color=TEXT_MUTED,
            anchor="w",
        ).pack(anchor="w")

    actions = ctk.CTkFrame(inner, fg_color="transparent")
    actions.pack(side="right", pady=14)

    ctk.CTkFrame(
        header,
        height=1,
        fg_color=DIVIDER,
        corner_radius=0,
    ).place(relx=0, rely=1.0, relwidth=1.0, anchor="sw")

    return header, actions


def make_status_banner(parent, text: str, tone: str = "info") -> ctk.CTkFrame:
    bg, fg = TONE_STYLES.get(tone, TONE_STYLES["info"])
    frame = ctk.CTkFrame(parent, fg_color=bg, corner_radius=10)
    ctk.CTkLabel(
        frame,
        text=text,
        font=F(11),
        text_color=fg,
        anchor="w",
        justify="left",
        wraplength=420,
    ).pack(fill="x", padx=14, pady=8)
    return frame


def make_empty_state(parent, title: str, message: str) -> ctk.CTkFrame:
    card = make_card(parent)
    card.pack(fill="both", expand=True, padx=40, pady=32)

    inner = ctk.CTkFrame(card, fg_color="transparent")
    inner.place(relx=0.5, rely=0.5, anchor="center")

    ctk.CTkLabel(inner, text=title, font=F(24, "bold"), text_color=NAVY).pack()
    ctk.CTkLabel(
        inner,
        text=message,
        font=F(13),
        text_color=TEXT_MUTED,
        justify="center",
    ).pack(pady=(10, 0))

    return card


def make_insight_panel(
    parent,
    title: str,
    body_height: int = 140,
) -> tuple[ctk.CTkFrame, ctk.CTkTextbox]:
    card = ctk.CTkFrame(
        parent,
        fg_color=WHITE,
        corner_radius=14,
        border_width=1,
        border_color=NAVY,
    )

    title_bar = ctk.CTkFrame(card, fg_color="#F0F4FA", corner_radius=12)
    title_bar.pack(fill="x", padx=2, pady=(2, 0))

    ctk.CTkLabel(
        title_bar,
        text=title,
        font=F(10, "bold"),
        text_color=NAVY,
        anchor="w",
    ).pack(side="left", padx=12, pady=8)

    textbox = ctk.CTkTextbox(
        card,
        height=body_height,
        corner_radius=0,
        border_width=0,
        font=ctk.CTkFont(family="Courier New", size=11),
        text_color=TEXT_DARK,
        fg_color=WHITE,
        wrap="word",
    )
    textbox.pack(fill="both", expand=True, padx=14, pady=(6, 12))
    textbox.configure(state="disabled")
    return card, textbox


def set_textbox_text(textbox: ctk.CTkTextbox, text: str) -> None:
    textbox.configure(state="normal")
    textbox.delete("0.0", "end")
    textbox.insert("0.0", text)
    textbox.configure(state="disabled")


# ---------------------------------------------------------------------------
# Table styling
# ---------------------------------------------------------------------------

def apply_table_style(style_name: str = "SmartOffer.Treeview") -> str:
    style = ttk.Style()
    try:
        style.theme_use("clam")
    except Exception:
        pass

    style.configure(
        style_name,
        background=WHITE,
        foreground=TEXT_DARK,
        rowheight=30,
        fieldbackground=WHITE,
        font=(FONT_FAMILY, 10),
        borderwidth=0,
    )
    style.configure(
        f"{style_name}.Heading",
        background=NAVY,
        foreground=WHITE,
        font=(FONT_FAMILY, 10, "bold"),
        relief="flat",
        padding=(8, 7),
    )
    style.map(
        style_name,
        background=[("selected", LIGHT_BLUE)],
        foreground=[("selected", TEXT_DARK)],
    )
    style.layout(
        style_name,
        [
            (
                "Treeview.treearea",
                {"sticky": "nswe"},
            )
        ],
    )
    return style_name


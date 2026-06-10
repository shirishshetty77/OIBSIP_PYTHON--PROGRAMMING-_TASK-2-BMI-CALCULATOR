"""
GUI Theme — Healthcare Blue palette
Clean, professional look inspired by medical/health UI.
"""

import customtkinter as ctk

# ── Color palette ─────────────────────────────────────────────────────────────
COLORS = {
    "bg":         "#EAF4FB",   # very light sky blue background
    "sidebar":    "#1A6FA8",   # strong healthcare blue
    "sidebar2":   "#155E91",   # darker sidebar accent
    "card":       "#FFFFFF",   # white cards
    "card2":      "#D6EAFA",   # soft blue card alt
    "border":     "#A8CEEA",   # light blue border
    "gold":       "#1A6FA8",   # reuse main blue as "accent" (was gold)
    "gold_light": "#2589C8",   # hover accent
    "neon_blue":  "#0A84C8",   # links / highlights
    "green":      "#1E9E6B",   # success / healthy
    "orange":     "#E07B2A",   # warning / overweight
    "red":        "#D03030",   # danger / obese
    "text":       "#0D2D45",   # near-black blue text
    "text_dim":   "#5A8AAD",   # muted text
    "white":      "#FFFFFF",
    # sidebar text
    "sb_text":    "#E8F4FD",
    "sb_text_dim":"#A8CCE8",
}

FONTS = {
    "title":    ("Segoe UI", 22, "bold"),
    "heading":  ("Segoe UI", 15, "bold"),
    "subhead":  ("Segoe UI", 12, "bold"),
    "body":     ("Segoe UI", 11),
    "small":    ("Segoe UI", 9),
    "bmi":      ("Segoe UI", 42, "bold"),
    "mono":     ("Consolas", 11),
}


def configure_ctk():
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")


def card_frame(parent, **kwargs) -> ctk.CTkFrame:
    defaults = dict(fg_color=COLORS["card"], corner_radius=12,
                    border_width=1, border_color=COLORS["border"])
    defaults.update(kwargs)
    return ctk.CTkFrame(parent, **defaults)


def section_label(parent, text, **kwargs) -> ctk.CTkLabel:
    defaults = dict(font=FONTS["heading"], text_color=COLORS["gold"])
    defaults.update(kwargs)
    return ctk.CTkLabel(parent, text=text, **defaults)


def body_label(parent, text, **kwargs) -> ctk.CTkLabel:
    defaults = dict(font=FONTS["body"], text_color=COLORS["text"])
    defaults.update(kwargs)
    return ctk.CTkLabel(parent, text=text, **defaults)


def dim_label(parent, text, **kwargs) -> ctk.CTkLabel:
    defaults = dict(font=FONTS["small"], text_color=COLORS["text_dim"])
    defaults.update(kwargs)
    return ctk.CTkLabel(parent, text=text, **defaults)


def primary_button(parent, text, command=None, **kwargs) -> ctk.CTkButton:
    defaults = dict(
        text=text, command=command,
        fg_color=COLORS["gold"], hover_color=COLORS["gold_light"],
        text_color=COLORS["white"], font=FONTS["subhead"],
        corner_radius=10, height=38,
    )
    defaults.update(kwargs)
    return ctk.CTkButton(parent, **defaults)


def secondary_button(parent, text, command=None, **kwargs) -> ctk.CTkButton:
    defaults = dict(
        text=text, command=command,
        fg_color="transparent", border_width=1,
        border_color=COLORS["neon_blue"], hover_color=COLORS["card2"],
        text_color=COLORS["neon_blue"], font=FONTS["body"],
        corner_radius=10, height=36,
    )
    defaults.update(kwargs)
    return ctk.CTkButton(parent, **defaults)


def styled_entry(parent, placeholder="", **kwargs) -> ctk.CTkEntry:
    defaults = dict(
        placeholder_text=placeholder,
        fg_color=COLORS["card"], border_color=COLORS["border"],
        text_color=COLORS["text"],
        placeholder_text_color=COLORS["text_dim"],
        font=FONTS["body"], corner_radius=8, height=38, border_width=1,
    )
    defaults.update(kwargs)
    return ctk.CTkEntry(parent, **defaults)


def styled_option_menu(parent, values, **kwargs) -> ctk.CTkOptionMenu:
    defaults = dict(
        values=values,
        fg_color=COLORS["card"], button_color=COLORS["gold"],
        button_hover_color=COLORS["gold_light"],
        dropdown_fg_color=COLORS["card"],
        dropdown_hover_color=COLORS["card2"],
        text_color=COLORS["text"],
        dropdown_text_color=COLORS["text"],
        font=FONTS["body"], corner_radius=8, height=38,
    )
    defaults.update(kwargs)
    return ctk.CTkOptionMenu(parent, **defaults)


def scrollable_frame(parent, **kwargs) -> ctk.CTkScrollableFrame:
    defaults = dict(fg_color=COLORS["bg"],
                    scrollbar_button_color=COLORS["border"],
                    scrollbar_button_hover_color=COLORS["gold"])
    defaults.update(kwargs)
    return ctk.CTkScrollableFrame(parent, **defaults)

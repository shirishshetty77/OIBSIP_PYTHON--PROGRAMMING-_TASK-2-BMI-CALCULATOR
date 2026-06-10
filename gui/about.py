"""
About Panel — healthcare blue theme.
"""

import customtkinter as ctk
from gui.theme import COLORS, FONTS, card_frame


class AboutPanel(ctk.CTkFrame):

    def __init__(self, parent, user: dict):
        super().__init__(parent, fg_color=COLORS["bg"])
        self._build()

    def _build(self):
        ctk.CTkLabel(self, text="ℹ️  About", font=FONTS["title"],
                     text_color=COLORS["gold"]).pack(anchor="w", padx=24, pady=(20,2))
        ctk.CTkLabel(self, text="BMI AI Application — Health Intelligence Platform",
                     font=FONTS["small"], text_color=COLORS["text_dim"]
                     ).pack(anchor="w", padx=24)

        scroll = ctk.CTkScrollableFrame(
            self, fg_color=COLORS["bg"],
            scrollbar_button_color=COLORS["border"],
            scrollbar_button_hover_color=COLORS["gold"])
        scroll.pack(fill="both", expand=True, padx=16, pady=12)

        # ── Identity ──────────────────────────────────────────────────────────
        id_card = card_frame(scroll, border_color=COLORS["gold"])
        id_card.pack(fill="x", pady=(0,10))
        ctk.CTkLabel(id_card, text="🏥", font=("Segoe UI Emoji",52)).pack(pady=(24,0))
        ctk.CTkLabel(id_card, text="BMI AI", font=("Segoe UI",28,"bold"),
                     text_color=COLORS["gold"]).pack()
        ctk.CTkLabel(id_card, text="Advanced Health Intelligence Platform",
                     font=FONTS["subhead"], text_color=COLORS["text_dim"]).pack()
        ctk.CTkLabel(id_card, text="Version 1.0.0",
                     font=FONTS["small"], text_color=COLORS["neon_blue"]).pack(pady=(4,20))

        # ── Features ──────────────────────────────────────────────────────────
        feat_card = card_frame(scroll)
        feat_card.pack(fill="x", pady=(0,10))
        ctk.CTkLabel(feat_card, text="🚀 Features", font=FONTS["subhead"],
                     text_color=COLORS["gold"]).pack(anchor="w", padx=16, pady=(14,8))

        features = [
            ("⚡","Advanced BMI Calculator",     "Metric and imperial unit support with activity level"),
            ("🤖","AI Health Analytics",          "Personalised insights, calorie, water, and sleep targets"),
            ("📈","BMI History Tracking",         "Line and bar charts showing your progress over time"),
            ("📄","PDF Report Generator",         "Professional downloadable health reports"),
            ("🔐","Secure Login System",          "Password hashing and multi-user SQLite storage"),
            ("🎨","Healthcare Blue UI",            "Clean, professional look inspired by medical interfaces"),
            ("🗄️","SQLite Database",              "All data stored locally — no cloud required"),
            ("📐","Unit Conversion",              "Seamless kg/lbs and cm/ft·in toggles"),
        ]
        for icon, title, desc in features:
            row = ctk.CTkFrame(feat_card, fg_color=COLORS["card2"], corner_radius=8)
            row.pack(fill="x", padx=16, pady=3)
            ctk.CTkLabel(row, text=icon, font=("Segoe UI Emoji",20),
                         width=40).pack(side="left", padx=10, pady=10)
            info = ctk.CTkFrame(row, fg_color="transparent")
            info.pack(side="left", padx=4, pady=8)
            ctk.CTkLabel(info, text=title, font=FONTS["subhead"],
                         text_color=COLORS["text"], anchor="w").pack(anchor="w")
            ctk.CTkLabel(info, text=desc, font=FONTS["small"],
                         text_color=COLORS["text_dim"], anchor="w").pack(anchor="w")
        ctk.CTkFrame(feat_card, fg_color="transparent", height=8).pack()

        # ── Tech stack ────────────────────────────────────────────────────────
        tech_card = card_frame(scroll)
        tech_card.pack(fill="x", pady=(0,10))
        ctk.CTkLabel(tech_card, text="🛠️ Tech Stack", font=FONTS["subhead"],
                     text_color=COLORS["gold"]).pack(anchor="w", padx=16, pady=(14,8))

        tech_grid = ctk.CTkFrame(tech_card, fg_color="transparent")
        tech_grid.pack(padx=16, pady=(0,16), fill="x")

        tech = [
            ("Python 3.10+",   "Core language",            COLORS["neon_blue"]),
            ("CustomTkinter",  "Modern GUI framework",     COLORS["gold"]),
            ("SQLite3",        "Local database",           COLORS["green"]),
            ("Matplotlib",     "Charts & visualisations",  COLORS["orange"]),
            ("ReportLab",      "PDF report generation",    COLORS["red"]),
            ("Pillow",         "Image processing",         COLORS["neon_blue"]),
        ]
        for i, (name, role, clr) in enumerate(tech):
            f = ctk.CTkFrame(tech_grid, fg_color=COLORS["card2"],
                              corner_radius=8, width=196, height=56)
            f.grid(row=i//3, column=i%3, padx=4, pady=4, sticky="ew")
            f.pack_propagate(False)
            tech_grid.columnconfigure(i%3, weight=1)
            ctk.CTkLabel(f, text=name, font=("Segoe UI",11,"bold"),
                         text_color=clr).pack(pady=(8,0))
            ctk.CTkLabel(f, text=role, font=FONTS["small"],
                         text_color=COLORS["text_dim"]).pack()

        # ── Disclaimer ────────────────────────────────────────────────────────
        disc = card_frame(scroll, border_color=COLORS["orange"])
        disc.pack(fill="x", pady=(0,10))
        ctk.CTkLabel(disc, text="⚠️ Medical Disclaimer",
                     font=FONTS["subhead"], text_color=COLORS["orange"]
                     ).pack(anchor="w", padx=16, pady=(14,4))
        ctk.CTkLabel(
            disc,
            text=("This application is for informational purposes only. "
                  "BMI is a screening tool and does not account for individual "
                  "variations in body composition. Always consult a qualified "
                  "healthcare professional before making medical decisions."),
            font=FONTS["body"], text_color=COLORS["text"],
            wraplength=680, justify="left"
        ).pack(anchor="w", padx=16, pady=(0,14))

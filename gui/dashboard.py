"""
Dashboard Panel — healthcare blue theme, no voice references.
"""

import customtkinter as ctk
from datetime import datetime
from random import choice

from gui.theme import (COLORS, FONTS, card_frame, primary_button, secondary_button)
from utils import database as db
from utils.bmi_logic import BMICalculator


class DashboardPanel(ctk.CTkFrame):

    def __init__(self, parent, user: dict, navigate_fn=None):
        super().__init__(parent, fg_color=COLORS["bg"])
        self.user     = user
        self.navigate = navigate_fn
        self._build()

    def refresh(self):
        for w in self.winfo_children():
            w.destroy()
        self._build()

    def _build(self):
        last = db.get_last_bmi_record(self.user["id"]) if self.user.get("id") else None

        # ── Greeting ──────────────────────────────────────────────────────────
        top = ctk.CTkFrame(self, fg_color="transparent")
        top.pack(fill="x", padx=24, pady=(22,0))

        hour = datetime.now().hour
        greet = "Good Morning" if hour < 12 else "Good Afternoon" if hour < 18 else "Good Evening"
        ctk.CTkLabel(top, text=f"{greet}, {self.user.get('name','User')}! 👋",
                     font=FONTS["title"], text_color=COLORS["gold"]).pack(side="left")
        ctk.CTkLabel(top, text=f"📅 {datetime.now().strftime('%A, %B %d, %Y')}",
                     font=FONTS["small"], text_color=COLORS["text_dim"]).pack(side="right")

        # ── Stat cards ────────────────────────────────────────────────────────
        sr = ctk.CTkFrame(self, fg_color="transparent")
        sr.pack(fill="x", padx=24, pady=14)

        bmi_v  = f"{last['bmi']:.1f}" if last else "—"
        wt_v   = f"{last['weight_kg']} kg" if last else "—"
        cat_v  = last["category"] if last else "—"
        date_v = last["date"][:10] if last else "—"

        for title, val, icon, clr in [
            ("BMI Score",    bmi_v,  "⚡", COLORS["gold"]),
            ("Weight",       wt_v,   "⚖️", COLORS["neon_blue"]),
            ("Category",     cat_v,  "📊", COLORS["green"]),
            ("Last Check",   date_v, "📅", COLORS["orange"]),
        ]:
            c = card_frame(sr, width=170, height=100)
            c.pack(side="left", padx=6)
            c.pack_propagate(False)
            ctk.CTkLabel(c, text=icon, font=("Segoe UI Emoji",22)).pack(pady=(10,0))
            ctk.CTkLabel(c, text=val,  font=FONTS["heading"],
                         text_color=clr).pack()
            ctk.CTkLabel(c, text=title, font=FONTS["small"],
                         text_color=COLORS["text_dim"]).pack()

        # ── Quick actions ─────────────────────────────────────────────────────
        ac = card_frame(self)
        ac.pack(fill="x", padx=24, pady=(0,12))
        ctk.CTkLabel(ac, text="Quick Actions", font=FONTS["subhead"],
                     text_color=COLORS["gold"]).pack(anchor="w", padx=16, pady=(14,8))

        br = ctk.CTkFrame(ac, fg_color="transparent")
        br.pack(padx=16, pady=(0,16))
        for label, page in [
            ("⚡ Calculate BMI","calculator"),
            ("📈 View History", "history"),
            ("🤖 AI Analytics", "analytics"),
            ("📄 Get Report",   "reports"),
        ]:
            ctk.CTkButton(
                br, text=label, command=lambda p=page: self.navigate(p),
                fg_color=COLORS["card2"], hover_color=COLORS["border"],
                text_color=COLORS["text"], font=FONTS["body"],
                corner_radius=10, height=40, border_width=1,
                border_color=COLORS["border"], width=158
            ).pack(side="left", padx=5)

        # ── Daily tip ─────────────────────────────────────────────────────────
        tip_card = card_frame(self, border_color=COLORS["gold"])
        tip_card.pack(fill="x", padx=24, pady=(0,12))
        ctk.CTkLabel(tip_card, text="💡  Daily Health Tip",
                     font=FONTS["subhead"], text_color=COLORS["gold"]
                     ).pack(anchor="w", padx=16, pady=(14,4))
        tips = [
            "💧 Staying hydrated boosts metabolism and cognitive function.",
            "🏃 Just 30 minutes of brisk walking daily can lower your BMI significantly.",
            "🥗 Eating colourful vegetables provides essential micronutrients.",
            "💤 Quality sleep regulates hunger hormones and aids weight management.",
            "🧘 Stress management is key — chronic stress elevates cortisol and body fat.",
            "☀️ Morning sunlight helps regulate your circadian rhythm and energy levels.",
        ]
        ctk.CTkLabel(tip_card, text=choice(tips), font=FONTS["body"],
                     text_color=COLORS["text"], wraplength=680, justify="left"
                     ).pack(anchor="w", padx=16, pady=(0,14))

        # ── AI insight if record exists ───────────────────────────────────────
        if last:
            cat = BMICalculator.get_category(last["bmi"])
            ai_card = card_frame(self, border_color=COLORS["neon_blue"])
            ai_card.pack(fill="x", padx=24, pady=(0,12))
            ctk.CTkLabel(ai_card, text="🤖  AI Insight",
                         font=FONTS["subhead"], text_color=COLORS["neon_blue"]
                         ).pack(anchor="w", padx=16, pady=(14,4))
            msg = (f"Your last recorded BMI was {last['bmi']:.1f} ({cat['label']}). "
                   "Visit AI Analytics for your full personalised health report.")
            ctk.CTkLabel(ai_card, text=msg, font=FONTS["body"],
                         text_color=COLORS["text"], wraplength=680, justify="left"
                         ).pack(anchor="w", padx=16, pady=(0,14))

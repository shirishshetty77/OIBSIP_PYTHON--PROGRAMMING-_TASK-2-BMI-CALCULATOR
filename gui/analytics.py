"""
Health Analytics Panel
All chart images injected on main thread via self.after() — no thread crashes.
"""

import customtkinter as ctk
from PIL import Image
import io, threading

from gui.theme import (COLORS, FONTS, card_frame)
from utils.bmi_logic import BMICalculator
from utils import database as db


class AnalyticsPanel(ctk.CTkFrame):

    def __init__(self, parent, user: dict):
        super().__init__(parent, fg_color=COLORS["bg"])
        self.user      = user
        self._insights = None
        self._build()

    def refresh(self):
        self._insights = None
        for w in self.winfo_children():
            w.destroy()
        self._build()

    def load_insights(self, insights: dict):
        """Called from calculator after a successful BMI calc."""
        self._insights = insights
        for w in self.winfo_children():
            w.destroy()
        self._build()

    # ── Build ─────────────────────────────────────────────────────────────────

    def _build(self):
        ctk.CTkLabel(self, text="🤖  Health Analytics", font=FONTS["title"],
                     text_color=COLORS["gold"]).pack(anchor="w", padx=24, pady=(20,2))
        ctk.CTkLabel(self, text="AI-powered personalised health insights",
                     font=FONTS["small"], text_color=COLORS["text_dim"]
                     ).pack(anchor="w", padx=24)

        # Try to load insights from last DB record if none provided
        if not self._insights and self.user.get("id"):
            rec = db.get_last_bmi_record(self.user["id"])
            if rec:
                h = rec["height_cm"] / 100
                self._insights = BMICalculator.get_health_insights(
                    rec["bmi"], rec["weight_kg"], h,
                    self.user.get("age", 25),
                    self.user.get("gender", "Other"),
                    rec["activity_level"],
                )

        if not self._insights:
            ctk.CTkLabel(
                self,
                text="\n📊\n\nNo data yet.\nCalculate your BMI first,\nthen come back here!",
                font=FONTS["body"], text_color=COLORS["text_dim"], justify="center"
            ).pack(expand=True)
            return

        self._render(self._insights)

    def _render(self, i: dict):
        cat = i["category"]

        scroll = ctk.CTkScrollableFrame(
            self, fg_color=COLORS["bg"],
            scrollbar_button_color=COLORS["border"],
            scrollbar_button_hover_color=COLORS["gold"]
        )
        scroll.pack(fill="both", expand=True, padx=16, pady=10)

        # ── AI Message ────────────────────────────────────────────────────────
        msg_card = card_frame(scroll, border_color=cat["color"])
        msg_card.pack(fill="x", pady=(0,8))
        ctk.CTkLabel(msg_card,
                     text=f"{cat['icon']}  AI Assessment — {cat['label']}",
                     font=FONTS["subhead"], text_color=cat["color"]
                     ).pack(anchor="w", padx=16, pady=(14,4))
        ctk.CTkLabel(msg_card, text=i["main_message"],
                     font=FONTS["body"], text_color=COLORS["text"],
                     wraplength=660, justify="left"
                     ).pack(anchor="w", padx=16, pady=(0,14))

        # ── Metrics grid ──────────────────────────────────────────────────────
        met_card = card_frame(scroll)
        met_card.pack(fill="x", pady=(0,8))
        ctk.CTkLabel(met_card, text="📐 Health Metrics",
                     font=FONTS["subhead"], text_color=COLORS["gold"]
                     ).pack(anchor="w", padx=16, pady=(14,8))

        g = ctk.CTkFrame(met_card, fg_color="transparent")
        g.pack(padx=16, pady=(0,16), fill="x")

        metrics = [
            ("BMI Score",      f"{i['bmi']:.1f}",                          COLORS["gold"],      "⚡"),
            ("Category",       cat["label"],                                cat["color"],        "📊"),
            ("BMR",            f"{i['bmr']} kcal",                         COLORS["neon_blue"], "🔥"),
            ("Daily Calories", f"{i['tdee']} kcal",                        COLORS["orange"],    "🍽️"),
            ("Water Intake",   f"{i['water_intake']} L/day",               COLORS["neon_blue"], "💧"),
            ("Ideal Weight",   f"{i['ideal_weight_min']}–{i['ideal_weight_max']} kg",
                                                                             COLORS["green"],     "⚖️"),
        ]
        for idx, (label, val, clr, ico) in enumerate(metrics):
            f = ctk.CTkFrame(g, fg_color=COLORS["card2"], corner_radius=10,
                              width=185, height=72)
            f.grid(row=idx//3, column=idx%3, padx=5, pady=5, sticky="ew")
            f.pack_propagate(False)
            g.columnconfigure(idx%3, weight=1)
            ctk.CTkLabel(f, text=ico, font=("Segoe UI Emoji",18)).pack(pady=(8,0))
            ctk.CTkLabel(f, text=val, font=("Segoe UI",12,"bold"),
                         text_color=clr).pack()
            ctk.CTkLabel(f, text=label, font=FONTS["small"],
                         text_color=COLORS["text_dim"]).pack()

        # ── Recommendations ───────────────────────────────────────────────────
        rec_card = card_frame(scroll)
        rec_card.pack(fill="x", pady=(0,8))
        ctk.CTkLabel(rec_card, text="💡 Personalised Recommendations",
                     font=FONTS["subhead"], text_color=COLORS["gold"]
                     ).pack(anchor="w", padx=16, pady=(14,8))
        for tip in i["tips"]:
            row = ctk.CTkFrame(rec_card, fg_color=COLORS["card2"], corner_radius=8)
            row.pack(fill="x", padx=16, pady=3)
            ctk.CTkLabel(row, text=tip, font=FONTS["body"],
                         text_color=COLORS["text"], anchor="w"
                         ).pack(anchor="w", padx=12, pady=8)

        # ── Lifestyle ─────────────────────────────────────────────────────────
        life_card = card_frame(scroll)
        life_card.pack(fill="x", pady=(0,8))
        ctk.CTkLabel(life_card, text="🏋️ Lifestyle Guide",
                     font=FONTS["subhead"], text_color=COLORS["gold"]
                     ).pack(anchor="w", padx=16, pady=(14,8))
        for icon, label, val in [
            ("🏃","Exercise Plan", i["exercise"]),
            ("💤","Sleep Target",  i["sleep"]),
        ]:
            r = ctk.CTkFrame(life_card, fg_color=COLORS["card2"], corner_radius=8)
            r.pack(fill="x", padx=16, pady=3)
            ctk.CTkLabel(r, text=f"{icon}  {label}:", font=FONTS["subhead"],
                         text_color=COLORS["neon_blue"], width=180
                         ).pack(side="left", padx=12, pady=10)
            ctk.CTkLabel(r, text=val, font=FONTS["body"],
                         text_color=COLORS["text"]).pack(side="left")
        ctk.CTkFrame(life_card, fg_color="transparent", height=8).pack()

        # ── Donut chart (main-thread injection) ───────────────────────────────
        chart_card = card_frame(scroll)
        chart_card.pack(fill="x", pady=(0,8))
        ctk.CTkLabel(chart_card, text="📊 BMI Category Chart",
                     font=FONTS["subhead"], text_color=COLORS["gold"]
                     ).pack(anchor="w", padx=16, pady=(14,4))

        placeholder = ctk.CTkLabel(chart_card, text="Loading chart…",
                                    font=FONTS["small"], text_color=COLORS["text_dim"])
        placeholder.pack(pady=(0,16))

        bmi_val = i["bmi"]

        def _gen():
            from utils.charts import category_donut_chart
            img_bytes = category_donut_chart(bmi_val)
            self.after(0, lambda: _inject(img_bytes))

        def _inject(img_bytes):
            try:
                placeholder.destroy()
                img     = Image.open(io.BytesIO(img_bytes))
                ctk_img = ctk.CTkImage(img, size=(260, 260))
                lbl = ctk.CTkLabel(chart_card, image=ctk_img, text="")
                lbl.image = ctk_img
                lbl.pack(pady=(0,16))
            except Exception:
                pass

        threading.Thread(target=_gen, daemon=True).start()

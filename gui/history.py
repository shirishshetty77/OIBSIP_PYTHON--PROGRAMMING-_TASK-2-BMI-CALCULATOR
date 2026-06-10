"""
History Panel — charts injected on main thread via after().
"""

import customtkinter as ctk
from PIL import Image
import io, threading

from gui.theme import (COLORS, FONTS, card_frame, secondary_button)
from utils import database as db


class HistoryPanel(ctk.CTkFrame):

    def __init__(self, parent, user: dict):
        super().__init__(parent, fg_color=COLORS["bg"])
        self.user    = user
        self.records = []
        self._build()

    def refresh(self):
        for w in self.winfo_children():
            w.destroy()
        self._build()

    def _build(self):
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=24, pady=(20,4))
        ctk.CTkLabel(hdr, text="📈  BMI History",
                     font=FONTS["title"], text_color=COLORS["gold"]).pack(side="left")
        secondary_button(hdr, "🔄  Refresh", command=self.refresh,
                          width=110).pack(side="right")
        ctk.CTkLabel(self, text="Track your BMI journey over time",
                     font=FONTS["small"], text_color=COLORS["text_dim"]
                     ).pack(anchor="w", padx=24)

        if self.user.get("id"):
            self.records = db.get_bmi_history(self.user["id"], limit=50)

        if not self.records:
            ctk.CTkLabel(
                self,
                text="\n📊\n\nNo history yet.\nCalculate your BMI to start tracking!",
                font=FONTS["body"], text_color=COLORS["text_dim"], justify="center"
            ).pack(expand=True)
            return

        scroll = ctk.CTkScrollableFrame(
            self, fg_color=COLORS["bg"],
            scrollbar_button_color=COLORS["border"],
            scrollbar_button_hover_color=COLORS["gold"]
        )
        scroll.pack(fill="both", expand=True, padx=16, pady=10)

        # ── Chart placeholders ────────────────────────────────────────────────
        charts_row = ctk.CTkFrame(scroll, fg_color="transparent")
        charts_row.pack(fill="x", pady=(0,10))
        charts_row.columnconfigure((0,1), weight=1)

        self._bmi_cf = card_frame(charts_row)
        self._bmi_cf.grid(row=0, column=0, sticky="nsew", padx=(0,6))
        self._wt_cf  = card_frame(charts_row)
        self._wt_cf.grid(row=0, column=1, sticky="nsew", padx=(6,0))

        ctk.CTkLabel(self._bmi_cf, text="BMI Trend",
                     font=FONTS["subhead"], text_color=COLORS["gold"]
                     ).pack(anchor="w", padx=12, pady=(10,2))
        ctk.CTkLabel(self._wt_cf, text="Weight History",
                     font=FONTS["subhead"], text_color=COLORS["gold"]
                     ).pack(anchor="w", padx=12, pady=(10,2))

        self._ph1 = ctk.CTkLabel(self._bmi_cf, text="Loading…",
                                  font=FONTS["small"], text_color=COLORS["text_dim"])
        self._ph1.pack(pady=20)
        self._ph2 = ctk.CTkLabel(self._wt_cf, text="Loading…",
                                  font=FONTS["small"], text_color=COLORS["text_dim"])
        self._ph2.pack(pady=20)

        threading.Thread(target=self._gen_charts, daemon=True).start()

        # ── Summary stats ─────────────────────────────────────────────────────
        stats_card = card_frame(scroll)
        stats_card.pack(fill="x", pady=(0,10))
        ctk.CTkLabel(stats_card, text="📐 Summary Statistics",
                     font=FONTS["subhead"], text_color=COLORS["gold"]
                     ).pack(anchor="w", padx=16, pady=(14,8))

        bmis    = [r["bmi"]       for r in self.records]
        weights = [r["weight_kg"] for r in self.records]
        sr = ctk.CTkFrame(stats_card, fg_color="transparent")
        sr.pack(padx=16, pady=(0,16), fill="x")

        for label, val, clr in [
            ("Current BMI",  f"{bmis[0]:.1f}",               COLORS["gold"]),
            ("Lowest BMI",   f"{min(bmis):.1f}",             COLORS["green"]),
            ("Highest BMI",  f"{max(bmis):.1f}",             COLORS["red"]),
            ("Avg BMI",      f"{sum(bmis)/len(bmis):.1f}",   COLORS["neon_blue"]),
            ("Records",      str(len(self.records)),           COLORS["text"]),
            ("Weight Now",   f"{weights[0]} kg",              COLORS["orange"]),
        ]:
            f = ctk.CTkFrame(sr, fg_color=COLORS["card2"],
                              corner_radius=10, width=130, height=66)
            f.pack(side="left", padx=4)
            f.pack_propagate(False)
            ctk.CTkLabel(f, text=val, font=FONTS["heading"],
                         text_color=clr).pack(pady=(10,0))
            ctk.CTkLabel(f, text=label, font=FONTS["small"],
                         text_color=COLORS["text_dim"]).pack()

        # ── Table ─────────────────────────────────────────────────────────────
        tbl = card_frame(scroll)
        tbl.pack(fill="x", pady=(0,10))
        ctk.CTkLabel(tbl, text="📋 Record Log",
                     font=FONTS["subhead"], text_color=COLORS["gold"]
                     ).pack(anchor="w", padx=16, pady=(14,4))

        cols  = ["Date","Weight (kg)","Height (cm)","BMI","Category","Activity"]
        col_w = [155, 105, 105, 76, 155, 155]

        hdr2 = ctk.CTkFrame(tbl, fg_color=COLORS["card2"], corner_radius=6)
        hdr2.pack(fill="x", padx=12, pady=(4,2))
        for c, w in zip(cols, col_w):
            ctk.CTkLabel(hdr2, text=c, font=("Segoe UI",10,"bold"),
                         text_color=COLORS["gold"], width=w, anchor="w"
                         ).pack(side="left", padx=6, pady=6)

        for idx, rec in enumerate(self.records[:30]):
            bg = COLORS["card"] if idx%2==0 else COLORS["card2"]
            row = ctk.CTkFrame(tbl, fg_color=bg, corner_radius=0)
            row.pack(fill="x", padx=12, pady=1)
            for val, w in zip([
                rec["date"], f"{rec['weight_kg']:.1f}",
                f"{rec['height_cm']:.1f}", f"{rec['bmi']:.1f}",
                rec["category"], rec["activity_level"]
            ], col_w):
                ctk.CTkLabel(row, text=val, font=FONTS["small"],
                             text_color=COLORS["text"], width=w, anchor="w"
                             ).pack(side="left", padx=6, pady=5)

        ctk.CTkFrame(tbl, fg_color="transparent", height=10).pack()

    # ── Chart generation (bg) + injection (main thread) ──────────────────────

    def _gen_charts(self):
        from utils.charts import bmi_history_chart, weight_history_chart
        bmi_bytes = bmi_history_chart(self.records)
        wt_bytes  = weight_history_chart(self.records)
        self.after(0, lambda: self._inject_charts(bmi_bytes, wt_bytes))

    def _inject_charts(self, bmi_bytes, wt_bytes):
        try:
            self._ph1.destroy()
            img1    = Image.open(io.BytesIO(bmi_bytes))
            ctk1    = ctk.CTkImage(img1, size=(390, 200))
            lbl1    = ctk.CTkLabel(self._bmi_cf, image=ctk1, text="")
            lbl1.image = ctk1
            lbl1.pack(pady=(0,10))
        except Exception:
            pass
        try:
            self._ph2.destroy()
            img2    = Image.open(io.BytesIO(wt_bytes))
            ctk2    = ctk.CTkImage(img2, size=(390, 200))
            lbl2    = ctk.CTkLabel(self._wt_cf, image=ctk2, text="")
            lbl2.image = ctk2
            lbl2.pack(pady=(0,10))
        except Exception:
            pass

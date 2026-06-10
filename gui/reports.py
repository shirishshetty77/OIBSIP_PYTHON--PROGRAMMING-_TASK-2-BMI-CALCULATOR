"""
Reports Panel — healthcare blue theme.
"""

import customtkinter as ctk
from tkinter import messagebox
import threading, os

from gui.theme import (COLORS, FONTS, card_frame, primary_button,
                        secondary_button, dim_label)
from utils import database as db
from utils.bmi_logic import BMICalculator


class ReportsPanel(ctk.CTkFrame):

    def __init__(self, parent, user: dict):
        super().__init__(parent, fg_color=COLORS["bg"])
        self.user = user
        self._build()

    def refresh(self):
        for w in self.winfo_children():
            w.destroy()
        self._build()

    def _build(self):
        ctk.CTkLabel(self, text="📄  Health Reports", font=FONTS["title"],
                     text_color=COLORS["gold"]).pack(anchor="w", padx=24, pady=(20,2))
        ctk.CTkLabel(self, text="Generate and download professional PDF health reports",
                     font=FONTS["small"], text_color=COLORS["text_dim"]
                     ).pack(anchor="w", padx=24)

        scroll = ctk.CTkScrollableFrame(
            self, fg_color=COLORS["bg"],
            scrollbar_button_color=COLORS["border"],
            scrollbar_button_hover_color=COLORS["gold"])
        scroll.pack(fill="both", expand=True, padx=16, pady=12)

        # ── What's included card ──────────────────────────────────────────────
        inc = card_frame(scroll, border_color=COLORS["gold"])
        inc.pack(fill="x", pady=(0,10))
        ctk.CTkLabel(inc, text="📋 Full Health Report",
                     font=FONTS["subhead"], text_color=COLORS["gold"]
                     ).pack(anchor="w", padx=16, pady=(14,4))

        features = [
            "✅  User profile and personal details",
            "✅  BMI score with colour-coded category",
            "✅  Daily calorie and water intake estimates",
            "✅  AI-powered personalised recommendations",
            "✅  BMI history trend chart",
            "✅  BMI category distribution chart",
            "✅  Exercise and lifestyle guidance",
        ]
        for feat in features:
            ctk.CTkLabel(inc, text=f"  {feat}", font=FONTS["body"],
                         text_color=COLORS["text"], anchor="w"
                         ).pack(anchor="w", padx=16)
        ctk.CTkFrame(inc, fg_color="transparent", height=8).pack()

        btn_row = ctk.CTkFrame(inc, fg_color="transparent")
        btn_row.pack(padx=16, pady=(0,16))
        primary_button(btn_row, "📥  Generate & Download PDF",
                        command=self._generate, height=44,
                        font=FONTS["heading"], width=280).pack(side="left", padx=4)
        secondary_button(btn_row, "📂  Open Reports Folder",
                          command=self._open_folder, width=180).pack(side="left", padx=4)

        # Status + progress
        self.status_lbl = ctk.CTkLabel(scroll, text="",
                                        font=FONTS["body"],
                                        text_color=COLORS["green"])
        self.status_lbl.pack(pady=2)

        self.progress = ctk.CTkProgressBar(
            scroll, width=400, height=8, corner_radius=4,
            fg_color=COLORS["card2"], progress_color=COLORS["gold"])
        self.progress.set(0)

        # ── Recent reports ────────────────────────────────────────────────────
        rec_card = card_frame(scroll)
        rec_card.pack(fill="x", pady=(8,0))
        ctk.CTkLabel(rec_card, text="📁 Recent Reports",
                     font=FONTS["subhead"], text_color=COLORS["gold"]
                     ).pack(anchor="w", padx=16, pady=(14,8))

        rdir = self._reports_dir()
        if os.path.exists(rdir):
            files = sorted(
                [f for f in os.listdir(rdir) if f.endswith(".pdf")],
                reverse=True)[:10]
            if files:
                for fname in files:
                    row = ctk.CTkFrame(rec_card, fg_color=COLORS["card2"],
                                        corner_radius=8)
                    row.pack(fill="x", padx=16, pady=3)
                    ctk.CTkLabel(row, text=f"📄 {fname}",
                                 font=FONTS["body"],
                                 text_color=COLORS["text"]
                                 ).pack(side="left", padx=12, pady=8)
                    secondary_button(row, "Open", width=80,
                                      command=lambda f=fname: self._open_file(f)
                                      ).pack(side="right", padx=8, pady=4)
            else:
                dim_label(rec_card, "No reports generated yet."
                           ).pack(padx=16, pady=(0,14))
        else:
            dim_label(rec_card, "No reports folder found yet."
                       ).pack(padx=16, pady=(0,14))

        ctk.CTkFrame(rec_card, fg_color="transparent", height=8).pack()

    # ── Actions ───────────────────────────────────────────────────────────────

    def _reports_dir(self):
        path = os.path.join(os.path.expanduser("~"), "BMI_AI_Reports")
        os.makedirs(path, exist_ok=True)
        return path

    def _generate(self):
        self.status_lbl.configure(text="⏳ Generating report…",
                                   text_color=COLORS["neon_blue"])
        self.progress.pack(pady=4)
        self.progress.set(0)

        def _run():
            try:
                from utils.pdf_generator import generate_pdf_report
                from datetime import datetime

                records  = db.get_bmi_history(self.user["id"], limit=20) \
                           if self.user.get("id") else []
                last_rec = records[0] if records else None

                if last_rec:
                    h = last_rec["height_cm"] / 100
                    insights = BMICalculator.get_health_insights(
                        last_rec["bmi"], last_rec["weight_kg"], h,
                        self.user.get("age", 25),
                        self.user.get("gender", "Other"),
                        last_rec["activity_level"])
                else:
                    insights = {
                        "bmi": 0,
                        "category": {"label":"N/A","color":"#1A6FA8","icon":""},
                        "main_message": "No BMI data recorded yet.",
                        "tips":[], "bmr":0, "tdee":0,
                        "ideal_weight_min":0,"ideal_weight_max":0,
                        "water_intake":0,"exercise":"N/A","sleep":"N/A"
                    }

                self.after(0, lambda: self.progress.set(0.4))
                ts       = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"BMI_Report_{self.user.get('name','User')}_{ts}.pdf"
                path     = os.path.join(self._reports_dir(), filename)

                generate_pdf_report(self.user, insights, records, save_path=path)
                self.after(0, lambda: self.progress.set(1.0))
                self.after(0, lambda: self.status_lbl.configure(
                    text=f"✅ Saved: {filename}",
                    text_color=COLORS["green"]))
                self.after(500, self.refresh)

            except ImportError:
                self.after(0, lambda: self.status_lbl.configure(
                    text="❌ Install reportlab:  pip install reportlab",
                    text_color=COLORS["red"]))
            except Exception as e:
                self.after(0, lambda: self.status_lbl.configure(
                    text=f"❌ Error: {e}",
                    text_color=COLORS["red"]))
            finally:
                self.after(4000, lambda: self.progress.pack_forget())

        threading.Thread(target=_run, daemon=True).start()

    def _open_folder(self):
        import subprocess, sys
        path = self._reports_dir()
        if sys.platform == "win32":
            os.startfile(path)
        elif sys.platform == "darwin":
            subprocess.Popen(["open", path])
        else:
            subprocess.Popen(["xdg-open", path])

    def _open_file(self, filename):
        import subprocess, sys
        path = os.path.join(self._reports_dir(), filename)
        if sys.platform == "win32":
            os.startfile(path)
        elif sys.platform == "darwin":
            subprocess.Popen(["open", path])
        else:
            subprocess.Popen(["xdg-open", path])

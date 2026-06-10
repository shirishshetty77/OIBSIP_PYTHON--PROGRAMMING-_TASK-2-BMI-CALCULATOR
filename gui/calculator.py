"""
BMI Calculator Panel
All chart images are rendered on the main thread via self.after()
to avoid the pyimage TclError on Python 3.14.
"""

import customtkinter as ctk
from tkinter import messagebox
from PIL import Image
import io, threading

from gui.theme import (COLORS, FONTS, card_frame, primary_button,
                        secondary_button, styled_entry, styled_option_menu)
from utils.bmi_logic import BMICalculator
from utils import database as db


class CalculatorPanel(ctk.CTkFrame):

    def __init__(self, parent, user: dict, on_calculated=None):
        super().__init__(parent, fg_color=COLORS["bg"])
        self.user          = user
        self.on_calculated = on_calculated
        self._weight_unit  = ctk.StringVar(value="kg")
        self._height_unit  = ctk.StringVar(value="cm")
        self._build()

    def _build(self):
        ctk.CTkLabel(self, text="⚡  BMI Calculator", font=FONTS["title"],
                     text_color=COLORS["gold"]).pack(anchor="w", padx=24, pady=(20, 2))
        ctk.CTkLabel(self, text="Enter your measurements to calculate Body Mass Index",
                     font=FONTS["small"], text_color=COLORS["text_dim"]
                     ).pack(anchor="w", padx=24)

        content = ctk.CTkFrame(self, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=18, pady=10)
        content.columnconfigure(0, weight=3)
        content.columnconfigure(1, weight=2)
        content.rowconfigure(0, weight=1)

        self._build_form(content)
        self._build_result_panel(content)

    # ── Input form ────────────────────────────────────────────────────────────

    def _build_form(self, parent):
        fc = card_frame(parent)
        fc.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        fc.columnconfigure((0, 1), weight=1)

        ctk.CTkLabel(fc, text="Personal Details", font=FONTS["subhead"],
                     text_color=COLORS["gold"]
                     ).grid(row=0, column=0, columnspan=2, sticky="w", padx=16, pady=(16, 8))

        # Name
        ctk.CTkLabel(fc, text="Name", font=FONTS["small"],
                     text_color=COLORS["text_dim"]).grid(row=1, column=0, sticky="w", padx=16)
        self.name_entry = styled_entry(fc, placeholder="Your name")
        if self.user.get("name"):
            self.name_entry.insert(0, self.user["name"])
        self.name_entry.grid(row=2, column=0, columnspan=2, sticky="ew",
                              padx=16, pady=(2, 10))

        # Age / Gender
        ctk.CTkLabel(fc, text="Age", font=FONTS["small"],
                     text_color=COLORS["text_dim"]).grid(row=3, column=0, sticky="w", padx=16)
        ctk.CTkLabel(fc, text="Gender", font=FONTS["small"],
                     text_color=COLORS["text_dim"]).grid(row=3, column=1, sticky="w", padx=(6,16))

        self.age_entry = styled_entry(fc, placeholder="e.g. 28")
        if self.user.get("age"):
            self.age_entry.insert(0, str(self.user["age"]))
        self.age_entry.grid(row=4, column=0, sticky="ew", padx=(16,6), pady=(2,10))

        self.gender_opt = styled_option_menu(fc, ["Male","Female","Other"])
        if self.user.get("gender"):
            self.gender_opt.set(self.user["gender"])
        self.gender_opt.grid(row=4, column=1, sticky="ew", padx=(6,16), pady=(2,10))

        # Weight
        ctk.CTkLabel(fc, text="Weight", font=FONTS["small"],
                     text_color=COLORS["text_dim"]).grid(row=5, column=0, sticky="w", padx=16)
        wr = ctk.CTkFrame(fc, fg_color="transparent")
        wr.grid(row=6, column=0, columnspan=2, sticky="ew", padx=16, pady=(2,10))
        self.weight_entry = styled_entry(wr, placeholder="e.g. 70")
        self.weight_entry.pack(side="left", expand=True, fill="x")
        ctk.CTkSegmentedButton(
            wr, values=["kg","lbs"], variable=self._weight_unit,
            fg_color=COLORS["card2"], selected_color=COLORS["gold"],
            selected_hover_color=COLORS["gold_light"],
            unselected_color=COLORS["card2"],
            text_color=COLORS["white"], font=FONTS["small"], width=90
        ).pack(side="right", padx=(8,0))

        # Height
        ctk.CTkLabel(fc, text="Height", font=FONTS["small"],
                     text_color=COLORS["text_dim"]).grid(row=7, column=0, sticky="w", padx=16)
        hr = ctk.CTkFrame(fc, fg_color="transparent")
        hr.grid(row=8, column=0, columnspan=2, sticky="ew", padx=16, pady=(2,10))
        self.height_cm_entry = styled_entry(hr, placeholder="e.g. 175")
        self.height_cm_entry.pack(side="left", expand=True, fill="x")
        self.height_ft_entry = styled_entry(hr, placeholder="ft", width=56)
        self.height_ft_entry.pack(side="left", padx=(6,0))
        self.height_in_entry = styled_entry(hr, placeholder="in", width=56)
        self.height_in_entry.pack(side="left", padx=(4,0))
        ctk.CTkSegmentedButton(
            hr, values=["cm","ft/in"], variable=self._height_unit,
            fg_color=COLORS["card2"], selected_color=COLORS["gold"],
            selected_hover_color=COLORS["gold_light"],
            unselected_color=COLORS["card2"],
            text_color=COLORS["white"], font=FONTS["small"], width=100,
            command=self._toggle_height
        ).pack(side="right", padx=(8,0))
        self._toggle_height("cm")

        # Activity
        ctk.CTkLabel(fc, text="Activity Level", font=FONTS["small"],
                     text_color=COLORS["text_dim"]).grid(row=9, column=0, sticky="w", padx=16)
        self.activity_opt = styled_option_menu(
            fc, ["Sedentary","Lightly Active","Moderately Active","Very Active","Extra Active"])
        self.activity_opt.grid(row=10, column=0, columnspan=2, sticky="ew",
                                padx=16, pady=(2,16))

        primary_button(fc, "⚡  Calculate BMI", command=self._calculate,
                        height=46, font=FONTS["heading"]
                        ).grid(row=11, column=0, columnspan=2, sticky="ew",
                                padx=16, pady=(0,16))

    def _toggle_height(self, val=None):
        unit = val or self._height_unit.get()
        if unit == "cm":
            self.height_cm_entry.configure(state="normal")
            self.height_ft_entry.configure(state="disabled")
            self.height_in_entry.configure(state="disabled")
        else:
            self.height_cm_entry.configure(state="disabled")
            self.height_ft_entry.configure(state="normal")
            self.height_in_entry.configure(state="normal")

    # ── Result panel ──────────────────────────────────────────────────────────

    def _build_result_panel(self, parent):
        self.result_card = card_frame(parent)
        self.result_card.grid(row=0, column=1, sticky="nsew", padx=(8,0))

        ctk.CTkLabel(self.result_card, text="Results", font=FONTS["subhead"],
                     text_color=COLORS["gold"]).pack(anchor="w", padx=16, pady=(16,4))
        ctk.CTkLabel(self.result_card,
                     text="📊\n\nCalculate your BMI\nto see results here",
                     font=FONTS["body"], text_color=COLORS["text_dim"],
                     justify="center").pack(expand=True)

    # ── Calculation ───────────────────────────────────────────────────────────

    def _calculate(self):
        try:
            age      = int(self.age_entry.get().strip())
            gender   = self.gender_opt.get()
            activity = self.activity_opt.get()
            name     = self.name_entry.get().strip() or self.user.get("name","User")
            w_raw    = float(self.weight_entry.get().strip())
            weight_kg = BMICalculator.lbs_to_kg(w_raw) \
                        if self._weight_unit.get() == "lbs" else w_raw

            if self._height_unit.get() == "cm":
                height_cm = float(self.height_cm_entry.get().strip())
            else:
                ft   = float(self.height_ft_entry.get().strip() or "0")
                inch = float(self.height_in_entry.get().strip() or "0")
                height_cm = BMICalculator.feet_inches_to_cm(ft, inch)

            height_m = BMICalculator.cm_to_m(height_cm)
        except (ValueError, ZeroDivisionError):
            messagebox.showerror("Input Error",
                                 "Please enter valid numeric values for all fields.")
            return

        bmi      = BMICalculator.calculate_bmi(weight_kg, height_m)
        insights = BMICalculator.get_health_insights(
            bmi, weight_kg, height_m, age, gender, activity)

        if self.user["id"]:
            db.save_bmi_record(self.user["id"], weight_kg, height_cm, bmi,
                               insights["category"]["label"], activity)

        # Render results on main thread
        self._show_results(insights, name)

        if self.on_calculated:
            self.on_calculated(insights)

    def _show_results(self, insights, name):
        """Clear result panel and populate — all on main thread."""
        for w in self.result_card.winfo_children():
            w.destroy()

        bmi   = insights["bmi"]
        cat   = insights["category"]
        color = cat["color"]

        ctk.CTkLabel(self.result_card, text="Results ✅",
                     font=FONTS["subhead"], text_color=COLORS["gold"]
                     ).pack(anchor="w", padx=16, pady=(16,4))

        # Big BMI number
        ctk.CTkLabel(self.result_card, text=f"{bmi:.1f}",
                     font=FONTS["bmi"], text_color=color).pack(pady=(8,0))
        ctk.CTkLabel(self.result_card, text=f"{cat['icon']}  {cat['label']}",
                     font=FONTS["heading"], text_color=color).pack()

        # Progress bar
        pct = min(bmi / 40.0, 1.0)
        pb = ctk.CTkProgressBar(self.result_card, width=200, height=10,
                                 corner_radius=6,
                                 fg_color=COLORS["card2"],
                                 progress_color=color)
        pb.set(pct)
        pb.pack(pady=(8,4))

        # Gauge — generated in bg thread, injected via after()
        self._schedule_gauge(bmi, color)

        # Quick metric grid
        metrics = [
            ("🔥 Calories",  f"{insights['tdee']} kcal/day"),
            ("💧 Water",     f"{insights['water_intake']} L/day"),
            ("⚖️ Ideal Wt",  f"{insights['ideal_weight_min']}–{insights['ideal_weight_max']} kg"),
            ("💤 Sleep",     insights["sleep"]),
        ]
        grid = ctk.CTkFrame(self.result_card, fg_color="transparent")
        grid.pack(padx=10, pady=6, fill="x")
        for i, (lbl, val) in enumerate(metrics):
            f = ctk.CTkFrame(grid, fg_color=COLORS["card2"],
                              corner_radius=8, width=108, height=52)
            f.grid(row=i//2, column=i%2, padx=4, pady=3, sticky="ew")
            f.pack_propagate(False)
            ctk.CTkLabel(f, text=lbl, font=FONTS["small"],
                         text_color=COLORS["text_dim"]).pack(pady=(6,0))
            ctk.CTkLabel(f, text=val, font=("Segoe UI",10,"bold"),
                         text_color=COLORS["text"]).pack()

    def _schedule_gauge(self, bmi, color):
        """Generate gauge PNG in bg thread, then inject label on main thread."""
        placeholder = ctk.CTkLabel(self.result_card, text="Loading chart…",
                                    font=FONTS["small"], text_color=COLORS["text_dim"])
        placeholder.pack(pady=4)

        def _gen():
            from utils.charts import bmi_gauge_chart
            img_bytes = bmi_gauge_chart(bmi, color)
            # Schedule UI update back on main thread
            self.after(0, lambda: _inject(img_bytes))

        def _inject(img_bytes):
            try:
                placeholder.destroy()
                img    = Image.open(io.BytesIO(img_bytes))
                ctk_img = ctk.CTkImage(img, size=(260, 156))
                lbl = ctk.CTkLabel(self.result_card, image=ctk_img, text="")
                lbl.image = ctk_img   # keep reference
                lbl.pack(pady=2)
            except Exception:
                pass  # widget may have been destroyed by navigation

        threading.Thread(target=_gen, daemon=True).start()

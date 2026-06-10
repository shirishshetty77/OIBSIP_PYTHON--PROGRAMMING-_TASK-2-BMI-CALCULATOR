"""
Settings Panel — healthcare blue theme, no voice assistant.
"""

import customtkinter as ctk
from tkinter import messagebox, filedialog
from PIL import Image
import io

from gui.theme import (COLORS, FONTS, card_frame, primary_button,
                        secondary_button, styled_entry, styled_option_menu)
from utils import database as db


class SettingsPanel(ctk.CTkFrame):

    def __init__(self, parent, user: dict, on_settings_change=None):
        super().__init__(parent, fg_color=COLORS["bg"])
        self.user               = user
        self.on_settings_change = on_settings_change
        self.settings           = db.get_settings(user["id"]) if user.get("id") else {}
        self._build()

    def _build(self):
        ctk.CTkLabel(self, text="⚙️  Settings", font=FONTS["title"],
                     text_color=COLORS["gold"]).pack(anchor="w", padx=24, pady=(20,2))
        ctk.CTkLabel(self, text="Manage your profile and app preferences",
                     font=FONTS["small"], text_color=COLORS["text_dim"]
                     ).pack(anchor="w", padx=24)

        scroll = ctk.CTkScrollableFrame(
            self, fg_color=COLORS["bg"],
            scrollbar_button_color=COLORS["border"],
            scrollbar_button_hover_color=COLORS["gold"]
        )
        scroll.pack(fill="both", expand=True, padx=16, pady=12)

        self._section_profile(scroll)
        self._section_appearance(scroll)
        self._section_units(scroll)
        self._section_notifications(scroll)

        primary_button(scroll, "💾  Save All Settings",
                        command=self._save,
                        height=44, font=FONTS["heading"]
                        ).pack(fill="x", padx=4, pady=(10,4))

        secondary_button(scroll, "🔄  Reset to Defaults",
                          command=self._reset, width=200).pack(pady=4)

    # ── Section helpers ───────────────────────────────────────────────────────

    def _section_card(self, parent, title):
        c = card_frame(parent)
        c.pack(fill="x", pady=(0,10))
        ctk.CTkLabel(c, text=title, font=FONTS["subhead"],
                     text_color=COLORS["gold"]).pack(anchor="w", padx=16, pady=(14,8))
        return c

    # ── Profile ───────────────────────────────────────────────────────────────

    def _section_profile(self, parent):
        card = self._section_card(parent, "👤 User Profile")
        form = ctk.CTkFrame(card, fg_color="transparent")
        form.pack(padx=16, pady=(0,16), fill="x")
        form.columnconfigure((0,1), weight=1)

        ctk.CTkLabel(form, text="Full Name", font=FONTS["small"],
                     text_color=COLORS["text_dim"]).grid(row=0, column=0, sticky="w")
        self.name_e = styled_entry(form, placeholder="Your name")
        self.name_e.insert(0, self.user.get("name",""))
        self.name_e.grid(row=1, column=0, sticky="ew", pady=(2,10), padx=(0,8))

        ctk.CTkLabel(form, text="Age", font=FONTS["small"],
                     text_color=COLORS["text_dim"]).grid(row=0, column=1, sticky="w")
        self.age_e = styled_entry(form, placeholder="Age")
        self.age_e.insert(0, str(self.user.get("age","")))
        self.age_e.grid(row=1, column=1, sticky="ew", pady=(2,10))

        ctk.CTkLabel(form, text="Gender", font=FONTS["small"],
                     text_color=COLORS["text_dim"]).grid(row=2, column=0, sticky="w")
        self.gender_o = styled_option_menu(form, ["Male","Female","Other"])
        self.gender_o.set(self.user.get("gender","Other"))
        self.gender_o.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(2,0))

        # Profile photo
        ctk.CTkLabel(card, text="Profile Photo", font=FONTS["small"],
                     text_color=COLORS["text_dim"]).pack(anchor="w", padx=16)
        ph_row = ctk.CTkFrame(card, fg_color="transparent")
        ph_row.pack(anchor="w", padx=16, pady=(4,16))

        self.photo_lbl = ctk.CTkLabel(
            ph_row, text="📷", font=("Segoe UI Emoji",24),
            width=80, height=80, corner_radius=40,
            fg_color=COLORS["card2"], text_color=COLORS["text_dim"])
        self.photo_lbl.pack(side="left")
        self._load_photo()

        secondary_button(ph_row, "Upload Photo",
                          command=self._upload_photo, width=130
                          ).pack(side="left", padx=10)

    def _load_photo(self):
        if not self.user.get("id"):
            return
        data = db.get_profile_photo(self.user["id"])
        if data:
            img = Image.open(io.BytesIO(data)).resize((80,80))
            ci  = ctk.CTkImage(img, size=(80,80))
            self.photo_lbl.configure(image=ci, text="")
            self.photo_lbl.image = ci

    def _upload_photo(self):
        path = filedialog.askopenfilename(
            title="Select Profile Photo",
            filetypes=[("Images","*.png *.jpg *.jpeg *.gif *.bmp")])
        if not path:
            return
        img = Image.open(path).resize((200,200))
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        data = buf.getvalue()
        if self.user.get("id"):
            db.save_profile_photo(self.user["id"], data)
        ci = ctk.CTkImage(Image.open(io.BytesIO(data)).resize((80,80)), size=(80,80))
        self.photo_lbl.configure(image=ci, text="")
        self.photo_lbl.image = ci

    # ── Appearance ────────────────────────────────────────────────────────────

    def _section_appearance(self, parent):
        card = self._section_card(parent, "🎨 Appearance")
        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(padx=16, pady=(0,16), fill="x")

        ctk.CTkLabel(inner, text="Theme Mode", font=FONTS["small"],
                     text_color=COLORS["text_dim"]).pack(anchor="w")
        self.theme_var = ctk.StringVar(
            value=self.settings.get("theme","light").capitalize())
        ctk.CTkSegmentedButton(
            inner, values=["Light","Dark","System"],
            variable=self.theme_var,
            fg_color=COLORS["card2"],
            selected_color=COLORS["gold"],
            selected_hover_color=COLORS["gold_light"],
            unselected_color=COLORS["card2"],
            text_color=COLORS["white"], font=FONTS["small"]
        ).pack(anchor="w", pady=(4,10), fill="x")

        ctk.CTkLabel(inner, text="Font Size", font=FONTS["small"],
                     text_color=COLORS["text_dim"]).pack(anchor="w")
        self.font_o = styled_option_menu(inner, ["Small","Medium","Large"])
        self.font_o.set(self.settings.get("font_size","medium").capitalize())
        self.font_o.pack(fill="x", pady=(4,0))

    # ── Units ─────────────────────────────────────────────────────────────────

    def _section_units(self, parent):
        card = self._section_card(parent, "📐 Units & Measurement")
        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(padx=16, pady=(0,16), fill="x")

        ctk.CTkLabel(inner, text="Default Unit System", font=FONTS["small"],
                     text_color=COLORS["text_dim"]).pack(anchor="w")
        self.units_var = ctk.StringVar(
            value=self.settings.get("units","metric").capitalize())
        ctk.CTkSegmentedButton(
            inner, values=["Metric","Imperial"],
            variable=self.units_var,
            fg_color=COLORS["card2"],
            selected_color=COLORS["gold"],
            selected_hover_color=COLORS["gold_light"],
            unselected_color=COLORS["card2"],
            text_color=COLORS["white"], font=FONTS["small"], width=260
        ).pack(anchor="w", pady=(4,0))

    # ── Notifications ─────────────────────────────────────────────────────────

    def _section_notifications(self, parent):
        card = self._section_card(parent, "🔔 Notifications")
        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(padx=16, pady=(0,16), fill="x")
        inner.columnconfigure((0,1), weight=1)

        ctk.CTkLabel(inner, text="Enable Notifications",
                     font=FONTS["body"], text_color=COLORS["text"]
                     ).grid(row=0, column=0, sticky="w")
        self.notif_sw = ctk.CTkSwitch(
            inner, text="",
            onvalue=True, offvalue=False,
            progress_color=COLORS["gold"],
            button_color=COLORS["gold_light"],
            button_hover_color=COLORS["gold"])
        self.notif_sw.grid(row=0, column=1, sticky="e")
        if self.settings.get("notifications", True):
            self.notif_sw.select()

        ctk.CTkLabel(inner, text="Show BMI tips on Dashboard",
                     font=FONTS["body"], text_color=COLORS["text"]
                     ).grid(row=1, column=0, sticky="w", pady=(12,0))
        self.tips_sw = ctk.CTkSwitch(
            inner, text="",
            onvalue=True, offvalue=False,
            progress_color=COLORS["gold"],
            button_color=COLORS["gold_light"],
            button_hover_color=COLORS["gold"])
        self.tips_sw.grid(row=1, column=1, sticky="e", pady=(12,0))
        if self.settings.get("show_tips", True):
            self.tips_sw.select()

    # ── Save / Reset ──────────────────────────────────────────────────────────

    def _save(self):
        name   = self.name_e.get().strip()
        gender = self.gender_o.get()
        try:
            age = int(self.age_e.get().strip())
        except ValueError:
            age = self.user.get("age", 25)

        if self.user.get("id"):
            db.update_profile(self.user["id"], name, age, gender)

        self.user["name"]   = name
        self.user["age"]    = age
        self.user["gender"] = gender

        new_settings = {
            "theme":         self.theme_var.get().lower(),
            "font_size":     self.font_o.get().lower(),
            "units":         self.units_var.get().lower(),
            "notifications": self.notif_sw.get(),
            "show_tips":     self.tips_sw.get(),
        }
        if self.user.get("id"):
            db.save_settings(self.user["id"], new_settings)

        # Apply theme live
        mode_map = {"dark":"dark","light":"light","system":"system"}
        ctk.set_appearance_mode(mode_map.get(new_settings["theme"], "light"))

        if self.on_settings_change:
            self.on_settings_change(new_settings)

        messagebox.showinfo("Saved","✅ Settings saved successfully!")

    def _reset(self):
        if messagebox.askyesno("Reset","Reset all settings to defaults?"):
            self.theme_var.set("Light")
            self.font_o.set("Medium")
            self.units_var.set("Metric")
            self.notif_sw.select()
            self.tips_sw.select()

"""
Login & Signup Screen — healthcare blue theme, Sign Up shown by default.
"""

import customtkinter as ctk
from gui.theme import COLORS, FONTS, styled_entry, primary_button, secondary_button
from utils import database as db


class LoginScreen(ctk.CTk):

    def __init__(self, on_success):
        super().__init__()
        self.on_success = on_success
        self._mode = "signup"

        self.title("BMI AI — Welcome")
        self.resizable(True, True)
        self.configure(fg_color=COLORS["bg"])

        W, H = 500, 700
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        self.geometry(f"{W}x{H}+{(sw-W)//2}+{(sh-H)//2}")
        self.minsize(420, 600)

        self._build()

    def _build(self):
        # Header
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(pady=(30,0))
        ctk.CTkLabel(hdr, text="🏥", font=("Segoe UI Emoji",52)).pack()
        ctk.CTkLabel(hdr, text="BMI AI", font=("Segoe UI",30,"bold"),
                     text_color=COLORS["gold"]).pack()
        ctk.CTkLabel(hdr, text="Your Personal Health Intelligence",
                     font=FONTS["small"], text_color=COLORS["text_dim"]).pack()

        # Tab bar
        tabs = ctk.CTkFrame(self, fg_color=COLORS["card"], corner_radius=12,
                             border_width=1, border_color=COLORS["border"])
        tabs.pack(padx=40, pady=(18,0), fill="x")
        tabs.columnconfigure((0,1), weight=1)

        self.su_tab = ctk.CTkButton(
            tabs, text="✨  Sign Up", font=FONTS["subhead"],
            corner_radius=10, height=40,
            fg_color=COLORS["gold"], hover_color=COLORS["gold_light"],
            text_color=COLORS["white"], command=self._show_signup)
        self.su_tab.grid(row=0, column=0, padx=6, pady=6, sticky="ew")

        self.si_tab = ctk.CTkButton(
            tabs, text="🔐  Sign In", font=FONTS["subhead"],
            corner_radius=10, height=40,
            fg_color="transparent", hover_color=COLORS["card2"],
            text_color=COLORS["text_dim"], command=self._show_login)
        self.si_tab.grid(row=0, column=1, padx=6, pady=6, sticky="ew")

        # Form card
        self.card = ctk.CTkFrame(self, fg_color=COLORS["card"], corner_radius=16,
                                  border_width=1, border_color=COLORS["border"])
        self.card.pack(padx=40, pady=10, fill="x")

        secondary_button(self, "👤  Continue as Guest",
                          command=self._guest, width=220).pack(pady=(4,2))
        ctk.CTkLabel(self, text="Guest mode does not save your data.",
                     font=FONTS["small"], text_color=COLORS["text_dim"]).pack()

        self._show_signup()

    # ── Tab helpers ───────────────────────────────────────────────────────────

    def _set_tab(self, active):
        if active == "signup":
            self.su_tab.configure(fg_color=COLORS["gold"], text_color=COLORS["white"])
            self.si_tab.configure(fg_color="transparent", text_color=COLORS["text_dim"])
        else:
            self.si_tab.configure(fg_color=COLORS["gold"], text_color=COLORS["white"])
            self.su_tab.configure(fg_color="transparent", text_color=COLORS["text_dim"])

    def _clear(self):
        for w in self.card.winfo_children():
            w.destroy()

    # ── Sign Up ───────────────────────────────────────────────────────────────

    def _show_signup(self):
        self._mode = "signup"
        self._set_tab("signup")
        self._clear()

        ctk.CTkLabel(self.card, text="Create Your Account 🚀",
                     font=FONTS["heading"], text_color=COLORS["gold"]
                     ).pack(pady=(18,2))
        ctk.CTkLabel(self.card, text="Fill in your details to get started",
                     font=FONTS["small"], text_color=COLORS["text_dim"]).pack()

        f = ctk.CTkFrame(self.card, fg_color="transparent")
        f.pack(padx=24, pady=10, fill="x")

        ctk.CTkLabel(f, text="Full Name", font=FONTS["small"],
                     text_color=COLORS["text_dim"]).pack(anchor="w")
        self.su_name = styled_entry(f, placeholder="e.g. Alex Johnson")
        self.su_name.pack(fill="x", pady=(2,8))

        ctk.CTkLabel(f, text="Username", font=FONTS["small"],
                     text_color=COLORS["text_dim"]).pack(anchor="w")
        self.su_user = styled_entry(f, placeholder="Choose a username")
        self.su_user.pack(fill="x", pady=(2,8))

        ctk.CTkLabel(f, text="Password", font=FONTS["small"],
                     text_color=COLORS["text_dim"]).pack(anchor="w")
        self.su_pass = styled_entry(f, placeholder="Min 6 characters", show="●")
        self.su_pass.pack(fill="x", pady=(2,8))

        row2 = ctk.CTkFrame(f, fg_color="transparent")
        row2.pack(fill="x", pady=(0,8))
        row2.columnconfigure(0, weight=1)
        row2.columnconfigure(1, weight=2)

        ctk.CTkLabel(row2, text="Age", font=FONTS["small"],
                     text_color=COLORS["text_dim"]).grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(row2, text="Gender", font=FONTS["small"],
                     text_color=COLORS["text_dim"]).grid(row=0, column=1, sticky="w", padx=(12,0))
        self.su_age = styled_entry(row2, placeholder="e.g. 25")
        self.su_age.grid(row=1, column=0, sticky="ew", pady=(2,0))
        self.su_gender = ctk.CTkOptionMenu(
            row2, values=["Male","Female","Other"],
            fg_color=COLORS["card"], button_color=COLORS["gold"],
            button_hover_color=COLORS["gold_light"],
            dropdown_fg_color=COLORS["card"],
            text_color=COLORS["text"], font=FONTS["body"],
            height=38, corner_radius=8)
        self.su_gender.grid(row=1, column=1, sticky="ew", padx=(12,0), pady=(2,0))

        self.su_err = ctk.CTkLabel(f, text="", font=FONTS["small"],
                                    text_color=COLORS["red"])
        self.su_err.pack(pady=(6,0))

        primary_button(f, "✅  Create Account", command=self._do_signup,
                        height=44, font=FONTS["heading"]).pack(fill="x", pady=(6,12))

        self.bind("<Return>", lambda e: self._do_signup())
        self.su_name.focus_set()

    # ── Sign In ───────────────────────────────────────────────────────────────

    def _show_login(self):
        self._mode = "login"
        self._set_tab("login")
        self._clear()

        ctk.CTkLabel(self.card, text="Welcome Back 👋",
                     font=FONTS["heading"], text_color=COLORS["gold"]
                     ).pack(pady=(18,2))
        ctk.CTkLabel(self.card, text="Sign in to continue your journey",
                     font=FONTS["small"], text_color=COLORS["text_dim"]).pack()

        f = ctk.CTkFrame(self.card, fg_color="transparent")
        f.pack(padx=24, pady=16, fill="x")

        ctk.CTkLabel(f, text="Username", font=FONTS["small"],
                     text_color=COLORS["text_dim"]).pack(anchor="w")
        self.li_user = styled_entry(f, placeholder="Enter your username")
        self.li_user.pack(fill="x", pady=(2,10))

        ctk.CTkLabel(f, text="Password", font=FONTS["small"],
                     text_color=COLORS["text_dim"]).pack(anchor="w")
        self.li_pass = styled_entry(f, placeholder="Enter your password", show="●")
        self.li_pass.pack(fill="x", pady=(2,6))

        self.li_err = ctk.CTkLabel(f, text="", font=FONTS["small"],
                                    text_color=COLORS["red"])
        self.li_err.pack(pady=(4,0))

        primary_button(f, "🔐  Sign In", command=self._do_login,
                        height=44, font=FONTS["heading"]).pack(fill="x", pady=(6,12))

        self.bind("<Return>", lambda e: self._do_login())
        self.li_user.focus_set()

    # ── Actions ───────────────────────────────────────────────────────────────

    def _do_signup(self):
        name     = self.su_name.get().strip()
        username = self.su_user.get().strip()
        password = self.su_pass.get()
        age_str  = self.su_age.get().strip()
        gender   = self.su_gender.get()

        if not all([name, username, password, age_str]):
            self.su_err.configure(text="⚠️  Please fill in all fields.")
            return
        if len(password) < 6:
            self.su_err.configure(text="⚠️  Password must be at least 6 characters.")
            return
        try:
            age = int(age_str)
            if not 1 <= age <= 120: raise ValueError
        except ValueError:
            self.su_err.configure(text="⚠️  Enter a valid age (1–120).")
            return

        if db.register_user(username, password, name, age, gender):
            self._launch(db.authenticate_user(username, password))
        else:
            self.su_err.configure(text="❌  Username already taken.")

    def _do_login(self):
        username = self.li_user.get().strip()
        password = self.li_pass.get()
        if not username or not password:
            self.li_err.configure(text="⚠️  Please fill in all fields.")
            return
        user = db.authenticate_user(username, password)
        if user:
            self._launch(user)
        else:
            self.li_err.configure(text="❌  Invalid username or password.")

    def _guest(self):
        self._launch({"id": 0, "name": "Guest", "age": 25, "gender": "Other"})

    def _launch(self, user):
        self.withdraw()
        self.on_success(user)
        self.destroy()

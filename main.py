"""
BMI AI — Main entry point.
Startup: Splash → Login → Main app (no voice assistant).
"""

import customtkinter as ctk
import threading, time, sys, os

sys.path.insert(0, os.path.dirname(__file__))

from gui.theme import COLORS, FONTS, configure_ctk
from utils import database as db


# ═══════════════════════════════════════════════════════════════════════════════
#  SPLASH
# ═══════════════════════════════════════════════════════════════════════════════

class SplashScreen(ctk.CTk):

    def __init__(self, on_done):
        super().__init__()
        self.on_done = on_done
        self.overrideredirect(True)
        self.configure(fg_color=COLORS["bg"])
        self.attributes("-topmost", True)

        W, H = 500, 340
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        self.geometry(f"{W}x{H}+{(sw-W)//2}+{(sh-H)//2}")
        self._build()
        self.after(150, self._animate)

    def _build(self):
        outer = ctk.CTkFrame(self, fg_color=COLORS["card"], corner_radius=20,
                              border_width=2, border_color=COLORS["gold"])
        outer.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.92, relheight=0.9)

        ctk.CTkLabel(outer, text="🏥", font=("Segoe UI Emoji",56)).pack(pady=(28,0))
        ctk.CTkLabel(outer, text="BMI AI", font=("Segoe UI",30,"bold"),
                     text_color=COLORS["gold"]).pack()
        ctk.CTkLabel(outer, text="Advanced Health Intelligence Platform",
                     font=FONTS["small"], text_color=COLORS["text_dim"]).pack()

        self.status = ctk.CTkLabel(outer, text="Initializing…",
                                    font=FONTS["small"], text_color=COLORS["neon_blue"])
        self.status.pack(pady=(16,6))

        self.bar = ctk.CTkProgressBar(outer, width=320, height=8, corner_radius=4,
                                       fg_color=COLORS["card2"],
                                       progress_color=COLORS["gold"])
        self.bar.set(0)
        self.bar.pack()
        ctk.CTkLabel(outer, text="v1.0.0", font=FONTS["small"],
                     text_color=COLORS["text_dim"]).pack(pady=(12,0))

    def _animate(self):
        steps = [(0.2,"Loading database…"),(0.45,"Initializing modules…"),
                 (0.7,"Setting up engine…"),(1.0,"Ready! ✅")]
        def run():
            for val, msg in steps:
                time.sleep(0.35)
                try:
                    self.bar.set(val)
                    self.status.configure(text=msg)
                except Exception:
                    return
            time.sleep(0.2)
            self.after(0, self._finish)
        threading.Thread(target=run, daemon=True).start()

    def _finish(self):
        self.destroy()
        self.on_done()


# ═══════════════════════════════════════════════════════════════════════════════
#  MAIN APP WINDOW
# ═══════════════════════════════════════════════════════════════════════════════

class BMIApp(ctk.CTk):

    NAV = [
        ("🏠","Dashboard",  "dashboard"),
        ("⚡","Calculator", "calculator"),
        ("🤖","Analytics",  "analytics"),
        ("📈","History",    "history"),
        ("📄","Reports",    "reports"),
        ("⚙️","Settings",   "settings"),
        ("ℹ️","About",      "about"),
    ]

    def __init__(self, user: dict):
        super().__init__()
        self.user         = user
        self._nav_btns    = {}
        self._last_insights = None

        self.title("BMI AI — Health Intelligence Platform")
        self.geometry("1140x720")
        self.minsize(900, 620)
        self.resizable(True, True)
        self.configure(fg_color=COLORS["bg"])

        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        self.geometry(f"1140x720+{(sw-1140)//2}+{(sh-720)//2}")

        self._build()
        self.navigate("dashboard")

    # ── Layout ────────────────────────────────────────────────────────────────

    def _build(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)
        self._build_topbar()
        self._build_sidebar()
        self._build_content()

    def _build_topbar(self):
        bar = ctk.CTkFrame(self, fg_color=COLORS["sidebar"], height=52,
                            corner_radius=0, border_width=0)
        bar.grid(row=0, column=0, columnspan=2, sticky="new")
        bar.grid_propagate(False)

        self.title_lbl = ctk.CTkLabel(bar, text="Dashboard",
                                       font=FONTS["heading"],
                                       text_color=COLORS["sb_text"])
        self.title_lbl.pack(side="left", padx=22, pady=14)

        self.clock_lbl = ctk.CTkLabel(bar, text="",
                                       font=FONTS["small"],
                                       text_color=COLORS["sb_text_dim"])
        self.clock_lbl.pack(side="right", padx=20)
        self._tick()

    def _build_sidebar(self):
        sb = ctk.CTkFrame(self, fg_color=COLORS["sidebar"], width=210,
                           corner_radius=0)
        sb.grid(row=1, column=0, sticky="nsew")
        sb.grid_propagate(False)

        # Logo
        logo = ctk.CTkFrame(sb, fg_color="transparent")
        logo.pack(pady=(18,6))
        ctk.CTkLabel(logo, text="🏥", font=("Segoe UI Emoji",28)).pack()
        ctk.CTkLabel(logo, text="BMI AI", font=("Segoe UI",17,"bold"),
                     text_color=COLORS["sb_text"]).pack()
        ctk.CTkLabel(logo, text="Health Intelligence",
                     font=FONTS["small"], text_color=COLORS["sb_text_dim"]).pack()

        ctk.CTkFrame(sb, height=1, fg_color=COLORS["sidebar2"]).pack(fill="x", pady=8)

        # Nav
        nav = ctk.CTkFrame(sb, fg_color="transparent")
        nav.pack(fill="x", padx=8)
        for icon, label, page in self.NAV:
            btn = ctk.CTkButton(
                nav, text=f"  {icon}  {label}", anchor="w",
                fg_color="transparent", hover_color=COLORS["sidebar2"],
                text_color=COLORS["sb_text_dim"],
                font=FONTS["body"], corner_radius=10, height=42,
                command=lambda p=page: self.navigate(p))
            btn.pack(fill="x", pady=2)
            self._nav_btns[page] = btn

        ctk.CTkFrame(sb, fg_color="transparent").pack(expand=True, fill="both")

        # User card
        uc = ctk.CTkFrame(sb, fg_color=COLORS["sidebar2"], corner_radius=10)
        uc.pack(padx=10, pady=(0,14), fill="x")
        ctk.CTkLabel(uc, text="👤", font=("Segoe UI Emoji",20)).pack(pady=(10,0))
        self.name_lbl = ctk.CTkLabel(uc, text=self.user.get("name","User"),
                                      font=FONTS["subhead"],
                                      text_color=COLORS["sb_text"])
        self.name_lbl.pack()
        ctk.CTkLabel(uc, text=self.user.get("gender",""),
                     font=FONTS["small"],
                     text_color=COLORS["sb_text_dim"]).pack()
        ctk.CTkButton(uc, text="🚪  Logout",
                       fg_color="transparent", text_color=COLORS["sb_text_dim"],
                       hover_color=COLORS["sidebar"], font=FONTS["small"],
                       height=28, command=self._logout).pack(pady=(4,10))

    def _build_content(self):
        self.content = ctk.CTkFrame(self, fg_color=COLORS["bg"], corner_radius=0)
        self.content.grid(row=1, column=1, sticky="nsew")

    # ── Navigation ────────────────────────────────────────────────────────────

    def navigate(self, page: str):
        for p, btn in self._nav_btns.items():
            if p == page:
                btn.configure(fg_color=COLORS["sidebar2"],
                               text_color=COLORS["sb_text"],
                               border_width=0)
            else:
                btn.configure(fg_color="transparent",
                               text_color=COLORS["sb_text_dim"],
                               border_width=0)

        titles = {item[2]: item[1] for item in self.NAV}
        self.title_lbl.configure(text=titles.get(page, page.capitalize()))

        for w in self.content.winfo_children():
            w.destroy()

        self._make_panel(page).pack(fill="both", expand=True)

    def _make_panel(self, page):
        if page == "dashboard":
            from gui.dashboard import DashboardPanel
            return DashboardPanel(self.content, self.user, navigate_fn=self.navigate)
        elif page == "calculator":
            from gui.calculator import CalculatorPanel
            return CalculatorPanel(self.content, self.user,
                                    on_calculated=self._on_calc)
        elif page == "analytics":
            from gui.analytics import AnalyticsPanel
            p = AnalyticsPanel(self.content, self.user)
            if self._last_insights:
                p.load_insights(self._last_insights)
            return p
        elif page == "history":
            from gui.history import HistoryPanel
            return HistoryPanel(self.content, self.user)
        elif page == "reports":
            from gui.reports import ReportsPanel
            return ReportsPanel(self.content, self.user)
        elif page == "settings":
            from gui.settings import SettingsPanel
            return SettingsPanel(self.content, self.user,
                                  on_settings_change=self._on_settings)
        elif page == "about":
            from gui.about import AboutPanel
            return AboutPanel(self.content, self.user)
        else:
            f = ctk.CTkFrame(self.content, fg_color=COLORS["bg"])
            ctk.CTkLabel(f, text=page, font=FONTS["title"],
                         text_color=COLORS["text_dim"]).pack(expand=True)
            return f

    # ── Callbacks ─────────────────────────────────────────────────────────────

    def _on_calc(self, insights):
        self._last_insights = insights

    def _on_settings(self, settings):
        self.name_lbl.configure(text=self.user.get("name","User"))

    def _logout(self):
        from tkinter import messagebox
        if messagebox.askyesno("Logout","Log out and return to sign-in screen?"):
            self.destroy()
            _start_login()

    def _tick(self):
        from datetime import datetime
        self.clock_lbl.configure(
            text="🕐 " + datetime.now().strftime("%a %b %d  %H:%M:%S"))
        self.after(1000, self._tick)


# ═══════════════════════════════════════════════════════════════════════════════
#  STARTUP
# ═══════════════════════════════════════════════════════════════════════════════

def _start_login():
    from gui.login import LoginScreen
    def on_success(user):
        app = BMIApp(user)
        app.mainloop()
    LoginScreen(on_success=on_success).mainloop()


def _start_splash():
    SplashScreen(on_done=_start_login).mainloop()


if __name__ == "__main__":
    configure_ctk()
    db.init_db()
    _start_splash()

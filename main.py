#!/usr/bin/env python3
import tkinter as tk
from tkinter import ttk

from modules.recon import ReconTab
from modules.osint import OsintTab
from modules.encoding import EncodingTab
from modules.crypto import CryptoTab
from modules.payloads import PayloadTab
from modules.rat import RatTab
from modules.stealer import StealerTab
from modules.c2 import C2Tab
from modules.phish import PhishTab
from modules.keylogger import KeyloggerTab
from modules.web import WebTab
from modules.ddos import DdosTab
from modules.network import NetworkTab
from modules.loot import LootTab
from modules.replay import ReplayTab
from modules.jwt_tool import JwtTab
from modules.spray import SprayTab
from modules.ad import AdTab
from modules.evasion import EvasionTab
from modules.dnsexfil import DnsExfilTab

APP_NAME = "ncvq Red Team Kit"

BG = "#101114"       # content background
PANEL = "#17191e"    # sidebar
FG = "#e3e6ec"       # primary text
MUTED = "#7d828c"    # secondary text
ACCENT = "#7aa2f7"   # active / focus
CONSOLE = "#0b0c0f"  # output + input consoles
FIELD = "#20232b"    # entry / combobox fields
HOVER = "#23262e"    # nav + button hover
BORDER = "#2b2e36"   # field + separator borders

TOOLS = {
    "Recon & Scan": ReconTab,
    "OSINT": OsintTab,
    "Web Recon": WebTab,
    "Network Tools": NetworkTab,
    "Reverse Shells": PayloadTab,
    "RAT Builder": RatTab,
    "C2 Profiles": C2Tab,
    "JWT Tool": JwtTab,
    "AD Attacks": AdTab,
    "Phishing Kit": PhishTab,
    "Cookie Stealer": StealerTab,
    "Keylogger": KeyloggerTab,
    "Hashing & Cracks": CryptoTab,
    "Password Sprayer": SprayTab,
    "Obfuscation & AMSI": EvasionTab,
    "DNS Exfil": DnsExfilTab,
    "Load Tester": DdosTab,
    "Loot Receiver": LootTab,
    "Session Replay": ReplayTab,
    "Encoding": EncodingTab,
}

NAV = [
    ("RECON", ["Recon & Scan", "OSINT", "Web Recon", "Network Tools"]),
    ("EXPLOIT", ["Reverse Shells", "RAT Builder", "C2 Profiles",
                 "JWT Tool", "AD Attacks"]),
    ("CREDENTIALS", ["Phishing Kit", "Cookie Stealer", "Keylogger",
                     "Hashing & Cracks", "Password Sprayer"]),
    ("EVASION", ["Obfuscation & AMSI", "DNS Exfil"]),
    ("OPERATE", ["Load Tester", "Loot Receiver", "Session Replay"]),
    ("UTILITY", ["Encoding"]),
]


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_NAME)
        self.geometry("1240x820")
        self.minsize(1000, 640)

        self._style()
        self._theme_text()
        self.nav_buttons: dict[str, ttk.Button] = {}
        self.frames: dict[str, ttk.Frame] = {}

        body = ttk.Frame(self)
        body.pack(fill="both", expand=True)

        self.sidebar = ttk.Frame(body, width=214, style="Side.TFrame")
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        self.canvas = tk.Canvas(self.sidebar, bg=PANEL, highlightthickness=0, bd=0)
        self.canvas.pack(side="left", fill="both", expand=True)
        vsb = ttk.Scrollbar(self.sidebar, orient="vertical", command=self.canvas.yview)
        vsb.pack(side="right", fill="y")
        self.canvas.configure(yscrollcommand=vsb.set)

        inner = ttk.Frame(self.canvas, style="Side.TFrame")
        self._nav_win = self.canvas.create_window((0, 0), window=inner, anchor="nw")
        inner.bind("<Configure>",
                   lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>",
                         lambda e: self.canvas.itemconfigure(self._nav_win, width=e.width))

        self.content = ttk.Frame(body, style="Content.TFrame")
        self.content.pack(side="left", fill="both", expand=True)
        self.content.grid_rowconfigure(0, weight=1)
        self.content.grid_columnconfigure(0, weight=1)

        for name, cls in TOOLS.items():
            frame = cls(self.content)
            frame.grid(row=0, column=0, sticky="nsew")
            self.frames[name] = frame

        self._build_nav(inner)
        self._bind_wheel()

        status = ttk.Frame(self, padding=(10, 4))
        status.pack(fill="x", side="bottom")
        ttk.Label(status, text="ready", style="Sub.TLabel").pack(side="left")
        ttk.Label(status, text="authorized targets only",
                  style="Sub.TLabel").pack(side="right")

        self.show("Recon & Scan")

    def _build_nav(self, parent):
        ttk.Label(parent, text="ncvq", style="Brand.TLabel").pack(
            anchor="w", padx=16, pady=(16, 0))
        ttk.Label(parent, text="RED TEAM KIT", style="Kicker.TLabel").pack(
            anchor="w", padx=16, pady=(0, 8))
        ttk.Separator(parent, orient="horizontal").pack(fill="x", padx=12, pady=(0, 4))

        for group, names in NAV:
            ttk.Label(parent, text=group, style="Group.TLabel").pack(
                anchor="w", padx=18, pady=(10, 2))
            for name in names:
                b = ttk.Button(parent, text=name, style="Nav.TButton",
                               command=lambda n=name: self.show(n))
                b.pack(fill="x", padx=10, pady=1)
                self.nav_buttons[name] = b
        ttk.Frame(parent, height=12, style="Side.TFrame").pack()

    def _bind_wheel(self):
        def on_wheel(e):
            px, py = self.winfo_pointerxy()
            ox, oy = self.sidebar.winfo_rootx(), self.sidebar.winfo_rooty()
            inside = (ox <= px <= ox + self.sidebar.winfo_width()
                      and oy <= py <= oy + self.sidebar.winfo_height())
            if not inside:
                return
            num = getattr(e, "num", None)
            if num == 4:
                delta = -1
            elif num == 5:
                delta = 1
            else:
                delta = -1 if getattr(e, "delta", 0) > 0 else 1
            self.canvas.yview_scroll(delta, "units")

        self.bind_all("<MouseWheel>", on_wheel)
        self.bind_all("<Button-4>", on_wheel)
        self.bind_all("<Button-5>", on_wheel)

    def show(self, name: str):
        self.frames[name].tkraise()
        for n, b in self.nav_buttons.items():
            b.configure(style="NavActive.TButton" if n == name else "Nav.TButton")

    def _theme_text(self):
        # Theme every tk.Text / ScrolledText console in one place, so modules
        # and BaseTab stay untouched and new consoles inherit the dark look.
        for opt, val in (
            ("background", CONSOLE), ("foreground", FG),
            ("insertBackground", ACCENT), ("selectBackground", "#2d3a5e"),
            ("selectForeground", FG), ("relief", "flat"),
            ("borderWidth", "0"), ("highlightThickness", "0"),
            ("padX", "10"), ("padY", "8"),
        ):
            self.option_add(f"*Text.{opt}", val)

    def _style(self):
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        self.configure(bg=BG)

        style.configure(".", background=BG, foreground=FG, fieldbackground=FIELD)
        style.configure("TFrame", background=BG)
        style.configure("Side.TFrame", background=PANEL)
        style.configure("Content.TFrame", background=BG)
        style.configure("TLabel", background=BG, foreground=FG)
        style.configure("Sub.TLabel", background=PANEL, foreground=MUTED)
        style.configure("Desc.TLabel", background=BG, foreground=MUTED,
                        font=("sans", 9, "italic"))
        style.configure("Brand.TLabel", background=PANEL, foreground=ACCENT,
                        font=("sans", 17, "bold"))
        style.configure("Kicker.TLabel", background=PANEL, foreground=MUTED,
                        font=("sans", 8, "bold"))
        style.configure("Group.TLabel", background=PANEL, foreground="#5f6672",
                        font=("sans", 8, "bold"))
        style.configure("TSeparator", background=BORDER)

        style.configure("Nav.TButton", background=PANEL, foreground=MUTED,
                        borderwidth=0, anchor="w", padding=(14, 7), font=("sans", 9))
        style.map("Nav.TButton", background=[("active", HOVER)],
                  foreground=[("active", FG)])
        style.configure("NavActive.TButton", background=ACCENT, foreground="#0b0d10",
                        borderwidth=0, anchor="w", padding=(14, 7),
                        font=("sans", 9, "bold"))
        style.map("NavActive.TButton", background=[("active", ACCENT)],
                  foreground=[("active", "#0b0d10")])

        style.configure("TButton", background=FIELD, foreground=FG,
                        borderwidth=0, padding=(10, 5))
        style.map("TButton", background=[("active", ACCENT)],
                  foreground=[("active", "#0b0d10")])
        style.configure("TEntry", fieldbackground=FIELD, foreground=FG,
                        insertcolor=ACCENT, borderwidth=1, bordercolor=BORDER,
                        padding=4)
        style.map("TEntry", bordercolor=[("focus", ACCENT)])
        style.configure("TCombobox", fieldbackground=FIELD, foreground=FG,
                        borderwidth=1, bordercolor=BORDER, arrowcolor=MUTED)
        style.map("TCombobox", bordercolor=[("focus", ACCENT)])
        style.configure("TCheckbutton", background=BG, foreground=FG)
        style.map("TCheckbutton", background=[("active", BG)])
        style.configure("TScrollbar", background=FIELD, troughcolor=PANEL,
                        borderwidth=0, arrowcolor=MUTED)
        style.map("TScrollbar", background=[("active", HOVER)])
        style.configure("TNotebook", background=BG, borderwidth=0)
        style.configure("TNotebook.Tab", background=PANEL, foreground=MUTED,
                        padding=(12, 6), borderwidth=0)
        style.map("TNotebook.Tab", background=[("selected", BG)],
                  foreground=[("selected", FG)])


if __name__ == "__main__":
    App().mainloop()

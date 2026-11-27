"""Shared helpers: threading, output console, parsing."""

import threading
import queue
import tkinter as tk
from tkinter import ttk, scrolledtext
from urllib.parse import urlsplit

from guides import GUIDES

GUIDE_BG = "#101114"
GUIDE_PANEL = "#17191e"
GUIDE_FG = "#e3e6ec"
GUIDE_MUTED = "#8b919c"
GUIDE_ACCENT = "#7aa2f7"


def parse_ports(spec: str) -> list[int]:
    """Parse '80,443,8000-8100' into a sorted list of ints."""
    ports: set[int] = set()
    for chunk in spec.split(","):
        chunk = chunk.strip()
        if not chunk:
            continue
        if "-" in chunk:
            lo, hi = chunk.split("-", 1)
            lo, hi = int(lo), int(hi)
            if lo > hi:
                lo, hi = hi, lo
            ports.update(range(lo, hi + 1))
        else:
            ports.add(int(chunk))
    return sorted(p for p in ports if 0 < p < 65536)


def normalize_host(value: str) -> str:
    """Turn a pasted URL or host:port into a bare hostname.

    Accepts 'https://host/#frag', 'host/path', 'user@host:443', 'host:8080'
    and plain hosts/IPs. IPv6 in brackets is preserved.
    """
    v = value.strip()
    if not v:
        return ""
    if "://" in v:
        return (urlsplit(v).hostname or "").strip().strip(".")
    v = v.split("/", 1)[0].split("?", 1)[0].split("#", 1)[0]
    if "@" in v:
        v = v.rsplit("@", 1)[1]
    if v.startswith("[") and "]" in v:
        v = v[1:v.index("]")]
    elif v.count(":") == 1:
        v = v.split(":", 1)[0]
    return v.strip().strip(".")


class BaseTab(ttk.Frame):
    """A tab with a control row on top and a shared scrolling console."""

    def __init__(self, parent, title: str, description: str = ""):
        super().__init__(parent, padding=8)
        self.title = title
        self._queue: queue.Queue[str] = queue.Queue()
        self._guide = GUIDES.get(title)

        if self._guide:
            bar = ttk.Frame(self)
            bar.pack(fill="x", pady=(0, 6))
            ttk.Button(bar, text="Guide", command=self.show_guide).pack(side="right")
            ttk.Label(bar, text="step-by-step + what each term does",
                      style="Desc.TLabel").pack(side="right", padx=(0, 10))

        if description:
            desc = ttk.Label(
                self, text=description, style="Desc.TLabel",
                wraplength=900, justify="left",
            )
            desc.pack(fill="x", pady=(0, 8))

        self.controls = ttk.Frame(self)
        self.controls.pack(fill="x", pady=(0, 8))

        self.output = scrolledtext.ScrolledText(
            self, wrap="word", height=16, font=("monospace", 10)
        )
        self.output.pack(fill="both", expand=True)
        self.input = None

        self._pump()

    def show_guide(self) -> None:
        """Open a read-only window with the step-by-step guide and term glossary."""
        guide = self._guide
        if not guide:
            return

        win = tk.Toplevel(self)
        win.title(f"{guide.get('title', self.title)} - Guide")
        win.geometry("760x680")
        win.minsize(560, 420)
        win.configure(bg=GUIDE_BG)

        head = tk.Frame(win, bg=GUIDE_PANEL)
        head.pack(fill="x")
        tk.Label(head, text=guide.get("title", self.title), bg=GUIDE_PANEL,
                 fg=GUIDE_ACCENT, font=("sans", 14, "bold"),
                 anchor="w", padx=14, pady=10).pack(side="left")
        tk.Label(head, text="guide", bg=GUIDE_PANEL, fg=GUIDE_MUTED,
                 font=("sans", 9, "italic"), padx=14).pack(side="right")

        body = scrolledtext.ScrolledText(
            win, wrap="word", bg=GUIDE_BG, fg=GUIDE_FG,
            insertbackground=GUIDE_ACCENT, relief="flat", borderwidth=0,
            padx=18, pady=14, font=("sans", 10),
        )
        body.pack(fill="both", expand=True)

        body.tag_configure("summary", foreground=GUIDE_MUTED,
                           font=("sans", 10, "italic"), spacing3=12)
        body.tag_configure("h2", foreground=GUIDE_ACCENT,
                           font=("sans", 11, "bold"), spacing1=16, spacing3=8)
        body.tag_configure("step", lmargin1=6, lmargin2=24, spacing3=5)
        body.tag_configure("term", foreground=GUIDE_FG,
                           font=("monospace", 10, "bold"), spacing1=8)
        body.tag_configure("meaning", foreground=GUIDE_MUTED,
                           lmargin1=6, lmargin2=22, spacing3=3)

        body.insert("end", guide.get("summary", "") + "\n", "summary")

        body.insert("end", "HOW TO USE\n", "h2")
        for i, step in enumerate(guide.get("steps", []), 1):
            body.insert("end", f"{i}.  {step}\n", "step")

        body.insert("end", "TERMS & CONTROLS\n", "h2")
        for term, meaning in guide.get("terms", []):
            body.insert("end", f"{term}\n", "term")
            body.insert("end", f"    {meaning}\n", "meaning")

        body.configure(state="disabled")
        body.see("1.0")

        foot = tk.Frame(win, bg=GUIDE_BG)
        foot.pack(fill="x", padx=14, pady=10)
        ttk.Button(foot, text="Close", command=win.destroy).pack(side="right")

    def add_input(self, height: int = 6):
        """Insert a text box between the controls and the output console."""
        self.input = scrolledtext.ScrolledText(
            self, wrap="word", height=height, font=("monospace", 10)
        )
        self.input.pack(fill="x", pady=(0, 6), before=self.output)
        return self.input

    def get_input(self) -> str:
        if self.input is None:
            return ""
        return self.input.get("1.0", "end").rstrip("\n")

    def log(self, text: str) -> None:
        self._queue.put(text if text.endswith("\n") else text + "\n")

    def clear(self) -> None:
        self._queue.put("\x00CLEAR\x00")

    def _pump(self) -> None:
        try:
            while True:
                item = self._queue.get_nowait()
                if item == "\x00CLEAR\x00":
                    self.output.delete("1.0", "end")
                else:
                    self.output.insert("end", item)
                    self.output.see("end")
        except queue.Empty:
            pass
        self.after(80, self._pump)

    def run_bg(self, fn, *args) -> None:
        threading.Thread(target=fn, args=args, daemon=True).start()

    def button(self, text: str, command) -> ttk.Button:
        b = ttk.Button(self.controls, text=text, command=command)
        b.pack(side="left", padx=(0, 6))
        return b

    def label(self, text: str) -> ttk.Label:
        lbl = ttk.Label(self.controls, text=text)
        lbl.pack(side="left", padx=(6, 4))
        return lbl

    def entry(self, width: int = 18) -> ttk.Entry:
        e = ttk.Entry(self.controls, width=width)
        e.pack(side="left", padx=(0, 6))
        return e

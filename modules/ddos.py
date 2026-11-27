"""HTTP stress tester: concurrent request flood with rate reporting.

Use only against systems you own or are authorized to test.
"""

import threading
import time
import urllib.request
import urllib.error
from tkinter import ttk

from utils import BaseTab

MAX_THREADS = 500


class DdosTab(BaseTab):
    def __init__(self, parent):
        super().__init__(parent, "Stress",
                         "HTTP load / stress tester with live requests-per-second. "
                         "Only run against systems you are authorized to test.")

        self.label("url")
        self.url = self.entry(34)
        self.url.insert(0, "http://127.0.0.1:8000")
        self.label("threads")
        self.threads = self.entry(6)
        self.threads.insert(0, "100")
        self.label("secs")
        self.duration = self.entry(6)
        self.duration.insert(0, "10")
        self.label("method")
        self.method = ttk.Combobox(self.controls, values=["GET", "POST", "HEAD"],
                                   width=7, state="readonly")
        self.method.set("GET")
        self.method.pack(side="left", padx=(0, 6))

        self.button("Start Flood", self.do_start)
        self.button("Clear", self.clear)

        self.log("[stress] authorized targets only. caps at "
                 f"{MAX_THREADS} threads. reports live rps.")

    def do_start(self):
        url = self.url.get().strip()
        if not url.startswith(("http://", "https://")):
            self.log("[!] url must start with http:// or https://")
            return
        try:
            n = min(int(self.threads.get()), MAX_THREADS)
            secs = max(1, int(self.duration.get()))
        except ValueError:
            self.log("[!] threads and secs must be numbers")
            return
        self.log(f"[*] flooding {url} | {n} threads | {secs}s | {self.method.get()}")
        self.run_bg(self._flood, url, n, secs, self.method.get())

    def _flood(self, url: str, n: int, secs: int, method: str):
        stop_at = time.time() + secs
        count = 0
        errors = 0
        lock = threading.Lock()

        def worker():
            nonlocal count, errors
            while time.time() < stop_at:
                req = urllib.request.Request(
                    url, method=method,
                    headers={"User-Agent": "Mozilla/5.0", "Cache-Control": "no-cache"},
                )
                try:
                    with urllib.request.urlopen(req, timeout=4) as r:
                        r.read(512)
                    with lock:
                        count += 1
                except Exception:
                    with lock:
                        errors += 1

        threads = [threading.Thread(target=worker, daemon=True) for _ in range(n)]
        start = time.time()
        for t in threads:
            t.start()

        # live rps reporting
        last = 0
        while time.time() < stop_at:
            time.sleep(1)
            elapsed = time.time() - start
            with lock:
                cur = count
            rps = (cur - last) / max(1e-9, 1)
            last = cur
            self.log(f"[*] t+{elapsed:4.1f}s  total={cur}  ~{rps:.0f} req/s  err={errors}")

        for t in threads:
            t.join()
        elapsed = time.time() - start
        self.log(f"[+] done. {count} ok / {errors} err in {elapsed:.1f}s "
                 f"=> {count / elapsed:.0f} req/s avg")

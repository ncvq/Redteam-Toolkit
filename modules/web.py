"""Web: header grabbing, robots.txt, directory brute force."""

import urllib.request
import urllib.error
import urllib.parse
import queue
import threading

from utils import BaseTab

BUILTIN_DIRS = """admin
login
dashboard
api
backup
config
uploads
images
css
js
robots.txt
sitemap.xml
.git
.env
wp-admin
server-status
phpmyadmin
console
debug
test
dev
private
secret
backup.zip
db.sql
"""


class WebTab(BaseTab):
    def __init__(self, parent):
        super().__init__(parent, "Web",
                         "Inspect a web target: response headers, robots.txt, and "
                         "directory brute force with a builtin or custom wordlist.")

        self.url = self.entry(38)
        self.url.insert(0, "http://example.com")
        self.label("wordlist")
        self.wordlist = self.entry(20)

        self.button("Headers", self.do_headers)
        self.button("Robots", self.do_robots)
        self.button("Dir Brute", self.do_dirs)
        self.button("Clear", self.clear)

        self.log("[web] set a URL. optional wordlist path, else builtin list.")

    def _base(self) -> str | None:
        u = self.url.get().strip()
        if not u:
            self.log("[!] no url")
            return None
        if not u.startswith(("http://", "https://")):
            u = "http://" + u
        return u

    def _fetch(self, url: str, method: str = "GET"):
        req = urllib.request.Request(url, method=method,
                                     headers={"User-Agent": "Mozilla/5.0"})
        return urllib.request.urlopen(req, timeout=8)

    # -- headers ------------------------------------------------------------
    def do_headers(self):
        base = self._base()
        if not base:
            return
        self.run_bg(self._headers, base)

    def _headers(self, base: str):
        try:
            with self._fetch(base, "HEAD") as r:
                self.log(f"[+] {base} -> {r.status} {r.reason}")
                for k, v in r.headers.items():
                    self.log(f"    {k}: {v}")
        except urllib.error.HTTPError as e:
            self.log(f"[+] {base} -> {e.code} {e.reason}")
            for k, v in e.headers.items():
                self.log(f"    {k}: {v}")
        except Exception as e:
            self.log(f"[!] {e}")

    # -- robots -------------------------------------------------------------
    def do_robots(self):
        base = self._base()
        if not base:
            return
        self.run_bg(self._robots, base)

    def _robots(self, base: str):
        target = urllib.parse.urljoin(base, "/robots.txt")
        try:
            with self._fetch(target) as r:
                self.log(f"[+] {target} -> {r.status}")
                self.log(r.read().decode(errors="replace"))
        except Exception as e:
            self.log(f"[!] {e}")

    # -- dir brute ----------------------------------------------------------
    def do_dirs(self):
        base = self._base()
        if not base:
            return
        path = self.wordlist.get().strip()
        if path:
            try:
                with open(path, "r", errors="replace") as f:
                    words = [w.strip() for w in f if w.strip()]
            except OSError as e:
                self.log(f"[!] {e}")
                return
        else:
            words = [w.strip() for w in BUILTIN_DIRS.splitlines() if w.strip()]
        self.log(f"[*] brute forcing {len(words)} paths on {base}")
        self.run_bg(self._dirs, base, words)

    def _dirs(self, base: str, words: list[str]):
        hits = []

        def worker(word: str):
            target = urllib.parse.urljoin(base + "/", word)
            try:
                with self._fetch(target) as r:
                    if r.status < 400:
                        hits.append((r.status, target))
                        self.log(f"[+] {r.status} {target}")
            except urllib.error.HTTPError as e:
                if e.code not in (404, 403):
                    self.log(f"[{e.code}] {target}")
            except Exception:
                pass

        q: queue.Queue[str] = queue.Queue()
        for w in words:
            q.put(w)

        def drain():
            while True:
                try:
                    worker(q.get_nowait())
                except queue.Empty:
                    return

        threads = [threading.Thread(target=drain, daemon=True) for _ in range(20)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self.log(f"[*] done. {len(hits)} hits.")

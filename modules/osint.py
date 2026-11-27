"""OSINT: Shodan, IP geolocation, DNS, breach lookup, Google dorks."""

import json
import socket
import subprocess
import urllib.request
import urllib.parse
import urllib.error
from tkinter import ttk

from utils import BaseTab


def fetch_json(url: str, headers: dict | None = None):
    req = urllib.request.Request(url, headers=headers or {"User-Agent": "osint"})
    with urllib.request.urlopen(req, timeout=12) as r:
        return json.loads(r.read().decode(errors="replace"))


class OsintTab(BaseTab):
    def __init__(self, parent):
        super().__init__(parent, "OSINT",
                         "Passive intelligence from public sources: Shodan, IP "
                         "geolocation, DNS records, breach data and Google dorks. "
                         "No packets touch the target.")

        self.label("api key")
        self.apikey = self.entry(30)
        self.label("query / ip / domain")
        self.target = self.entry(28)
        self.target.insert(0, "example.com")

        row2 = ttk.Frame(self)
        row2.pack(fill="x", pady=(0, 8), before=self.output)
        self.row2 = row2

        for text, cmd in [
            ("Shodan Search", self.do_shodan),
            ("Shodan Host", self.do_shodan_host),
            ("IP Geo", self.do_geo),
            ("DNS", self.do_dns),
            ("Breaches", self.do_hibp),
            ("Dorks", self.do_dorks),
            ("Clear", self.clear),
        ]:
            ttk.Button(row2, text=text, command=cmd).pack(side="left", padx=(0, 6))

        self.log("[osint] shodan/hibp need an api key. ip geo and dns are free.")

    def _t(self) -> str:
        return self.target.get().strip()

    def _key(self) -> str:
        return self.apikey.get().strip()

    # -- shodan -------------------------------------------------------------
    def do_shodan(self):
        q = self._t()
        key = self._key()
        if not (q and key):
            self.log("[!] need a query and a shodan api key")
            return
        self.run_bg(self._shodan, key, q)

    def _shodan(self, key: str, query: str):
        url = ("https://api.shodan.io/shodan/host/search?"
               + urllib.parse.urlencode({"key": key, "query": query}))
        try:
            data = fetch_json(url)
            self.log(f"[+] total results: {data.get('total')}")
            for m in data.get("matches", [])[:25]:
                loc = m.get("location", {})
                self.log(
                    f"[+] {m.get('ip_str')}:{m.get('port')} "
                    f"{m.get('org', '?')} | {loc.get('country_name', '?')} "
                    f"| {m.get('product', '')}"
                )
                if m.get("data"):
                    self.log("    " + m["data"].strip().splitlines()[0][:120])
        except urllib.error.HTTPError as e:
            self.log(f"[!] shodan http {e.code}: {e.read().decode(errors='replace')[:200]}")
        except Exception as e:
            self.log(f"[!] {e}")

    def do_shodan_host(self):
        ip = self._t()
        key = self._key()
        if not (ip and key):
            self.log("[!] need an ip and a shodan api key")
            return
        self.run_bg(self._shodan_host, key, ip)

    def _shodan_host(self, key: str, ip: str):
        url = f"https://api.shodan.io/shodan/host/{ip}?" + urllib.parse.urlencode({"key": key})
        try:
            d = fetch_json(url)
            for k in ("ip_str", "org", "isp", "os", "country_name", "city"):
                self.log(f"[+] {k}: {d.get(k)}")
            self.log(f"[+] ports: {d.get('ports')}")
            for v in d.get("vulns", {}):
                self.log(f"[vuln] {v}")
            for item in d.get("data", []):
                self.log(f"[+] {item.get('port')}/{item.get('transport')} "
                         f"{item.get('product', '')} {item.get('version', '')}")
        except urllib.error.HTTPError as e:
            self.log(f"[!] http {e.code}")
        except Exception as e:
            self.log(f"[!] {e}")

    # -- ip geo -------------------------------------------------------------
    def do_geo(self):
        ip = self._t()
        if not ip:
            self.log("[!] no ip")
            return
        self.run_bg(self._geo, ip)

    def _geo(self, ip: str):
        try:
            d = fetch_json(f"http://ip-api.com/json/{ip}")
            if d.get("status") != "success":
                self.log(f"[!] {d.get('message')}")
                return
            for k in ("query", "country", "regionName", "city", "zip",
                      "lat", "lon", "isp", "org", "as", "timezone"):
                self.log(f"[+] {k}: {d.get(k)}")
        except Exception as e:
            self.log(f"[!] {e}")

    # -- dns ----------------------------------------------------------------
    def do_dns(self):
        dom = self._t()
        if not dom:
            self.log("[!] no domain")
            return
        self.run_bg(self._dns, dom)

    def _dns(self, dom: str):
        try:
            _, _, addrs = socket.gethostbyname_ex(dom)
            for a in addrs:
                self.log(f"[A] {a}")
        except socket.gaierror as e:
            self.log(f"[!] {e}")
        for rtype in ("MX", "TXT", "NS", "CNAME", "SOA"):
            try:
                r = subprocess.run(["dig", "+short", rtype, dom],
                                   capture_output=True, text=True, timeout=8)
                out = r.stdout.strip()
                if out:
                    for line in out.splitlines():
                        self.log(f"[{rtype}] {line}")
            except (FileNotFoundError, subprocess.TimeoutExpired):
                break

    # -- breaches -----------------------------------------------------------
    def do_hibp(self):
        email = self._t()
        key = self._key()
        if not (email and key):
            self.log("[!] need an email and an hibp api key")
            return
        self.run_bg(self._hibp, email, key)

    def _hibp(self, email: str, key: str):
        url = ("https://haveibeenpwned.com/api/v3/breachedaccount/"
               + urllib.parse.quote(email) + "?truncateResponse=false")
        try:
            data = fetch_json(url, {"hibp-api-key": key, "User-Agent": "osint"})
            self.log(f"[+] {email} found in {len(data)} breaches:")
            for b in data:
                self.log(f"[breach] {b.get('Name')} ({b.get('BreachDate')}) "
                         f"classes={b.get('DataClasses')}")
        except urllib.error.HTTPError as e:
            self.log("[+] no breaches" if e.code == 404 else f"[!] http {e.code}")
        except Exception as e:
            self.log(f"[!] {e}")

    # -- google dorks -------------------------------------------------------
    def do_dorks(self):
        dom = self._t() or "example.com"
        dorks = [
            f"site:{dom}",
            f"site:{dom} filetype:pdf",
            f"site:{dom} filetype:xlsx OR filetype:csv",
            f"site:{dom} inurl:admin",
            f"site:{dom} inurl:login",
            f"site:{dom} ext:sql",
            f"site:{dom} intitle:index.of",
            f"site:{dom} intext:password",
            f"site:{dom} -www",
            f'site:pastebin.com "{dom}"',
            f'"{dom}" api_key OR apikey OR token',
            f"site:{dom} inurl:backup OR inurl:bak",
        ]
        self.log(f"[+] google dorks for {dom}:")
        for d in dorks:
            self.log(f"    {d}")
        self.log("[*] paste these into google / the target's search.")

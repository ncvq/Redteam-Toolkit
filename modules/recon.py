"""Recon: port scanning, DNS, whois, subdomain brute force."""

import socket
import queue
import threading
from tkinter import ttk

from utils import BaseTab, parse_ports, normalize_host

BUILTIN_SUBDOMAINS = """www
mail
ftp
webmail
smtp
pop
ns1
ns2
dev
test
staging
api
admin
portal
vpn
remote
git
blog
shop
cdn
app
m
support
help
status
"""


class ReconTab(BaseTab):
    def __init__(self, parent):
        super().__init__(parent, "Recon",
                         "Port scanning, DNS, WHOIS and subdomain brute force "
                         "against a single target. Paste a bare host, IP, host:port "
                         "or a full URL — the scheme, path, query and #fragment are "
                         "stripped automatically. Start here to map what is exposed.")

        self.target = self.entry(24)
        self.target.insert(0, "example.com")
        self.ports = self.entry(16)
        self.ports.insert(0, "21,22,23,25,53,80,110,143,443,445,3306,3389,8080")

        self.button("Port Scan", self.do_portscan)
        self.button("DNS", self.do_dns)
        self.button("Whois", self.do_whois)
        self.button("Subdomains", self.do_subdomains)
        self.button("Clear", self.clear)

        self.log("[recon] ready. target field drives every action.")

    # -- helpers ------------------------------------------------------------
    def _host(self) -> str | None:
        raw = self.target.get().strip()
        if not raw:
            self.log("[!] no target set")
            return None
        h = normalize_host(raw)
        if not h:
            self.log(f"[!] could not read a host from {raw!r}")
            return None
        if h != raw:
            self.log(f"[*] target normalized: {raw} -> {h}")
        return h

    # -- port scan ----------------------------------------------------------
    def do_portscan(self):
        host = self._host()
        if not host:
            return
        try:
            ports = parse_ports(self.ports.get())
        except ValueError:
            self.log("[!] bad port spec")
            return
        self.log(f"[*] scanning {host} ({len(ports)} ports)")
        self.run_bg(self._scan, host, ports)

    def _scan(self, host: str, ports: list[int]):
        try:
            ip = socket.gethostbyname(host)
        except socket.gaierror:
            self.log(f"[!] cannot resolve {host}")
            return
        self.log(f"[*] {host} -> {ip}")
        open_ports = []
        lock = threading.Lock()

        def worker(port: int):
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(0.6)
            try:
                if s.connect_ex((ip, port)) == 0:
                    with lock:
                        open_ports.append(port)
                        self.log(f"[+] {port}/tcp open")
            finally:
                s.close()

        q: queue.Queue[int] = queue.Queue()
        for p in ports:
            q.put(p)

        def drain():
            while True:
                try:
                    worker(q.get_nowait())
                except queue.Empty:
                    return

        threads = [threading.Thread(target=drain, daemon=True) for _ in range(200)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self.log(f"[*] done. {len(open_ports)} open: {sorted(open_ports)}")

    # -- dns ----------------------------------------------------------------
    def do_dns(self):
        host = self._host()
        if not host:
            return
        self.run_bg(self._dns, host)

    def _dns(self, host: str):
        try:
            name, aliases, addrs = socket.gethostbyname_ex(host)
            self.log(f"[+] canonical: {name}")
            if aliases:
                self.log(f"[+] aliases:   {', '.join(aliases)}")
            for a in addrs:
                self.log(f"[+] A:         {a}")
        except socket.gaierror as e:
            self.log(f"[!] dns error: {e}")
        try:
            infos = socket.getaddrinfo(host, None)
            v6 = sorted({i[4][0] for i in infos if i[0] == socket.AF_INET6})
            for a in v6:
                self.log(f"[+] AAAA:      {a}")
        except socket.gaierror:
            pass

    # -- whois --------------------------------------------------------------
    def do_whois(self):
        host = self._host()
        if not host:
            return
        self.run_bg(self._whois, host)

    def _whois(self, host: str):
        # ask IANA for the authoritative whois server, then query it
        def query(server: str, q: str) -> str:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(8)
            try:
                s.connect((server, 43))
                s.sendall((q + "\r\n").encode())
                data = b""
                while True:
                    chunk = s.recv(4096)
                    if not chunk:
                        break
                    data += chunk
                return data.decode(errors="replace")
            finally:
                s.close()

        try:
            iana = query("whois.iana.org", host)
            server = None
            for line in iana.splitlines():
                if line.lower().startswith("refer:"):
                    server = line.split(":", 1)[1].strip()
                    break
            if server:
                self.log(f"[*] querying {server}")
                self.log(query(server, host))
            else:
                self.log(iana)
        except Exception as e:
            self.log(f"[!] whois failed: {e}")

    # -- subdomains ---------------------------------------------------------
    def do_subdomains(self):
        host = self._host()
        if not host:
            return
        words = [w.strip() for w in BUILTIN_SUBDOMAINS.splitlines() if w.strip()]
        self.log(f"[*] brute forcing {len(words)} subdomains of {host}")
        self.run_bg(self._subdomains, host, words)

    def _subdomains(self, host: str, words: list[str]):
        found = []

        def worker(sub: str):
            full = f"{sub}.{host}"
            try:
                ip = socket.gethostbyname(full)
                found.append(full)
                self.log(f"[+] {full} -> {ip}")
            except socket.gaierror:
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

        threads = [threading.Thread(target=drain, daemon=True) for _ in range(40)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self.log(f"[*] done. {len(found)} found.")

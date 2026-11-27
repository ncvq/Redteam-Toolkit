"""Network: ping sweep, banner grab, traceroute."""

import subprocess
import socket
import queue
import threading

from utils import BaseTab, normalize_host


class NetworkTab(BaseTab):
    def __init__(self, parent):
        super().__init__(parent, "Network",
                         "Ping sweep a /24, grab service banners, and traceroute. "
                         "Quick view of what is alive on a network.")

        self.label("subnet/host")
        self.target = self.entry(22)
        self.target.insert(0, "192.168.1")
        self.label("port")
        self.port = self.entry(6)
        self.port.insert(0, "22")

        self.button("Ping Sweep", self.do_ping)
        self.button("Banner Grab", self.do_banner)
        self.button("Traceroute", self.do_trace)
        self.button("Clear", self.clear)

        self.log("[network] sweep a /24 (enter prefix), grab banners, trace routes.")

    # -- ping sweep ---------------------------------------------------------
    def do_ping(self):
        prefix = self.target.get().strip().rstrip(".")
        if not prefix:
            self.log("[!] no target")
            return
        self.log(f"[*] sweeping {prefix}.0/24")
        self.run_bg(self._ping, prefix)

    def _ping(self, prefix: str):
        alive = []

        def worker(octet: int):
            ip = f"{prefix}.{octet}"
            try:
                r = subprocess.run(
                    ["ping", "-c", "1", "-W", "1", ip],
                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                    timeout=2,
                )
                if r.returncode == 0:
                    alive.append(ip)
                    self.log(f"[+] {ip} up")
            except (subprocess.TimeoutExpired, FileNotFoundError):
                pass

        q: queue.Queue[int] = queue.Queue()
        for i in range(1, 255):
            q.put(i)

        def drain():
            while True:
                try:
                    worker(q.get_nowait())
                except queue.Empty:
                    return

        threads = [threading.Thread(target=drain, daemon=True) for _ in range(64)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self.log(f"[*] done. {len(alive)} hosts up.")

    # -- banner grab --------------------------------------------------------
    def do_banner(self):
        host = normalize_host(self.target.get())
        if not host:
            self.log("[!] no host")
            return
        try:
            port = int(self.port.get().strip())
        except ValueError:
            self.log("[!] bad port")
            return
        self.log(f"[*] grabbing banner {host}:{port}")
        self.run_bg(self._banner, host, port)

    def _banner(self, host: str, port: int):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(4)
            s.connect((host, port))
            try:
                s.sendall(b"\r\n")
            except OSError:
                pass
            data = s.recv(2048)
            s.close()
            self.log(f"[+] {host}:{port}\n{data.decode(errors='replace').strip()}")
        except Exception as e:
            self.log(f"[!] {e}")

    # -- traceroute ---------------------------------------------------------
    def do_trace(self):
        host = normalize_host(self.target.get())
        if not host:
            self.log("[!] no target")
            return
        self.log(f"[*] traceroute {host}")
        self.run_bg(self._trace, host)

    def _trace(self, host: str):
        try:
            r = subprocess.run(
                ["traceroute", "-n", "-w", "2", "-m", "20", host],
                capture_output=True, text=True, timeout=90,
            )
            self.log(r.stdout or r.stderr)
        except FileNotFoundError:
            self.log("[!] traceroute not installed")
        except subprocess.TimeoutExpired:
            self.log("[!] traceroute timed out")

"""Hashing: generate digests, crack against a wordlist."""

import hashlib
import hmac
from tkinter import ttk, filedialog

from utils import BaseTab

ALGOS = ["md5", "sha1", "sha256", "sha512", "sha3_256", "blake2b"]


class CryptoTab(BaseTab):
    def __init__(self, parent):
        super().__init__(parent, "Hash",
                         "Generate hashes or crack a hash against a wordlist. "
                         "The algorithm is inferred from digest length when cracking.")
        self.add_input(6)
        self.input.insert("1.0", "text to hash")

        self.algo = ttk.Combobox(self.controls, values=ALGOS, width=10, state="readonly")
        self.algo.set("sha256")
        self.algo.pack(side="left", padx=(0, 6))

        self.button("Hash It", self.do_hash)
        self.button("All Algos", self.do_all)

        self.label("| target hash")
        self.target = self.entry(40)

        self.label("| wordlist")
        self.wordlist = self.entry(24)
        self.button("Browse", self.pick_wordlist)
        self.button("Crack", self.do_crack)
        self.button("Clear", self.clear)

        self.log("[hash] generate digests or crack a hash with a wordlist.")

    def pick_wordlist(self):
        path = filedialog.askopenfilename(title="wordlist")
        if path:
            self.wordlist.delete(0, "end")
            self.wordlist.insert(0, path)

    def _hash(self, algo: str, data: bytes) -> str:
        return hashlib.new(algo, data).hexdigest()

    def do_hash(self):
        data = self.get_input().encode()
        algo = self.algo.get()
        self.log(f"[{algo}] {self._hash(algo, data)}")

    def do_all(self):
        data = self.get_input().encode()
        for algo in ALGOS:
            self.log(f"[{algo}] {self._hash(algo, data)}")

    # -- cracker ------------------------------------------------------------
    def do_crack(self):
        target = self.target.get().strip().lower()
        path = self.wordlist.get().strip()
        if not target:
            self.log("[!] set a target hash")
            return
        if not path:
            self.log("[!] set a wordlist path")
            return
        self.log(f"[*] cracking {target[:16]}... against {path}")
        self.run_bg(self._crack, target, path)

    def _crack(self, target: str, path: str):
        # infer algorithm from digest length
        by_len = {32: "md5", 40: "sha1", 64: "sha256", 128: "sha512"}
        algo = by_len.get(len(target))
        if not algo:
            self.log("[!] unknown hash length, cannot infer algo")
            return
        self.log(f"[*] inferred algo: {algo}")

        tried = 0
        try:
            with open(path, "r", errors="replace") as f:
                for line in f:
                    word = line.rstrip("\r\n")
                    if not word:
                        continue
                    tried += 1
                    if hmac.compare_digest(self._hash(algo, word.encode()), target):
                        self.log(f"[+] CRACKED after {tried}: {word}")
                        return
                    if tried % 100000 == 0:
                        self.log(f"[*] {tried} tried...")
        except OSError as e:
            self.log(f"[!] {e}")
            return
        self.log(f"[-] exhausted {tried} candidates. no match.")

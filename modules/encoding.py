"""Encoding / decoding transforms."""

import base64
import binascii
import codecs
import urllib.parse
from tkinter import ttk

from utils import BaseTab


class EncodingTab(BaseTab):
    def __init__(self, parent):
        super().__init__(parent, "Encode",
                         "Transform text between common encodings — useful for "
                         "crafting payloads and decoding captured data.")
        self.add_input(8)
        self.input.insert("1.0", "paste text here")

        self.button("Base64 ->", self.b64_enc)
        self.button("<- Base64", self.b64_dec)
        self.button("Hex ->", self.hex_enc)
        self.button("<- Hex", self.hex_dec)
        self.button("URL ->", self.url_enc)
        self.button("<- URL", self.url_dec)
        self.button("ROT13", self.rot13)
        self.button("Binary ->", self.bin_enc)
        self.button("Reverse", self.reverse)
        self.button("Clear", self.clear)

        self.log("[encode] transforms read the top box, results print below.")

    # -- helpers ------------------------------------------------------------
    def _out(self, label: str, value: str):
        self.log(f"[{label}]\n{value}\n")

    # -- transforms ---------------------------------------------------------
    def b64_enc(self):
        raw = self.get_input().encode()
        self._out("base64", base64.b64encode(raw).decode())

    def b64_dec(self):
        try:
            self._out("base64", base64.b64decode(self.get_input()).decode(errors="replace"))
        except (binascii.Error, ValueError) as e:
            self.log(f"[!] {e}")

    def hex_enc(self):
        self._out("hex", self.get_input().encode().hex())

    def hex_dec(self):
        try:
            self._out("hex", bytes.fromhex(self.get_input()).decode(errors="replace"))
        except ValueError as e:
            self.log(f"[!] {e}")

    def url_enc(self):
        self._out("url", urllib.parse.quote(self.get_input(), safe=""))

    def url_dec(self):
        self._out("url", urllib.parse.unquote(self.get_input()))

    def rot13(self):
        self._out("rot13", codecs.encode(self.get_input(), "rot_13"))

    def bin_enc(self):
        bits = " ".join(f"{b:08b}" for b in self.get_input().encode())
        self._out("binary", bits)

    def reverse(self):
        self._out("reverse", self.get_input()[::-1])

# ncvq Red Team Kit

A self-contained desktop red-team toolkit with a dark-themed GUI built on Python/Tkinter. Every tool runs from a single window with a sidebar-navigated interface — no external frameworks, no web server, no Electron. Launch with `python3 main.py`.

> **For authorized engagements and lab use only.**

---

## Quick Start

No install step — just run it:

```bash
python3 main.py
```

Python >= 3.10 required (uses `|` union type hints).

### Optional Dependencies

Some modules gain extra capability when these are installed on the operator box or on the target (noted per tool):

| Package | Used By |
|---|---|
| `requests` | C2 beacon (HTTPS profile) |
| `cryptography` | Loot Receiver TLS, Cookie Stealer (Chrome decryption) |
| `paramiko` | Password Sprayer (SSH) |
| `ldap3` | AD Attacks (LDAP enumeration) |
| `impacket` | AD Attacks (Kerberoast / AS-REP roast) |
| `pynput` | Keylogger, RAT keylog feature (target) |
| `pillow` | RAT screenshot feature (target) |

---

## Architecture

```text
main.py              – App shell, sidebar navigation, theming
utils.py             – BaseTab (threaded console, controls), host/port parsing
guides.py            – In-app step-by-step guide content for every tab
modules/
    recon.py         – Recon & Scan
    osint.py         – OSINT
    web.py           – Web Recon
    network.py       – Network Tools
    payloads.py      – Reverse Shells
    rat.py           – RAT Builder
    c2.py            – C2 Profiles
    jwt_tool.py      – JWT Tool
    ad.py            – AD Attacks
    phish.py         – Phishing Kit
    stealer.py       – Cookie Stealer
    keylogger.py     – Keylogger
    crypto.py        – Hashing & Cracks
    spray.py         – Password Sprayer
    evasion.py       – Obfuscation & AMSI
    dnsexfil.py      – DNS Exfil
    ddos.py          – Load Tester
    loot.py          – Loot Receiver
    replay.py        – Session Replay
    encoding.py      – Encoding
```

Every module is a `BaseTab` subclass. Background operations run in daemon threads with thread-safe console output. Each tab has an in-app **Guide** button that opens a step-by-step walkthrough and term glossary.

---

## Tools

### RECON

#### Recon & Scan

Port scanning, DNS lookup, WHOIS and subdomain brute force against a single target. Accepts hosts, IPs, `host:port`, or full URLs — scheme/path/query/fragment are stripped automatically.

- **Port Scan** — TCP connect scan with 200 threads. Ports specified as comma-separated values or ranges (`21,22,80,8000-8100`).
- **DNS** — Canonical name, aliases, `A` and `AAAA` records.
- **WHOIS** — Queries IANA for the authoritative server, then dumps the raw record.
- **Subdomains** — Brute-forces ~27 common labels (`www`, `mail`, `api`, `admin`, `vpn`, `git`, etc.) with 40 threads.

#### OSINT

Passive intelligence from public sources — no packets touch the target.

- **Shodan Search** — Query Shodan; lists matches with org, country, product, banners (requires API key).
- **Shodan Host** — Dumps one IP's ports, vulns, services and banners (requires API key).
- **IP Geo** — Free geolocation via `ip-api.com`: country, city, lat/lon, ISP, ASN.
- **DNS** — `A` records via socket, `MX`/`TXT`/`NS`/`CNAME`/`SOA` via `dig`.
- **Breaches** — HaveIBeenPwned breach list for an email (requires HIBP API key).
- **Dorks** — Generates 12 Google dork queries for admin pages, file types, pastes and exposed keys.

#### Web Recon

Inspect a web target's response headers, `robots.txt`, and hidden paths.

- **Headers** — `HEAD` request, prints status and all response headers.
- **Robots** — Fetches and prints `/robots.txt`.
- **Dir Brute** — Requests each path from a wordlist (or a built-in list of ~26 common paths: `.git`, `.env`, `backup.zip`, `phpmyadmin`, etc.) with 20 threads.

#### Network Tools

Quick network-level reconnaissance.

- **Ping Sweep** — ICMP sweep of a `/24` subnet with 64 threads.
- **Banner Grab** — TCP connect, sends a newline, reads up to 2 KB of the service banner.
- **Traceroute** — `traceroute -n`, max 20 hops.

---

### EXPLOIT

#### Reverse Shells

Generate copy-paste reverse-shell one-liners for 10 platforms.

Supported shells: `bash`, `bash-base64`, `python`, `php`, `nc-fifo`, `powershell`, `perl`, `ruby`, `socat`, `msfvenom` (generates build commands for Linux/Windows ELF/EXE plus a listener line).

Set `LHOST`/`LPORT`, pick a shell, generate, and copy to clipboard.

#### RAT Builder

Generate a Python remote-access agent and its matching console listener as reviewable source.

Agent capabilities:

- Remote shell execution
- File upload / download
- Screenshot (requires `pillow` or `scrot`)
- Keylogging (requires `pynput`)
- Cron-based persistence
- Sysinfo / exit

Listener: Interactive console with commands: `shell <cmd>`, `download <file>`, `upload <remote> <local>`, `sysinfo`, `screenshot`, `keylog_start`, `keylog_dump`, `persist`, `exit`.

#### C2 Profiles

Build command-and-control infrastructure configs. Six profile types:

| Profile | Output |
|---|---|
| `beacon-https` | Python HTTPS beacon with configurable sleep + jitter |
| `sliver-http` | Sliver HTTP listener + implant commands |
| `sliver-mtls` | Sliver mTLS listener + implant commands |
| `msf-handler` | Metasploit `exploit/multi/handler` resource script |
| `nginx-redirector` | nginx reverse proxy config (TLS, path-based routing) |
| `domain-fronting` | Checklist and configuration notes for CDN-based fronting |

#### JWT Tool

Decode, tamper, forge and crack JSON Web Tokens.

- **Decode** — Base64url-decodes header and payload, loads claims into an editable JSON box.
- **Forge** — Re-signs edited claims with a chosen algorithm (`HS256`/`HS384`/`HS512`) and secret.
- **Forge none** — Builds an `alg=none` token with an empty signature.
- **Crack** — Brute-forces the HMAC secret against a built-in list of 17 common secrets plus a custom wordlist.

#### AD Attacks

Active Directory enumeration and hash roasting.

- **LDAP Users** — Enumerates user objects via `ldap3`; flags `KERBEROASTABLE` (has SPN) and `NO_PREAUTH/AS-REP` accounts.
- **Kerberoast** — Runs `impacket-GetUserSPNs` with `-request`, saves hashes to `kerberoast.txt`.
- **AS-REP Roast** — Runs `impacket-GetNPUsers` in hashcat format, saves to `asrep.txt`.
- **Commands** — Prints exact `impacket` and `ldapsearch` command lines filled with your values (works without tools installed).

---

### CREDENTIALS

#### Phishing Kit

Generate phishing artifacts for authorized awareness and red-team engagements.

6 email lure templates:

- Credential verification
- Invoice
- Password reset
- Shared document
- Voicemail notification
- HR policy acknowledgement

- **Landing page** — Responsive branded login form that POSTs credentials to a configurable collector endpoint.
- **Collector** — Standalone Python HTTP server that logs submitted credentials to `creds.log`.

#### Cookie Stealer

Generate a no-trace browser cookie / session extractor.

- Reads Chrome-family (Chrome, Chromium, Brave, Edge) and Firefox cookie databases read-only in place using SQLite immutable URIs — no copies, no temp files, no disk writes.
- Decrypts Chrome v10/v11 cookies in memory (Linux peanuts key; DPAPI / v127+ not supported).
- Firefox cookies are plaintext.
- Deduplicates and POSTs JSON to a configurable exfil URL (pairs with the Loot Receiver).

#### Keylogger

Generate a standalone `pynput`-based keylogger.

- Logs keystrokes to a local file at a configurable flush interval.
- Optional HTTP exfiltration endpoint (`POST`).
- Requires `pynput` on the target.

#### Hashing & Cracks

Generate digests and crack hashes.

- **Hash It** — Hash input text with a selected algorithm (`md5`, `sha1`, `sha256`, `sha512`, `sha3_256`, `blake2b`).
- **All Algos** — Print the digest under every supported algorithm at once.
- **Crack** — Wordlist-based hash cracker. Algorithm is auto-inferred from digest length. Progress reported every 100k candidates.

#### Password Sprayer

Spray one password (or a list) across many users with a configurable per-attempt delay.

Supported protocols:

- **HTTP form** — `POST` with configurable field names and success-string detection.
- **FTP** — Standard `ftplib` login.
- **SSH** — `paramiko`-based authentication (requires `paramiko`).

---

### EVASION

#### Obfuscation & AMSI

Obfuscate payloads and generate bypass snippets.

Obfuscation types:

- `powershell-enc` — `-EncodedCommand` (UTF-16LE Base64)
- `powershell-b64iex` — Base64 -> `IEX` via `FromBase64String`
- `powershell-char` — Char-code array -> `IEX`
- `python-b64` — Base64 -> `exec()`
- `python-xor` — XOR + Base64 -> `exec()`

Bypass snippets:

- `amsi-init` — `amsiInitFailed` reflection bypass
- `amsi-char` — Char-concatenated variant to dodge string signatures
- `amsi-patch` — Patch `AmsiScanBuffer` to return `E_INVALIDARG`
- `etw-patch` — Patch `EtwEventWrite` to `ret`

#### DNS Exfil

Generate a DNS tunneling client/server pair.

- **Client** — Chunks a file into base32-encoded DNS `A` queries with configurable delay and prefix.
- **Server** — Listens on UDP/53, reassembles chunks by sequence number, writes the recovered file. Requires root for port 53.

---

### OPERATE

#### Load Tester

HTTP stress tester with live requests-per-second reporting.

- Configurable URL, method (`GET`/`POST`/`HEAD`), thread count (capped at 500), and duration.
- Reports per-second RPS, total count, errors, and final average.

#### Loot Receiver

Run an in-GUI HTTP(S) server that catches stolen cookies and phished credentials in real time.

- `POST /cookies` — Receives cookie JSON from the Cookie Stealer.
- `POST /creds` — Receives form-encoded or JSON credentials from the Phishing Kit.
- `GET /` — Live loot dashboard viewable in a browser.
- `GET /export` — JSON download of all captured entries.
- **TLS** — Self-signed cert generated automatically (via `cryptography` or `openssl` fallback).
- **Export Loot** — Save all entries to a JSON file from the GUI.

#### Session Replay

Convert exported loot or raw cookie arrays into importable formats.

- **Cookie-Editor JSON** — For the Cookie-Editor / EditThisCookie browser extensions.
- **Netscape `cookies.txt`** — For `curl -b` and most HTTP tools.
- **`curl`** — Ready-to-run `curl` commands with inline `Cookie` headers.

Handles Chrome microsecond timestamps, millisecond timestamps, and Unix timestamps transparently.

---

### UTILITY

#### Encoding

Transform text between common encodings for payload crafting and data decoding.

Transforms: Base64 <->, Hex <->, URL-encode <->, ROT13, Binary, Reverse.

---

## UI

- Dark theme throughout (background `#101114`, accent `#7aa2f7`).
- Scrollable sidebar with grouped navigation.
- Every tab has a scrolling monospace console for output.
- Tabs with generators include a source/payload text editor above the console.
- Thread-safe logging — all background operations write to the console without blocking the UI.
- In-app **Guide** button on each tab opens a step-by-step walkthrough with a term glossary.

---

## Project Structure

| File | Purpose |
|---|---|
| `main.py` | Application entry point, sidebar, navigation, theme |
| `utils.py` | `BaseTab` base class, `parse_ports`, `normalize_host` |
| `guides.py` | In-app guide content (steps + term glossary) for all 20 tabs |
| `modules/*.py` | One module per tool tab |

---

## License

Not specified. Contact the author for terms.

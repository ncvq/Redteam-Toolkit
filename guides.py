"""In-app guide content for every tool tab.

Keyed by the title each tab passes to BaseTab. Each guide has:
  summary : one-line purpose shown at the top
  steps   : ordered how-to strings
  terms   : (term, meaning) pairs for the fields, buttons and concepts
"""

GUIDES = {
    "Recon": {
        "summary": "Map a single target: open ports, DNS records, WHOIS and "
                   "subdomains. Every button is driven by the Target field.",
        "steps": [
            "Set Target to a host, IP, host:port or a full URL. The scheme, path, query and #fragment are stripped to a bare hostname.",
            "Example: https://site.example/#contact becomes site.example automatically.",
            "Set Ports to a spec like 80,443,8000-8100. Commas and ranges both work.",
            "Click Port Scan to resolve the host and probe every port with 200 threads.",
            "Click DNS for canonical name, aliases, A and AAAA records.",
            "Click Whois to find the authoritative server and dump its record.",
            "Click Subdomains to brute-force the built-in list and list resolving names.",
            "Click Clear to wipe the console.",
        ],
        "terms": [
            ("Target", "Host, IP, host:port or full URL. Scheme, path, query and #fragment are stripped to a bare hostname."),
            ("Ports", "Comma/range list, e.g. 21,22,80,8000-8100. Parsed and sorted before scanning."),
            ("Port Scan", "Resolves the target, then opens TCP connections and logs each open port."),
            ("DNS", "Prints canonical name, aliases, all A records and AAAA (IPv6) addresses."),
            ("Whois", "Asks IANA for the authoritative WHOIS server, then dumps the raw record."),
            ("Subdomains", "Brute-forces ~27 common subdomain labels and logs each that resolves."),
            ("Clear", "Empties the console."),
        ],
    },

    "OSINT": {
        "summary": "Passive intelligence from public sources. No packets touch "
                   "the target.",
        "steps": [
            "Paste a Shodan API key (Shodan buttons) and/or a HIBP key (Breaches).",
            "Set the query / ip / domain field to whatever the button expects.",
            "Shodan Search: the field is a Shodan query, e.g. apache country:US.",
            "Shodan Host: the field is an IP; dumps ports, vulns and banners.",
            "IP Geo: the field is an IP; geolocates it for free.",
            "DNS: the field is a domain; resolves A plus MX/TXT/NS/CNAME/SOA via dig.",
            "Breaches: the field is an email; checks HaveIBeenPwned.",
            "Dorks: the field is a domain; builds Google dorks to paste into Google.",
        ],
        "terms": [
            ("api key", "Shodan key for search/host; HIBP key for breach lookups."),
            ("query / ip / domain", "The subject; its meaning depends on which button you press."),
            ("Shodan Search", "Searches Shodan by query string; lists matches with org, country, product."),
            ("Shodan Host", "Dumps one IP's org, ISP, OS, location, ports, vulns and service banners."),
            ("IP Geo", "Free ip-api.com lookup: country, city, lat/lon, ISP, ASN, timezone."),
            ("DNS", "A records via socket, then MX/TXT/NS/CNAME/SOA via dig."),
            ("Breaches", "HaveIBeenPwned breach list for an email: names, dates, data classes."),
            ("Dorks", "Generates Google dorks for admin pages, file types, pastes and exposed keys."),
            ("Clear", "Empties the console."),
        ],
    },

    "Web": {
        "summary": "Inspect a web target's headers, robots.txt and hidden paths.",
        "steps": [
            "Set URL (http:// is added automatically if you omit the scheme).",
            "Optional: set wordlist to a file path; blank uses the built-in list.",
            "Click Headers for the status line and every response header.",
            "Click Robots to fetch and print /robots.txt.",
            "Click Dir Brute to request each path with 20 threads and log non-404 hits.",
            "Click Clear to wipe the console.",
        ],
        "terms": [
            ("URL", "Target base URL. The scheme is added if missing."),
            ("wordlist", "Optional file, one path per line. Blank = built-in ~26 paths (.git, .env, backup.zip...)."),
            ("Headers", "HEAD request; prints status and all response headers."),
            ("Robots", "Fetches /robots.txt and prints it in full."),
            ("Dir Brute", "Requests each wordlist path; logs status <400 and flags 401/403/redirects."),
            ("Clear", "Empties the console."),
        ],
    },

    "Network": {
        "summary": "Ping sweep a /24, grab service banners, and traceroute.",
        "steps": [
            "For Ping Sweep enter a /24 prefix like 192.168.1 (it appends .1-.254).",
            "Click Ping Sweep to find live hosts with 64 threads.",
            "For Banner Grab enter a full host/IP and a port.",
            "Click Banner Grab to connect, send a newline and read the service banner.",
            "For Traceroute enter a host and click Traceroute.",
            "Click Clear to wipe the console.",
        ],
        "terms": [
            ("subnet/host", "A /24 prefix for sweep; a full host/IP/URL for banner grab and traceroute (URL is reduced to host)."),
            ("port", "Port to connect to for Banner Grab (default 22)."),
            ("Ping Sweep", "Pings .1-.254 of the prefix; lists hosts that reply."),
            ("Banner Grab", "Connects to host:port, sends a newline, reads up to 2 KB."),
            ("Traceroute", "Runs traceroute -n, max 20 hops."),
            ("Clear", "Empties the console."),
        ],
    },

    "Payloads": {
        "summary": "Generate copy-paste reverse-shell one-liners for many platforms.",
        "steps": [
            "Pick a Shell from the dropdown.",
            "Set LHOST to your listener IP and LPORT to your listener port.",
            "Click Generate to build the payload into the text box.",
            "Click Copy to copy the payload to the clipboard.",
            "Start your listener (e.g. nc -lvnp LPORT), then run the payload on the target.",
        ],
        "terms": [
            ("Shell", "bash, bash-base64, python, php, nc-fifo, powershell, perl, ruby, socat, msfvenom."),
            ("LHOST", "Your listener IP that the target connects back to."),
            ("LPORT", "Your listener port (default 4444)."),
            ("Generate", "Builds the selected payload into the text box."),
            ("Copy", "Copies the generated payload to the clipboard."),
            ("msfvenom", "Outputs ready-made linux/windows build commands plus a listener line."),
        ],
    },

    "RAT": {
        "summary": "Generate a Python remote agent and its console listener "
                   "(source you review before use).",
        "steps": [
            "Set LHOST (where the agent calls back) and LPORT (listener port).",
            "Click Generate Agent to render the agent source into the text box.",
            "Click Save Agent to write it (default agent.py, marked executable).",
            "Click Generate Listener, then Save Listener (default listener.py).",
            "Run the listener on your box, then deploy the agent on the target.",
        ],
        "terms": [
            ("LHOST", "Callback address baked into the agent."),
            ("LPORT", "Port the listener binds."),
            ("Generate Agent", "Renders the agent: shell, download, upload, sysinfo, screenshot, keylog, persist, exit."),
            ("Generate Listener", "Renders the console listener that talks to the agent."),
            ("Save Agent / Save Listener", "Writes the current source to disk and chmod +x."),
            ("Requirements", "pillow for screenshots, pynput for keylogging on the target."),
        ],
    },

    "C2": {
        "summary": "Build command-and-control infrastructure profiles.",
        "steps": [
            "Pick a Profile from the dropdown.",
            "Fill LHOST/LPORT, host, path and sleep as the profile needs.",
            "Click Generate to render the profile into the text box.",
            "Click Save to write it with the right extension.",
            "Clear wipes the console.",
        ],
        "terms": [
            ("Profile", "beacon-https, sliver-http, sliver-mtls, msf-handler, nginx-redirector, domain-fronting."),
            ("LHOST / LPORT", "Backend C2 address/port; ignored by profiles that do not use them."),
            ("host", "Public or domain-fronting hostname."),
            ("path", "Callback URI used to blend with normal traffic."),
            ("sleep", "Beacon sleep seconds; jitter is applied on top."),
            ("Generate / Save", "Render the profile, then write .py / .conf / .txt."),
        ],
    },

    "JWT Tool": {
        "summary": "Decode, tamper, forge and crack JSON Web Tokens.",
        "steps": [
            "Paste a token into the token field.",
            "Click Decode to print header/payload/signature and load claims into the JSON box.",
            "Edit the claims in the payload box.",
            "Try Forge none first (the alg=none bypass).",
            "If rejected, set a wordlist and click Crack to recover the HMAC secret.",
            "Set alg + secret and click Forge to re-sign; Copy to grab the token.",
        ],
        "terms": [
            ("token", "The JWT in header.payload.signature form."),
            ("Decode", "Base64url-decodes and loads claims into the editable JSON box."),
            ("payload box", "Editable claims used by Forge / Forge none."),
            ("alg", "none, HS256, HS384 or HS512."),
            ("secret", "Signing secret used by Forge."),
            ("Forge", "Re-signs edited claims with alg + secret."),
            ("Forge none", "Builds an alg=none token with an empty signature."),
            ("wordlist / Crack", "Tries built-in secrets plus a file to recover the HMAC secret."),
            ("Copy", "Copies the current token."),
        ],
    },

    "AD Attacks": {
        "summary": "Enumerate Active Directory and roast service / AS-REP hashes.",
        "steps": [
            "Set DC, domain and (optionally) user/password.",
            "Click LDAP Users to list accounts and flag roastable ones.",
            "Click Kerberoast to request SPN tickets and save kerberoast.txt.",
            "Click AS-REP Roast to save asrep.txt in hashcat format.",
            "Click Commands to print exact impacket/ldapsearch lines.",
            "Crack the saved hashes offline.",
        ],
        "terms": [
            ("DC", "Domain controller IP."),
            ("domain", "AD domain; the LDAP base DN is derived from it."),
            ("user / password", "Credentials for LDAP/impacket actions."),
            ("LDAP Users", "Lists users, flags KERBEROASTABLE and NO_PREAUTH/AS-REP."),
            ("Kerberoast", "impacket-GetUserSPNs -request -> kerberoast.txt."),
            ("AS-REP Roast", "impacket-GetNPUsers -format hashcat -> asrep.txt."),
            ("Commands", "Prints exact commands filled with your values; works without tools installed."),
        ],
    },

    "Phish": {
        "summary": "Generate email lures, a credential landing page and a collector.",
        "steps": [
            "Pick a Template from the dropdown.",
            "Set brand and sender.",
            "Set link/collector URL, redirect and port.",
            "Click Generate to render the artifact.",
            "Click Save to write .html (emails/landing) or .py (collector).",
            "Chain it: collector -> landing page -> email.",
        ],
        "terms": [
            ("Template", "6 email lures, a landing-page, and a collector."),
            ("brand", "Impersonated brand (__BRAND__)."),
            ("sender", "Displayed sender/team name (__SENDER__)."),
            ("link / collector url", "Email button URL; landing page POST target."),
            ("redirect", "Where the victim lands after submitting."),
            ("port", "Port for the standalone collector."),
            ("Generate / Save", "Render, then write .html or .py."),
        ],
    },

    "Cookie Stealer": {
        "summary": "Generate a no-trace browser cookie / session extractor.",
        "steps": [
            "Set exfil url to your receiver, e.g. http://<vps>:8443/cookies.",
            "Click Generate to render the stealer.",
            "Click Save to write cookie_stealer.py (executable).",
            "Run the Loot Receiver to catch the POSTed cookies.",
        ],
        "terms": [
            ("exfil url", "Where cookies are POSTed; required."),
            ("Generate", "Renders a stealer that reads DBs read-only in place, decrypts in memory, dedupes, POSTs JSON."),
            ("Save", "Writes cookie_stealer.py and chmod +x."),
            ("No-trace", "SQLite immutable URI: no copies, no temp files, no disk writes."),
            ("Limits", "Chrome v10/v11 on Linux; Firefox plaintext. DPAPI / Chrome v127+ yield blanks."),
        ],
    },

    "Keylog": {
        "summary": "Generate a standalone pynput keylogger with optional HTTP exfil.",
        "steps": [
            "Set log path (default /tmp/.kl.log).",
            "Optional: set exfil url; leave empty for local-only.",
            "Set flush interval in seconds.",
            "Click Generate, then Save.",
        ],
        "terms": [
            ("log path", "Where keystrokes are appended."),
            ("exfil url", "Optional POST endpoint; empty = local only."),
            ("flush s", "How often the buffer is written/sent (must be numeric)."),
            ("Generate / Save", "Render and write keylogger.py."),
            ("Requirement", "pynput must be installed on the target."),
        ],
    },

    "Hash": {
        "summary": "Generate digests or crack a hash against a wordlist.",
        "steps": [
            "Type text into the input box.",
            "Pick an algo and click Hash It, or All Algos.",
            "To crack: paste a target hash and a wordlist path (Browse).",
            "Click Crack; the algo is inferred from hash length.",
        ],
        "terms": [
            ("algo", "md5, sha1, sha256, sha512, sha3_256, blake2b."),
            ("Hash It", "Hashes the input with the selected algorithm."),
            ("All Algos", "Prints the digest under every algorithm."),
            ("target hash", "Hash to crack; length infers algo (32/40/64/128)."),
            ("wordlist", "Candidate file for cracking."),
            ("Crack", "Tries each line, progress every 100k, reports plaintext on match."),
        ],
    },

    "Password Sprayer": {
        "summary": "Try one password across many users (or a list) with a delay.",
        "steps": [
            "Pick proto and set target (and port for FTP/SSH).",
            "Load a users file and a password or password file.",
            "For http-form set the user/pass field names and a success string.",
            "Set delay to stay under lockout thresholds.",
            "Click Start and watch for [+] HIT.",
        ],
        "terms": [
            ("proto", "http-form, ftp or ssh."),
            ("target", "Login URL for HTTP; host for FTP/SSH."),
            ("users file", "One username per line."),
            ("passwords", "A single password or a file path."),
            ("user/pass field", "HTTP form field names."),
            ("success string", "Text that appears only on a successful login."),
            ("delay s", "Pause between attempts to avoid lockouts."),
            ("Start", "Runs the spray in the background; logs hits and a summary."),
        ],
    },

    "Obfuscation & AMSI": {
        "summary": "Obfuscate payloads and generate AMSI / ETW bypass snippets.",
        "steps": [
            "Put a script in the input box.",
            "Pick an obfuscation type and click Obfuscate.",
            "Pick a bypass and click Generate Bypass.",
            "Click Copy Output to copy the last result.",
        ],
        "terms": [
            ("input box", "Script to obfuscate."),
            ("type", "powershell-enc, powershell-b64iex, powershell-char, python-b64, python-xor."),
            ("Obfuscate", "Transforms the script and prints it."),
            ("bypass", "amsi-init, amsi-char, amsi-patch, etw-patch."),
            ("Generate Bypass", "Prints the selected bypass snippet."),
            ("Copy Output", "Copies the last generated output."),
        ],
    },

    "DNS Exfil": {
        "summary": "Generate a DNS-tunneling client/server pair (base32 over A records).",
        "steps": [
            "Set nameserver, domain, prefix and delay.",
            "Set the file to exfil and the server output path.",
            "Click Server, Save, and run it as root on udp/53.",
            "Click Client, Save, and run it on the target.",
        ],
        "terms": [
            ("nameserver", "IP of your DNS server."),
            ("domain", "Domain to tunnel under."),
            ("prefix", "Label prefix for chunks."),
            ("delay", "Seconds between chunks."),
            ("file to exfil", "File the client reads."),
            ("output", "Where the server writes the reassembled file."),
            ("Client / Server", "Render the sender or the udp/53 receiver."),
            ("Save", "Writes whichever you generated last."),
        ],
    },

    "Stress": {
        "summary": "HTTP load / stress tester with live requests-per-second.",
        "steps": [
            "Set url (must start with http:// or https://).",
            "Set threads (max 500) and secs.",
            "Pick a method and click Start Flood.",
            "Watch per-second rps and the final average.",
        ],
        "terms": [
            ("url", "Target HTTP(S) URL."),
            ("threads", "Concurrent workers, capped at 500."),
            ("secs", "Test duration."),
            ("method", "GET, POST or HEAD."),
            ("Start Flood", "Runs the flood and logs rps/errors once per second."),
            ("Clear", "Empties the console."),
        ],
    },

    "Loot Receiver": {
        "summary": "Catch stolen cookies and phished credentials live in the GUI.",
        "steps": [
            "Set bind and port; keep TLS checked unless you need plain HTTP.",
            "Click Start Receiver and note the printed URLs.",
            "Point the Cookie Stealer at /cookies and the phishing page at /creds.",
            "Open GET / for the dashboard; Export Loot to save JSON.",
        ],
        "terms": [
            ("bind", "Interface to listen on (0.0.0.0 = all)."),
            ("port", "Listening port (default 8443)."),
            ("TLS", "Self-signed cert; stealer skips verification. Off = plain HTTP."),
            ("Start Receiver", "Binds the socket and prints the endpoint URLs."),
            ("/cookies", "Cookie JSON endpoint for the stealer."),
            ("/creds", "Credential endpoint for the phishing collector."),
            ("GET /", "Live dashboard in a browser."),
            ("GET /export", "JSON download of all loot."),
            ("Export Loot", "Saves captured entries to a JSON file."),
            ("Stop", "Shuts the receiver down."),
        ],
    },

    "Session Replay": {
        "summary": "Turn exported loot or a raw cookie array into importable formats.",
        "steps": [
            "Load a loot.json file or paste a cookie array into the input box.",
            "Set the target url.",
            "Pick Cookie-Editor JSON, Netscape cookies.txt or curl.",
            "Click Save to write the output.",
        ],
        "terms": [
            ("Load File", "Loads a loot.json export into the input box."),
            ("input box", "Loot JSON or a raw cookie array."),
            ("target url", "Site the cookies belong to (used by curl)."),
            ("Cookie-Editor JSON", "Format for Cookie-Editor / EditThisCookie extensions."),
            ("Netscape cookies.txt", "Format for curl -b and most tools."),
            ("curl", "Generates ready-to-run curl commands."),
            ("Save", "Writes .json, .txt or .sh."),
            ("Note", "Cookie values are live session tokens; treat them as secrets."),
        ],
    },

    "Encode": {
        "summary": "Transform text between common encodings.",
        "steps": [
            "Paste text into the input box.",
            "Click a transform button; the result prints to the console.",
            "Use the <- buttons to decode.",
        ],
        "terms": [
            ("Base64 -> / <-", "Encode or decode Base64."),
            ("Hex -> / <-", "Encode or decode hex."),
            ("URL -> / <-", "Percent-encode or decode."),
            ("ROT13", "Reversible letter rotation."),
            ("Binary ->", "Space-separated 8-bit binary of UTF-8 bytes."),
            ("Reverse", "Reverses the string."),
            ("Clear", "Empties the console."),
        ],
    },
}

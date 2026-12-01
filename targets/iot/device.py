#!/usr/bin/env python3
"""Simuliertes IoT-Geraet (Web-Admin) fuer das Lab. NUR Lab-Umgebung.

Absichtliche Schwachstellen zum Ueben:
  * Default-Zugangsdaten admin/admin.
  * Command Injection im Diagnose-"Ping"-Tool (os.popen auf ungefilterte Eingabe).

Laeuft als einfacher stdlib-HTTP-Server (kein Framework), damit das Image winzig
bleibt.
"""
import os
import subprocess
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

USER = os.environ.get("IOT_USER", "admin")
PASSWORD = os.environ.get("IOT_PASSWORD", "admin")
DEVICE = "SmartHome Cam X1 (Lab)"

PAGE = """<!doctype html><html lang="de"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{device}</title>
<style>body{{font:14px sans-serif;background:#10151c;color:#dfe7ef;margin:0}}
.box{{max-width:560px;margin:8vh auto;padding:24px;background:#18212c;border:1px solid #28303c;border-radius:10px}}
h1{{font-size:18px}} input,button{{font:14px sans-serif;padding:8px;border-radius:6px;border:1px solid #28303c}}
input{{background:#0e141b;color:#dfe7ef;width:100%;margin:6px 0}} button{{background:#2f81f7;color:#fff;border:none;cursor:pointer}}
pre{{background:#0e141b;padding:10px;border-radius:6px;overflow:auto}} a{{color:#2f81f7}} .muted{{color:#8b97a6}}</style>
</head><body><div class="box">{body}</div></body></html>"""

LOGIN_BODY = """<h1>{device} — Admin</h1>
<p class="muted">Bitte anmelden.</p>
<form method="POST" action="/login">
<input name="username" placeholder="Benutzername" autofocus>
<input name="password" type="password" placeholder="Passwort">
<button type="submit">Login</button></form>{msg}"""

PANEL_BODY = """<h1>{device}</h1>
<p class="muted">Firmware 1.0.3 · Status: online · angemeldet als {user}</p>
<h3>Netzwerk-Diagnose (Ping)</h3>
<form method="GET" action="/ping">
<input name="host" placeholder="Host/IP, z.B. 8.8.8.8">
<button type="submit">Ping</button></form>
<pre>{output}</pre>
<p><a href="/logout">Logout</a></p>"""


class Handler(BaseHTTPRequestHandler):
    def _send(self, body, code=200, headers=None):
        self.send_response(code)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body.encode("utf-8"))

    def _authed(self):
        return "auth=1" in self.headers.get("Cookie", "")

    def _page(self, body):
        return PAGE.format(device=DEVICE, body=body)

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/":
            self._send(self._page(LOGIN_BODY.format(device=DEVICE, msg="")))
        elif parsed.path == "/logout":
            self._send(self._page(LOGIN_BODY.format(device=DEVICE, msg="")),
                       headers={"Set-Cookie": "auth=0; Path=/"})
        elif parsed.path == "/panel":
            if not self._authed():
                self._send(self._page(LOGIN_BODY.format(device=DEVICE, msg="")), code=401)
                return
            self._send(self._page(PANEL_BODY.format(device=DEVICE, user=USER, output="")))
        elif parsed.path == "/ping":
            if not self._authed():
                self._send(self._page(LOGIN_BODY.format(device=DEVICE, msg="")), code=401)
                return
            host = parse_qs(parsed.query).get("host", [""])[0]
            # ABSICHTLICH verwundbar (Command Injection) – nur Lab!
            try:
                output = subprocess.run("ping -c 1 " + host, shell=True,
                                        capture_output=True, text=True, timeout=10)
                text = output.stdout + output.stderr
            except Exception as exc:
                text = f"Fehler: {exc}"
            self._send(self._page(PANEL_BODY.format(device=DEVICE, user=USER,
                                                    output=text or "(keine Ausgabe)")))
        else:
            self._send(self._page(LOGIN_BODY.format(device=DEVICE, msg="")), code=404)

    def do_POST(self):
        if urlparse(self.path).path != "/login":
            self._send(self._page(LOGIN_BODY.format(device=DEVICE, msg="")), code=404)
            return
        length = int(self.headers.get("Content-Length", 0))
        form = parse_qs(self.rfile.read(length).decode("utf-8"))
        user = form.get("username", [""])[0]
        pw = form.get("password", [""])[0]
        if user == USER and pw == PASSWORD:
            self._send(self._page(PANEL_BODY.format(device=DEVICE, user=USER, output="")),
                       headers={"Set-Cookie": "auth=1; Path=/"})
        else:
            msg = '<p style="color:#f85149">Falsche Zugangsdaten.</p>'
            self._send(self._page(LOGIN_BODY.format(device=DEVICE, msg=msg)), code=401)

    def log_message(self, *args):
        # Zugriffe nach stdout -> von docker logs / Dashboard erfassbar.
        super().log_message(*args)


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", 80), Handler).serve_forever()

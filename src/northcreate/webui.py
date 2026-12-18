# SPDX-License-Identifier: MIT
"""Local web UI fallback (stdlib http.server), navy/gold, EN/BN."""
from __future__ import annotations
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from .core import MODULES, t
from . import __version__

def dashboard_html(lang="en"):
    cards="".join(f'<article class="card"><h3>{m["name"]}</h3><p>{m["category"]}</p><small>{m["compares"]}</small></article>' for m in MODULES)
    return f"""<!doctype html><html lang="{lang}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{t('app',lang)}</title>
<style>body{{margin:0;font-family:system-ui,sans-serif;background:#f4f6fb;color:#0A1F44}}
header{{background:linear-gradient(135deg,#0A1F44,#14306b);color:#fff;padding:40px 5%}}
header h1{{margin:0}} .gold{{color:#C9A227}} main{{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px;padding:24px 5%}}
.card{{background:#fff;border-radius:16px;padding:20px;box-shadow:0 4px 18px rgba(10,31,68,.08);border-top:4px solid #C9A227}}
footer{{padding:20px 5%;color:#5a6a8a}}</style></head><body>
<header><h1>North<span class="gold">Create</span> Studio</h1><p>Open-source creative suite · v{__version__} · EN / বাংলা</p></header>
<main>{cards}</main><footer>MIT · Copyright (c) 2026 Abu Samet Ibna Haque</footer></body></html>"""

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith("/api/modules"):
            body=json.dumps({"version":__version__,"modules":MODULES}).encode(); ctype="application/json"
        elif self.path.startswith("/api/health"):
            body=b'{"status":"ok","app":"NorthCreate Studio"}'; ctype="application/json"
        else:
            lang="bn" if "lang=bn" in self.path else "en"
            body=dashboard_html(lang).encode(); ctype="text/html; charset=utf-8"
        self.send_response(200); self.send_header("Content-Type",ctype)
        self.send_header("Content-Length",str(len(body))); self.end_headers(); self.wfile.write(body)
    def log_message(self,*a): pass

def serve(host="127.0.0.1",port=8810):
    print(f"NorthCreate Studio web UI: http://{host}:{port}")
    HTTPServer((host,port),Handler).serve_forever()

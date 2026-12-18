# SPDX-License-Identifier: MIT
"""Web/UI builder: components -> responsive HTML/CSS export."""
from __future__ import annotations
import html

class Page:
    def __init__(self,title="NorthCreate Site",lang="en",theme="navy-gold"):
        self.title=title; self.lang=lang; self.theme=theme; self.components=[]
    def hero(self,heading,sub="",cta="Get started"):
        self.components.append(f'<section class="hero"><h1>{html.escape(heading)}</h1><p>{html.escape(sub)}</p><a class="btn" href="#">{html.escape(cta)}</a></section>'); return self
    def nav(self,brand,links):
        items="".join(f'<a href="#">{html.escape(l)}</a>' for l in links)
        self.components.insert(0,f'<nav><strong>{html.escape(brand)}</strong><span>{items}</span></nav>'); return self
    def cards(self,cards):
        inner="".join(f'<article class="card"><h3>{html.escape(c["title"])}</h3><p>{html.escape(c.get("text",""))}</p></article>' for c in cards)
        self.components.append(f'<section class="grid">{inner}</section>'); return self
    def section(self,heading,text):
        self.components.append(f'<section><h2>{html.escape(heading)}</h2><p>{html.escape(text)}</p></section>'); return self
    def footer(self,text):
        self.components.append(f'<footer>{html.escape(text)}</footer>'); return self
    def export_html(self):
        css=("*{box-sizing:border-box}body{margin:0;font-family:system-ui,sans-serif;color:#0A1F44}"
             "nav{display:flex;justify-content:space-between;padding:16px 5%;background:#0A1F44;color:#fff}"
             "nav a{color:#C9A227;margin-left:16px;text-decoration:none}"
             ".hero{padding:72px 5%;background:linear-gradient(135deg,#0A1F44,#14306b);color:#fff}"
             ".hero h1{font-size:clamp(32px,6vw,56px);margin:0 0 12px}.btn{display:inline-block;background:#C9A227;color:#0A1F44;"
             "padding:12px 22px;border-radius:999px;font-weight:700;text-decoration:none}"
             "section{padding:40px 5%}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px}"
             ".card{border:1px solid #e3e7f0;border-radius:16px;padding:20px;box-shadow:0 4px 18px rgba(10,31,68,.06)}"
             "footer{padding:24px 5%;background:#0A1F44;color:#fff}"
             "@media(max-width:640px){nav{flex-direction:column;gap:8px}}")
        return (f"<!doctype html><html lang='{self.lang}'><head><meta charset='utf-8'>"
                f"<meta name='viewport' content='width=device-width,initial-scale=1'>"
                f"<title>{html.escape(self.title)}</title><style>{css}</style></head>"
                f"<body>{''.join(self.components)}</body></html>")
    def save(self,path):
        from pathlib import Path; Path(path).write_text(self.export_html(),encoding="utf-8"); return str(path)

def landing_page(brand="True North Digital",lang="en"):
    p=Page(brand,lang); p.nav(brand,["Home","Services","Work","Contact"])
    p.hero("Borderless creativity, everyday power","Design, video, photo and web — one open studio.","Start creating")
    p.cards([{"title":"Photo","text":"Filters, layers, batch edits."},{"title":"Video","text":"Timeline, captions, export presets."},
             {"title":"Vector","text":"Logos and illustration in SVG."}])
    p.footer(f"© 2026 {brand} — built with NorthCreate Studio"); return p

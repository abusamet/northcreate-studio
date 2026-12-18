# SPDX-License-Identifier: MIT
"""Page layout: templates -> print HTML / PDF."""
from __future__ import annotations
import html
from .pdf import save_pdf

TEMPLATES={
 "poster":{"size":"A4","css":"h1{font-size:64px}","label":"Poster"},
 "brochure":{"size":"A4","css":"columns:2;column-gap:32px","label":"Brochure"},
 "magazine":{"size":"A4","css":"h1{font-size:40px;border-bottom:4px solid #C9A227}","label":"Magazine"},
 "business_card":{"size":"85x55mm","css":"h1{font-size:22px}","label":"Business card"},
 "invoice":{"size":"A4","css":"table{width:100%}","label":"Invoice"},
}
class Document:
    def __init__(self,title="Untitled",template="poster",lang="en"):
        if template not in TEMPLATES: raise ValueError(f"unknown template {template}")
        self.title=title; self.template=template; self.lang=lang; self.blocks=[]
    def heading(self,text,level=1): self.blocks.append(("h",level,text)); return self
    def paragraph(self,text): self.blocks.append(("p",0,text)); return self
    def bullet(self,text): self.blocks.append(("li",0,text)); return self
    def table(self,rows): self.blocks.append(("table",0,rows)); return self
    def page_break(self): self.blocks.append(("break",0,"")); return self
    def export_html(self):
        parts=[]; in_list=False
        for kind,level,val in self.blocks:
            if kind=="li" and not in_list: parts.append("<ul>"); in_list=True
            if kind!="li" and in_list: parts.append("</ul>"); in_list=False
            if kind=="h": parts.append(f"<h{level}>{html.escape(val)}</h{level}>")
            elif kind=="p": parts.append(f"<p>{html.escape(val)}</p>")
            elif kind=="li": parts.append(f"<li>{html.escape(val)}</li>")
            elif kind=="break": parts.append('<div style="page-break-after:always"></div>')
            elif kind=="table":
                rows="".join("<tr>"+"".join(f"<td>{html.escape(str(c))}</td>" for c in r)+"</tr>" for r in val)
                parts.append(f"<table border='1' cellspacing='0' cellpadding='6'>{rows}</table>")
        if in_list: parts.append("</ul>")
        tpl=TEMPLATES[self.template]
        return (f"<!doctype html><html lang='{self.lang}'><head><meta charset='utf-8'>"
                f"<title>{html.escape(self.title)}</title><style>"
                f"@page{{size:{tpl['size']};margin:18mm}}body{{font-family:sans-serif;color:#0A1F44}}"
                f"h1{{color:#0A1F44}} .gold{{color:#C9A227}} {tpl['css']}</style></head>"
                f"<body>{''.join(parts)}<footer><hr>NorthCreate Studio</footer></body></html>")
    def export_pdf(self,path):
        pages=[[]]
        for kind,level,val in self.blocks:
            if kind=="break": pages.append([]); continue
            if kind=="table":
                for r in val: pages[-1].append(" | ".join(str(c) for c in r))
            elif kind=="li": pages[-1].append("- "+val)
            else: pages[-1].append(val)
        return save_pdf(path,pages,title=self.title)
    def word_count(self):
        return sum(len(str(v).split()) for _,_,v in self.blocks if isinstance(v,str))

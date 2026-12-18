# SPDX-License-Identifier: MIT
"""Tkinter desktop GUI (PC application). Import-safe without a display."""
from __future__ import annotations
from .core import MODULES, t

NAVY="#0A1F44"; GOLD="#C9A227"

def build_app(lang="en"):
    import tkinter as tk
    from tkinter import ttk
    root=tk.Tk(); root.title(t("app",lang)); root.geometry("980x640"); root.configure(bg=NAVY)
    header=tk.Frame(root,bg=NAVY); header.pack(fill="x",padx=20,pady=16)
    tk.Label(header,text="NorthCreate Studio",font=("TkDefaultFont",24,"bold"),fg="white",bg=NAVY).pack(anchor="w")
    tk.Label(header,text="Open-source creative suite · EN / বাংলা",fg=GOLD,bg=NAVY).pack(anchor="w")
    body=tk.Frame(root,bg="white"); body.pack(fill="both",expand=True,padx=20,pady=(0,20))
    status=tk.StringVar(value="Ready")
    for i,m in enumerate(MODULES):
        btn=ttk.Button(body,text=f'{m["name"]}\n{m["category"]}',
                       command=lambda m=m: status.set(f'{m["name"]} — {m["compares"]}'))
        btn.grid(row=i//3,column=i%3,sticky="nsew",padx=8,pady=8,ipady=14)
    for c in range(3): body.columnconfigure(c,weight=1)
    tk.Label(root,textvariable=status,fg="white",bg=NAVY).pack(anchor="w",padx=20,pady=(0,12))
    return root

def main(lang="en"):
    try:
        root=build_app(lang)
    except Exception as exc:  # no display / no tkinter
        print(f"Desktop GUI unavailable ({exc}). Use web UI: northcreate serve")
        return 1
    root.mainloop(); return 0

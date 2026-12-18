# SPDX-License-Identifier: MIT
"""CLI: northcreate <command>."""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path
from . import __version__
from .core import MODULES, Project

def _demo(out_dir):
    from .photo import gradient
    from .vector import logo_canvas
    from .audio import Audio
    from .pdf import save_pdf
    from .layout import Document
    from .web import landing_page
    from .motion import title_animation
    from .video import Timeline, captions_to_srt
    from .encoder import Queue
    out=Path(out_dir); out.mkdir(parents=True,exist_ok=True); made=[]
    gradient(64,64).sepia().save_ppm(out/"photo_demo.ppm"); made.append("photo_demo.ppm")
    logo_canvas().save(out/"logo.svg"); made.append("logo.svg")
    Audio.tone(440,1.0).fade(.1,.1).normalize().save_wav(out/"tone.wav"); made.append("tone.wav")
    save_pdf(out/"doc.pdf",[["NorthCreate Studio","Open-source creative suite"]]); made.append("doc.pdf")
    Document("Poster","poster").heading("NorthCreate").paragraph("Create everything.").export_pdf(out/"poster.pdf"); made.append("poster.pdf")
    landing_page().save(out/"site.html"); made.append("site.html")
    (out/"motion.html").write_text(title_animation().export_html(),encoding="utf-8"); made.append("motion.html")
    tl=Timeline(); tl.append("clip1.mp4",5); tl.append("clip2.mp4",4)
    (out/"render.sh").write_text("#!/bin/sh\n"+tl.ffmpeg_command("final.mp4")+"\n",encoding="utf-8"); made.append("render.sh")
    (out/"captions.srt").write_text(captions_to_srt([{"start":0,"end":2,"text":"Welcome to NorthCreate"}]),encoding="utf-8"); made.append("captions.srt")
    q=Queue(); q.add("final.mp4","youtube_1080p"); q.add("final.mp4","reels_9x16")
    (out/"encode.sh").write_text(q.shell_script(),encoding="utf-8"); made.append("encode.sh")
    Project("Demo","photo",{"demo":True}).save(out/"demo.ncproj.json"); made.append("demo.ncproj.json")
    return made

def main(argv=None):
    p=argparse.ArgumentParser(prog="northcreate",description="NorthCreate Studio — open-source creative suite")
    p.add_argument("--version",action="version",version=__version__)
    sub=p.add_subparsers(dest="cmd")
    sub.add_parser("modules")
    d=sub.add_parser("demo"); d.add_argument("--out",default="northcreate-demo")
    s=sub.add_parser("serve"); s.add_argument("--port",type=int,default=8810); s.add_argument("--host",default="127.0.0.1")
    sub.add_parser("gui")
    f=sub.add_parser("photo-filter"); f.add_argument("input"); f.add_argument("filter"); f.add_argument("--out",required=True)
    a=sub.add_parser("audio-info"); a.add_argument("input")
    args=p.parse_args(argv)
    if args.cmd=="modules":
        print(json.dumps(MODULES,indent=2)); return 0
    if args.cmd=="demo":
        print("\n".join(_demo(args.out))); return 0
    if args.cmd=="serve":
        from .webui import serve; serve(args.host,args.port); return 0
    if args.cmd=="gui":
        from .gui import main as gui_main; return gui_main()
    if args.cmd=="photo-filter":
        from .photo import Image; Image.load_ppm(args.input).apply_filter(args.filter).save_ppm(args.out)
        print(args.out); return 0
    if args.cmd=="audio-info":
        from .audio import Audio; print(json.dumps(Audio.load_wav(args.input).stats(),indent=2)); return 0
    p.print_help(); return 0

if __name__=="__main__":
    sys.exit(main())

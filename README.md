# NorthCreate Studio

![CI](https://img.shields.io/badge/CI-GitHub%20Actions-blue) ![License](https://img.shields.io/badge/license-MIT-green) ![Python](https://img.shields.io/badge/python-3.11%2B-blue) ![Tests](https://img.shields.io/badge/tests-81-brightgreen)

![NorthCreate Studio banner](assets/banner.svg)

**An open-source creative suite for PC** — photo, vector, video, motion, audio, PDF, layout, catalog, web design and media encoding in one zero-install Python application, with a desktop GUI, a local web UI, a CLI, English/বাংলা interface strings, and navy/gold branding.

> Honest scope: NorthCreate Studio is an original, lightweight creative toolkit. It is **not** a full replacement for Adobe Creative Cloud and does not claim feature parity, file-format compatibility (PSD/AI/PRPROJ/INDD), or Adobe affiliation. See [Honest limits](#honest-limits) and [docs/research.md](docs/research.md).

## Modules

| Module | Workflow class | What actually works today |
|---|---|---|
| **NorthPhoto** | Raster editing (Photoshop-class) | PPM/PGM load/save, grayscale/invert/sepia/brightness/contrast/saturation/threshold, blur/sharpen/edge convolution, crop/resize/rotate/flip, layers with opacity compositing, histogram, batch filters, SVG preview |
| **NorthVector** | Vector illustration (Illustrator-class) | Rect/circle/ellipse/line/polygon/star/text, smooth pen paths (Catmull-Rom → Bézier), layers, SVG export, logo generator |
| **NorthCut** | Video editing (Premiere-class) | Multi-track timeline model, trim/split, overlap detection, SRT captions parse/write/shift, ffmpeg render command export |
| **NorthMotion** | Motion graphics (After Effects / Animate-class) | Keyframe tracks, easing, frame sampling, animated HTML/CSS export, title animation preset |
| **NorthWave** | Audio editing (Audition-class) | 16-bit WAV load/save, trim, gain, normalize, fade in/out, reverse, mix, peak/RMS stats, waveform SVG |
| **NorthPDF** | PDF tools (Acrobat-class) | Create multi-page text PDFs, extract text, metadata, page count, merge, split (simple text PDFs) |
| **NorthPress** | Page layout (InDesign-class) | Poster/brochure/magazine/business-card/invoice templates, headings/paragraphs/lists/tables/page breaks, print HTML + PDF export |
| **NorthCatalog** | Photo catalog (Lightroom-class) | Catalog with tags/ratings/search, develop presets (vivid/mono/warm/soft/golden hour/crisp), JPEG/PNG/PPM metadata sniffing |
| **NorthWeb** | Web/UI design (Dreamweaver / XD-class) | Nav/hero/cards/sections/footer builder, responsive navy/gold HTML/CSS export, landing-page preset |
| **NorthEncode** | Media encoding (Media Encoder-class) | Preset queue (YouTube 1080p/4K, Reels 9:16, WebM, GIF, MP3, WAV, proxy), ffmpeg commands + shell script, progress parsing, size estimation |

Plus: `.ncproj.json` project files, undo/redo history, EN/BN strings, tkinter desktop GUI, local web dashboard.

![Architecture](assets/architecture.svg)

## Download (Windows, no git needed)

**[Download NorthCreate Studio v0.1.0 portable zip](https://github.com/abusamet/northcreate-studio/releases/download/v0.1.0/NorthCreate-Studio-v0.1.0-portable.zip)**

1. Install Python 3.11 or newer.
2. Extract the zip.
3. Double-click `NorthCreate-Studio.bat`.
4. Your browser opens the local web UI at http://127.0.0.1:8810

On macOS/Linux, extract the zip and run `./NorthCreate-Studio.sh`.
Full instructions are in `INSTALL.md` inside the zip.

## Quick start (zero install, Python 3.11+)

```bash
git clone https://github.com/abusamet/northcreate-studio.git
cd northcreate-studio
PYTHONPATH=src python3 -m northcreate demo --out northcreate-demo   # generates real sample files
PYTHONPATH=src python3 -m northcreate modules                      # list the 10 modules (JSON)
PYTHONPATH=src python3 -m northcreate serve                        # web UI at http://127.0.0.1:8810
PYTHONPATH=src python3 -m northcreate gui                          # desktop GUI (needs tkinter + display)
PYTHONPATH=src python3 -m northcreate photo-filter in.ppm sepia --out out.ppm
PYTHONPATH=src python3 -m northcreate audio-info tone.wav
```

Not on PyPI — install from the git URL above, or `pip install .` from a clone.

## Library use

```python
from northcreate.photo import gradient, Layer, composite
from northcreate.vector import logo_canvas
from northcreate.audio import Audio
from northcreate.pdf import save_pdf, extract_text
from northcreate.video import Timeline

gradient(64, 64).sepia().save_ppm("photo.ppm")
logo_canvas("True North").save("logo.svg")
Audio.tone(440, 1.0).fade(0.1, 0.1).normalize().save_wav("tone.wav")
save_pdf("doc.pdf", [["NorthCreate Studio", "Open-source creative suite"]])
print(extract_text("doc.pdf"))

tl = Timeline(); tl.append("clip1.mp4", 5); tl.append("clip2.mp4", 4)
print(tl.ffmpeg_command("final.mp4"))  # run with ffmpeg installed to render
```

## Why

Creative Cloud is 20+ subscription apps. The open-source world answers with excellent single-purpose tools (GIMP, Krita, Inkscape, darktable, Scribus, Kdenlive, Audacity, Blender, Penpot) — but no single lightweight, scriptable, zero-install suite that a small team can read, modify and automate end-to-end. NorthCreate Studio is that readable core: every engine is plain Python stdlib, every module is testable, and exports use open formats (SVG, WAV, PDF, SRT, HTML/CSS, ffmpeg commands). Research and comparison: [docs/research.md](docs/research.md).

## Honest limits

- **Not Adobe parity.** No PSD/AI/INDD/PRPROJ/AEP import, no CMYK print pipeline, no RAW development, no GPU rendering, no AI generative fill.
- Photo engine reads/writes **PPM/PGM** (stdlib); JPEG/PNG are metadata-sniffed in the catalog, not decoded. Convert with your usual tools, or extend `photo.py`.
- Video/motion/encoder modules **model and export** (timeline, keyframes, ffmpeg commands); actual rendering needs `ffmpeg` installed.
- PDF support is a **simple text-PDF subset**: create/extract/merge/split works for text PDFs like the ones NorthCreate generates, not arbitrary compressed/encrypted PDFs.
- Audio is **16-bit WAV** only.
- Desktop GUI needs tkinter and a display; the web UI and CLI work everywhere.

## Roadmap

- PNG/JPEG decode via optional Pillow extra
- More develop presets and batch catalog export
- Timeline preview in web UI, drag-and-drop clips
- PDF form fields and annotations
- Plugin API for custom filters/presets

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Run tests with `PYTHONPATH=src python3 -m unittest discover -s tests`.

## License

MIT — Copyright (c) 2026 Abu Samet Ibna Haque. Adobe, Photoshop, Illustrator, Premiere, After Effects, Audition, Acrobat, InDesign, Lightroom, Animate, XD, Dreamweaver and Media Encoder are trademarks of Adobe Inc.; used here only nominatively for comparison. NorthCreate Studio is not affiliated with or endorsed by Adobe.

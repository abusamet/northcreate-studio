# Research — Adobe product line, open-source equivalents, and the NorthCreate gap

Researched 19 Dec 2026 for Abu Samet Ibna Haque. Original summary; sources listed at the end. Adobe product names are used nominatively for comparison only.

## 1. What Adobe sells today

Adobe Creative Cloud (now marketed as Creative Cloud Pro) bundles **20+ apps** on subscription. Adobe's own pages list, by category:

- **Photography:** Photoshop, Lightroom, Lightroom Classic, Photoshop Express
- **Design:** Photoshop, Illustrator, InDesign, Firefly, Express, Fresco
- **Video:** Premiere, After Effects, Audition, Animate, Character Animator, Media Encoder
- **And more:** Acrobat Pro/Reader, Dreamweaver, Bridge, Capture, Adobe Scan, Fill & Sign, XD (legacy), InCopy, Aero, Portfolio, Fonts, 100 GB cloud storage

Search results in Dec 2026 showed individual-app plans from about US$9.99/mo and All Apps / Pro pricing in the US$52.99–69.99/mo range depending on region and promotion — i.e. roughly US$840/year for an individual at list price. Pricing changes often; verify on Adobe's site before quoting.

The suite's real strength is not any single app: it is **integration** — shared file formats (PSD/AI/INDD/PRPROJ/AEP), Dynamic Link between Premiere and After Effects, shared libraries/fonts/cloud storage, and decades of professional workflow depth (CMYK print, RAW pipelines, GPU effects, AI generative tools).

## 2. Open-source equivalents (the established map)

Every serious 2026 comparison converges on the same FOSS stack:

| Adobe workflow | Best open-source equivalent | Notes |
|---|---|---|
| Photoshop (raster) | **GIMP** (3.x, non-destructive GEGL filters) | Closest functional equivalent; CMYK needs extra steps |
| Photoshop/Fresco (painting) | **Krita** | Superior brush engine; not a RAW catalog |
| Lightroom (RAW/DAM) | **darktable**, RawTherapee, digiKam | Scene-referred RAW pipeline; steeper learning curve |
| Illustrator (vector) | **Inkscape** (1.4.x) | Native SVG; complex AI files don't round-trip cleanly |
| InDesign (layout) | **Scribus** | CMYK/PDF-X print layout; cannot open .indd |
| Premiere (video) | **Kdenlive**, Shotcut | Multi-track NLE on FFmpeg codecs; no PRPROJ import |
| After Effects / 3D | **Blender** | Node compositing, 3D, motion tracking; complex UI for simple titles |
| Audition (audio) | **Audacity** / Tenacity, Ardour | Multitrack, VST, spectral editing |
| XD (UI/UX) | **Penpot** | Collaborative UI design; doesn't open Figma/XD files directly |
| Acrobat (PDF) | PDF Arranger, Stirling-PDF, Okular | Fragmented; no single Acrobat Pro equivalent |
| Dreamweaver (web) | VS Code + frameworks | Code-first won; WYSIWYG largely abandoned |
| Media Encoder | **FFmpeg** / HandBrake | The engine under most tools |

Key structural facts from the comparisons:

1. **There is no single FOSS Creative Cloud.** The replacement is a collection of focused apps with different UIs, file formats and release cadences.
2. **Proprietary formats don't translate 1:1.** Smart Objects, Lumetri presets, After Effects expressions flatten or fail on import; the practical migration path is rendered intermediates and open formats (SVG, WAV, PDF, SRT).
3. **Each FOSS tool is genuinely production-grade in its niche** (GIMP 3, Inkscape 1.4, darktable 5.x, Kdenlive, Blender) — the gap is integration, automation and approachability, not raw capability.

## 3. The gap NorthCreate Studio fills

None of the above gives a small team or a solo creator:

- **One readable codebase** covering photo/vector/video/motion/audio/PDF/layout/catalog/web/encoding that they can audit, modify and script in an afternoon.
- **Zero-install automation**: stdlib-only Python engines usable from CLI, cron, CI or an AI agent, with open-format exports (SVG/WAV/PDF/SRT/HTML/ffmpeg commands).
- **Bilingual EN/বাংলা** interface and Bangladesh-first defaults (navy/gold True North branding) for creators priced out of a US$840/year subscription.

NorthCreate Studio therefore does **not** try to clone Photoshop. It implements the *core engine* of each workflow class honestly — real filters, real WAV processing, real PDF generation, real timeline/keyframe models, real ffmpeg export — in original code, and documents exactly where the professional tools remain stronger (see README "Honest limits"). Users who outgrow a module graduate to GIMP/Inkscape/Kdenlive/etc. with their open-format files intact.

## 4. Design decisions from research

- **Open formats only** (SVG, WAV, PDF, SRT, HTML/CSS, JSON project files) — the migration research shows proprietary round-tripping is where alternatives fail.
- **ffmpeg as the render backend** via exported commands — same engine Kdenlive/Shotcut build on; no fake in-browser rendering claims.
- **Module-per-workflow** mirroring how users already think (photo/vector/video/…) with one project format and undo model.
- **No Adobe assets, icons, code or trade dress**; original name (NorthCreate Studio), original navy/gold identity, nominative comparison only.

## Sources

- Adobe Creative Cloud product/pricing pages — https://www.adobe.com/creativecloud.html and https://www.adobe.com/products/catalog.html (app list, categories, plan structure; crawled Dec 2026)
- Adobe HelpX, Creative Cloud All Apps FAQ — https://helpx.adobe.com/creative-cloud/help/faq-creative-cloud-all-apps-plan.html
- Ethical.net, "Ethical alternatives to Adobe" (checked 6 Nov 2026) — https://ethical.net/ethical/ethical-alternatives-to-adobe/
- DexHow, "Best free and open-source alternatives to Adobe Creative Cloud" (2026 releases/pricing) — https://dexhow.com/best-free-and-open-source-alternatives-to-adobe-creative-cloud/
- Mobi Tech Updates, "Best Open-Source Alternatives to Adobe Creative Cloud" — https://mobitechupdates.com/best-open-source-alternatives-adobe-creative-cloud/
- Comprehensive Adobe CC alternatives map for Linux (gist) — https://gist.github.com/itachi-re/4032205c11c871a03871f5132a75e3f9

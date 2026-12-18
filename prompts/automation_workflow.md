# Automation workflows

## Batch photo preset
```python
from northcreate.photo import batch_filter
batch_filter(["a.ppm", "b.ppm"], "sepia", "out/")
```

## Social content pack (poster + reel captions + encode queue)
1. NorthPress poster template → PDF/HTML
2. NorthCut timeline + SRT captions → ffmpeg render command
3. NorthEncode queue: `reels_9x16` + `youtube_1080p` → `encode.sh`
4. NorthVector logo SVG overlay asset

## Podcast cleanup
NorthWave: trim → normalize → fade → stats check (peak/RMS/clipping) → NorthEncode `mp3_podcast` command.

## Document pack
NorthPress invoice/brochure → PDF; NorthPDF merge with cover page; metadata check before sending.

#!/usr/bin/env python3
"""Contact sheet of stills: python3 sheet.py <dir-or-files...> <out.jpg> [cols]"""
import glob, os, sys
from PIL import Image, ImageDraw
args = sys.argv[1:]
out = args[-1] if args[-1].endswith(".jpg") else "sheet.jpg"
cols = 6
files = []
for a in args:
    if a.endswith(".jpg"): continue
    files += sorted(glob.glob(os.path.join(a, "*.png"))) if os.path.isdir(a) else [a]
tw, th, g = 360, 640, 12
rows = (len(files) + cols - 1) // cols
sheet = Image.new("RGB", (cols * tw + (cols + 1) * g, rows * th + (rows + 1) * g), (26, 16, 51))
for i, f in enumerate(files):
    im = Image.open(f).convert("RGB").resize((tw, th), Image.LANCZOS)
    x, y = g + (i % cols) * (tw + g), g + (i // cols) * (th + g)
    sheet.paste(im, (x, y))
sheet.save(out, quality=88)
print(out, len(files))

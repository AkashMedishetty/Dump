# Monthly contact sheets. args: outdir, JSON {"YYYY-MM": [{label, files}]}
import sys, json, os
from PIL import Image, ImageDraw, ImageFont
out, months = sys.argv[1], json.loads(sys.argv[2])
os.makedirs(out, exist_ok=True)
FONT = os.path.join(os.path.dirname(__file__), '../../brand/fonts/DMSans.ttf')
def font(sz):
    try:
        f = ImageFont.truetype(FONT, sz)
        try: f.set_variation_by_axes([500])
        except Exception: pass
        return f
    except Exception: return ImageFont.load_default()
WARM, VIOLET, BLUE, GREY = (244,241,235), (42,13,110), (37,99,235), (110,106,122)
TH, GAP, PAD, LBL, W = 300, 14, 60, 34, 2600
NAMES = {'2026-12':'December 2026','2027-01':'January 2027','2027-02':'February 2027'}
for m, items in months.items():
    # tiles: (img, label or None)
    tiles = []
    for it in items:
        for k, f in enumerate(it['files']):
            im = Image.open(f).convert('RGB'); w = round(im.width * TH / im.height)
            tiles.append((im.resize((w, TH), Image.LANCZOS), it['label'] if k == 0 else f'{k+1}/{len(it["files"])}'))
    rows, row, x = [], [], 0
    for t in tiles:
        if x + t[0].width > W - 2*PAD and row: rows.append(row); row, x = [], 0
        row.append(t); x += t[0].width + GAP
    if row: rows.append(row)
    H = PAD + 130 + len(rows) * (TH + LBL + 26) + PAD
    sheet = Image.new('RGB', (W, H), WARM); d = ImageDraw.Draw(sheet)
    d.text((PAD, PAD - 6), 'PurpleHat Events · non-reel social', font=font(26), fill=BLUE)
    d.text((PAD, PAD + 30), NAMES.get(m, m), font=font(64), fill=VIOLET)
    y = PAD + 130
    for r in rows:
        x = PAD
        for im, lab in r:
            sheet.paste(im, (x, y)); d.text((x, y + TH + 8), lab, font=font(17 if '/' not in lab or '·' in lab else 15), fill=VIOLET if '·' in lab else GREY); x += im.width + GAP
        y += TH + LBL + 26
    p = os.path.join(out, f'contact-sheet-{m}.jpg'); sheet.save(p, quality=86, optimize=True); print('sheet', p, sheet.size)

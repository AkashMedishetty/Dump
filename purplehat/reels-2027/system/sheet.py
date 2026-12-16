"""Contact sheet: python3 sheet.py out.jpg "title" still1.png still2.png ...  (6 per row, each 270x480, captioned)."""
import sys, os, re
from PIL import Image, ImageDraw, ImageFont
out, title, files = sys.argv[1], sys.argv[2], sys.argv[3:]
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'brand', 'fonts', 'DMSans.ttf')
cols = 6 if len(files) > 8 else len(files); rows = (len(files) + cols - 1) // cols
tw, th, pad, head, cap = 270, 480, 14, 64, 30
W = cols * tw + (cols + 1) * pad; H = head + rows * (th + cap + pad) + pad
S = Image.new('RGB', (W, H), (244, 241, 235)); d = ImageDraw.Draw(S)
f1 = ImageFont.truetype(FONT, 24); f1.set_variation_by_axes([14, 500]) if hasattr(f1, 'set_variation_by_axes') else None
f2 = ImageFont.truetype(FONT, 16)
d.text((pad, 20), title, fill=(42, 13, 110), font=f1)
for i, f in enumerate(files):
    r, c = divmod(i, cols); x = pad + c * (tw + pad); y = head + r * (th + cap + pad)
    S.paste(Image.open(f).convert('RGB').resize((tw, th), Image.LANCZOS), (x, y))
    m = re.search(r'_([\d.]+)\.png$', f); d.text((x, y + th + 6), f't = {m.group(1)} s' if m else os.path.basename(f), fill=(26, 16, 51), font=f2)
S.save(out, quality=90); print('sheet', out, S.size)

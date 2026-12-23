"""A contact sheet of a folder, every picture with its frame number.   sheet.py <folder> <out.jpg> <cell width> <columns> [every n-th] [first-last]"""
import sys, os; from PIL import Image, ImageDraw, ImageFont
d, o, w, c = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); n = int(sys.argv[5]) if len(sys.argv) > 5 else 1; a, b = map(int, sys.argv[6].split('-')) if len(sys.argv) > 6 else (0, 10**6)
F = [f for f in sorted(p for p in os.listdir(d) if p[0] != '.' and p[-4:] in ('.jpg', '.png')) if a <= int(f[:4]) < b][::n]; h = w*16//9; im = Image.new('RGB', (c*(w+6), -(-len(F)//c)*(h+6))); g = ImageDraw.Draw(im); t = ImageFont.truetype('/opt/phe/ttf/AnekLatin-Medium.ttf', max(14, w//12))
for i, f in enumerate(F): x, y = (i % c)*(w+6), (i//c)*(h+6); im.paste(Image.open(d+'/'+f).convert('RGB').resize((w, h), Image.LANCZOS), (x, y)); s = f[:4].lstrip('0') or '0'; g.rectangle((x, y+h-w//9, x+w//4, y+h), fill=(0, 0, 0)); g.text((x+4, y+h-w//9), s, font=t, fill=(255, 255, 255))
im.save(o, quality=86); print(len(F), 'pictures', im.size)

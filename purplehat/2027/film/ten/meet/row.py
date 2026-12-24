"""Puts test pictures side by side: row.py <out.jpg> <height> <picture> ..."""
import sys
from PIL import Image
I = [Image.open(p).convert('RGB') for p in sys.argv[3:]]; h = int(sys.argv[2]); I = [i.resize((round(i.width*h/i.height), h), Image.LANCZOS) for i in I]; R = Image.new('RGB', (sum(i.width for i in I)+6*(len(I)-1), h)); x = 0
for i in I: R.paste(i, (x, 0)); x += i.width+6
R.save(sys.argv[1], quality=90)

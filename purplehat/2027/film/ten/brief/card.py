"""python card.py <outdir>   the card as height and colour: five lines pressed deep into thick cotton board. card<k>.npz: k lines printed. 100 pixels a centimetre."""
import sys, numpy as np, cv2; from PIL import Image, ImageDraw, ImageFont
PX = 100; CW, CH = 13., 18.; X0 = 2.35; SIZE = 1.62; LEAD = 2.25; TOPY = 3.35          # card in cm; left edge of the words, size of the type, distance of the lines, first baseline from the upper edge
ROWS = (('1', 'Why.'), ('2', 'For whom.'), ('3', 'When.'), ('4', 'Where.'), ('5', 'Roughly'), ('', 'how much.'))
FACE = '/opt/phe/ttf/AnekLatin-ExpandedExtraBold.ttf'; SS = 2
def base(r): return TOPY+LEAD*r+(.25 if r >= 0 else 0)
def rows(k): return ROWS[:k] if k < 5 else ROWS
def mask(k):
    im = Image.new('L', (int(CW*PX*SS), int(CH*PX*SS)), 0); g = ImageDraw.Draw(im); nb = Image.new('L', im.size, 0); h = ImageDraw.Draw(nb); f, n = ImageFont.truetype(FACE, int(SIZE*PX*SS)), ImageFont.truetype(FACE, int(.80*PX*SS))
    for r, (a, s) in enumerate(rows(k)): y = base(r)*PX*SS; g.text((X0*PX*SS, y), s, font=f, fill=255, anchor='ls'); a and h.text((1.0*PX*SS, y), a, font=n, fill=255, anchor='ls')
    q = lambda i: cv2.resize(np.asarray(i, np.float32)/255, (int(CW*PX), int(CH*PX)), interpolation=cv2.INTER_AREA); return q(im), q(nb)
def build(k, seed=1):
    a, b = mask(k); m = np.maximum(a, b); g = np.random.default_rng(seed); H, W = m.shape; blur = lambda x, s: cv2.GaussianBlur(x, (0, 0), s); noise = lambda s: (lambda n: n/n.std())(blur(g.normal(0, 1, (H, W)).astype(np.float32), s))
    down = np.clip(blur(m, 2.2)*1.9-.42, 0, 1); lip = np.clip(blur(m, 7.)-down, 0, 1)          # steep wall, a soft shoulder that is drawn down with it
    fib = .5*noise(1.1)+.7*noise(2.6)+.6*noise(7.); dn = np.clip(blur(b, 2.2)*1.9-.42, 0, 1); z = -.175*down+.095*dn-.060*lip*1.4+.0016*fib*(1-.75*down)+.004*noise(60.)
    wear = np.clip(.5+.23*noise(1.4)+.28*noise(9.), 0, 1); ink = np.clip(blur(m, .8)*1.25-.12, 0, 1); ink = ink*(1-.16*np.clip(wear-.72, 0, 1)*3); rim = np.clip(blur(m, 3.)*(1-blur(m, 3.))*4, 0, 1)*ink
    ind, blu, pap = (np.float32([int(h[i:i+2], 16) for i in (0, 2, 4)])/255 for h in ('2A0D6E', '1C55EE', 'FBFAF6')); part = (b > a).astype(np.float32); part = cv2.dilate(part, np.ones((9, 9)))[..., None]; col = ind*(1-part)+blu*part; col = col*(1-.35*rim[..., None]); C = pap*(1+.012*fib[..., None]*0)*(1-ink[..., None])+col*ink[..., None]
    return z.astype(np.float32), np.clip(C, 0, 1), ink
if __name__ == '__main__':
    for k in range(6):
        z, C, ink = build(k); np.savez(sys.argv[1]+'/card%d.npz' % k, z=z); cv2.imwrite(sys.argv[1]+'/card%d.png' % k, np.uint8(C[..., ::-1]*255+.5)); cv2.imwrite(sys.argv[1]+'/card%d-ink.png' % k, np.uint8(ink*255))

"""Everything flat in "2 a.m.": the phone's screen, the two backdrops, the faces on the sample cards, the labels in the store. Drawn once into /opt/phe/work/twoam.
python ten/twoam/art.py"""
import os, glob, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = '/opt/phe/work/twoam/'; FS_ = '/opt/phe/fonts/node_modules/@fontsource/'; SS = 1
OLD = '/opt/phe/ttf/AnekLatin-ExpandedSemiBold.ttf'; LINES = ('Annual', 'Meet', '2027'); BW, BH = 600., 680.                      # the backdrop, in cm
FACES = dict(nice='chewy-latin-400', comic='comic-neue-latin-700', play='playfair-display-latin-700', abril='abril-fatface-latin-400', bebas='bebas-neue-latin-400', paci='pacifico-latin-400', mono='space-mono-latin-700', bodoni='bodoni-moda-latin-700', lora='lora-latin-400', archivo='archivo-black-latin-400', slab='alfa-slab-one-latin-400', baloo='baloo-2-latin-800', fredoka='fredoka-latin-700')
def ttf(k):
    """An open face from npm (@fontsource) as a ttf that Pillow and Blender can read."""
    p = '/opt/phe/ttf/twoam-%s.ttf' % k
    if not os.path.exists(p):
        from fontTools.ttLib import TTFont
        n = FACES[k]; g = TTFont(FS_+n.split('-latin-')[0]+'/files/'+n+'-normal.woff2'); g.flavor = None; g.save(p)
    return p
def F(p, s): return ImageFont.truetype(p, int(s))
def fit(lines, path, wide, high, lead):
    """The size at which the widest line fills wide (px)."""
    q = F(path, 1000); w = max(q.getbbox(t)[2]-q.getbbox(t)[0] for t in lines); return wide/w*1000
def backdrop(path, face, ink, ground, wide, lead, top, res=3.4, wob=0.):
    """One print, 0..1 ink as a separate mask, so that the cloth's colour is made in the shader."""
    w, h = int(BW*res), int(BH*res); m = Image.new('L', (w, h), 0); d = ImageDraw.Draw(m); s = fit(LINES, face, wide*w, h, lead); f = F(face, s); y = top*h
    for i, t in enumerate(LINES): d.text((w/2, y+i*lead*s), t, 255, font=f, anchor='ms')
    m.save(OUT+path+'.png'); return m
def call(f, W=1080, H=2340, at='2:04'):
    """The screen while it rings."""
    y, x = np.mgrid[0:H, 0:W].astype(np.float32); g = np.zeros((H, W, 3), np.float32); u = np.clip(y/H, 0, 1)[..., None]; a, b = np.float32([37, 99, 235]), np.float32([16, 24, 120]); g = a*(1-u)+b*u; r = np.hypot(x-W*.5, y-H*.42)
    ph = f/1.
    for k in range(3): q = (ph*26+k*150) % 450; g += (np.exp(-((r-190-q)/16)**2)*(1-q/450)*70)[..., None]
    im = Image.fromarray(np.uint8(np.clip(g, 0, 255))); d = ImageDraw.Draw(im); S = '/opt/phe/ttf/AnekLatin-ExpandedSemiBold.ttf'; M = '/opt/phe/ttf/AnekLatin-ExpandedMedium.ttf'
    d.text((W/2, 330), at, 'white', font=F(S, 250), anchor='ms'); d.ellipse((W/2-190, H*.42-190, W/2+190, H*.42+190), fill='white'); d.text((W/2, H*.42+78), 'C', (31, 91, 234), font=F(OLD, 250), anchor='ms')
    d.text((W/2, 1480), 'Client', 'white', font=F(S, 215), anchor='ms'); d.text((W/2, 1590), 'calling', (205, 222, 255), font=F(M, 84), anchor='ms')
    for cx, c, rot in ((W*.26, (12, 16, 78), 135), (W*.74, (255, 255, 255), 0)):
        cy = 1960; d.ellipse((cx-128, cy-128, cx+128, cy+128), fill=c); g_ = Image.new('L', (256, 256), 0); e = ImageDraw.Draw(g_); e.arc((40, 20, 236, 216), 100, 170, 255, 40); e.rounded_rectangle((34, 76, 86, 122), 14, 255); e.rounded_rectangle((116, 172, 168, 224), 14, 255); g_ = g_.rotate(rot, resample=3); im.paste(Image.new('RGB', (256, 256), (255, 255, 255) if c[0] < 100 else (31, 91, 234)), (int(cx-128), int(cy-128)), g_)
    return im
def talk(level, W=1080, H=2340, at='2:04'):
    """The screen while somebody speaks: level 0..1 opens the bars."""
    y = np.mgrid[0:H, 0:W][0].astype(np.float32); u = (y/H)[..., None]; g = np.float32([37, 99, 235])*(1-u)+np.float32([16, 24, 120])*u; im = Image.fromarray(np.uint8(g)); d = ImageDraw.Draw(im); S = '/opt/phe/ttf/AnekLatin-ExpandedSemiBold.ttf'
    d.text((W/2, 480), 'Client', 'white', font=F(S, 215), anchor='ms'); d.text((W/2, 610), at+' am', (205, 222, 255), font=F(S, 90), anchor='ms')
    for i in range(9): k = .35+.65*abs(math.sin(i*2.1+.6)); h = 34+level*430*k*math.exp(-((i-4)/3.6)**2); x = W/2+(i-4)*92; d.rounded_rectangle((x-27, 1160-h, x+27, 1160+h), 27, fill='white')
    d.ellipse((W/2-128, 1960-128, W/2+128, 1960+128), fill='white'); d.rounded_rectangle((W/2-70, 1936, W/2+70, 1984), 20, fill=(31, 91, 234)); return im
def main():
    os.makedirs(OUT, exist_ok=True); [ttf(k) for k in FACES]
    backdrop('old', OLD, 0, 0, .80, .98, .335); backdrop('nice', ttf('nice'), 0, 0, .80, .83, .335)
    for i in range(18): call(i).resize((540, 1170), Image.LANCZOS).save(OUT+'call%02d.png' % i)
    for i in range(9): talk(i/8).resize((540, 1170), Image.LANCZOS).save(OUT+'talk%d.png' % i)
    for i in range(18): call(i, at='3:12').resize((540, 1170), Image.LANCZOS).save(OUT+'late-call%02d.png' % i)
    for i in range(9): talk(i/8, at='3:12').resize((540, 1170), Image.LANCZOS).save(OUT+'late-talk%d.png' % i)
if __name__ == '__main__': main()

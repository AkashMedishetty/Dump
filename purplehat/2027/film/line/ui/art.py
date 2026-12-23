"""python art.py <folder>      The poster of the event as a picture (blue, white type, a halftone sun) and what the LED wall shows. Masks: white = paper or light, black = blue."""
import sys, math, numpy as np; from PIL import Image, ImageDraw, ImageFont
T = '/opt/phe/ttf/AnekLatin-%s.ttf'
def fnt(face, px): return ImageFont.truetype(T % face, px)
def put(d, xy, s, face, px, v=255, a='ls'): d.text(xy, s, font=fnt(face, px), fill=v, anchor=a)
def halftone(im, cx, cy, R, pitch, ang=22.5, v=255):
    """A round sun, printed as dots: full in its middle, thinning out downwards."""
    d = ImageDraw.Draw(im); a = math.radians(ang); n = int(2.2*R/pitch)
    for i in range(-n, n+1):
        for j in range(-n, n+1):
            x, y = pitch*(i*math.cos(a)-j*math.sin(a)), pitch*(i*math.sin(a)+j*math.cos(a)); q = math.hypot(x, y)
            if q > R: continue
            k = .96-.80*(y+R)/(2*R); r = pitch*.72*math.sqrt(max(k, 0)); d.ellipse([cx+x-r, cy+y-r, cx+x+r, cy+y+r], fill=v)
def poster(w=2300, h=3200):
    im = Image.new('L', (w, h), 0); halftone(im, w*.66, h*.30, w*.46, 62); d = ImageDraw.Draw(im); m = w*.075
    for i, s in enumerate(('Save', 'the', 'date.')): put(d, (m, h*(.58+.125*i)), s, 'ExpandedExtraBold', 470)
    d.rectangle([m, h*.895, w-m, h*.899], fill=255); put(d, (m, h*.950), '12.03.27', 'ExpandedSemiBold', 128); put(d, (w-m, h*.950), 'Hyderabad', 'ExpandedSemiBold', 128, a='rs'); return im
def home(w=1080, h=2340):
    """The same poster on the phone."""
    im = Image.new('L', (w, h), 0); halftone(im, w*.66, h*.255, w*.50, 32); d = ImageDraw.Draw(im); m = w*.08
    for i, s in enumerate(('Save', 'the', 'date.')): put(d, (m, h*(.51+.0855*i)), s, 'ExpandedExtraBold', 236)
    d.rectangle([m, h*.733, w-m, h*.7365], fill=255); put(d, (m, h*.768), '12.03.27', 'ExpandedSemiBold', 54); put(d, (w-m, h*.768), 'Hyderabad', 'ExpandedSemiBold', 54, a='rs'); return im
if __name__ == '__main__': o = sys.argv[1]; poster().save(o+'/poster.png'); a = np.asarray(home(), np.float32)[..., None]/255; Image.fromarray((np.array([37, 99, 235])*(1-a)+255*a).round().astype(np.uint8)).save(o+'/home.png'); print('poster, home')

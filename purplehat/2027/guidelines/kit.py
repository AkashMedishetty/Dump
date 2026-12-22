"""The building blocks of the 2027 brand book: light, mark, type, pages. build.py writes the pages."""
import json, os, math, re, base64
H = os.path.dirname(os.path.abspath(__file__)); L = json.load(open(H+'/../../brand/logo.json')); LW, LH, RD = L['width'], L['height'], L['rd']; BLU, IND, SKY, INK, WHT, SHD = '#2563EB', '#2A0D6E', '#4F8BFF', '#0D0822', '#FFFFFF', '#E1EDF9'; TOTAL = 33
def lum(h): v = [int(h[i:i+2], 16)/255 for i in (1, 3, 5)]; v = [x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4 for x in v]; return .2126*v[0]+.7152*v[1]+.0722*v[2]
def contrast(a, b): a, b = sorted((lum(a), lum(b)), reverse=True); return (a+.05)/(b+.05)
def mark(st=IND, dt=BLU, style='', cls='', extra='', vb=None): return '<svg class="%s" style="%s" viewBox="%s"><path fill="%s" d="%s"/>%s%s</svg>' % (cls, style, vb or '0 0 %s %s' % (LW, LH), st, L['outline'], ''.join('<circle cx="%s" cy="%s" r="%s" fill="%s"/>' % (d['x'], d['y'], RD, dt) for d in L['dots']), extra)
def logo(name, style=''): s = open(H+'/../logo/phe-%s.svg' % name).read(); return s.replace('<svg ', '<svg style="%s" ' % style, 1)
def part(id_, fill): return '<path fill="%s" d="%s"/>' % (fill, L['outline_parts'][id_])
def ring(r, w=None, c=BLU, n=None, style=''):
    """The dashed ring: the floor-tape circle a thing will stand in."""
    w = w or r*.105; n = n or 16; C = 2*math.pi*r; d = C/n; R = r+w; return '<svg style="width:%.1fpx;height:%.1fpx;overflow:visible;%s" viewBox="%.1f %.1f %.1f %.1f"><circle r="%.1f" fill="none" stroke="%s" stroke-width="%.1f" stroke-dasharray="%.2f %.2f"/></svg>' % (2*R, 2*R, style, -R, -R, 2*R, 2*R, r, c, w, d*.61, d*.39)
def dot(r, c=BLU, style=''): return '<i class="dot" style="width:%.1fpx;height:%.1fpx;background:%s;%s"></i>' % (2*r, 2*r, c, style)
def light(n, tone, x=None, w=1500, rows=3, cols=2, y=-120, h=470, k=None):
    """The window's light on the floor of page n. The wall is along the top, so the bars across stay level and the posts lean with the sun: morning on page 1, evening on the last."""
    t = (n-1)/(TOTAL-1); lean = -1.05+2.1*t if k is None else k; x = (560-700*t) if x is None else x; a, b = {'white': (SHD, WHT), 'blue': ('#1C52D0', BLU), 'floor': ('#C9DEF5', '#DDEAF9'), 'ink': (INK, '#150D33'), 'indigo': (IND, '#33127F')}[tone]; g = 11; P = []
    for c in range(cols):
        for r in range(rows):
            x0, x1, y0, y1 = x+c*w/cols+g, x+(c+1)*w/cols-g, y+r*h+g, y+(r+1)*h-g; P.append('M%.1f %.1fL%.1f %.1fL%.1f %.1fL%.1f %.1fZ' % (x0-lean*(y0-y), y0, x1-lean*(y0-y), y0, x1-lean*(y1-y), y1, x0-lean*(y1-y), y1))
    return '<svg class="light" viewBox="0 0 1920 1080"><rect width="1920" height="1080" fill="%s"/><path fill="%s" d="%s"/></svg>' % (a, b, ''.join(P))
def sun_shadow(n, d=26): t = (n-1)/(TOTAL-1); return '%.0fpx %.0fpx 0' % (d*(1.05-2.1*t), d)
PAGES = []
def page(body, tone='white', bg=None, foot=True, num='', **k):
    """One page. tone: white, blue, ink, indigo. bg: a picture instead of the floor."""
    n = len(PAGES)+1; b = '<img class="full" src="%s">' % bg if bg else light(n, tone, **k); f = '<div class="foot"><span>PurpleHat Events</span><span>Brand guidelines 2027</span><b style="color:%s">%d</b></div>' % (num or 'inherit', n) if foot else ''; PAGES.append('<section class="page %s" id="p%d">%s<div class="in">%s</div>%s</section>' % (tone, n, b, body, f)); return n
def T(s, cls='', style=''): return '<h2 class="%s" style="%s">%s</h2>' % (cls, style, s)
def P(s, cls='', style=''): return '<p class="%s" style="%s">%s</p>' % (cls, style, s)
def at(x, y, w, body, h=None, cls='', style=''): return '<div class="at %s" style="left:%spx;top:%spx;width:%spx;%s%s">%s</div>' % (cls, x, y, w, 'height:%spx;' % h if h else '', style, body)
def pic(src, x, y, w, h, pos='50% 50%', style=''): return '<div class="at pic" style="left:%spx;top:%spx;width:%spx;height:%spx;%s"><img src="%s" style="object-position:%s"></div>' % (x, y, w, h, style, src, pos)
CSS = open(H+'/book.css').read() if os.path.exists(H+'/book.css') else ''
def html(): return '<!doctype html><html lang="en"><meta charset="utf-8"><title>PurpleHat Events. Brand guidelines 2027</title><meta name="viewport" content="width=1920"><style>%s</style><body>%s</body></html>' % (CSS, ''.join(PAGES))

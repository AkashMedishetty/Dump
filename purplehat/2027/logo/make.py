"""python make.py      writes every 2027 logo file next to this script.
The mark is taken as it is from brand/logo.json. The name and the line are Anek Latin Expanded, turned into outlines, and set exactly as wide as the mark."""
import json, os; from fontTools.ttLib import TTFont; from fontTools.pens.svgPathPen import SVGPathPen; from fontTools.pens.transformPen import TransformPen; from fontTools.pens.boundsPen import BoundsPen; from fontTools.varLib.instancer import instantiateVariableFont
H = os.path.dirname(os.path.abspath(__file__)); L = json.load(open(H+'/../../brand/logo.json')); W, HT, RD = L['width'], L['height'], L['rd']; IND, BLU, SKY, INK = '#2A0D6E', '#2563EB', '#4F8BFF', '#0D0822'; X = 4*RD                 # X: two dots, the clear space
_F = {}
def font(wg):
    if wg not in _F: f = TTFont(H+'/../fonts/anek-latin.woff2'); _F[wg] = instantiateVariableFont(f, dict(wght=wg, wdth=125))
    return _F[wg]
def words(s, wg, width=None, size=None, x=0., y=0., track=0.):
    """The outline of a line of text: exactly 'width' wide (ink to ink) or at a size; baseline at y. Returns path, size, cap height, width."""
    f = font(wg); gs, cm, up = f.getGlyphSet(), f.getBestCmap(), f['head'].unitsPerEm; k = f['kern'].kernTables[0].kernTable if 'kern' in f else {}; adv = 0; P = []
    for c in s: n = cm[ord(c)]; P.append((n, adv)); adv += gs[n].width+track*up
    def run(pen, m):
        for n, a in P: gs[n].draw(TransformPen(pen, (m[0], 0, 0, m[3], m[0]*a+m[4], m[5])))
    b = BoundsPen(gs); run(b, (1, 0, 0, 1, 0, 0)); x0, y0, x1, y1 = b.bounds; q = width/(x1-x0) if width else size/up; p = SVGPathPen(gs, ntos=lambda v: ('%.2f' % v).rstrip('0').rstrip('.')); run(p, (q, 0, 0, -q, x-x0*q, y)); return p.getCommands(), q*up, f['OS/2'].sCapHeight*q, (x1-x0)*q
def mark(st, dt, x=0., y=0., k=1.):
    t = '' if (x, y, k) == (0., 0., 1.) else ' transform="translate(%.3f %.3f) scale(%.4f)"' % (x, y, k); return '<g%s><path fill="%s" d="%s"/><g fill="%s">%s</g></g>' % (t, st, L['outline'], dt, ''.join('<circle cx="%s" cy="%s" r="%s"/>' % (d['x'], d['y'], RD) for d in L['dots']))
N1, N2 = 'PurpleHat Events', 'We compose experiences.'
def stacked(st, dt, tag=False):
    """Mark, name, and the line under it, all the same width: the end of the brand film."""
    p, s, cap, _ = words(N1, 600, W); y = HT+1.55*X; o = mark(st, dt)+'<path fill="%s" d="%s"/>' % (st, words(N1, 600, W, y=y)[0]); h = y+.25*X
    if tag: y2 = y+1.02*X; o += '<path fill="%s" d="%s"/>' % (st, words(N2, 500, W, y=y2)[0]); h = y2+.24*X
    return o, W, h
def line(st, dt):
    """Mark, then the name on two lines, as tall as the mark's strokes."""
    x = W+1.35*X; cap = 47.; f = font(600); up = f['head'].unitsPerEm; size = cap/f['OS/2'].sCapHeight*up; a, _, _, w1 = words('PurpleHat', 600, size=size, x=x, y=cap+1.2); b, _, _, w2 = words('Events', 600, size=size, x=x, y=HT-.8); return mark(st, dt)+'<path fill="%s" d="%s"/><path fill="%s" d="%s"/>' % (st, a, st, b), x+max(w1, w2), HT+.24*X
def svg(body, w, h, pad=0., bg=None, title='PurpleHat Events'): return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="%.2f %.2f %.2f %.2f" role="img"><title>%s</title>%s%s</svg>' % (-pad, -pad, w+2*pad, h+2*pad, title, '<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="%s"/>' % (-pad, -pad, w+2*pad, h+2*pad, bg) if bg else '', body)
C = dict(colour=(IND, BLU), dark=('#FFFFFF', SKY), white=('#FFFFFF', '#FFFFFF'), indigo=(IND, IND), black=('#000000', '#000000'))
if __name__ == '__main__':
    for n, (a, b) in C.items():
        open(H+'/phe-mark-%s.svg' % n, 'w').write(svg(mark(a, b), W, HT)); open(H+'/phe-name-%s.svg' % n, 'w').write(svg(*stacked(a, b))); open(H+'/phe-full-%s.svg' % n, 'w').write(svg(*stacked(a, b, True))); open(H+'/phe-line-%s.svg' % n, 'w').write(svg(*line(a, b)))
    g = L['outline_parts']['P']; d = L['dots'][0]
    for n, (bg, a, b) in dict(colour=('#FFFFFF', IND, BLU), blue=(BLU, '#FFFFFF', '#FFFFFF'), dark=(INK, '#FFFFFF', SKY)).items():
        k = 512*.52/HT; w = 142.; open(H+'/phe-icon-%s.svg' % n, 'w').write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512"><title>PurpleHat Events</title><rect width="512" height="512" fill="%s"/><g transform="translate(%.2f %.2f) scale(%.4f)"><path fill="%s" d="%s"/><circle cx="%s" cy="%s" r="%s" fill="%s"/></g></svg>' % (bg, 256-k*w/2, 256-k*151/2, k, a, g, d['x'], d['y'], RD, b))
    print(len(os.listdir(H))-1, 'files')

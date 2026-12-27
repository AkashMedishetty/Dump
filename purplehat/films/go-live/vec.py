"""Vector toolkit: easing, brand colours, flat 3D slabs with hairline edges, type, cursor, menu. Everything is flat colour."""
import math, os
import numpy as np, skia, uharfbuzz as hb
import geom as G
HERE = os.path.dirname(os.path.abspath(__file__)); W, H = 1080, 1920
hx = lambda h: (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255)
VIOLET, BLUE, CREAM, INK, BLACK, LILAC, SKY, DEEP, WHITE = map(hx, ('2A0D6E', '2563EB', 'F4F1EB', '1A1033', '050308', 'B7A5F5', '8FB4FF', '1B4BBE', 'FFFFFF'))
clamp = lambda x, a=0., b=1.: max(a, min(b, x)); seg = lambda t, a, b: clamp((t - a) / (b - a)); lerp = lambda a, b, k: a + (b - a) * k
smooth = lambda x: x * x * (3 - 2 * x); outq = lambda x: 1 - (1 - x) ** 5; expo = lambda x: 1. if x >= 1 else 1 - 2 ** (-10 * x); inq = lambda x: x ** 3
io = lambda x: 16 * x ** 5 if x < .5 else 1 - (-2 * x + 2) ** 5 / 2
def spring(t, f=2.4, z=.5):
    if t <= 0: return 0.
    w = 2 * math.pi * f; d = w * math.sqrt(1 - z * z); return 1 - math.exp(-z * w * t) * (math.cos(d * t) + z * w / d * math.sin(d * t))
mix = lambda a, b, k: tuple(lerp(x, y, clamp(k)) for x, y in zip(a, b))
def P(col, a=1., stroke=0., cap=False, dash=None):
    p = skia.Paint(AntiAlias=True, Color4f=skia.Color4f(*col[:3], clamp(a)))
    if stroke: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(stroke); p.setStrokeJoin(skia.Paint.kRound_Join); p.setStrokeCap(skia.Paint.kRound_Cap if cap else skia.Paint.kButt_Cap)
    if dash: p.setPathEffect(skia.DashPathEffect.Make(list(dash), 0))
    return p
def poly(rings):
    b = skia.PathBuilder() if hasattr(skia, 'PathBuilder') else None; path = skia.Path() if b is None else b
    for r in rings: path.addPolygon([skia.Point(float(x), float(y)) for x, y in r], True) if hasattr(path, 'addPolygon') else path.addPoly([skia.Point(float(x), float(y)) for x, y in r], True)
    return path if b is None else path.detach()
def line(pts):
    return skia.Path.Polygon([skia.Point(float(x), float(y)) for x, y in pts], False) if hasattr(skia.Path, 'Polygon') else skia.Path().addPoly([skia.Point(float(x), float(y)) for x, y in pts], False)
rings_of = lambda g: [np.array(r.coords)[:-1] for r in ([g.exterior] + list(g.interiors))]

# ---- logo pieces (logo units, y down)
PART = {k: rings_of(G.outline(v)) for k, v in G.PARTS.items()}
DOT = [rings_of(G.dot(i)) for i in range(3)]
CEN = {s: G.sample(s, 1.) for s in G.ORDER}
ALL = {**PART, 'd0': DOT[0], 'd1': DOT[1], 'd2': DOT[2]}

# ---- flat 3D: rotate about the piece's pivot, perspective project
class Cam:
    def __init__(s, cx=540, cy=930, k=2.05, ry=0., rx=0., rz=0., f=1500., pivot=(G.W / 2, G.H / 2)):
        s.cx, s.cy, s.k, s.f, s.pv = cx, cy, k, f, pivot; a, b, c = ry, rx, rz
        Ry = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]); Rx = np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]]); Rz = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
        s.R = Rx @ Ry @ Rz
    def __call__(s, p, z=0., off=(0, 0, 0)):
        p = np.asarray(p, float); q = np.stack([p[:, 0] - s.pv[0] + off[0], p[:, 1] - s.pv[1] + off[1], np.full(len(p), z + off[2], float)], 1) @ s.R.T * s.k; w = s.f / np.maximum(s.f + q[:, 2], 40)
        return np.stack([s.cx + q[:, 0] * w, s.cy + q[:, 1] * w], 1)
def sgn(r): x, y = r[:, 0], r[:, 1]; return np.sign((x * np.roll(y, -1) - np.roll(x, -1) * y).sum())
def walls(fr, bk, o=1):
    """side quads that face the viewer; o = winding of the outer ring at rest"""
    out = []
    for a, b in zip(fr, bk):
        a2, b2 = np.roll(a, -1, 0), np.roll(b, -1, 0); d1, d2 = a2 - b, b2 - a; ar = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]
        for i in np.nonzero(ar * o < 0)[0]: out.append(np.array([a[i], a2[i], b2[i], b[i]]))
    return out
def slab(c, rings, cam, depth, face, side, edge=None, off=(0, 0, 0), fa=1., sa=1., ew=2.2, ea=1., back=None, bea=0.):
    fr = [cam(r, -depth / 2, off) for r in rings]; bk = [cam(r, depth / 2, off) for r in rings]; q = walls(fr, bk, sgn(max(rings, key=lambda r: np.ptp(r[:, 0]) * np.ptp(r[:, 1]))))
    if back is not None: c.drawPath(poly(bk), P(back, fa))
    if bea: c.drawPath(poly(bk), P(edge, bea, ew * .6))
    if q and sa: c.drawPath(poly(q), P(side, sa))
    if fa: c.drawPath(poly(fr), P(face, fa))
    if edge is not None: c.drawPath(poly(fr), P(edge, ea, ew))
    return fr, bk

# ---- type
class Face:
    def __init__(s, file, track=-.01):
        s.path = os.path.join(HERE, 'fonts', file); s.tf = skia.Typeface.MakeFromFile(s.path); s.hb = hb.Font(hb.Face(hb.Blob.from_file_path(s.path))); s.track = track; s.font = skia.Font(s.tf, 1000); s.font.setHinting(skia.FontHinting.kNone); s.font.setSubpixel(True); s.memo = {}
    def glyphs(s, text):
        """[(x, path, advance)] in 1000 upm units"""
        if text not in s.memo:
            b = hb.Buffer(); b.add_str(text); b.guess_segment_properties(); hb.shape(s.hb, b, {'kern': True}); u = 1000 / s.hb.face.upem; x = 0; out = []
            for i, p in zip(b.glyph_infos, b.glyph_positions): out.append((x + p.x_offset * u, s.font.getPath(i.codepoint), p.x_advance * u)); x += p.x_advance * u + s.track * 1000
            s.memo[text] = (out, x - s.track * 1000)
        return s.memo[text]
    def draw(s, c, text, x, y, size, paint, align=0., track=None):
        g, w = s.glyphs(text); k = size / 1000; ex = 0 if track is None else track * 1000; w = w + ex * (len(g) - 1); c.save(); c.translate(x - w * k * align, y); c.scale(k, k)
        for i, (gx, p, _) in enumerate(g):
            if p: c.save(); c.translate(gx + ex * i, 0); c.drawPath(p, paint); c.restore()
        c.restore(); return w * k
F5, F6, F7 = Face('DMSans-500.ttf'), Face('DMSans-600.ttf', 0), Face('DMSans-700.ttf', -.015)
def flatten(path, n=9):
    rings, cur = [], []
    for v, p in path:
        p = [(q.x(), q.y()) for q in p]; v = str(v)
        if 'Move' in v: cur = [p[0]]
        elif 'Line' in v: cur.append(p[-1])
        elif 'Quad' in v or 'Conic' in v:
            a, b, d = p[-3:]; cur += [((1 - u) ** 2 * a[0] + 2 * u * (1 - u) * b[0] + u * u * d[0], (1 - u) ** 2 * a[1] + 2 * u * (1 - u) * b[1] + u * u * d[1]) for u in np.linspace(0, 1, n + 1)[1:]]
        elif 'Cubic' in v:
            a, b, d, e = p[-4:]; cur += [tuple((1 - u) ** 3 * a[i] + 3 * u * (1 - u) ** 2 * b[i] + 3 * u * u * (1 - u) * d[i] + u ** 3 * e[i] for i in (0, 1)) for u in np.linspace(0, 1, n + 1)[1:]]
        elif 'Close' in v and len(cur) > 2:
            r = np.array(cur); r = r[:-1] if np.allclose(r[0], r[-1]) else r; keep = np.linalg.norm(r - np.roll(r, 1, 0), axis=1) > 1e-6; rings.append(r[keep]); cur = []
    return rings

# ---- interface pieces
def rrect(x, y, w, h, r): return skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r)
def cursor(c, x, y, col, ink, s=1., a=1., press=0., label='purplehat'):
    c.save(); c.translate(x, y); c.scale(s * (1 - .14 * press), s * (1 - .14 * press)); p = skia.Path(); p.moveTo(0, 0); p.lineTo(31, 13.5); p.lineTo(10.5, 33); p.close()
    c.drawPath(p, P(col, a, 5)); c.drawPath(p, P(col, a)); w = F6.glyphs(label)[1] * .030
    c.drawRRect(rrect(30, 30, w + 40, 50, 25), P(col, a)); F6.draw(c, label, 50, 65.5, 30, P(ink, a)); c.restore()
def menu(c, x, y, items, k, hot, bg, fg, hotc, hot_ink, w=300, rowh=62, press=0.):
    """k: open 0-1, rows cascade; hot: (index, 0-1)"""
    if k <= 0: return
    n = len(items); h = 28 + rowh * n; c.save(); c.translate(x, y); e = outq(clamp(k * 1.5)); c.clipRRect(rrect(0, 0, w, 28 + (h - 28) * e, 26), True); c.drawRRect(rrect(0, 0, w, h, 26), P(bg, 1))
    for i, tx in enumerate(items):
        a = seg(k, .1 + i * .15, .45 + i * .15); yy = 14 + rowh * i; on = hot[1] if hot[0] == i else 0
        if on: q = 12 + 4 * press; c.drawRRect(rrect(q, yy + 3, w - 2 * q, rowh - 6, 18), P(hotc, on))
        F6.draw(c, tx, 34, yy + 41, 27, P(mix(fg, hot_ink, on), a * (1 if on > .5 else .62)), track=.045)
    c.restore()
def handles(c, x0, y0, x1, y1, col, k=1., w=3.):
    m = 18 * (1 - k); x0, y0, x1, y1 = x0 - m, y0 - m, x1 + m, y1 + m; c.drawRect(skia.Rect(x0, y0, x1, y1), P(col, k, w))
    for x in (x0, x1):
        for y in (y0, y1): c.drawRect(skia.Rect.MakeXYWH(x - 9, y - 9, 18, 18), P(col, k))
def keys(t, ks, e=io):
    """[(t, x, y)] -> eased position; each segment eases independently, holds in between when repeated"""
    if t <= ks[0][0]: return ks[0][1:]
    for a, b in zip(ks, ks[1:]):
        if t < b[0]: k = e(seg(t, a[0], b[0])); return tuple(lerp(p, q, k) for p, q in zip(a[1:], b[1:]))
    return ks[-1][1:]

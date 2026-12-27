"""PhE GO LIVE: one logo, 16 seconds, 120 BPM (1 beat = 0.5 s = 15 frames). Loops.
  python film.py sheet out.png t0 t1 fps cols [w]     |  python film.py render outdir [i n]     |  python film.py still out.png t
Build -> house lights -> GO LIVE -> the show -> STRIKE."""
import sys, os, json, math
import numpy as np, cv2
from vec import *
STAGE = os.environ.get('STAGE', ''); FPS = 30; DUR = 16.0; CY = 930
MW, MH = G.W, G.H; S0 = 2.08                                     # resting mark: 913 px wide
to_px = lambda x, y, k, cx=540, cy=CY, ox=MW / 2, oy=MH / 2: (cx + (x - ox) * k, cy + (y - oy) * k)
MENU = ['GO LIVE', 'REHEARSE', 'EDIT', 'STRIKE']


def stroke_part(c, sid, a, b, pt, paint, w=G.SW):
    """round-capped stroke between arc fractions a..b under the transform pt(xy)->px; returns the leading point"""
    p = CEN[sid]; n = len(p) - 1; i, j = int(a * n), max(int(a * n) + 1, int(round(b * n))); q = np.array([pt(*z) for z in p[i:j + 1]]); return q
def outlined(c, q, w, fill, fa, edge, ew, ea=1.):
    """a capsule sweep drawn as real outline: translucent fill + hairline"""
    pa = skia.Paint(AntiAlias=True); pa.setStyle(skia.Paint.kStroke_Style); pa.setStrokeWidth(w); pa.setStrokeCap(skia.Paint.kRound_Cap); pa.setStrokeJoin(skia.Paint.kRound_Join)
    path = line(q); o = skia.PathUtils.FillPathWithPaint(path, pa) if hasattr(skia, 'PathUtils') else None
    if o is None: o = skia.Path(); pa.getFillPath(path, o)
    o = skia.Simplify(o) or o
    if fa: c.drawPath(o, P(fill, fa))
    if ea: c.drawPath(o, P(edge, ea, ew))
def dotted(c, x0, y0, x1, y1, col, a): c.drawLine(x0, y0, x1, y1, P(col, a, 2.2, True, (.1, 9)))
def ring(c, x, y, r, col, a): c.drawCircle(x, y, r, P(col, a, 2.2, True, (.1, 9)))


# ------------------------------------------------------------ 0.0 - 4.5  build, house lights, GO LIVE
def build(c, t):
    dim = io(seg(t, 2.0, 2.42)); bg = mix(BLUE, BLACK, dim); c.clear(skia.Color4f(*bg, 1)); 
    z = expo(seg(t, .96, 1.5)); k = lerp(3.75, S0, z); k = lerp(k, 1.62, io(seg(t, 1.98, 2.5))); k = lerp(k, 2.2, outq(seg(t, 2.98, 3.3)))
    hc = (231.7, 78.0); ox, oy = lerp(hc[0], MW / 2, z), lerp(hc[1], MH / 2, z); pt = lambda x, y: to_px(x, y, k, 540, CY, ox, oy)
    g = 1 - seg(t, 2.0, 2.2); solid = smooth(seg(t, 2.06, 2.42))
    # construction guides, exactly the logo's own tangents and circles
    if g > 0:
        A = .55 * g
        for x, t0 in ((175.24, .0), (199.24, .0), (264.24, .5), (288.24, .5), (.75, 1.0), (24.75, 1.0), (153.86, 1.08), (312.08, 1.25), (438.24, 1.25)):
            e = outq(seg(t, t0, t0 + .3)); X, Y = pt(x, 80); dotted(c, X, Y - 1500 * e, X, Y + 1500 * e, CREAM, A * min(1, e * 2))
        for y, t0 in ((.37, .0), (155.73, .16), (57.09, .5), (25.26, 1.25), (118.27, 1.05)):
            e = outq(seg(t, t0, t0 + .3)); X, Y = pt(231, y); dotted(c, X - 1200 * e, Y, X + 1200 * e, Y, CREAM, A * min(1, e * 2))
        for (x, y, r), t0 in (((231.74, 113.59, 56.5), .5), ((231.74, 113.59, 32.5), .5), ((96.35, 57.51, 57.51), 1.02), ((96.35, 57.51, 33.51), 1.02), ((361.64, 107.98, 51.11), 1.3), ((361.64, 107.98, 27.11), 1.3)):
            e = outq(seg(t, t0, t0 + .3))
            if e > 0: X, Y = pt(x, y); ring(c, X, Y, r * k * lerp(.7, 1, e), CREAM, A * e)
    hl = lambda t0, t1: 1 - .55 * smooth(seg(t, t1, t1 + .25))
    drag = outq(seg(t, 3.5, 3.86)); hblue = smooth(seg(t, 3.0, 3.18)); dy = 62 * drag
    tip = {}
    DR = [('h-stem', -.12, .30, False), ('h-arch', .5, .80, False), ('P', 1.0, 1.36, True), ('E-top', 1.25, 1.5, True), ('E-bowl', 1.25, 1.6, False)]
    ghost = drag * (1 - 0)
    for sid, a, b, rev in DR:
        e = io(seg(t, a, b)) if sid != 'h-stem' else outq(seg(t, a, b))
        if e <= 0 or solid >= 1: continue
        p = CEN[sid][::-1] if rev else CEN[sid]; n = max(2, int(e * (len(p) - 1)) + 1); q = np.array([pt(*z_) for z_ in p[:n]]); tip[sid] = q[-1]
        outlined(c, q, G.SW * k, CREAM, lerp(.22, 1, solid), CREAM, 2.6, hl(a, b))
    dots_t = (1.5, 1.625, 1.75)
    if solid >= 1:
        for n in ('P', 'Et', 'Eb', 'h'):
            r = [np.array([pt(x, y + (dy if n == 'h' else 0)) for x, y in q]) for q in PART[n]]
            if n == 'h' and drag > 0:
                r0 = [np.array([pt(x, y) for x, y in q]) for q in PART[n]]; c.drawPath(poly(r0), P(BLUE, .26 * drag)); 
                for x in (175.24, 199.24, 264.24, 288.24): X, Y = pt(x, 80); dotted(c, X, Y - 1500 * drag, X, Y + 1500 * drag, SKY, .5 * drag)
            c.drawPath(poly(r), P(mix(CREAM, BLUE, hblue) if n == 'h' else CREAM))
            if n == 'h' and hblue > 0: c.drawPath(poly(r), P(WHITE, hblue, 2.6))
    for i, t0 in enumerate(dots_t):
        e = spring(t - t0, 3.2, .42)
        if e > 0:
            x, y = G.DOTS[i]; X, Y = pt(x, y + (dy if i == 1 else 0)); R = G.RD * k * e; c.drawCircle(X, Y, R, P(mix(CREAM, BLUE, hblue if i == 1 else 0), lerp(.22, 1, solid)))
            if i == 1 and hblue > 0: c.drawCircle(X, Y, R, P(WHITE, hblue, 2.6))
            if solid < 1: c.drawCircle(X, Y, R, P(CREAM, hl(t0, t0 + .1), 2.6)); f = seg(t, t0, t0 + .35)
            if solid < 1 and f < 1: c.drawCircle(X, Y, R + 60 * outq(f), P(CREAM, 1 - f, 3))
    # house-lights fader: the brand's toggle, stretched
    s_in = outq(seg(t, 1.72, 1.92)) * (1 - smooth(seg(t, 2.5, 2.68)))
    fx0, fx1, fy = 270, 810, CY + 330
    if s_in > 0:
        kx = lerp(fx0, fx1, dim); c.drawLine(fx0, fy, fx1, fy, P(CREAM, .28 * s_in, 8, True)); c.drawLine(fx0, fy, kx, fy, P(CREAM, s_in, 8, True)); c.drawCircle(kx, fy, 19 * s_in, P(CREAM, s_in))
        F6.draw(c, 'HOUSE LIGHTS', fx0 - 4, fy - 46, 27, P(CREAM, s_in), track=.045); F6.draw(c, f'{int(round(100 * (1 - dim)))}%', fx1 + 6, fy - 46, 27, P(CREAM, s_in), 1.)
    # menu + cursor
    mx, my = 132, CY + 262; hot = smooth(seg(t, 3.92, 4.0)); pr = seg(t, 4.2, 4.25) * (1 - seg(t, 4.3, 4.36))
    menu(c, mx, my, MENU, seg(t, 3.7, 4.0), (0, hot), (.105, .10, .125), CREAM, BLUE, WHITE, press=pr)
    T = lambda s_, d=(0, 0): (tip[s_][0] + d[0], tip[s_][1] + d[1]) if s_ in tip else (0, 0)
    ax = lambda i: pt(*G.DOTS[i])
    if t < .32: x, y = T('h-stem', (0, 12 * k * .9))
    elif t < .5: k_ = io(seg(t, .32, .5)); a_ = T('h-stem', (0, 12 * k * .9)); b_ = pt(187.24, 113.59); x, y = lerp(a_[0], b_[0], k_), lerp(a_[1], b_[1], k_)
    elif t < .82: x, y = T('h-arch') if 'h-arch' in tip else pt(187.24, 113.59)
    elif t < 1.0: k_ = io(seg(t, .82, 1.0)); a_, b_ = pt(276.24, 113.59), pt(86.2, 103.02); x, y = lerp(a_[0], b_[0], k_), lerp(a_[1], b_[1], k_)
    elif t < 1.36: x, y = T('P') if 'P' in tip else pt(86.2, 103.02)
    else:
        a_ = pt(12.75, 106.27); x, y = keys(t, [(1.36, *a_), (1.48, *ax(0)), (1.52, *ax(0)), (1.61, *ax(1)), (1.64, *ax(1)), (1.74, *ax(2)), (1.79, *ax(2)), (1.96, fx0, fy)])
        if t > 2.0: x = lerp(fx0, fx1, dim)
        hh = pt(276.24, 113.59 + dy)
        if t > 2.52: k_ = io(seg(t, 2.62, 2.96)); q = pt(240, 78); x, y = lerp(fx1, q[0], k_), lerp(fy, q[1], k_)
        if t > 3.0: x, y = pt(240, 78 + dy)
        if t > 3.86: k_ = io(seg(t, 3.84, 3.98)); q = pt(240, 78 + dy); x, y = lerp(q[0], mx + 238, k_), lerp(q[1], my + 40, k_)
    cc, ci = (BLUE, WHITE) if (t > 2.2 and t < 3.05) else (CREAM, VIOLET); pr2 = max(seg(t, u - .03, u) * (1 - seg(t, u + .05, u + .12)) for u in (0.5, 1.0, 1.5, 1.625, 1.75, 3.0, 3.5)) if t > .3 else 0
    if t > 3.02: cc, ci = CREAM, VIOLET
    cursor(c, x + 3, y + 3, cc, ci, press=max(pr, pr2))


# ------------------------------------------------------------ 4.5 - 7.5  live: solid slab, then clear slabs, square to camera, then small
def live(c, t):
    c.clear(skia.Color4f(*BLACK, 1)); 
    if t >= 7.0:
        k = 1.05 + .02 * (1 - expo(seg(t, 7.0, 7.3))); pt = lambda x, y: to_px(x, y, k)
        for n in ('P', 'h', 'Et', 'Eb'): c.drawPath(poly([np.array([pt(*q) for q in r]) for r in PART[n]]), P(CREAM))
        for i in range(3): h = seg(t, 7.06 + i * .125, 7.31 + i * .125); x, y = pt(*G.DOTS[i]); c.drawCircle(x, y - 46 * 4 * h * (1 - h), G.RD * k, P(BLUE))
        return
    a = spring(t - 4.48, 1.7, .62); turn = io(seg(t, 5.55, 6.1)); gl = smooth(seg(t, 5.42, 5.66)); out = io(seg(t, 6.72, 7.02))
    k = lerp(lerp(5.4, 4.1, a), S0, io(seg(t, 5.0, 5.75))) * lerp(1, 1.04, seg(t, 6.05, 6.75)); k = lerp(k, 1.07, out)
    ry = lerp(lerp(1.15, .62, a) - .10 * seg(t, 4.6, 5.6), 0, turn); rx = lerp(lerp(.5, .24, a), 0, turn); rz = lerp(lerp(-.5, -.10, a), 0, turn)
    pv = (lerp(231.7, MW / 2, io(seg(t, 5.0, 5.75))), lerp(78, MH / 2, io(seg(t, 5.0, 5.75)))); cam = Cam(540, CY, k, ry, rx, rz, 1700, pv); D = 44 * (1 - out)
    face = mix(CREAM, BLUE, gl); fa = lerp(1, lerp(.80, .34, smooth(seg(t, 6.05, 6.6))), gl); sd = mix(BLUE, DEEP, gl); sa = lerp(1, .85, gl); ed = mix(BLUE, SKY, gl)
    flat = smooth(seg(t, 6.72, 6.98)); face = mix(face, CREAM, flat); fa = lerp(fa, 1, flat)
    P_, E_, D_ = 1 - expo(seg(t, 5.12, 5.62)), 1 - expo(seg(t, 5.25, 5.75)), [1 - expo(seg(t, u, u + .4)) for u in (5.5, 5.62, 5.75)]
    items = [('P', (-420 * P_, -60 * P_, 260 * P_), t > 5.12), ('Et', (420 * E_, -120 * E_, 300 * E_), t > 5.25), ('Eb', (420 * E_, 90 * E_, 200 * E_), t > 5.25), ('h', (0, 0, 0), True)] + [(f'd{i}', (0, 520 * D_[i], 0), D_[i] < 1) for i in range(3)]
    for n, off, on in items:
        if not on: continue
        if n[0] == 'd': slab(c, ALL[n], cam, D, mix(CREAM, BLUE, flat), mix(SKY, BLUE, flat), None, off); continue
        first = n == 'h' and gl < 1; f_, s_, a_, sa_ = (face, sd, fa, sa) if (n == 'h') else (mix(BLUE, CREAM, flat), DEEP, lerp(lerp(.80, .34, smooth(seg(t, 6.05, 6.6))), 1, flat), .85)
        slab(c, ALL[n], cam, D, f_, s_, None if first and gl == 0 else ed, off, a_, sa_, 2.6, (gl if n == 'h' else 1) * (1 - flat), None, .55 * (gl if n == 'h' else 1) * (1 - flat))


# ------------------------------------------------------------ 7.5 - 9.5  the wordmark, drawn on its own metrics
def word_letters(size, x0, base, lead):
    out = []
    for r, w in enumerate(('PurpleHat', 'Events')):
        for x, p, a in F5.glyphs(w)[0]: out.append((x0 + x * size / 1000, base + r * lead, p, a * size / 1000, r))
    return out
def word(c, t):
    b = 0 if t < 8 else 1 if t < 8.5 else 2 if t < 9 else 3
    bg, ink, gr = [((.957, .945, .922), VIOLET, VIOLET), (BLUE, INK, INK), (BLACK, BLUE, None), (BLUE, CREAM, None)][b]; c.clear(skia.Color4f(*bg, 1))
    big = b < 2; size = 200 if big else 124; w = F5.glyphs('PurpleHat')[1] * size / 1000; lead = size * 1.02; x0 = 540 - w / 2; base = CY - lead / 2 + size * .35
    cap, xh, desc = .70 * size, .492 * size, .21 * size
    if big:
        o = (t - 7.5) * 14
        for i in range(-1, 32): x = i * 36 + 0; c.drawLine(x, 0, x, H, P(gr, .085 if b == 0 else .13, 1.6))
        for i in range(-1, 55): y = (i * 36 + CY % 36); c.drawLine(0, y, W, y, P(gr, .085 if b == 0 else .13, 1.6))
        e = expo(seg(t, 7.5, 7.75)) if b == 0 else 1
        for r in range(2):
            y = base + r * lead; col = BLUE if b == 0 else INK
            c.drawRect(skia.Rect(0, y - cap - 13, W * e, y - cap), P(col, .20)); c.drawRect(skia.Rect(0, y, W * e, y + 13), P(col, .20)); dotted(c, 0, y - cap, W * e, y - cap, col, .8); dotted(c, 0, y, W * e, y, col, .8); dotted(c, W * (1 - e), y - xh, W, y - xh, col, .55)
        for x in (x0 + .0815 * size, x0 + w - .02 * size): dotted(c, x, CY - 900 * e, x, CY + 900 * e, BLUE if b == 0 else INK, .55)
    z = 1 + (.025 * expo(seg(t, 7.5 + .5 * b, 7.9 + .5 * b)) if b != 3 else 0); zz = seg(t, 9.36, 9.5) ** 3; z *= 1 + 3.2 * zz
    c.save(); c.translate(540, CY); c.scale(z, z); c.translate(-540 - 300 * zz, -CY)
    for i, (x, y, p, a, r) in enumerate(word_letters(size, x0, base, lead)):
        if p is None or not p.countVerbs(): continue
        c.save()
        if b == 0:
            e = expo(seg(t, 7.46 + i * .022, 7.82 + i * .022)); c.clipRect(skia.Rect(-2000, y - cap - 60, 4000, y + desc + 6)); c.translate(x + 260 * (1 - e) , y + size * 1.1 * (1 - e) * (1 if i % 2 else -1))
        else: c.translate(x, y)
        if b == 2: h = seg(t, 8.84 + i * .012, 9.0 + i * .012 + .1); c.translate(a / 2, 0); c.scale(1, lerp(1, .55, inq(h))); c.translate(-a / 2, 0)
        if b == 3: h = spring(t - 9.0 - i * .016, 3.0, .45); s_ = lerp(.5, 1, h); c.translate(a / 2, 0); c.scale(1, s_); c.translate(-a / 2, 0)
        c.scale(size / 1000, size / 1000); c.drawPath(p, P(ink)); c.restore()
    if b >= 1 and b < 3 or b == 3:
        pass
    c.restore()


# ------------------------------------------------------------ 9.5 - 10.5  giant extruded type sliding behind the clear mark
_T = [(x / 1000, flatten(p, 14)) for x, p, _ in F7.glyphs('PurpleHat Events')[0] if p and p.countVerbs()]
def big(c, t):
    c.clear(skia.Color4f(*BLUE, 1)); k = seg(t, 9.5, 10.5); e = expo(seg(t, 9.42, 9.9)); o = seg(t, 10.24, 10.5) ** 2
    size = 640; X = lerp(1400, 250, e) - 2650 * smooth(seg(t, 9.6, 10.62)) ** 1.05 - 1500 * o
    ry = lerp(-.70, lerp(-.34, .36, smooth(k)), e) + .75 * o
    cam = Cam(540, CY, 1, ry, 0, 0, 1700, (0, 0)); L = sorted(((X + x * size, r) for x, r in _T), key=lambda q: -abs(q[0]))
    for x, r in L:
        if not -2600 < x < 2300: continue
        slab(c, [np.asarray(q) * size / 1000 for q in r], cam, 230, CREAM, mix(BLUE, INK, .34), None, (x, size * .35, 330))
    m = Cam(540, CY, 2.12, lerp(.62, -.30, expo(k * .8)) - 1.0 * o, lerp(.16, -.05, k), 0, 1600)
    for n in ('P', 'Et', 'Eb', 'h', 'd0', 'd1', 'd2'): slab(c, ALL[n], m, 40, WHITE, WHITE, WHITE, (0, 0, 0), .13, .10, 3.2, 1., None, .55)


# ------------------------------------------------------------ 10.5 - 12.0  the palette is made of the logo's own capsules
PBG = (.882, .867, .835)
def palette(c, t):
    c.clear(skia.Color4f(*PBG, 1)); m = io(seg(t, 11.36, 11.72)); cols = [VIOLET, BLUE, CREAM, INK]; tx = ['#2A0D6E', '#2563EB', '', '#1A1033']; ti = [CREAM, WHITE, VIOLET, CREAM]
    w, g, h = 176, 22, 640; x0 = 540 - (4 * w + 3 * g) / 2 + w / 2; k = lerp(1.72, 1.78, expo(seg(t, 11.72, 12)))
    pt = lambda p: np.stack([540 + (p[:, 0] - MW / 2) * k, CY + (p[:, 1] - MH / 2) * k], 1)
    def bar(i, e, rev=1): L = (h - w) / 2 * e; return np.stack([np.full(80, x0 + i * (w + g)), np.linspace(CY - L, CY + L, 80)[::rev]], 1)
    tgt = [(0, 'P', 1), (3, 'h-stem', 1), (3, 'h-arch', 1), (2, 'E-top', 1), (2, 'E-bowl', 1)]
    for i, sid, rv in tgt:
        e = spring(t - 10.47 - .05 * i, 2.0, .62); q = G.resample(CEN[sid], 80); a = bar(i, e, rv); d = clamp(m * 1.0); p = a * (1 - d) + pt(q) * d; ww = lerp(w * min(1, e), G.SW * k, d)
        c.drawPath(line(p), P(mix(cols[i], VIOLET, smooth(seg(t, 11.40, 11.66))), 1, ww, True))
    e = spring(t - 10.52, 2.0, .62)
    for j, (x, y) in enumerate(G.DOTS):
        d = clamp(m); a = bar(1, e * (1 - seg(t, 11.36, 11.5))); q = pt(np.array([[x, y]]))[0]; hop = -120 * 4 * d * (1 - d) * (1 if j != 1 else .4); p = a * (1 - d) + q * d + [0, hop]
        c.drawPath(line(p + np.array([[0, 1e-3 * n] for n in range(80)])), P(BLUE, 1, lerp(w * min(1, e), 2 * G.RD * k, d), True))
    f = smooth(seg(t, 10.7, 10.86)) * (1 - seg(t, 11.32, 11.4))
    if f:
        for i in range(4):
            c.save(); c.translate(x0 + i * (w + g), CY); c.rotate(-90)
            if i == 2: F7.draw(c, 'PurpleHat', 0, 25, 74, P(VIOLET, f), .5)
            else: F6.draw(c, tx[i], 0, 10, 29, P(ti[i], f), .5, track=.03)
            c.restore()


# ------------------------------------------------------------ 12.0 - 13.0  flat colour bands running through the slab
def bands(t, k):
    ss = 2; w, h = int(MW * ss), int(MH * ss); y, x = np.mgrid[0:h, 0:w] / ss; u = (x - 220) / 160; v = (y - 80) / 160
    q = 1.15 * u + .9 * v + .55 * np.sin(1.7 * v + 1.3 * u + 2.2 * k * 3) + .42 * np.sin(2.3 * u - 1.9 * v - 1.6 * k * 3) + 2.3 * k; q = q * 1.55 % 6
    cols = np.array([CREAM, LILAC, VIOLET, VIOLET, SKY, WHITE]); g = np.hypot(*np.gradient(q)) + 1e-6; g = np.minimum(g, .2); i = np.floor(q).astype(int); f = q - i; a = np.clip(.5 + (1 - f) / g, .5, 1)[..., None]
    a = np.where((1 - f)[..., None] < g[..., None] * .5, .5 + (1 - f)[..., None] / g[..., None], 1.); im = cols[i % 6] * a + cols[(i + 1) % 6] * (1 - a); b = np.where(f[..., None] < g[..., None] * .5, .5 + f[..., None] / g[..., None], 1.); im = im * b + cols[(i - 1) % 6] * (1 - b)
    return skia.Image.fromarray(np.dstack([np.clip(im * 255 + .5, 0, 255).astype(np.uint8), np.full((h, w), 255, np.uint8)]).copy(), skia.kRGBA_8888_ColorType)
def foil(c, t):
    c.clear(skia.Color4f(*BLUE, 1)); k = seg(t, 12, 13); s_ = spring(t - 11.96, 2.2, .5); z = lerp(.72, 1, s_) * 2.12; ex = seg(t, 12.88, 13.0) ** 2
    cam = Cam(540, CY, z * (1 - .5 * ex), lerp(-.62, .42, 1 - (1 - k) ** 2), lerp(.26, -.12, smooth(k)), 0, 1600); D = 40
    for r in ALL.values(): c.drawPath(poly([cam(q, 120) + [26, 96 * z / 2.12] for q in r]), P(DEEP))
    im = bands(t, k); q = np.array([[0, 0], [MW, 0], [MW, MH], [0, MH]]); d = cam(q, -D / 2); s = im.width() / MW; M = skia.Matrix(); M.setPolyToPoly([skia.Point(*(p * s)) for p in q.tolist() and q], [skia.Point(*map(float, p)) for p in d])
    for r in ALL.values():
        fr = [cam(p, -D / 2) for p in r]; bk = [cam(p, D / 2) for p in r]; w = walls(fr, bk, sgn(r[0])); 
        if w: c.drawPath(poly(w), P(INK))
        c.save(); c.clipPath(poly(fr), True); c.concat(M); c.drawImage(im, 0, 0, skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)); c.restore(); c.drawPath(poly(fr), P(WHITE, 1, 3.0))


# ------------------------------------------------------------ 13.0 - 14.0  one dot becomes a crowd
_hex = [(0, 0)]
for n in range(1, 7):
    for s_ in range(6):
        for j in range(n): a0, a1 = math.pi / 3 * s_, math.pi / 3 * (s_ + 1); _hex.append((n * lerp(math.cos(a0), math.cos(a1), j / n), n * lerp(math.sin(a0), math.sin(a1), j / n)))
_rg = np.random.default_rng(11); _kind = _rg.choice([0, 0, 0, 1, 2], len(_hex)); _kind[0] = 0
def crowd(c, t):
    c.clear(skia.Color4f(*BLACK, 1)); ir = 1 - expo(seg(t, 13.0, 13.3)); r0 = 118
    if ir > 0: c.drawCircle(540, CY, r0 + 1500 * ir, P(BLUE))
    sq = 0
    stage_ = [(1, 13.25), (2, 13.375), (3, 13.5), (4, 13.625), (5, 13.6875), (6, 13.75)]; T = {n: u for n, u in stage_}; fall = seg(t, 13.80, 14.0) ** 2
    sp = lerp(1, .66, io(seg(t, 13.25, 13.75))); R = r0 * sp
    for i, (hx_, hy_) in reversed(list(enumerate(_hex))):
        n = 0 if i == 0 else 1 + int((math.sqrt(12 * i - 3) - 3) / 6 + 1e-9); 
        if n and t < T[n]: continue
        e = 1 if n == 0 else spring(t - T[n], 2.6, .55); f = lerp((n - 1) / n if n else 0, 1, e); p = 2.32 * R; x, y = 540 + hx_ * p * f, CY + hy_ * p * f; hop = -26 * abs(math.sin((t - 13) * 2 * math.pi)) * (1 if n else 1.2) * (t > 13.25)
        y += hop + 2300 * fall * (1 + .25 * (_rg_u[i] - .5)); c.drawCircle(x, y, R * (min(1, .3 + .7 * e) if n else 1 + .16 * math.exp(-max(0, t - 13.12) * 9) * math.sin((t - 13.12) * 40) * (t > 13.12)), P([BLUE, CREAM, LILAC][_kind[i]]))
_rg_u = _rg.random(len(_hex))


# ------------------------------------------------------------ 14.0 - 16.0  the stage (3D frames), then STRIKE
_cache = {}
to_l = lambda x: x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4
def stage_frame(f):
    if f not in _cache:
        import OpenEXR
        p = os.path.join(STAGE, f'{f:04d}.exr')
        if not STAGE or not os.path.exists(p): return None
        with OpenEXR.File(p) as fl: ch = fl.channels(); a = (ch['RGBA'].pixels if 'RGBA' in ch else np.stack([ch[q].pixels for q in 'RGBA'], -1)).astype(np.float32)
        rgb = np.maximum(a[..., :3], 0); bg = np.array([to_l(v) for v in (CREAM if f < 450 else BLUE)], np.float32); far = np.clip((np.abs(rgb - bg).max(-1, keepdims=True) - .012) / .02, 0, 1); rgb = bg + (rgb - bg) * far      # flat means flat: denoiser ripple snaps to the brand colour
        rgb = np.where(rgb > .92, .92 + .08 * (1 - np.exp(-(rgb - .92) / .16)), rgb); s = np.where(rgb <= .0031308, rgb * 12.92, 1.055 * rgb ** (1 / 2.4) - .055)      # brand colours untouched, highlights roll off
        if a.shape[1] != W: s = cv2.resize(s, (W, H), interpolation=cv2.INTER_CUBIC)
        _cache.clear(); _cache[f] = skia.Image.fromarray(np.dstack([np.clip(s * 255 + .5, 0, 255), np.full(s.shape[:2], 255)]).astype(np.uint8).copy(), skia.kRGBA_8888_ColorType)
    return _cache[f]
def track(f):
    p = os.path.join(STAGE, 'track.json')
    if '_tr' not in _cache_tr: _cache_tr['_tr'] = json.load(open(p)) if STAGE and os.path.exists(p) else {}
    return _cache_tr['_tr'].get(str(f), [270, 700, 810, 900])
_cache_tr = {}
def stage(c, t):
    c.clear(skia.Color4f(*(CREAM if t < 15 else BLUE), 1)); f = int(t * FPS + 1e-6); im = stage_frame(f)
    if im: c.drawImage(im, 0, 15600 * max(0, t - 15.5) ** 3)         # extra gravity: the frame is clear before the loop point
    x0, y0, x1, y1 = track(f); 
    if 15.0 <= t < 15.5: handles(c, x0 - 16, y0 - 16, x1 + 16, y1 + 16, WHITE, outq(seg(t, 15.0, 15.12)))
    mx, my = 640, 1010; hot = smooth(seg(t, 15.2, 15.27)); pr = seg(t, 15.36, 15.40) * (1 - seg(t, 15.42, 15.48))
    if t < 15.5: menu(c, mx, my, MENU, seg(t, 15.06, 15.24) * 1.0 + (0 if t < 15.24 else 0), (3, hot), INK, CREAM, BLUE, WHITE, press=pr)
    q = ((x0 + x1) / 2, (y0 + y1) / 2 + 10); x, y = keys(t, [(14.1, 980, 1560), (14.62, 650, q[1] + 40), (15.0, *q), (15.05, *q), (15.24, mx + 200, my + 14 + 62 * 3 + 32), (15.5, mx + 200, my + 14 + 62 * 3 + 32), (15.98, 545.6, 1158 - 0)])
    if t >= 15.5: k = io(seg(t, 15.52, 15.98)); a = (mx + 200, my + 232); b = _start(); x, y = lerp(a[0], b[0], k), lerp(a[1], b[1], k)
    cc, ci = (BLUE, WHITE) if t < 15 else (CREAM, VIOLET); cursor(c, x, y, cc, ci, a=seg(t, 14.1, 14.2), press=max(pr, seg(t, 14.97, 15) * (1 - seg(t, 15.05, 15.12))))
def _start():
    k = 3.75; e = outq(seg(0, -.12, .30)); y = 12.37 + (143.73 - 12.37) * e; return 540 + (187.24 - 231.7) * k + 3, CY + (y - 78) * k + 12 * k * .9 + 3


SCN = [(0, build), (4.5, live), (7.5, word), (9.5, big), (10.5, palette), (12.0, foil), (13.0, crowd), (14.0, stage), (99, None)]
def draw(c, t):
    for (a, fn), (b, _) in zip(SCN, SCN[1:]):
        if a <= t < b: return fn(c, t)
_surf = {}
def raster(t, w=W):
    if w not in _surf: _surf[w] = skia.Surface.MakeRaster(skia.ImageInfo.Make(w, w * H // W, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType))
    s = _surf[w]; c = s.getCanvas(); c.save(); c.scale(w / W, w / W); draw(c, t); c.restore(); return np.array(s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType))[..., :3]
LUT = (lambda x: np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4))(np.arange(256) / 255.).astype(np.float32)
def frame(f, sub=10, shutter=.2):
    """temporal supersampling in linear light: short-shutter motion blur, crisp when still"""
    first = raster(f / FPS); acc = LUT[first]; same = True
    for i in range(1, sub):
        a = raster((f + shutter * i / sub) / FPS); acc = acc + LUT[a]; same = same and np.array_equal(a, first)
    if same: return first
    acc /= sub; return (np.where(acc <= .0031308, acc * 12.92, 1.055 * np.maximum(acc, 1e-9) ** (1 / 2.4) - .055) * 255 + .5).astype(np.uint8)
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'sheet':
        o, t0, t1, fps, cols = sys.argv[2], *map(float, sys.argv[3:7]); w = int(sys.argv[7]) if len(sys.argv) > 7 else 200; n = int(round((t1 - t0) * fps)); fr = [raster(t0 + i / fps + 1e-6, w) for i in range(n)]; cols = int(cols)
        while len(fr) % cols: fr.append(np.zeros_like(fr[0]))
        pad = [cv2.copyMakeBorder(x, 0, 4, 0, 4, cv2.BORDER_CONSTANT, value=(90, 90, 90)) for x in fr]; cv2.imwrite(o, np.vstack([np.hstack(pad[i:i + cols]) for i in range(0, len(pad), cols)])[..., ::-1])
    elif m == 'still': cv2.imwrite(sys.argv[2], np.hstack([frame(int(float(t) * FPS + 1e-6)) for t in sys.argv[3:]])[..., ::-1])
    elif m == 'render':
        o = sys.argv[2]; i, n = map(int, sys.argv[3:5]) if len(sys.argv) > 3 else (0, 1); os.makedirs(o, exist_ok=True)
        a, b = map(int, os.environ.get('RANGE', f'0,{int(DUR * FPS)}').split(','))
        for f in range(a + i, b, n): cv2.imwrite(os.path.join(o, f'{f:04d}.png'), frame(f)[..., ::-1], [cv2.IMWRITE_PNG_COMPRESSION, 2])

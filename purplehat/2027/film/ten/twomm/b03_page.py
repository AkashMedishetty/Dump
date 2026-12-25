"""108-168. A page of a comic, built as a stage: three paper doors slide open, and a microphone, a lamp and the neighbours look at the one that stands wrong."""
from ten.twomm.things import *
from ten.miccheck.things import Mic, head_c
A = START['b03_page']; D0 = 266.7
px = lambda x, y: ((x-540)/10., (960-y)/10.)
P1 = [px(60, 640), px(1020, 560), px(1020, 285), px(60, 315)]; P2 = [px(60, 965), px(1020, 905), px(1020, 600), px(60, 680)]; P3 = [px(60, 1335), px(1020, 1335), px(1020, 945), px(60, 1005)]
OPEN = (1, 13, 25)
def rays(c, col, n, y, seed, zz, r0=(17, 28), r1=150., wd=(.4, 1.5)):
    """Concentration lines: thin wedges that point at c."""
    g = np.random.default_rng(seed); V, F = [], []; a = np.sort(g.uniform(0, 2*math.pi, n))
    for u in a:
        w = math.radians(g.uniform(*wd)); q = g.uniform(*r0); b = len(V); e = lambda v: min(r1, ((zz[1] if math.sin(v) > 0 else zz[0])-c[1])/(math.sin(v) or 1e-6)); r_ = min(e(u-w), e(u+w))                        # they end where their stage ends
        if r_ > q+2: V += [(c[0]+q*math.cos(u), y, c[1]+q*.62*math.sin(u)), (c[0]+r_*math.cos(u-w), y, c[1]+r_*math.sin(u-w)), (c[0]+r_*math.cos(u+w), y, c[1]+r_*math.sin(u+w))]; F.append((b, b+1, b+2))
    return mesh_obj('rays', V, F, col, False)
def tone(x0, x1, z0, z1, y, col, p=2.6, fn=lambda u, v: v):
    """Screen tone: dots whose size follows fn(u, v), 0..1 across and up."""
    V, F = [], []; a = np.linspace(0, 2*math.pi, 17)[:-1]; i = 0; z = z0
    while z < z1:
        for x in np.arange(x0+(p/2 if i % 2 else 0), x1, p):
            r = p*.62*math.sqrt(max(0., min(1., fn((x-x0)/(x1-x0), (z-z0)/(z1-z0)))))
            if r > .12: b = len(V); V += [(x+r*math.cos(q), y, z+r*math.sin(q)) for q in a]; F.append(tuple(range(b, b+16)))
        z += p*.866; i += 1
    return mesh_obj('tone', V, F, col, False)
def spot(FR, at_, k, pose_, lit, back_):
    """A theatre lamp in its yoke; pose_(f) -> (pan, tilt) in degrees, lit(f) 0..1."""
    r = empty('lamp', at_); r.scale = (k,)*3; bk, st = coat('q-lamp', '#2A0D6E', .30, .06, spec=.5), chrome('q-lampst', '#DDE2EC', .16); y = empty('yoke', (0, 0, 0), r); tube('yoke', [tuple(p) for p in bez((-10.6, 0, 0), (-10.8, 0, 8.), (-9.6, 0, 14.6), (0, 0, 16.2), (9.6, 0, 14.6), (10.8, 0, 8.), (10.6, 0, 0), n=10)], .62, st, 20, 6, y); lathe('stem', [(0, 16), (1.4, 16), (1.4, 40), (0, 40)], st, 32, y); h = empty('can', (0, 0, 0), y)
    def L(n, prof, m, seg=96): o = lathe(n, prof, m, seg, h); o.rotation_euler = (math.pi/2, 0, 0); return o
    L('body', [(0, -13), (4.6, -13), (6.2, -12), (7.0, -10), (7.2, -5), (9.2, 3), (9.4, 11), (9.9, 11.2), (9.9, 12.2), (9.2, 12.4), (8.7, 11.6), (8.5, 9.6)], bk); [L('fin', [(7.0, -9.4+1.5*i), (8.0, -9.3+1.5*i), (8.0, -8.9+1.5*i), (7.0, -8.8+1.5*i)], bk) for i in range(4)]; L('bezel', [(8.4, 9.2), (8.75, 9.4), (8.75, 11.7), (8.3, 11.9)], st)
    m = glow('q-eye', '#F4F8FF', FR, lambda f: .10+9.*lit(f)); L('eye', [(0, 10.9), (3., 10.7), (6., 10.1), (8.5, 9.2)], m); [L('ridge', [(q-.16, 10.98-q*q*.024), (q, 11.12-q*q*.024), (q+.16, 10.98-q*q*.024)], st) for q in (2.2, 4.4, 6.6)]
    for s_ in (-1, 1): o = lathe('knob', [(0, 0), (1.5, 0), (1.5, 1.3), (1.1, 1.7), (0, 1.7)], st, 40, y, (s_*10.2, 0, 0)); o.rotation_euler = (0, s_*math.pi/2, 0)
    bake(r, FR, [Matrix.Translation(Vector(at_)+Vector((0, back_(f), 0))) @ Matrix.Scale(k, 4) for f in FR]); bake(y, FR, [Matrix.Rotation(math.radians(pose_(f)[0]), 4, 'Z') for f in FR]); bake(h, FR, [Matrix.Rotation(math.radians(pose_(f)[1]), 4, 'X') for f in FR]); return r
def look(t, t0, a, b, n=5): u = t-t0; return a if u <= 0 else a+(b-a)*(out3(ramp(t, t0, t0+n))+(.10*math.exp(-(u-n)/2.4)*math.sin((u-n)*1.1) if u > n else 0))
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(50); s_ = daylight(az=-122., el=38., power=5.0, hex_='#FFF3E0', sky_hex='#C4D4FF', sky=.95, angle=.5); pp, ed, bl, wt, ind = paper('q-page', '#FBFBFA', '#EEF0F4', scale=.5), principled('q-pedge', '#E6EAF4', rough=.8), principled('q-pblue', '#1C55EE', rough=.7, spec=.2), principled('q-pwhite', '#F6F8FD', rough=.8, spec=.15), principled('q-pind', '#2A0D6E', rough=.7, spec=.2)
    cut_sheet('page', [(-230, -260), (230, -260), (230, 260), (-230, 260)], [p[::-1] for p in (P1, P2, P3)], 2.4, [pp, ed]); Y = 25.
    def back(P, m, lo, hi): z = [p[1] for p in P]; mesh_obj('back', [(-75, Y, max(min(z)-4, lo)), (75, Y, max(min(z)-4, lo)), (75, Y, min(max(z)+4, hi)), (-75, Y, min(max(z)+4, hi))], [(0, 1, 2, 3)], m, False)
    back(P1, wt, 33.5, 90); rays((9, 48), bl, 130, Y-.3, 3, (33.6, 72)); back(P2, bl, 1.5, 33.); rays((2, 18), wt, 150, Y-.3, 5, (1.6, 33), wd=(.4, 1.5)); back(P3, wt, -60, .8); tone(-66, 66, -38, 0, Y-.3, principled('q-ptone', '#8FB2FF', rough=.8), 2.6, lambda u, v: .10+.62*v)
    for z, P in ((33.5, 0), (1., 0)): rbox('shelf', 460, 23, .8, .2, pp, loc=(0, 14.5, z))                                       # between the three stages
    for i, (P, t0) in enumerate(zip((P1, P2, P3), OPEN)):                                      # the paper doors
        z0, z1 = min(p[1] for p in P)-2, max(p[1] for p in P)+2; d = empty('door'); wd = 118.; mesh_obj('leaf', [(-wd/2, 5.2, z0), (wd/2, 5.2, z0), (wd/2, 5.2, z1), (-wd/2, 5.2, z1)], [(0, 1, 2, 3)], pp, False, d)
        for x in np.linspace(-wd/2, wd/2, 9): rbox('bar', .9, .9, z1-z0, .1, ind, 2, (x, 4.9, (z0+z1)/2), d)
        for z in np.linspace(z0, z1, 4): rbox('bar', wd, .8, .8, .1, ind, 2, (0, 4.9, z), d)
        sx = 1 if i % 2 == 0 else -1; bake(d, FR, [Matrix.Translation((sx*124.*(1-(1-ramp(T_(f), t0, t0+5))**2.2), 0, 0)) for f in FR])
    pop = lambda f, t0: 17.*(1-out3(ramp(T_(f), t0+1, t0+7)))                                   # they stand further back until their door is open
    hc = head_c(); m = Mic(True, None, (0, 0, 0), 0.); q = empty('microot'); m.root.parent = q; K = 3.5
    bake(q, FR, [Matrix.Translation((10, 11+pop(f, OPEN[0]), 46.5)) @ Matrix.Rotation(math.radians(look(T_(f), 6, 38, 104)), 4, 'Y') @ Matrix.Rotation(math.radians(look(T_(f), 7, -8, 16)), 4, 'X') @ Matrix.Scale(K, 4) @ Matrix.Translation(-hc) for f in FR])
    spot(FR, (3, 12, 17.0), 1.22, lambda f: (look(T_(f), 18, -58, 14), look(T_(f), 19, 26, -24)), lambda f: ramp(T_(f), 21, 23), lambda f: pop(f, OPEN[1]))
    for i, c in enumerate((-1, 0, 1)):
        o = one(name='pc'); k = .385; M = []
        for f in FR: a = c*look(T_(f), 30, 0, 10.5); M.append(Matrix.Translation((c*27.+c*look(T_(f), 30, 0, 1.8), 13+.5*pop(f, OPEN[2]), -37.3)) @ Matrix.Rotation(math.radians(a), 4, 'Y') @ Matrix.Rotation(math.radians(c*look(T_(f), 31, 0, -16)), 4, 'Z') @ Matrix.Scale(k, 4) @ FLIP)
        bake(o, FR, M)
    rbox('ground', 460, 30, 1.2, .2, pp, loc=(0, 14.5, -38.1))
    C = [(-2, (8, 47), 132.), (9, (8, 47), 122.), (12, (6, 45), 120.), (15, (2, 17.5), 122.), (22, (2, 17.5), 116.), (24, (0, 15), 116.), (27, (0, -19), 128.), (36, (0, -19), 120.), (39, (0, -17), 122.), (46, (0, 0), D0+4), (62, (0, 0), D0)]
    def fn(f):
        t = T_(f)
        for a, b in zip(C[:-1], C[1:]):
            if t <= b[0]: break
        u = smooth(ramp(t, a[0], b[0])) if b[0]-a[0] < 8 else ramp(t, a[0], b[0]); x, z, D = mix(a[1][0], b[1][0], u), mix(a[1][1], b[1][1], u), mix(a[2], b[2], u); ro = 2.2*math.exp(-((t-6)/7.)**2)-2.6*math.exp(-((t-19)/6.)**2)+2.2*math.exp(-((t-32)/6.)**2)
        return dict(loc=(x+6*(1-ramp(t, 38, 48))*math.sin(t*.12), -D, z+4*(1-ramp(t, 38, 48))), at=(x, 0, z), lens=50., fstop=16., focus=D+8, roll=ro, up=(0, 0, 1))
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.05, vig=.10, contrast=1.08, sat=1.05)

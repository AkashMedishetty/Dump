"""120-192: scan in. The code on the card is a city: we fly low through its streets in hard sun, then up, until it reads as a code (a real one, it leads to purplehatevents.in). A bar of light passes over it and presses every house flat.
192-240: check in. The houses go down, others come up: a tick, and the lens swings round it."""
from ten.kit import *
A, A2 = START['i03_scan'], START['i04_check']; BOUNCES = (4, 2); N = 25; S = 10.                                                       # modules a side, cm to a module
Q = np.array([[int(c) for c in r.strip()] for r in open(os.path.dirname(__file__)+'/qr.txt')])[::-1]                                      # row 0 at the front
def tick():
    """The tick on the same grid."""
    y, x = np.mgrid[:N, :N].astype(float)
    def d(a, b): a, b = np.array(a, float), np.array(b, float); t = np.clip(((x-a[0])*(b-a)[0]+(y-a[1])*(b-a)[1])/((b-a)**2).sum(), 0, 1); return np.hypot(x-a[0]-t*(b-a)[0], y-a[1]-t*(b-a)[1])
    return np.minimum(d((4.5, 12.), (10., 6.5)), d((10., 6.5), (20., 17.5))) < 2.15
TK = tick(); SCAN = (43, 60)                                                                                                              # frames in which the bar of light passes
def bar(t): return mix(-N*S/2-22, N*S/2+22, smooth(ramp(t, *SCAN))*.6+.4*ramp(t, *SCAN))
def heights(f):
    """How high every house is on frame f (cm); below 0 it is not there."""
    t = f-A; j, i = np.mgrid[:N, :N]; h1 = np.vectorize(hash1)(i*1., j*1.); y = (j-N/2+.5)*S; H = 9+34*h1**1.6; H = np.where((i > 0) & (i < 6) & ((j > 18) | (j < 6)) & (Q > 0), 15+6*h1, H)
    beat_ = sum(math.exp(-(t-b)/3.2)*math.cos((t-b)*1.1)*(t >= b) for b in (12, 24, 36)); H = H*(1+.16*beat_*np.sin(i*1.7+j*.9))
    p = np.clip((bar(t)-y)/16., 0, 1) if t > SCAN[0]-6 else np.zeros_like(y); p = p*p*(3-2*p); low = 1.1; H = H*(1-p)+low*p; H = np.where(Q > 0, H, -2.)
    if f >= A2-2:
        u = f-A2; r = np.hypot(i-10., j-7.); d = r*.33; dn = np.clip((u-d*.45)/3., 0, 1); up_ = np.clip((u-1.5-d)/9., 0, 1); w = up_-1; b = w*w*((2.6)*w+1.6)+1; H = H*(1-dn)-2.*dn; T_ = np.where(TK & (up_ > 0), 1.+30.*b, -2.)
        return H, T_
    return H, np.full((N, N), -2.)
def box(h, g=.35, c=.45):
    """A house: 12 points. Sides, and an edge that catches the light."""
    a = S/2-g; b = a-c; return [(-a, -a, -3), (a, -a, -3), (a, a, -3), (-a, a, -3), (-a, -a, h-c), (a, -a, h-c), (a, a, h-c), (-a, a, h-c), (-b, -b, h), (b, -b, h), (b, b, h), (-b, b, h)]
def flood(F, fn):
    """The ground: white card. From the middle of the tick a circle of electric blue runs over it; fn(f): how far."""
    m, k = fresh('i-ground', '#FBFAF6', rough=.85, spec=.14); b, N_, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N_('ShaderNodeNewGeometry').outputs['Position']; v = N_('ShaderNodeValue'); sb = N_('ShaderNodeVectorMath'); sb.operation = 'DISTANCE'; K_(P, sb.inputs[0]); sb.inputs[1].default_value = (-25., -55., 0.); e = M('ADD', sb.outputs['Value'], M('MULTIPLY', M('SUBTRACT', noise(P, .02, 3, .5), .5), 30.)); t = noise(P, 1.6, 4, .7); K_(mix_(M('LESS_THAN', e, v.outputs[0]), mix_(rng(t, .4, .8, 0, 1, True), '#F3F0E8', '#FBFAF6'), mix_(rng(t, .4, .8, 0, 1, True), '#1A50D6', '#1F5BEA')), b.inputs['Base Color']); K_(bump(t, .4, .3), b.inputs['Normal']); bake_value(m.node_tree, v.outputs[0].path_from_id('default_value'), F, [fn(f) for f in F]); return m
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(26); s_ = daylight(az=212, el=32, power=5.0, hex_='#FFE4BE', sky_hex='#7FB0FF', sky=.62, low='#DCE9FF', angle=.5); g = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 9, 8), (5, 6, 10, 9), (6, 7, 11, 10), (7, 4, 8, 11), (8, 9, 10, 11)]; Hs = {f: heights(f) for f in FR}
    for w, C, mat in ((0, Q > 0, coat('i-house', '#1C55EE', .38, .04, spec=.35)), (1, TK, coat('i-tick', '#F7F9FF', .40, .04, spec=.35))):
        use = [(i, j) for j in range(N) for i in range(N) if C[j, i]]; F_ = [tuple(k*12+q for q in p) for k in range(len(use)) for p in g]; sh = [np.array([(x+(i-N/2+.5)*S, y+(j-N/2+.5)*S, z) for i, j in use for x, y, z in box(max(Hs[f][w][j, i], -2.))]) for f in FR]
        if max(q[:, 2].max() for q in sh) <= 0: continue
        o = mesh_obj('city' if w == 0 else 'tick', sh[0], F_, mat, False); shape_anim(o, FR, sh)
    global WHERE; g_ = mesh_obj('ground', [(-4000, -4000, 0), (4000, -4000, 0), (4000, 4000, 0), (-4000, 4000, 0)], [(0, 1, 2, 3)], flood(FR, lambda f: -99. if T_(f) < 72 else 4200*ramp(T_(f), 72, 86)**2.2+40*ramp(T_(f), 71, 73)), False)
    WHERE = dict(a=(g_, (-125, 125, 1)), b=(g_, (125, 125, 1)), c=(g_, (-125, -125, 1)), d=(g_, (125, -125, 1)), tick=(g_, (-25, -55, 24)))
    # the bar of light
    gl = glow('i-bar', '#4F8BFF', FR, lambda f: 26. if SCAN[0]-6 < T_(f) < SCAN[1]+2 else 0.); rod = tube('rod', [(-190, 0, 0), (190, 0, 0)], 1.1, gl, 12, 2); M = [Matrix.Translation((0, bar(T_(f)), 7.)) for f in FR]; bake(rod, FR, M, [SCAN[0]-6 < T_(f) < SCAN[1]+2 for f in FR]); rod.visible_shadow = False
    la = area('sheet', (0, 0, 9), (0, 0, 0), 380, 1., '#5E93FF', 6); bake_value(la.data, 'energy', FR, [9e5 if SCAN[0]-6 < T_(f) < SCAN[1]+2 else 0. for f in FR]); bake(la, FR, [Matrix.Translation((0, bar(T_(f)), 9.)) for f in FR])
    E = N*S/2; pc = path_cam([(-3, (-20, -E-190, 14.), (-14, -E, 16.), 10., 24, 11.), (5, (-16, -E-86, 24.), (-8, 0, 12.), 6., 23, 11.), (15, (4, -E+6, 47.), (10, 90, 4.), -9., 22, 11.), (25, (30, -E+96, 58.), (2, 190, -30.), -20., 23, 11.), (33, (22, -40, 170.), (2, 46, 0.), -10., 26, 11.), (45, (1., -84, 560.), (1., -50, -6.), -1., 35, 11.), (58, (0, -80., 765.), (0, -74., 0.), 0., 40, 11.), (70, (0, -80., 750.), (0, -74., 0.), 0., 40, 11.), (76, (-22., -110., 520.), (-14, -50., 0.), -4., 37, 11.), (88, (-130, -190., 300.), (-26, -58., 6.), -12., 30, 11.), (102, (-40, -226., 282.), (-22, -62., 8.), -5., 30, 11.), (114, (60, -204., 288.), (-16, -58., 6.), 7., 31, 11.), (123, (190, -110., 300.), (0, -40., 0.), 22., 28, 11.)])
    def fn(f): t = T_(f); k = pc(t); e = smooth(ramp(t, 26, 46))*(1-smooth(ramp(t, 72, 88))); d = (Vector(k['at'])-Vector(k['loc'])).normalized(); u = Vector((0, 0, 1)).lerp(Vector((0, 1, 0)), e); k['up'] = tuple((u-d*u.dot(d)).normalized()); k['focus'] = (k['loc'][0], k['loc'][1]+90., 8.) if t < 26 else k['at']; return k
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.10, vig=.14, contrast=1.08, sat=1.02)

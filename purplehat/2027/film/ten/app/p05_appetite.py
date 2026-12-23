"""270-342: appetite. The tile on a plate, between knife and fork. Something bites: crunch, twice. Then the others roll in: Veg, Jain, Vegan."""
from ten.app.things import *
A = START['p05_appetite']; BOUNCES = (8, 2); BITES = (18., 27.); PZ = 1.45
def bitten(k):
    """Outline of the tile with k bites out of its upper right corner, clean teeth marks."""
    import cv2
    S = 90; N = 14*S; im = np.zeros((N, N), np.uint8); q = lambda P: np.int32(np.round((np.asarray(P)*[1, -1]+7)*S*16)); cv2.fillPoly(im, [q(sq(TW, n=24))], 255, cv2.LINE_8, 4)
    for cx, cy, R, a0, a1, m in (((6.6, 6.2, 4.7, 165, 285, 7), (1.3, 7.7, 3.6, 200, 325, 6)))[:k]:
        cv2.fillPoly(im, [q([(cx+(R-.35)*math.cos(a), cy+(R-.35)*math.sin(a)) for a in np.linspace(0, 2*math.pi, 60)])], 0, cv2.LINE_8, 4)
        for a in np.radians(np.linspace(a0, a1, m)): cv2.fillPoly(im, [q([(cx+(R-.25)*math.cos(a)+1.05*math.cos(b), cy+(R-.25)*math.sin(a)+1.05*math.sin(b)) for b in np.linspace(0, 2*math.pi, 30)])], 0, cv2.LINE_8, 4)
    im = cv2.GaussianBlur(im, (0, 0), 7); im = np.uint8(im > 127)*255; C = max(cv2.findContours(im, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=len)[:, 0].astype(float)/S; P = np.c_[C[:, 0]-7, 7-C[:, 1]]; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([P, P[:1]]), axis=0), axis=1))]; u = np.linspace(0, d[-1], 261)[:-1]; W = np.vstack([P, P[:1]]); P = np.stack([np.interp(u, d, W[:, i]) for i in (0, 1)], 1); K = np.array([1, 2, 3, 2, 1.])/9; P = sum(k_*np.roll(P, s, 0) for k_, s in zip(K, range(-2, 3))); a = P[:, 0]*np.roll(P[:, 1], -1)-np.roll(P[:, 0], -1)*P[:, 1]; return P if a.sum() > 0 else P[::-1]
def fork(mat):
    r = empty('fork'); K = [(.0, .30), (4., .36), (8., .50), (11.5, .42), (13.2, .55), (14.6, 1.12), (15.6, 1.22), (16.3, 1.22)]; P = np.array([(w, y) for y, w in K]+[(-w, y) for y, w in K[::-1]]); u = bez(*[(x, y, 0) for x, y in P], n=6)[:, :2]; slab_('h', u, .0, .30, mat, .12, r, 4)
    for x in (-1.0, -.335, .335, 1.0): Q = np.array([(x-.17, 16.), (x+.17, 16.), (x+.13, 20.4), (x, 20.8), (x-.13, 20.4)]); slab_('t', Q, .0, .28, mat, .08, r, 3)
    return r
def knife(mat):
    r = empty('knife'); P = bez((.42, 0, 0), (.50, 5, 0), (.44, 9.5, 0), (.62, 11, 0), (1.0, 16, 0), (.75, 20, 0), (-.1, 21.8, 0), (-.5, 20.8, 0), (-.5, 11, 0), (-.42, 5, 0), (-.40, 0, 0), n=8)[:, :2]; slab_('k', P, 0, .30, mat, .12, r, 4); return r
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(45); s_ = daylight(az=138, el=32, power=5.7, hex_='#FFDDB0', sky_hex='#7FA2FF', angle=.5); gobo(s_, (0, 2, 0), 120, (2, 3), (32., 32.), 1.9, 34, 21, 18, (3, 4), 420)
    plane_('table', -220, 220, -220, 220, walnut('l-walnut', '#9A6038', '#55301A', axis=0)); por = principled('a-porcelain', '#FCFCFB', rough=.16, coat=1., coat_rough=.03, spec=.5)
    # plate: porcelain with a blue line near its rim
    pf = [(0, .45), (4.8, .45), (5.2, 0), (6.2, 0), (6.6, .35), (9.6, .75), (13.2, 1.75), (13.75, 2.05), (13.85, 2.25), (13.6, 2.35), (13.1, 2.25), (9.9, 1.30), (9.3, 1.15), (0, 1.10)]; pl = turned_('plate', pf, por, 160); L_ = lambda r0, r1, z0, z1: turned_('line', [(r0, z0), (r1, z1)], blue_(), 160); L_(12.25, 12.95, 2.055+.02, 2.225+.02)
    # napkin and cutlery
    st = weave('a-linen', '#1C55EE', .2); nk = empty('nap', (18.2, -.5, 0)); nk.rotation_euler = (0, 0, math.radians(-7)); slab_('n0', sq(8.4, 25, .3, 3), 0, .32, st, .14, nk, 3); slab_('n1', sq(8.1, 24.6, .3, 3)+[-.1, .1], .33, .64, st, .14, nk, 3)
    ch = chrome('a-steel', '#E6E8EE', .08); kn = knife(ch); kn.location = (18.4, -10.5, .66); kn.rotation_euler = (0, 0, math.radians(-7)); fk = fork(ch); fk.location = (-18.2, -9.5, .02); fk.rotation_euler = (0, 0, math.radians(6))
    # the tile, whole, bitten, bitten twice
    T3 = [glass_tile('t%d' % k, P=None if k == 0 else bitten(k)) for k in range(3)]
    for k, o in enumerate(T3):
        M = []; lo, hi = (-99, BITES[0], BITES[1])[k], (BITES[0], BITES[1], 999)[k]
        for f in FR:
            t = T_(f); a = 0
            for h, g in zip(BITES, (1., .8)): d = t-h; a += g*math.exp(-d/3.2)*math.sin(d*1.35+.5) if d >= 0 else 0
            a += .5*math.sin(math.pi*ramp(t, 40, 47))*0; M.append(Matrix.Translation((0, 0, PZ-.3+.35*abs(a))) @ Matrix.Rotation(math.radians(9+3.2*a), 4, 'Z') @ Matrix.Rotation(math.radians(2.6*a), 4, 'Y') @ Matrix.Rotation(math.radians(-2.*a), 4, 'X'))
        put(o, FR, M, [lo <= T_(f) < hi for f in FR])
    # crumbs of glass: they fly, fall and stay
    g = np.random.default_rng(8); cl = clear('a-crumb', (.62, .80, 1.), (.7, .86, 1.)); cb = blue_('a-crumbb', '#2A66F2', .15); sh = []
    for m in (cl, cb):
        V = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float); Fc = [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]
        for q in range(4): o = mesh_obj('c', V*g.uniform(.45, 1.1, (6, 1))*[1, .8, .7], Fc, m, False); sh.append(o.data); bpy.data.objects.remove(o)
    for i in range(110):
        b = 0 if i < 60 else 1; t0 = BITES[b]; p0 = np.array([(4.0, 4.0), (1.4, 5.0)][b])+g.normal(0, .8, 2); an = math.radians(50+g.normal(0, 55)); sp = g.uniform(.25, 1.25); vz = g.uniform(.5, 1.9); r = g.choice([.09, .14, .2, .34], p=[.4, .3, .2, .1])*g.uniform(.8, 1.2); G_ = .17; o = link(bpy.data.objects.new('crumb', sh[i % 8])); M = []; ax = Vector(g.normal(size=3)).normalized(); w = g.uniform(.3, .9)
        def rest(x, y): d = math.hypot(x, y); return 1.12 if d < 9.3 else (float(np.interp(d, (9.3, 9.9, 13.1, 13.7), (1.15, 1.3, 2.25, 2.3))) if d < 13.8 else 0.)
        T = (vz+math.sqrt(vz*vz+2*G_*2.2))/G_
        for f in FR:
            t = clamp(T_(f)-t0, 0, 60); u = min(t, T); e = u+(1-math.exp(-(t-u)/2.))*1.2; x, y = p0+np.array([math.cos(an), math.sin(an)])*sp*e; z = max(PZ+1.6+vz*u-.5*G_*u*u, rest(x, y)+r*.5) if t < T else rest(x, y)+r*.5; M.append(Matrix.Translation((x, y, z)) @ Matrix.Rotation(w*min(t, T+1.5), 4, ax) @ Matrix.Scale(r, 4))
        o2 = empty('ce'); o.parent = o2
        o.scale = (r,)*3; bake(o2, FR, [m @ Matrix.Scale(1/r, 4) for m in M]); bake_vis(o, FR, [T_(f) >= t0 for f in FR])
    # the small ones roll in like wheels and tip over
    for i, (s, x1, y1, yaw, t0, m) in enumerate((('Veg', -8.0, 15.6, 10., 33., 0), ('Jain', 1.9, 18.4, -6., 39., 1), ('Vegan', 11.6, 15.2, -13., 45., 0))):
        w = 8.2; o = empty('sm'); slab_('s', sq(w, r=2.1, n=8), 0, 1.7, white_() if m == 0 else blue_(), .35, o); letters3(s, 2.35 if len(s) > 4 else 2.9, ink_() if m == 0 else principled('a-milk', '#FFFFFF', rough=.35, spec=.4, coat=.3, emit=.10), 1.68, 1.9, o, .03, loc=(0, .1)); M = []; per = 4*(w-2*2.1)+2*math.pi*2.1
        for f in FR:
            t = T_(f)-t0; u = clamp(t/8.); s_x = 52*(1-(1-(1-u)**1.6)); roll_ = -s_x/per*360; a = math.radians(roll_ % 90); r_ = (w/2-2.1)*(math.cos(a)+math.sin(a))+2.1 if True else 0; fl = in2(ramp(t, 7.5, 12.)); fl += -.06*abs(math.sin((t-12)*1.1))*math.exp(-(t-12)/2.) if t > 12 else 0; M.append(Matrix.Translation((x1+s_x, y1-4, 0)) @ Matrix.Rotation(math.radians(yaw), 4, 'Z') @ Matrix.Rotation(math.radians(90*(1-fl)), 4, 'X') @ Matrix.Translation((0, r_, 0)) @ Matrix.Rotation(math.radians(roll_), 4, 'Z'))
        bake(o, FR, M)
    # steam
    global WHERE; WHERE = dict(tile=(T3[0], (0, 0, 2)))
    area('strip', (-46, 46, 40), (0, 0, 0), 4, 20000., '#FFFFFF', 70); area('front', (-30, -70, 50), (0, 0, 0), 50, 30000., '#DCE6FF').visible_glossy = False
    pc = path_cam([(-4, (0., -7., 26.), (0, -2.2, 2.), 3., 42, 9.), (6, (-7., -22., 30.), (-.5, -2.6, 2.), -5., 38, 8.), (17, (-4., -26., 21.), (1.4, -1.2, 1.6), -9., 40, 8.), (28, (9., -29., 22.), (1., -1.8, 1.6), 5., 38, 8.), (40, (7., -34., 42.), (.8, -4.2, 1.), 5., 33, 8.), (58, (0., -24., 58.), (1., -3.0, 1.), 0., 31.5, 8.), (66, (0., -13., 62.), (0, -1., 1.), 0., 36, 8.), (75, (0., -3., 42.), (0, 0., 1.), 0., 38, 8.)])
    Cam(cam, lambda f: pc(T_(f)), FR); return None, lambda f: dict(bloom=.08, vig=.15, contrast=1.10, sat=1.03)

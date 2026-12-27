"""1032-1128. From straight above: people with umbrellas run in from all sides over the white plain and stand together as our mark. On the three last notes three electric-blue umbrellas open: the three dots."""
from ten.small.people import *
from ten.small.stuff import *
from phe3d.core import LOGO
A = START['s14_end']; T_ = lambda f: f-A; BOUNCES = (4, 2, 2, 1, 6); SPP = 1.2; RU = .56; W_ = LOGO['w']; U = 2*RU*1.0/(W_*.5); NOTES = (51, 57, 63); CX, CY = LOGO['width']/2, LOGO['height']/2; LIFT = 7.5
def spots():
    """Two rows of umbrellas along every stroke."""
    P = []
    for s in LOGO['strokes']:
        q = np.array(s['pts'], float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; L = d[-1]; n = max(2, int(round(L/(W_*.5*.93)))); t = (np.arange(n)+.5)/n*L; x, y = np.interp(t, d, q[:, 0]), np.interp(t, d, q[:, 1]); e = .8; tx, ty = np.interp(t+e, d, q[:, 0])-np.interp(t-e, d, q[:, 0]), np.interp(t+e, d, q[:, 1])-np.interp(t-e, d, q[:, 1]); l = np.hypot(tx, ty); nx, ny = -ty/l, tx/l
        for k in (-1, 1): P.append(np.stack([x+nx*k*W_*.25, y+ny*k*W_*.25], 1))
    P = np.concatenate(P); keep = [0]
    for i in range(1, len(P)): (np.min(np.hypot(*(P[keep]-P[i]).T)) > W_*.5*.62) and keep.append(i)
    P = P[keep]; return np.stack([(P[:, 0]-CX)*U, -(P[:, 1]-CY)*U+LIFT], 1)
def build(F):
    FR = list(F); g = np.random.default_rng(14); cam = begin(30); cam.data.clip_end = 900; az, el = 128., 31.; HD = 'goegap'; lv = level(HD); _, _, w0 = sun_in(HD, '4k', 0.); hdri(HD, '4k', w0[1]-az, .24/lv); sun('key', -Vector((math.cos(math.radians(az))*math.cos(math.radians(el)), math.sin(math.radians(az))*math.cos(math.radians(el)), math.sin(math.radians(el)))), 6., '#FFF3E4', .5); m = salt(7.5, .26, .52); np_mesh('plain', [[-400, -400, 0], [400, -400, 0], [400, 400, 0], [-400, 400, 0]], [[0, 1, 2, 3]], m, uv=[[-400, -400], [400, -400], [400, 400], [-400, 400]])
    um = [one_mesh(umbrella('u%d' % i, h, RU, .20, .35), 'um%d' % i) for i, h in enumerate(('#070B2A', '#0A1036', '#060820'))]; blue = one_mesh(umbrella('ub', '#0A3BD6', RU*2.02, .42, .35), 'umb')
    who = (('Business_Male_01', 'm_walk_fast_01'), ('Female_Adult_02', 'f_walk_fast_01'), ('Male_Adult_12', 'm_walk_fast_01'), ('Business_Female_03', 'f_walk_fast_01'), ('Construction_Male_03', 'm_walk_fast_01')); ST = {}
    def up(a): g_ = min(boneat(a, 'Bip01 %s Toe0' % s).to_translation().z for s in 'LR')-.025; reach(a, 'Bip01 R UpperArm', 'Bip01 R Forearm', 'Bip01 R Hand', (-.13, -.27, g_+1.17), (-.7, .3, -.9))
    for i, (n, a) in enumerate(who):
        for k in range(6): o = person(n, a, 3+4*k, (0, 0, -90), 0, .1, 0, key='-u', fn=up, px=256); ST[i, k] = o.data
    P = spots(); n = len(P); print(n, 'umbrellas', flush=True); c = np.array([0, LIFT]); d = P-c; d = d/np.maximum(np.hypot(*d.T), 1e-3)[:, None]*.8+g.normal(0, .55, (n, 2)); d /= np.hypot(*d.T)[:, None]; far = g.uniform(4., 17., n); t1 = g.uniform(33, 47, n); hz = 1.18+.055*(np.arange(n) % 4)+g.normal(0, .015, n); ph = g.integers(0, 6, n); kind = g.integers(0, len(who), n); spin = g.uniform(0, 6.28, n); Ob = []
    for i in range(n): p = link(bpy.data.objects.new('p%03d' % i, ST[int(kind[i]), 0])); u = link(bpy.data.objects.new('u%03d' % i, um[i % 3])); Ob.append((p, u))
    B = []
    for s in ('P', 'h', 'E'): q = next(x for x in LOGO['dots'] if x['id'] == s); x, y = (q['x']-CX)*U, -(q['y']-CY)*U+LIFT; p = link(bpy.data.objects.new('pb', ST[len(B), 0])); u = link(bpy.data.objects.new('ub'+s, blue)); p.location = (x-.12, y+.2, 0); u.location = (x, y, 1.30); B.append((u, x, y))
    ink = principled('ink', '#02030C', rough=1., spec=0.); bl = principled('inkb', '#0528B4', rough=1., spec=0.)
    for tx, sz, y, face, mt in (('Get together.', 6.3, 19.6, 'AnekLatin-ExpandedExtraBold', ink), ('PurpleHat Events', 3.0, -5.4, 'AnekLatin-ExpandedSemiBold', ink), ('We compose experiences.', 2.35, -9.0, 'AnekLatin-ExpandedMedium', bl)): text(tx, sz, mt, (0, y, .008), (0, 0, 0), face)
    def at(i, t): k = min(max(t/t1[i], -.2), 1.); e = 1-(1-k)**1.9 if k >= 0 else k*1.9; q = P[i]+d[i]*far[i]*(1-e); return q, k
    def each(f):
        t = T_(f)
        for i, (p, u) in enumerate(Ob):
            q, k = at(i, t); mv = k < 1; a = math.atan2(-d[i, 1], -d[i, 0])+math.pi/2; p.data = ST[int(kind[i]), int((ph[i]+t*.42) % 6) if mv else 0]; w = .10*math.sin(t*.8+ph[i]) if mv else .02*math.sin(t*.12+i); c_, s_ = math.cos(a), math.sin(a); u.location = (q[0], q[1], hz[i]+(.03*math.sin(t*1.7+ph[i]) if mv else 0)); u.rotation_euler = (w, .10*mv*math.cos(t*.7+i), spin[i]); p.location = (q[0]-(-.13*c_+.27*s_), q[1]-(-.13*s_-.27*c_), 0); p.rotation_euler = (0, 0, a)
        for (u, x, y), t0 in zip(B, NOTES): k = ramp(t, t0-1, t0+3.4); s = .10+.90*(1-math.exp(-5.2*k)*math.cos(7.5*k)) if k > 0 else .10; u.scale = (s, s, 1.6-.6*min(1, s)); u.location = (x, y, 1.30-.62*(1-min(1, s))); u.rotation_euler = (0, 0, .4+.5*k)
    def fn(f):
        t = T_(f); u = float(spline(t, [(-3, -.02), (6, .06), (30, .74), (46, .98), (60, 1.005), (86, 1.03)])); h = 15.*(88./15.)**u; return dict(loc=(mix(-8, .5, min(1, u*1.1)), mix(LIFT+1.5, 0, min(1, u*1.1)), h), at=(mix(-8, .5, min(1, u*1.1)), mix(LIFT+1.5, 0, min(1, u*1.1))+.001, 0), lens=mix(26, 35, u), roll=mix(-34, 0, smooth(min(1, u*1.02))), fstop=22., focus=(0, 0, 1))
    Cam(cam, fn, FR); return each, lambda f: dict(HARD, ev=-.10, lilac=1.)

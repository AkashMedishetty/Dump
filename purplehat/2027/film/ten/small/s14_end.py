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
def ground():
    """Salt that still shows its skin from ninety metres up: the fine cracks, the large plates, old water lines."""
    m = salt(7.5, .20, .44); nt, b, N, K = nodes_of(m); c = b.inputs['Base Color'].links[0].from_socket; tc = N('ShaderNodeTexCoord'); nz = N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = .035; nz.inputs['Detail'].default_value = 9; nz.inputs['Distortion'].default_value = 1.4; K(tc.outputs['Object'], nz.inputs['Vector']); v = N('ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE'); v.inputs['Scale'].default_value = .30; ad = N('ShaderNodeVectorMath', operation='ADD'); sc = N('ShaderNodeVectorMath', operation='SCALE'); K(nz.outputs['Color'], sc.inputs[0]); sc.inputs['Scale'].default_value = 5.; K(tc.outputs['Object'], ad.inputs[0]); K(sc.outputs[0], ad.inputs[1]); K(ad.outputs[0], v.inputs['Vector'])
    r = N('ShaderNodeMapRange'); K(v.outputs['Distance'], r.inputs[0]); [setattr(r.inputs[i+1], 'default_value', x) for i, x in enumerate((0., .07, .74, 1.))]; r2 = N('ShaderNodeMapRange'); K(nz.outputs[0], r2.inputs[0]); [setattr(r2.inputs[i+1], 'default_value', x) for i, x in enumerate((.32, .68, .80, 1.08))]; mu = N('ShaderNodeMath', operation='MULTIPLY'); K(r.outputs[0], mu.inputs[0]); K(r2.outputs[0], mu.inputs[1]); x = N('ShaderNodeVectorMath', operation='SCALE'); K(c, x.inputs[0]); K(mu.outputs[0], x.inputs['Scale']); K(x.outputs[0], b.inputs['Base Color']); return m
def build(F):
    FR = list(F); g = np.random.default_rng(14); cam = begin(30); cam.data.clip_end = 900; az, el = 122., 24.; HD = 'goegap'; lv = level(HD); _, _, w0 = sun_in(HD, '4k', 0.); hdri(HD, '4k', w0[1]-az, .24/lv); sun('key', -Vector((math.cos(math.radians(az))*math.cos(math.radians(el)), math.sin(math.radians(az))*math.cos(math.radians(el)), math.sin(math.radians(el)))), 6.4, '#FFE4C2', .5); m = ground(); np_mesh('plain', [[-400, -400, 0], [400, -400, 0], [400, 400, 0], [-400, 400, 0]], [[0, 1, 2, 3]], m, uv=[[-400, -400], [400, -400], [400, 400], [-400, 400]])
    um = [one_mesh(umbrella('u%d' % i, h, RU, .20, .35), 'um%d' % i) for i, h in enumerate(('#0C0842', '#100C54', '#080530'))]; blue = one_mesh(umbrella('ub', '#0021A8', RU*2.02, .42, .8), 'umb')
    who = (('Business_Male_01', 'm_walk_fast_01'), ('Female_Adult_02', 'f_walk_fast_01'), ('Male_Adult_12', 'm_walk_fast_01'), ('Business_Female_03', 'f_walk_fast_01'), ('Construction_Male_03', 'm_walk_fast_01')); ST = {}
    def up(a): g_ = min(boneat(a, 'Bip01 %s Toe0' % s).to_translation().z for s in 'LR')-.025; reach(a, 'Bip01 R UpperArm', 'Bip01 R Forearm', 'Bip01 R Hand', (-.13, -.27, g_+1.17), (-.7, .3, -.9))
    for i, (n, a) in enumerate(who):
        for k in range(6): o = person(n, a, 3+4*k, (0, 0, -90), 0, .1, 0, key='-u', fn=up, px=256); ST[i, k] = o.data
    P = spots(); n = len(P); print(n, 'umbrellas', flush=True); c = np.array([0, LIFT]); d = P-c; d = d/np.maximum(np.hypot(*d.T), 1e-3)[:, None]*.8+g.normal(0, .55, (n, 2)); d /= np.hypot(*d.T)[:, None]; far = g.uniform(4., 17., n); t1 = g.uniform(33, 47, n); hz = 1.18+.055*(np.arange(n) % 4)+g.normal(0, .015, n); ph = g.integers(0, 6, n); kind = g.integers(0, len(who), n); spin = g.uniform(0, 6.28, n); Ob = []
    for i in range(n): p = link(bpy.data.objects.new('p%03d' % i, ST[int(kind[i]), 0])); u = link(bpy.data.objects.new('u%03d' % i, um[i % 3])); Ob.append((p, u))
    B = []
    for s in ('P', 'h', 'E'): q = next(x for x in LOGO['dots'] if x['id'] == s); x, y = (q['x']-CX)*U, -(q['y']-CY)*U+LIFT; p = link(bpy.data.objects.new('pb', ST[len(B), 0])); u = link(bpy.data.objects.new('ub'+s, blue)); p.location = (x-.12, y+.2, 0); u.location = (x, y, 1.30); B.append((u, x, y))
    ink = principled('ink', '#02030C', rough=1., spec=0.); bl = principled('inkb', '#011474', rough=1., spec=0.)
    for tx, sz, y, face, mt in (('Get together.', 6.3, 19.6, 'AnekLatin-ExpandedExtraBold', ink), ('PurpleHat Events', 3.0, -5.4, 'AnekLatin-ExpandedSemiBold', ink), ('We compose experiences.', 2.35, -9.0, 'AnekLatin-ExpandedMedium', bl)): text(tx, sz, mt, (0, y, .008), (0, 0, 0), face)
    # everybody else: pale umbrellas from all sides, around a free space for the mark and the words
    pale = [one_mesh(umbrella('w%d' % i, h, RU, .20, .55), 'wm%d' % i) for i, h in enumerate(('#D9E0EC', '#C9D4E8', '#E6E8EE', '#A9C2F0'))]; free = lambda x, y, e=0.: (np.abs(x) < 26.+e) & (y > -13.6-e+1.2*math.sin(x*.23)) & (y < 25.6+e+1.1*math.sin(x*.31+1.)); Q = []
    while len(Q) < 1500:
        x, y = g.uniform(-46, 46), g.uniform(-52, 58)
        if free(x, y) or (Q and min(math.hypot(x-a, y-b) for a, b in Q[-260:]) < 1.25) or g.random() > .95-.012*abs(math.hypot(x, y-6)-20): continue
        Q.append((x, y))
    Q = np.array(Q); m2 = len(Q); e2 = np.array([0., 6.])-Q; e2 /= np.hypot(*e2.T)[:, None]; e2 += g.normal(0, .22, (m2, 2)); fr2 = g.uniform(5., 16., m2); t2 = g.uniform(38, 62, m2); k2 = g.integers(0, len(who), m2); p2 = g.integers(0, 6, m2); s2 = g.uniform(0, 6.28, m2); h2 = 1.18+.05*g.normal(0, 1, m2); Cr = [(link(bpy.data.objects.new('cp', ST[int(k2[i]), 0])), link(bpy.data.objects.new('cu', pale[int(g.choice(4, p=(.4, .3, .22, .08)))]))) for i in range(m2)]
    # the steps they leave in the salt
    fs, fo = [], []
    for i in range(n+m2):
        a, b, L = (P[i], d[i], 46.) if i < n else (Q[i-n], -e2[i-n], 30.); w = np.array([-b[1], b[0]]); r = np.arange(0, L, .46)+g.uniform(0, .4); q = a+b*r[:, None]+w*(np.where(np.arange(len(r)) % 2, .13, -.13)[:, None]+.35*np.sin(r*.35+i)[:, None]); q = q[(np.abs(q[:, 0]) < 60) & (np.abs(q[:, 1]) < 70)]; fs.append(q); fo.append(np.full(len(q), math.atan2(b[1], b[0])))
    fs, fo = np.concatenate(fs), np.concatenate(fo); j = g.permutation(len(fs))[:70000]; fs, fo = fs[j], fo[j]; c1, s1 = np.cos(fo)*.17, np.sin(fo)*.17; c3, s3 = -np.sin(fo)*.075, np.cos(fo)*.075; V = np.stack([np.stack([fs[:, 0]+x*c1+y*c3, fs[:, 1]+x*s1+y*s3, np.full(len(fs), .004)], 1) for x, y in ((-1, -.8), (.4, -1), (1, 0), (.4, 1), (-1, .8))], 1).reshape(-1, 3); np_mesh('steps', V, np.arange(len(V)).reshape(-1, 5), principled('step', '#5C6474', rough=1., spec=0.))
    def at(i, t): k = min(max(t/t1[i], -.2), 1.); e = 1-(1-k)**1.9 if k >= 0 else k*1.9; q = P[i]+d[i]*far[i]*(1-e); return q, k
    def each(f):
        t = T_(f)
        for i, (p, u) in enumerate(Ob):
            q, k = at(i, t); mv = k < 1; a = math.atan2(-d[i, 1], -d[i, 0])+math.pi/2; p.data = ST[int(kind[i]), int((ph[i]+t*.42) % 6) if mv else 0]; w = .10*math.sin(t*.8+ph[i]) if mv else .02*math.sin(t*.12+i); c_, s_ = math.cos(a), math.sin(a); u.location = (q[0], q[1], hz[i]+(.03*math.sin(t*1.7+ph[i]) if mv else 0)); u.rotation_euler = (w, .10*mv*math.cos(t*.7+i), spin[i]); p.location = (q[0]-(-.13*c_+.27*s_), q[1]-(-.13*s_-.27*c_), 0); p.rotation_euler = (0, 0, a)
        for i, (p, u) in enumerate(Cr):
            k = min(max(t/t2[i], 0), 1.); q = Q[i]-e2[i]*fr2[i]*(1-k)**1.7; mv = k < 1; a = math.atan2(e2[i, 1], e2[i, 0])+math.pi/2; c_, s_ = math.cos(a), math.sin(a); p.data = ST[int(k2[i]), int((p2[i]+t*.42) % 6) if mv else 0]; u.location = (q[0], q[1], h2[i]); u.rotation_euler = (.07*mv*math.sin(t*.8+i), 0, s2[i]); p.location = (q[0]-(-.13*c_+.27*s_), q[1]-(-.13*s_-.27*c_), 0); p.rotation_euler = (0, 0, a)
        for (u, x, y), t0 in zip(B, NOTES): k = ramp(t, t0-1, t0+3.4); s = .10+.90*(1-math.exp(-5.2*k)*math.cos(7.5*k)) if k > 0 else .10; u.scale = (s, s, 1.6-.6*min(1, s)); u.location = (x, y, 1.30-.62*(1-min(1, s))); u.rotation_euler = (0, 0, .4+.5*k)
    def fn(f):
        t = T_(f); u = float(spline(t, [(-3, -.02), (6, .06), (30, .74), (46, .98), (60, 1.005), (86, 1.03)])); h = 15.*(88./15.)**u; return dict(loc=(mix(-8, .5, min(1, u*1.1)), mix(LIFT+1.5, 0, min(1, u*1.1)), h), at=(mix(-8, .5, min(1, u*1.1)), mix(LIFT+1.5, 0, min(1, u*1.1))+.001, 0), lens=mix(26, 35, u), roll=mix(-34, 0, smooth(min(1, u*1.02))), fstop=22., focus=(0, 0, 1))
    Cam(cam, fn, FR); return each, lambda f: dict(HARD, ev=-.52, lilac=1.)

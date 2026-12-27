"""374-492. Rush hour in the rain, and time stands still. One long curved dolly past the people who keep the world going: the rider in the puddle, the builder in the sparks, the one who is late, the medics, the cook. Then up, over all the umbrellas."""
from ten.small.crew import *
from ten.small.edit import SAY
A = START['s05_ride']; T_ = lambda f: f-A; BOUNCES = (6, 2, 4, 6, 14); SPP = 1.2; STILL = True                                  # nothing moves but the lens
R0 = Vector((0, 3.2, 0)); ONLY = os.environ.get('ONLY', '')
def hero(n): return not ONLY or n in ONLY.split(',')
def water_():
    """What the front wheel throws up: a wing of water on both sides, and the tail behind the rear wheel."""
    if os.path.exists(CACHE+'liq-wing.npz'): return liquid('wing', None, vox=.0036)
    Q = [sheet((1.10, s*.012, .004), (1, 0, 0), (0, s, 0), (0, 0, 1), .27, 700000, 5+s, (.7, 3.6), (1.3, 3.5), 6., hole=.62, spread=.42) for s in (-1, 1)]+[sheet((.02, s*.006, .02), (1, 0, 0), (0, s, 0), (0, 0, 1), .20, 180000, 9+s, (.05, .7), (2.2, 3.3), 6., hole=.75, spread=.55) for s in (-1, 1)]; return liquid('wing', (np.concatenate([q[0] for q in Q]), np.concatenate([q[1] for q in Q])), .0040, .0036)
def splash_drops(g):
    n = 2600; a = .05+.33*g.random(n)**.8; s = g.choice([-1, 1], n); e = g.random(n); P = np.stack([1.10-a*6*.42+g.normal(0, .03, n), s*(.7+3.4*e)*a+g.normal(0, .02, n), (1.4+2.6*(1-(e-.45)**2*2))*a*g.uniform(.8, 1.25, n)-4.905*a*a+.02], 1); k = P[:, 2] > .01; return P[k], (.0016+.0075*g.random(n)**3.2)[k]
def crowd(g):
    """Everybody else, on their way over the crossing."""
    M_ = ('m_walk_neutral', 'm_walk_neutral_01', 'm_walk_fast_01', 'm_walk_neutral_02'); F_ = ('f_walk_neutral', 'f_walk_neutral_01', 'f_walk_fast_01', 'f_walk_neutral_02'); W = [('Business_Male_01', M_[0], 9), ('Female_Adult_06', F_[0], 12), ('Male_Adult_12', M_[2], 14), ('Business_Female_03', F_[2], 7), ('Male_Adult_15', M_[1], 8), ('Construction_Male_03', M_[3], 11), ('Medical_Female_01', F_[1], 5), ('Pilot_Male_02', M_[0], 20), ('Female_Adult_02', F_[3], 9), ('Fire_Male_03', M_[1], 18), ('Male_Adult_17', M_[2], 5), ('Male_Adult_19', M_[3], 16)]; N = {}
    def up(a): g_ = floor_(a); hold(a, 'R', (-.13, -.27, g_+1.17), (-.7, .3, -.9), (.1, -.6, .8))
    um = [umbrella('um%d' % i, h) for i, h in enumerate(('#0C0D10', '#0E58F2', '#5B6068', '#0C0D10', '#8A1518'))]; [setattr(u, 'location', (0, 0, -60)) for u in um]; X = [(.35, 24.6)]
    while len(X) < 40:
        q = (g.uniform(-7, 7), g.uniform(21.8, 28.6) if len(X) < 30 else g.uniform(30, 42))
        if all(math.hypot(q[0]-p[0], q[1]-p[1]) > .95 for p in X): X.append(q)
    for i, (x, y) in enumerate(X):
        w = W[i % len(W)]; k = '-u' if i % 5 != 4 else ''
        if (w, k) not in N: N[w, k] = person(*w, (0, 0, -60), 0, .3, 0, key=k, fn=up if k else None, px=512)
        a = (90 if g.random() < .5 else -90)+g.normal(0, 14); o = bpy.data.objects.new('p', N[w, k].data); link(o); o.location = (x, y, 0); o.rotation_euler = (0, 0, math.radians(a)); t = math.radians(a)
        if k: h = Vector((-.12, -.31, 1.20)); dup(um[1 if i == 0 else 0 if i % 3 else (2, 3, 4)[g.integers(3)]], (x+h.x*math.cos(t)-h.y*math.sin(t), y+h.x*math.sin(t)+h.y*math.cos(t), h.z), (g.normal(0, .10), g.normal(0, .10), g.uniform(0, 6)))
    wh = principled('stripe', '#D4D6D8', rough=.38, coat=.5, coat_rough=.06); nt, b, N, K = nodes_of(wh); tc, n1, mr, mx = N('ShaderNodeTexCoord'), N('ShaderNodeTexNoise'), N('ShaderNodeMapRange'), N('ShaderNodeMix'); mx.data_type = 'RGBA'; n1.inputs['Scale'].default_value = 7.; n1.inputs['Detail'].default_value = 9.; n1.inputs['Roughness'].default_value = .72; K(tc.outputs['Object'], n1.inputs['Vector']); K(n1.outputs[0], mr.inputs[0]); mr.inputs[1].default_value, mr.inputs[2].default_value = .54, .66; K(mr.outputs[0], mx.inputs['Factor']); mx.inputs[6].default_value = (.60, .61, .62, 1); mx.inputs[7].default_value = (.035, .038, .042, 1); K(mx.outputs[2], b.inputs['Base Color'])
    for k in range(13): x = -7.2+k*1.15; np_mesh('zebra', [[x, 21.6, .006], [x+.58, 21.6, .006], [x+.58, 28.8, .006], [x, 28.8, .006]], [[0, 1, 2, 3]], wh, uv=[[x, 21.6], [x+.58, 21.6], [x+.58, 28.8], [x, 28.8]])
def dup(root, loc, rot, s=1.):
    """The same thing again (shares its meshes)."""
    n = bpy.data.objects.new(root.name+'x', None); link(n); n.location = loc; n.rotation_euler = rot; n.scale = (s,)*3
    for c in root.children: o = bpy.data.objects.new(c.name, c.data); link(o); o.parent = n; o.location = c.location; o.rotation_euler = c.rotation_euler; o.scale = c.scale
    return n
def town(g):
    """A real street, photographed, all the way round; the ground in front of it is ours."""
    T = os.environ.get('TOWN', 'docklands_01'); HD, u = dict(docklands_01=(T, .60), urban_street_04=(T, .589))[T]; hdri(HD, '4k', facing(u, 90.), .42/level(HD)); street(45.); kb = pbr('kerb', 'pavement_03', '2k', 2.2, 1.)
    sun('sun', -Vector((math.cos(math.radians(112))*math.cos(math.radians(27)), math.sin(math.radians(112))*math.cos(math.radians(27)), math.sin(math.radians(27)))), 5.2, '#FFF1DE', .53)
def lanes():
    m = bpy.data.materials.get('stripe') or principled('lane', '#C9CCCE', rough=.4, coat=.5, coat_rough=.06); [np_mesh('lane', [[1.30, y, .006], [1.43, y, .006], [1.43, y+1.9, .006], [1.30, y+1.9, .006]], [[0, 1, 2, 3]], m) for y in np.arange(-3.2, 20, 3.7)]
def house(x0, x1, y0, y1, h, m):
    V = np.array([[x, y, z] for z in (0, h) for y in (y0, y1) for x in (x0, x1)], float); Q = [[0, 2, 6, 4], [1, 5, 7, 3], [0, 4, 5, 1], [2, 3, 7, 6], [4, 6, 7, 5]]; uv = []
    for q in Q: p = V[q]; u = p[:, 1] if abs(np.ptp(p[:, 0])) < .01 else p[:, 0]; uv += list(np.stack([u, p[:, 2]], 1))
    return np_mesh('house', V, Q, m, uv=np.array(uv))
HERO = lambda n: not n.startswith(('wing', 'rain', 'house', 'drops', 'oil'))
STOP = 14                                                                                    # the wheel meets the water, and time stops
PATH = [  # t, lens at, looks at, mm, f, sharp at
    (-3, (.52, 1.00, .15), (.02, 2.10, .42), 24, 5.6, (0, 2.0, .4)), (13, (.62, 1.00, .17), (.02, 2.20, .50), 24, 5.6, (0, 2.1, .5)), (20, (1.00, 1.10, .32), (.0, 2.50, .78), 25, 5.6, (0, 2.4, .8)), (29, (1.62, 1.85, .78), (-.02, 2.80, 1.02), 28, 5.6, (0, 2.6, 1.2)), (35, (1.70, 3.8, 1.0), (.9, 5.4, 1.0), 26, 6.3, (.8, 5.2, 1.)),
    (42, (1.10, 5.8, .84), (2.95, 8.5, .70), 27, 5.6, (3.0, 8.4, .7)), (55, (.82, 7.0, .95), (3.05, 8.8, .80), 31, 5.6, (3.1, 8.5, .8)), (62, (.95, 8.9, 1.20), (-.4, 11.4, 1.3), 27, 6.3, (-.6, 11.4, 1.3)),
    (68, (.92, 9.8, 1.32), (-1.02, 12.0, 1.42), 27, 5.6, (-1., 12.0, 1.4)), (81, (.60, 10.9, 1.46), (-1.05, 12.5, 1.42), 29, 5.6, (-1., 12.2, 1.4)), (87, (.05, 12.7, 1.30), (1.1, 15.2, 1.15), 27, 6.3, (1.3, 15.4, 1.2)),
    (92, (-.10, 13.2, 1.22), (1.22, 15.5, 1.12), 28, 5.6, (1.35, 15.4, 1.2)), (100, (-.35, 14.2, 1.22), (.95, 16.1, 1.12), 28, 5.6, (1.35, 15.6, 1.2)), (106, (-.62, 15.1, 1.45), (-2.5, 17.0, 1.52), 27, 6.3, (-2.7, 17., 1.4)),
    (116, (-1.22, 15.95, 1.74), (-2.75, 17.1, 1.46), 27, 6.3, (-2.8, 17.1, 1.4)), (125, (-.1, 17.4, 4.1), (.1, 24.3, .9), 22, 9.0, (0, 24, 1.)), (135, (.3, 18.6, 6.6), (.2, 26.3, .4), 21, 9.0, (0, 26, 1.))]
SPEED = 9.2/24.                                                                              # metres a frame
def lead(t): return SPEED*max(0., STOP-t)
def fn(f):
    """The lens is bolted to the bicycle until time stops; then it goes on alone."""
    t = T_(f); g = lambda k: [float(spline(t, [(p[0], p[k][i]) for p in PATH])) for i in range(3)]; s = lambda k: float(spline(t, [(p[0], p[k]) for p in PATH])); d = lead(t); k = 1. if t < STOP else math.exp(-(t-STOP)/1.6); sh = lambda a, b: k*(math.sin(t*a)+.6*math.sin(t*b+1)); L, a_, fo = g(1), g(2), g(5); return dict(loc=(L[0]+.006*sh(5.1, 9.7), L[1]+d, L[2]+.008*sh(7.3, 11.9)), at=(a_[0]+.016*sh(6.1, 12.7), a_[1]+d, a_[2]+.018*sh(4.7, 10.3)), lens=s(3), fstop=s(4), focus=(fo[0], fo[1]+d, fo[2]), roll=5*math.sin(t*.085+.6)+.7*sh(3.9, 8.1))
def build(F, ride=False):
    FR = list(F); g = np.random.default_rng(12); cam = begin(26); cam.data.clip_start = .01; cam.data.clip_end = 400; town(g); lanes()
    if hero('rider'):
        r = empty('spot', tuple(R0)); r.rotation_euler = (0, 0, math.radians(-90)); B, J = rider(r); B.rotation_euler = (math.radians(-13), 0, 0); w = water_(); w.parent = r; P, q = splash_drops(g); d = drops(P, q, name='wingdrops'); d.parent = r; fl = area('fill', (3.0, -.9, 1.9), (0, 2.6, 1.2), 1.6, 46, '#EAF2FF'); fl.visible_glossy = False
        if ride:
            W = [o for o in B.children if o.name.startswith(('front', 'rear'))]
            for f in FR:
                t = T_(f); y = lead(t); r.location = (R0.x, R0.y+y, 0); B.rotation_euler = (math.radians(-13+1.2*math.sin(t*1.9)), 0, 0); fl.location = (3., -.9+y, 1.9); k = max(1e-3, min(1., (t-(STOP-3.2))/3.2)); [setattr(o, 'scale', (k**.6, k**.8, k)) for o in (w, d)]; [setattr(o, 'hide_render', t < STOP-3.2) for o in (w, d)]; [setattr(o, 'rotation_euler', (0, y/.335, 0)) for o in W]
                [o.keyframe_insert(p, frame=f) for o, p in ((r, 'location'), (B, 'rotation_euler'), (fl, 'location'), (w, 'scale'), (d, 'scale'), (w, 'hide_render'), (d, 'hide_render'))+tuple((o, 'rotation_euler') for o in W)]
    if hero('builder'): builder((3.15, 8.75, 0), -58); [cone(p, t) for p, t in (((2.2, 6.9, 0), 0), ((4.3, 7.2, 0), 0), ((1.95, 9.9, 0), 0))]
    if hero('late'): late((-1.0, 12.1), 14)
    if hero('medics') and not ride: medics((1.35, 15.4, 0), -30)
    if hero('cook') and not ride: cook((-3.05, 17.35, 0), 58)
    if hero('crowd') and not ride: crowd(g)
    Cam(cam, fn, FR); L = np.array([[float(spline(t, [(p[0], p[1][i]) for p in PATH])) for i in range(3)] for t in np.linspace(-3, 135, 190)])
    if ride:                                                                                 # rain that still falls: streaks
        n = 5200; P = np.stack([g.uniform(-3.2, 3.6, n), g.uniform(.4, 17., n), 4.4*g.random(n)], 1); s = np.array([.05, .02, -1.]); l = g.uniform(.10, .22, n); u = np.array([1., 0, 0]); w_ = .0011; V = np.stack([P-u*w_, P+u*w_, P+u*w_+s*l[:, None], P-u*w_+s*l[:, None]], 1).reshape(-1, 3); ra = np_mesh('rain', V, np.arange(n*4).reshape(-1, 4), emission('streak', '#D9E6EE', .9)); ra.visible_shadow = ra.visible_diffuse = False
        for f in FR: ra.location = (0, 0, -.36*(T_(f)-STOP)); ra.keyframe_insert('location', frame=f)
    else:                                                                                    # the rain hangs in the air all along the way
        n = 15000; P = np.stack([g.uniform(-2.6, 3.4, n), g.uniform(.2, 22., n), .05+3.2*g.random(n)], 1); dm = np.min(np.linalg.norm(P[:, None]-L[None], axis=2), 1); k = dm > .50; drops(P[k], .0014+.0042*g.random(k.sum())**1.8, name='rain', seed=3)
    return None, lambda f: dict(HARD, ev=.10)

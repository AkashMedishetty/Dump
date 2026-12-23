"""350-400. lifeline. The string goes quiet: a flat line. Then a heartbeat. It is the first of eighty-odd threads of light; a hand comes down over them, and with every beat of its pulse a ring runs out through the field."""
from line.kit import *
from remember.arm import mat_skin
A = START['l09_life']; BOUNCES = (4, 2); C0 = np.array([2., 34.]); BEATS = ((10, 1.), (17, .62), (30, 1.1), (37, .68), (50, 1.1))       # 72 beats a minute, each one a double stroke
NX, NY = 330, 92; XS = np.linspace(-112, 112, NX); YS = np.linspace(0, 150, NY)
def ecg(u):
    q = lambda c, w, a: a*np.exp(-((u-c)/w)**2); return q(-2.6, .75, .10)+q(-.62, .26, -.16)+q(0, .30, 1.)+q(.62, .30, -.30)+q(2.7, .9, .17)
def height(t, hand, X, Y):
    """The field at time t. hand: how far the threads have risen to the palm."""
    R = np.hypot(X-C0[0], (Y-C0[1])*1.0); Z = np.zeros(X.shape)
    for tb, a in BEATS[1:]:
        if t > tb: d = t-tb; Z += 7.5*a*ecg((4.6*d+3-R)/3.1)*math.exp(-d/15.)*np.exp(-R/85.)
    front = np.exp(-(Y/2.2)**2); Z = Z*(1-front*(1-ramp(t, 14, 26))); x0 = -19+4.6*t; Z += front*(1-ramp(t, 18, 30))*11.*ecg((x0-X)/2.6)*ramp(t, -1, 1)
    return Z+hand[0]*hand[1]*smooth(ramp(t, 14, 27))
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(50); world('#0B1C66', '#02030E', .16); X, Y = np.meshgrid(XS, YS)
    # the hand, palm down, wrist towards the back right; under it the threads rise
    q = np.load(os.path.join(os.path.dirname(__file__), '..', 'room', 'hand.npz')); V = q['open']*.80+q['curl']*.20; V = V.astype(float); V -= [0., 1.5, 0.]; QF = [tuple(map(int, f)) for f in q['faces']]; V = V*1.06; turn = Matrix.Rotation(math.radians(158), 4, 'Z') @ Matrix.Rotation(math.radians(-15), 4, 'X') @ Matrix.Rotation(math.pi, 4, 'Y'); sk = mat_skin('l-skin', '#4A2C1E', '#331D13'); hd = mesh_obj('hand', V, QF, sk); hd.modifiers.new('s', 'SUBSURF').render_levels = 1
    ylo = V[:, 1].min(); sl = fresh('l-sleeve', '#070A24', rough=.8, sheen=.35, sheen_tint='#7FA2FF')[0]; n, m = 110, 72; a = np.linspace(0, 2*math.pi, m, endpoint=False); g = np.random.default_rng(3); SV = []
    for i in range(n): u = i/(n-1); y = ylo+3.4-92*u; w, h = 3.75+3.6*u, 3.05+3.4*u; f_ = (.12*np.sin(3*a+20*u+1.)*np.sin(u*37+2)+.07*np.sin(5*a-30*u))*min(1, u*14); lip = -.45 if i == 0 else 0; SV += [(1.05+(w+lip+f_[j])*math.cos(a[j]), y+.06*math.sin(2*a[j]+u*20), -3.75+(h+lip+f_[j])*math.sin(a[j])) for j in range(m)]
    sv = mesh_obj('sleeve', SV, [(i*m+j, i*m+(j+1) % m, (i+1)*m+(j+1) % m, (i+1)*m+j) for i in range(n-1) for j in range(m)], sl)
    def M_(f): t = T_(f); z = 9.8+34*(1-out3(ramp(t, 11, 28)))-.9*sum(a*math.exp(-abs(t-tb)/2.) for tb, a in BEATS[2:]); return Matrix.Translation((C0[0], C0[1]+10*(1-out3(ramp(t, 9, 27))), z)) @ turn @ Matrix.Rotation(math.radians(7*(1-smooth(ramp(t, 14, 32)))), 4, 'X')
    for o in (hd, sv): bake(o, FR, [M_(f) for f in FR])
    P = np.array([(turn @ Vector(v))[:] for v in V])+[C0[0], C0[1], 0]; from scipy.ndimage import gaussian_filter; H, _, _ = np.histogram2d(P[:, 1], P[:, 0], bins=[np.r_[YS, YS[-1]+1], np.r_[XS, XS[-1]+1]]); foot = gaussian_filter((gaussian_filter((H > 0).astype(float), (.9, 1.6)) > .16).astype(float), (.75, 1.8)); hand = (4.6, foot/foot.max())
    # eighty-odd threads of light over black lacquer
    fl = principled('l-black', '#03050F', rough=.10, spec=.7, coat=.6, coat_rough=.05); mesh_obj('floor', [(-600, -300, -1.1), (600, -300, -1.1), (600, 900, -1.1), (-600, 900, -1.1)], [(0, 1, 2, 3)], fl, False); sg = 6; aa = 2*math.pi*np.arange(sg)/sg; rr = .115; cs, sn = rr*np.cos(aa), rr*np.sin(aa)
    def shape(t): Z = height(t, hand, X, Y); return np.stack([np.repeat(X[..., None], sg, 2), Y[..., None]+cs, Z[..., None]+sn], -1).reshape(-1, 3)
    idx = np.arange(NY*NX*sg).reshape(NY, NX, sg); j2 = np.roll(np.arange(sg), -1); Q = np.stack([idx[:, :-1, :], idx[:, :-1, j2], idx[:, 1:, j2], idx[:, 1:, :]], -1).reshape(-1, 4)
    m = bpy.data.materials.new('l-thread'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K_ = nt.nodes.new, nt.links.new; P_ = N('ShaderNodeNewGeometry'); sp = N('ShaderNodeSeparateXYZ'); K_(P_.outputs['Position'], sp.inputs[0])
    def M(op, x, y=None, z=None): e = N('ShaderNodeMath'); e.operation = op; [K_(v, e.inputs[i]) if hasattr(v, 'links') else setattr(e.inputs[i], 'default_value', v) for i, v in enumerate((x, y, z)) if v is not None]; return e.outputs[0]
    h = M('MAXIMUM', M('MULTIPLY', sp.outputs[2], 1/7.5), 0.); mr = N('ShaderNodeValToRGB'); K_(h, mr.inputs[0]); e = mr.color_ramp.elements; e[0].color = (*lin('#1238C8'), 1); e[1].color = (*lin('#FFFFFF'), 1); x = e.new(.16); x.color = (*lin('#2563EB'), 1); x = e.new(.48); x.color = (*lin('#7FAAFF'), 1); lit = N('ShaderNodeValue'); near = M('LESS_THAN', sp.outputs[1], M('MULTIPLY', lit.outputs[0], 1.)); st = M('MULTIPLY', M('ADD', .75, M('MULTIPLY', M('POWER', h, 1.2), 7.)), near); first = M('LESS_THAN', sp.outputs[1], .8); st = M('ADD', st, M('MULTIPLY', first, 1.6)); em = N('ShaderNodeEmission'); K_(mr.outputs[0], em.inputs[0]); K_(st, em.inputs[1]); o_ = N('ShaderNodeOutputMaterial'); K_(em.outputs[0], o_.inputs[0]); bake_value(nt, lit.outputs[0].path_from_id('default_value'), FR, [.9+155*in2(ramp(T_(f), 7, 24)) for f in FR])
    ln = mesh_obj('threads', shape(T_(FR[0])), [tuple(map(int, f)) for f in Q], m); shape_anim(ln, FR, [shape(T_(f)) for f in FR]); ln.visible_shadow = False
    under = area('under', (C0[0], C0[1], .5), (C0[0], C0[1], 20), 34, 1., '#5C8CFF'); under.visible_glossy = False; bake_value(under.data, 'energy', FR, [2600.*smooth(ramp(T_(f), 10, 24))*(1+.9*sum(a*math.exp(-max(0, T_(f)-tb)/4.)*(T_(f) >= tb) for tb, a in BEATS[1:])) for f in FR]); gd = area('gold', (62, 80, 40), (2, 32, 11), 12, 17000., '#FFB868'); gd.visible_glossy = False; gd.data.spread = math.radians(38); rm = area('rim', (-64, 78, 46), (2, 32, 11), 14, 8000., '#8FB2FF'); rm.data.spread = math.radians(38)
    g = np.random.default_rng(8)
    for i in range(26): b = ball('bokeh', g.uniform(1.2, 2.6), emission('l-bk%d' % (i % 2), '#FFB45E' if i % 2 else '#4F86FF', 9.), (g.uniform(-190, 190), g.uniform(230, 420), g.uniform(12, 150)), 16); b.visible_diffuse = b.visible_shadow = False
    K = [(-3, (-6, -58, 1.6), (0, 0, 1.2), -9., 50, 4., (0, 0, 1)), (7, (-3, -60, 4.0), (0, 0, 2.6), -3., 47, 4., (0, 0, 1)), (15, (-15, -64, 19.), (0, 12, 3.2), 4., 38, 4., (0, 8, 2)), (24, (-31, -36, 25.), (1, 30, 5.), 8., 34, 4., (1, 26, 6)), (36, (-26, -14, 17.), (2, 34, 6.6), 3., 32, 3.6, (0, 27, 8)), (46, (-6, -14, 8.), (4, 36, 7.), -6., 30, 3.6, (0, 26, 8)), (53, (12, -8, 3.4), (6, 40, 5.), -10., 28, 4., (3, 26, 7))]; pc = path_cam(K); Cam(cam, lambda f: pc(T_(f)), FR)
    return None, lambda f: dict(bloom=.20, thr=1.1, halo=.03, vig=.20, contrast=1.08, ink=.03)

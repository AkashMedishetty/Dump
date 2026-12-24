"""91-273: the hall behind the wall. Hundreds of guests hang on long cords. The thread runs from one to the next and reads what they like; the lens runs after it. The sun goes down; two threads meet; then light finds light everywhere."""
from ten.kit import *
from ten.meet.things import *
from ten.meet.pair import light_mat, fibres
A2, A3 = START['m02_look'], START['m03_match']; BOUNCES = (4, 2)
FLOOR_, CEIL, SIDE, Y1 = -165., 215., 205., 1500.
ZL = -9.75                                                                                  # height of the line below the point a card hangs on
STOP = (('Kabir', 'bridges', (-9.5, 92., 6.), 104), ('Meera', 'chess', (10.5, 196., 1.), 117), ('Imran', 'filter coffee', (-10., 300., 7.), 130))          # who is asked, where they hang, when
PAIR = (('Zoya', (-8.6, 960., 8.)), ('Kiran', (8.6, 960., 8.))); MEET = 195
PEOPLE = (('Zoya', 'bees'), ('Kiran', 'jazz'), ('Meera', 'night trains'), ('Kabir', 'old films'), ('Divya', 'cricket'), ('Imran', 'chess'), ('Farah', 'mangoes'), ('Joseph', 'bridges'), ('Asha', 'filter coffee'), ('Rahul', 'kites'), ('Neha', 'puzzles'), ('Vikram', 'street food'), ('Sana', 'typefaces'), ('Tara', 'rain'))
def day(f): return 1-smooth(ramp(f, 146, 184))
# ------------------------------------------------ the way of the thread, and of the lens
def way():
    """Points of the thread and the arc length it has reached at each frame."""
    K, at_ = [(-60, -30, -6), (-34, 4, -8), (-20, 40, -4)], []
    for (_, _, (x, y, z), f) in STOP: K += [(x-10, y-9, z+ZL+1), (x-4.6, y-1.3, z+ZL-1.6), (x+4.6, y-1.3, z+ZL-1.6), (x+10., y+6, z+ZL+2.), (x*-.1, y+48, z-3+4*math.sin(y))]; at_ += [(f-1.5, len(K)-4), (f+4.5, len(K)-3)]
    K += [(9, 430, -8), (-8, 500, 2), (7, 580, -10), (-6, 670, 0), (6, 760, -8), (-2, 850, -4), (14, 915, 16), (60, 1000, 60), (150, 1150, 110)]; n = 40; P = bez(*K, n=n); u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; T = [(A2-4, u[2*n-30]*.4), (A2+4, u[2*n])]+[(f, u[i*n]) for f, i in at_]+[(146, u[len(STOP)*5*n+3*n]), (164, u[22*n]), (175, u[23*n]), (183, u[25*n]), (189, u[-1])]; return P, u, T
WP, WU, WT = way()
def head_(f): return float(spline(f, WT))
def on(d): return np.array([np.interp(d, WU, WP[:, i]) for i in range(3)])
def cam_keys():
    K = [(-4, (-62., -74., -2.), (-6., 60., -5.), 12., 30, 4.5), (4, (-24., 14., 1.), (-9., 92., -4.), 5., 32, 4.5)]
    for i, (_, _, (x, y, z), f) in enumerate(STOP): s = -1 if x < 0 else 1; K += [(f-A2+.5, (x*.30, y-44., z-6.), (x*.86, y, z-12.), -3.*s, 35, 5.6), (f-A2+6, (x*.12, y-37., z-6.5), (x*.80, y, z-11.5), -4.*s, 35, 5.6)]
    K += [(52, (-1., 344., 2.), (2., 440., -8.), 4., 28, 5.6), (64, (4., 520., -2.), (-3., 640., -10.), -8., 25, 5.6), (76, (-3., 740., 0.), (0., 880., -10.), 6., 25, 5.6), (91, (-1., 893., -1.), (0., 960., -6.), 0., 30, 5.6)]; return K
def camera_(t):
    if t < 91: return path_cam(CK)(t)
    return path_cam(CM)(t-91)
CK = cam_keys()
CM = [(-15, (-3., 740., 0.), (0., 880., -10.), 6., 25, 5.6), (0, (-1., 893., -1.), (0., 960., -6.), 0., 30, 5.6), (13, (0., 900., -3.), (0., 960., -8.4), 0., 40, 5.6), (30, (1., 903., -3.), (0., 960., -8.4), 1., 41, 5.6), (40, (1., 896., 0.), (0., 960., -7.8), 0., 38, 5.6), (56, (-4., 760., 16.), (0., 960., -2.), -4., 27, 8.), (74, (-10., 560., 34.), (0., 900., -8.), -5., 24, 11.), (91, (-14., 420., 44.), (0., 860., -16.), -3., 23, 11.), (94, (-14.5, 400., 45.), (0., 850., -16.), -3., 23, 11.)]
# ------------------------------------------------ the guests
def guests():
    """[(x, y, z, turn, who)]: a loose grid, clear of the way of the lens and of the thread."""
    g = np.random.default_rng(21); L_ = np.array([camera_(t)['loc'] for t in np.arange(-4, 182, .5)]); H = np.array([s[2] for s in STOP]+[p[1] for p in PAIR], float); out = []
    for j in range(47):
        for i in range(15):
            x, y = (i-7+.5*(j % 2))*26+g.uniform(-7, 7), 20+j*29+g.uniform(-9, 9); z = float(np.clip(g.normal(14, 44), -95, 135)); d = np.hypot(L_[:, 0]-x, L_[:, 1]-y); near = d < 15.
            if np.any(near & (z+6 > L_[:, 2]-200)) and np.any(near): continue                       # its cord would brush the lens
            if min(np.hypot(H[:, 0]-x, H[:, 1]-y)) < 19 or min(np.hypot(WP[::10, 0]-x, WP[::10, 1]-y)) < 8: continue
            if any(abs(x-h[0]*.6) < 15 and h[1]-48 < y < h[1] for h in H): continue                  # nobody stands in front of those who are asked
            if abs(x) < 24 and 872 < y < 985 or abs(x) < 15 and 985 <= y < 1040: continue
            if any(abs(x-h[0]) < 26 and h[1] < y < h[1]+130 and z < -14 for h in H[:3]): continue          # nor under them, where the words are
            out.append((x, y, z, g.normal(0, 24)+(180 if g.uniform() < .10 else 0), int(g.integers(len(PEOPLE)))))
    return out
def shake_(f, f0):
    """No: a shake of the head that dies away."""
    d = f-f0; return 0. if d < 0 else 34*math.exp(-d/6.)*math.sin(d*.92)
def build(F):
    FR = list(F); f0 = FR[len(FR)//2]; cam = begin(30); s_ = daylight(az=238, el=24, power=5.6, hex_='#FFF1DF', sky_hex='#6F9BFF', sky=.62, angle=.6); bake_value(s_.data, 'energy', FR, [5.6*day(f)+1.3*(1-day(f)) for f in FR]); gold, cold = lin('#FFF1DF'), lin('#6E9BFF'); [bake_value(s_.data, 'color', FR, [mix(cold[c], gold[c], day(f)) for f in FR], c) for c in range(3)]; bg = bpy.context.scene.world.node_tree.nodes['Background']; bake_value(bpy.context.scene.world.node_tree, bg.inputs[1].path_from_id('default_value'), FR, [.62*day(f)+.80*(1-day(f)) for f in FR])
    Cam(cam, lambda f: camera_(f-A2), FR); sc = bpy.context.scene; EYE = {}
    for f in FR: sc.frame_set(f); EYE[f] = cam.matrix_world.copy()
    room(s_); G = guests(); cm = cord_mat(); hk, hf = hook_mesh(False), hook_mesh(); ms = [badge_mesh(a, b, 20+i, False) for i, (a, b) in enumerate(PEOPLE)]
    away = {i for i, (x, y, z, _, _) in enumerate(G) if any(abs(x-h[0]) < 36 and h[1]-5 < y < h[1]+210 and z < -4 for h in (q[2] for q in STOP))}          # behind the words: left out
    cords = [np.array([(x, y, CEIL-6), (x, y, (CEIL+z)/2), (x, y, z+HK)]) for i, (x, y, z, _, _) in enumerate(G) if i not in away]; cord('cords', cords[::2], .30, cm, 7); cord('cordw', cords[1::2], .30, cord_mat('q-cordw', '#FBFBF8', '#C9D6F2', '#1C55EE'), 7); rnd = np.random.default_rng(5); LIT = links(G)
    for i, (x, y, z, a, w) in enumerate(G):
        if i in away: continue
        ph = i*1.3; M = [Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(a+(9*math.sin(f*.07+ph)+5*math.sin(f*.13+ph*2))), 4, 'Z') @ Matrix.Rotation(math.radians(1.6*math.sin(f*.11+ph)), 4, 'Y') for f in FR]; on_ = LIT.get(i)
        for me in (hk, ms[w]):
            o = put_('g', me); bake(o, FR, M)
            if me is not hk and on_ is not None and FR[-1] > on_: bake_value(o, 'color', FR, [.8*smooth(ramp(f, on_, on_+4)) for f in FR], 0)
    for nm, lk, (x, y, z), k in STOP:                                                         # those who are asked
        cord('hc', [np.array([(x, y, CEIL-6), (x, y, 90), (x, y, z+HK)])], .21, cm, 18); M = []
        for f in FR: t = f-k; M.append(Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(-x*.9+(24*(1-smooth(ramp(t, -9, -1))))+shake_(f, k+4)), 4, 'Z') @ Matrix.Rotation(math.radians(2.5*math.exp(-max(t, 0)/7.)*math.sin(t*.5)*(t > 0)), 4, 'Y'))
        for me in (hf, badge_mesh(nm, lk, 30+k % 9)):
            o = put_('h', me); bake(o, FR, M)
            if me is not hf: bake_value(o, 'color', FR, [.30*smooth(ramp(f, k-1, k+1))*(1-smooth(ramp(f, k+5, k+8))) for f in FR], 0)
    global WHERE; WHERE = {}
    for i, (nm, (x, y, z)) in enumerate(PAIR):                                                # two who belong together
        s = -1 if i == 0 else 1; M = []; P = []
        for f in FR:
            t = f-MEET; r = -s*(4.*back(ramp(t, 2, 12), 2.2)-1.6*math.exp(-max(t-12, 0)/9.)*math.sin(max(t-12, 0)*.5)); yw = -s*(-14*(1-smooth(ramp(t, -8, 2)))+44*back(ramp(t, 3, 15), 1.7)); p = Matrix.Translation((x, y, CEIL-6)) @ Matrix.Rotation(math.radians(-r*.16), 4, 'Y'); P.append(p); M.append(p @ Matrix.Translation((0, 0, z-CEIL+6)) @ Matrix.Rotation(math.radians(yw), 4, 'Z') @ Matrix.Rotation(math.radians(-r*.9), 4, 'Y'))
        bake(cord('hc', [np.array([(0, 0, 0), (0, 0, -90), (0, 0, z+HK-CEIL+6)])], .21, cm, 18), FR, P)
        for me in (hf, badge_mesh(nm, 'bees', 7+i)):
            o = put_('p', me); bake(o, FR, M)
            if me is not hf: bake_value(o, 'color', FR, [(.7+.5*math.exp(-max(f-MEET-2, 0)/6.))*smooth(ramp(f, MEET, MEET+3)) for f in FR], 0); WHERE[nm] = (o, (0, 0, -6))
    threads(FR, G, (cam, EYE)); e = lambda f: 1-day(f); return None, lambda f: dict(bloom=.08+.05*e(f), vig=.14, contrast=1.08, sat=1.02)
def room(s_):
    """A hall painted in our blue, a pale polished floor, a white ceiling with rails; the sun falls in through tall windows."""
    bl = paper('l-bluecard', '#1F5BEA', '#1A50D6', scale=.12); X, Y0 = SIDE, -260.; O = [mesh_obj('walls', [(-X, Y0, FLOOR_), (-X, Y1, FLOOR_), (-X, Y1, CEIL), (-X, Y0, CEIL), (X, Y0, FLOOR_), (X, Y1, FLOOR_), (X, Y1, CEIL), (X, Y0, CEIL)], [(0, 1, 2, 3), (5, 4, 7, 6), (1, 5, 6, 2)], bl, False)]
    m, k = fresh('q-floor', '#1F5BEA', rough=.12, spec=.5, coat=.5); b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; K_(mix_(rng(noise(P, .05, 6, .6), .35, .65, 0, 1, True), '#2563EB', '#1A50D6'), b.inputs['Base Color']); K_(rng(noise(P, .03, 5, .6), .35, .65, .03, .09), b.inputs['Roughness']); O.append(mesh_obj('floor', [(-X, Y0, FLOOR_), (X, Y0, FLOOR_), (X, Y1, FLOOR_), (-X, Y1, FLOOR_)], [(0, 1, 2, 3)], m, False)); O.append(mesh_obj('ceiling', [(-X, Y0, CEIL), (X, Y0, CEIL), (X, Y1, CEIL), (-X, Y1, CEIL)], [(3, 2, 1, 0)], principled('q-ceil', '#1F5BEA', rough=.8), False)); oak = principled('q-rail', '#FFFFFF', rough=.4)
    for i in range(9): O.append(rbox('rail', 2.6, Y1-Y0, 5., .5, oak, 1, loc=((i-4)*48., (Y1+Y0)/2, CEIL-9)))
    for o in O: o.visible_shadow = False
    d = Vector(s_['dir']); V, F = [], []; q = d.to_track_quat('-Z', 'Y').to_matrix().to_4x4()
    for i in range(16):                                                                      # piers between the windows
        y = -240+i*120; b = len(V); V += [(-X-40, y-17, -400), (-X-40, y+17, -400), (-X-40, y+17, 700), (-X-40, y-17, 700)]; F.append((b, b+1, b+2, b+3))
    for z in (-60, 60, 180): b = len(V); V += [(-X-41, -900, z-4), (-X-41, 2200, z-4), (-X-41, 2200, z+4), (-X-41, -900, z+4)]; F.append((b, b+1, b+2, b+3))
    shade_only(mesh_obj('piers', V, F, principled('gobo', '#000000'), False))
def links(G, pairs=None):
    """Which guests find each other after the first two: {number: frame on which its card lights up}."""
    return {k: v for a, b, t in couples(G) for k, v in ((a, t), (b, t+3))}
@functools.lru_cache(2)
def _couples(key):
    G = np.array(guests())[:, :3]; g = np.random.default_rng(8); L_ = np.array([camera_(t)['loc'] for t in np.arange(110, 182, 1.)]); out = []; free = set(range(len(G)))
    for i in g.permutation(len(G)):
        if i not in free: continue
        d = np.linalg.norm(G-G[i], axis=1); c = [j for j in free if 26 < d[j] < 120 and j != i]
        if not c: continue
        for j in g.permutation(c)[:8]:
            m = (G[i]+G[j])/2; q = np.array([G[i]*(1-u)+G[j]*u for u in np.linspace(0, 1, 7)])
            if np.min(np.linalg.norm(q[:, None]-L_[None], axis=2)) > (22 if m[1] > 930 else 50 if m[1] > 800 else 62): free -= {i, j}; out.append((int(i), int(j), 217+float(np.linalg.norm(m-[0, 960, 0]))/15.+g.uniform(-2, 3))); break
    return out
def couples(G): return _couples(0)
def threads(FR, G, rig):
    m = emission('q-fire', GOLD, 20.); eye = lambda f: camera_(f-A2)['loc']
    if FR[0] < A3+16:                                                                        # the one that looks for a match
        def one(f):
            """The last stretch is the way through the hall; behind it the thread comes from the left edge of the picture and goes along with the lens, so it stays a fine line and is not smeared."""
            h = head_(min(f, 189)); k = camera_(f-A2); M = cam_matrix(k); tip = on(h); d = float(np.linalg.norm(tip-np.array(k['loc']))); a = max(0., h-min(.55*d, 70.)); q = on(np.linspace(a, h, 60)).T; hh = 46*18/k['lens']; C0 = np.array(M @ Vector((-1.25*hh*9/16, -.02*hh, -46.))); C1 = np.array(M @ Vector((-.75*hh*9/16, -.42*hh, -.5*46-.35*d))); D_ = q[1]-q[0]; D_ /= np.linalg.norm(D_); L_ = np.linalg.norm(q[0]-C0); C2 = q[0]-D_*.33*L_; v = np.linspace(0, 1, 100)[:-1, None]; return np.vstack([(1-v)**3*C0+3*v*(1-v)**2*C1+3*v*v*(1-v)*C2+v**3*q[0], q])
        if FR[0] < 189: moving('thread', FR, lambda f: one(f) if f < 189 else None, .13, m, 180, eye=eye, rig=rig, bead=.26); point('ember', FR, lambda f: on(head_(min(f, 189)))+[0, -2.5, 0], lambda f: 1700. if f < 189 else 0., FIRE, .8)
    if FR[-1] >= A3-6:                                                                       # two that meet
        z = 8+ZL-1.; C = np.array([0, 954., z])
        for s in (-1, 1):
            K = bez((s*120, 700., -40.), (s*46, 900., 14.), (s*24, 972., -8.), (s*9, 973., z+1.2), (s*4.2, 967., z+.5), *[(x, 955+.42*math.cos(2*math.pi*x/2.1+(0 if s > 0 else math.pi)), z+.4+.42*math.sin(2*math.pi*x/2.1+(0 if s > 0 else math.pi))) for x in np.linspace(s*2.1, -s*1.9, 25)], n=12); P, u = along(K, .12); tot = u[-1]; k0 = [(178, tot*.25), (MEET-1, tot-14), (MEET+3, tot)]
            moving('two', FR, lambda f, P=P, u=u, k0=k0: (lambda h: np.stack([np.interp(np.concatenate([np.linspace(max(0, h-190), max(0, h-17), 90, endpoint=False), np.linspace(max(0, h-17), h, 160)]), u, P[:, i]) for i in range(3)], 1))(float(spline(f, k0))) if f >= 178 else None, .13, m, 260, eye=eye, rig=rig, tail=16.)
        point('knot', FR, lambda f: C+[0, -5, 0], lambda f: 9000.*smooth(ramp(f, MEET-3, MEET+1))*(.6+.8*math.exp(-max(f-MEET, 0)/5.)), FIRE, 1.2)
    if FR[-1] > 206:                                                                         # everybody else
        P_ = np.array(G)[:, :3]; g = np.random.default_rng(2); L_ = []
        for a, b, t in couples(G):
            p, q = P_[a]+[0, -.4, -13.4], P_[b]+[0, -.4, -13.4]; d = np.linalg.norm(p-q); c = (p+q)/2+[g.normal(0, 5), g.normal(0, 5), -.10*d]; W_ = bez(tuple(p), tuple(c), tuple(q), n=16); L_.append((W_, t+6*np.linspace(0, 1, len(W_)), .8))
        E_ = np.array([camera_(t)['loc'] for t in range(123, 183, 3)]); R_ = [float(np.clip(.0019*np.min(np.linalg.norm(W_[:, None]-E_[None], axis=2)), .06, .14)) for W_, _, _ in L_]; n_, _ = light_mat('q-net', FR, GOLD, 11., '#3F70EE'); fibres('net', L_, R_, n_).visible_diffuse = False; star = [(np.array([W_[len(W_)//2]+[0, 0, -.5], W_[len(W_)//2], W_[len(W_)//2]+[0, 0, .5]]), np.full(3, a_[-1]), 2.) for W_, a_, _ in L_]; fibres('star', star, .6, n_, 8)

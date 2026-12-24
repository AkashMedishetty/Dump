"""528-694: seen from high above, the path we came along is a line of the mark. The others unroll, three round stages come up, the name stands up out of the floor. A question comes in over it, and the lens all but stands still. Then it lets go and falls on to the last dot."""
from ten.way.things import *
A = START['w09_mark']; BOUNCES = (4, 2); from remember.floor import path, W, RD, DOT
MW = 1830.; K_M = MW/840.; MY = 250.; E_T = {'h-stem': (-30, -1), 'P': (5, 27), 'h-arch': (12, 26), 'E-top': (18, 30), 'E-bowl': (20, 38)}; D_T = {'P': 33, 'h': 38.5, 'E': 44}
def clock(t):
    """The scene's own time: from 80 to 144 it nearly stands (20 frames of drift in 64) while question and button are read."""
    if t <= 80: return t
    if t >= 144: return t-44
    u = (t-80)/64.; m = 57.; return (2*u**3-3*u*u+1)*80+(u**3-2*u*u+u)*m+(3*u*u-2*u**3)*100+(u**3-u*u)*m
def build(F):
    FR = list(F); T_ = lambda f: clock(f-A); cam = begin(35); s_ = daylight(az=141, el=41, power=4.7, hex_='#FFEBD2', sky_hex='#7FA6FF', angle=.5, sky=.50); g = gobo(s_, (0, 0, 0), 5200, (3, 3), (150., 160.), 4., 70, 9, 90, (0, 0), 0)
    for o in g: o.matrix_world = o.matrix_world @ Matrix.Scale(17., 4)
    m, k = fresh('y-white9', '#F5F6FA', rough=.55, spec=.35)
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeNewGeometry').outputs['Position']; sp = N('ShaderNodeSeparateXYZ'); K_(P, sp.inputs[0]); fr = lambda v: M('ABSOLUTE', M('SUBTRACT', M('FRACT', M('DIVIDE', v, 244.)), .5)); jt = M('MAXIMUM', M('GREATER_THAN', fr(sp.outputs[0]), .4975), M('GREATER_THAN', fr(sp.outputs[1]), .4975)); c = mix_(rng(noise(P, .006, 5, .6), .35, .7, 0, 1, True), '#F8F9FC', '#ECEFF6'); K_(mix_(M('MULTIPLY', jt, .5), c, '#A9B8D8'), b.inputs['Base Color']); K_(rng(noise(P, .03, 5, .6), .3, .7, .4, .66), b.inputs['Roughness'])
    quad(-12000, 12000, -12000, 12000, 0, m); C = lambda p: np.array([p[0]*K_M, p[1]*K_M+MY]); h = W/2*K_M; mp = principled('y-strokes', PATH, rough=.55, spec=.25); bc = nodes(mp).inputs['Base Color']; c0, c1 = np.array(lin(PATH)), np.array(lin('#2A0D6E'))
    pth = bc.path_from_id('default_value'); [bake_value(mp.node_tree, pth, FR, [float(mix(c0[i], c1[i], smooth(ramp(T_(f), 40, 54)))) for f in FR], i) for i in range(3)]
    LN = []
    for id_, (a, e) in E_T.items():
        if id_ == 'h-stem':                                                                 # the path itself: it runs right through the picture, then draws in to its place
            u, q, t, n = path(id_, 4.); p0, p1 = C(q[0]-t[0]*W/2), C(q[-1]+t[-1]*W/2); d = (p1-p0)/np.linalg.norm(p1-p0); X_ = 7000.; L0 = np.linalg.norm(p1-p0); Pq = np.array([p0-d*X_, p0, p1, p1+d*X_]); e_ = lambda f: in2(ramp(T_(f), 4, 15)); LN.append(Line('S'+id_, np.c_[Pq, np.zeros(4)], h, mp, FR, lambda f: X_+L0+X_*(1-e_(f))**2.2, lambda f: X_*(1-(1-e_(f))**2.2), .06, 12, 20.)); continue
        u, q, t, n = path(id_, 4.); q = np.array([C(p) for p in np.vstack([q[0]-t[0]*W/2, q, q[-1]+t[-1]*W/2])]); L_ = np.linalg.norm(np.diff(q, axis=0), axis=1).sum(); LN.append(Line('S'+id_, np.c_[q, np.full(len(q), 0.)], h, mp, FR, lambda f, a=a, e=e, L_=L_: L_*out3(ramp(T_(f), a, e)) if T_(f) > a else .01, lambda f: 0., .06, 12, 6.))
    # when all strokes are there, one clean solid from the drawing of the mark takes their place
    V, Fm, _ = flat_mark(MW, 0, 0)[0]; so = mesh_obj('solid', [(x, y+MY, 3.) for x, y in V], Fm, mp, False); sm = so.modifiers.new('s', 'SOLIDIFY'); sm.thickness = 2.95; sm.offset = -1; full = [T_(f) >= 40 for f in FR]
    if not all(full): bake_vis(so, FR, full)
    if any(full): [bake_vis(l.o, FR, [not v for v in full]) for l in LN]
    bl = coat('y-dot', PATH, .30, .05, spec=.5); R = RD*K_M; global WHERE; dots = {}
    for i_, c in DOT.items():
        o = turned_('stage', [(0, 30), (R-5, 30), (R-1.5, 28.5), (R, 25), (R, 0)][::-1], bl, 96); dots[i_] = o; x, y = C(c); bake(o, FR, [Matrix.Translation((x, y, -34+34*back(ramp(T_(f), D_T[i_]-3, D_T[i_]+4), 2.4))) for f in FR])
    WHERE = {k_: (o, (0, 0, 30)) for k_, o in dots.items()}; ik = principled('y-name', '#2A0D6E', rough=.5, spec=.3)
    for s, width, y, t0, st, face in (('PurpleHat Events', 1500., -300., 48, .75, 'AnekLatin-ExpandedSemiBold'), ('We compose experiences.', 1500., -500., 58, .6, 'AnekLatin-ExpandedMedium')):
        sz = width/advance(s, 1., face)
        for i, (ch, o, x, w) in enumerate(solid(s, sz, ik, 5., .8, face)): bake(o, FR, [Matrix.Translation((-width/2+x-w/2, y, -9+11*back(ramp(T_(f), t0+st*i, t0+st*i+6), 2.))) for f in FR])
    from ten.way.w08_all import chair_                                                      # the rows of the hall, above and below
    a, b = chair_(coat('y-shell9', PATH, .34, .05, spec=.4), chrome()); a.location = b.location = (0, 0, -900); me = bpy.data.meshes.new_from_object(a.evaluated_get(bpy.context.evaluated_depsgraph_get())); g_ = np.random.default_rng(8); hx = C(path('h-stem', 4.)[1][0])[0]
    for sy in (-1, 1):
        for r in range(17):
            y = MY-20+sy*1330+sy*r*108-(170 if sy < 0 else 0)
            for c in range(-24, 25):
                x = hx+c*62+(58 if c > 0 else -58)
                if c and abs(x) < 1600: o = link(bpy.data.objects.new('ch', me)); o.location = (x, y+g_.normal(0, 1.5), 0); o.rotation_euler = (0, 0, (math.pi if sy < 0 else 0)+g_.normal(0, .02))
    ex, ey = C(DOT['E']); hs = C(path('h-stem', 4.)[1][len(path('h-stem', 4.)[1])//2])
    pc = path_cam([(-3, (hs[0], hs[1], 2600), (hs[0], hs[1], 0), 0., 35, 11.), (0, (hs[0], hs[1]-10, 2850), (hs[0], hs[1]-10, 0), 0., 35, 11.), (12, (hs[0]*.6, 60, 3900), (hs[0]*.6, 60, 0), -7., 35, 11.), (30, (0, -40, 4850), (0, -40, 0), -2., 35, 11.), (46, (0, -60, 4950), (0, -60, 0), 0., 35, 11.), (100, (0, -60, 4720), (0, -60, 0), 0., 35, 11.), (106, (60, -50, 4350), (60, -50, 0), -1., 35, 11.), (115, (ex*.96, ey, 1500), (ex*.96, ey, 0), -10., 38, 11.), (122, (ex, ey, 175), (ex, ey, 0), -23., 50, 11.), (125, (ex, ey, 120), (ex, ey, 0), -24., 50, 11.)])
    def fn(f): k_ = pc(T_(f)); k_['up'] = (0, 1, 0); k_['focus'] = max(60., k_['loc'][2]-30); return k_
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.06, vig=.10, contrast=1.06, sat=1.02, ev=.8*(1-ramp(T_(f), -1, 6)))

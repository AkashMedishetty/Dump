"""0-80: a sheet of thick cotton paper on electric blue, in raking morning sun. The title is pressed into it, blind; the full stop is missing. A drop of ink falls past the lens and is the full stop.
512-576: the marks of all the shots come back, each in its own material, and lie down in their places: they were one mark all along.
576-768: the first drop runs over the whole sheet, the marks turn white on blue; a question, and the name is the answer; they sink into the paper, the blue goes back into the drop, the drop goes back up, and the title stands there again."""
from ten.mark.things import *
A, B, C_ = START['m01_make'], START['m08_trade'], START['m09_mark']; BOUNCES = (4, 2)
PX = 1920/26.; Y_ = lambda p: (960-p)/PX; X_ = lambda p: (p-540)/PX; EM = 3.50; TX = X_(122); LINES = [('Make', EM, TX, Y_(575)), ('your', EM, TX, Y_(812)), ('mark', EM, TX, Y_(1049))]
STOP = np.array([TX+2.9595*EM+.60, Y_(1049)+.45]); RS = .45; SHEET = (6.62, 11.35)                                    # full stop: middle and radius; half the sheet
K = 9.7/LW; AT = (0., Y_(765)); HIT = 32; GOB = eval(os.environ.get('GOB', '(5.4, .2)'))
def edges(X, Y):
    """Distance to the torn edge of the sheet (inside > 0)."""
    g = np.random.default_rng(8); w = lambda q, s: sum(a*np.sin(q*f+p) for a, f, p in zip((.07, .045, .035, .02, .014), (1.1, 2.7, 5.9, 13., 29.), g.uniform(0, 6.28, 5)+s)); return np.minimum(SHEET[0]+w(Y, 1.)-np.abs(X), SHEET[1]+w(X, 3.)-np.abs(Y))
def drop_shape(t, seg=40, n=18):
    """The drop on the paper t frames after it landed: splat, spring back, shiver, sink in."""
    a = np.linspace(0, 2*math.pi, seg, endpoint=False); e = math.exp(-t/6.); R = RS*(1.02+.42*e*math.cos(t*1.05-.5)); h = .30*(1-.45*e*math.cos(t*1.05-.5)); th = np.linspace(0, math.pi/2, n); rr = R*np.cos(th)**.75; z = h*np.sin(th)
    wob = 1+.05*e*np.cos(3*a+.6)[None]*math.cos(t*1.3)+.025*np.cos(2*a+1.)[None]+.018*np.cos(5*a)[None]; return np.stack([rr[:, None]*np.cos(a)*wob, rr[:, None]*np.sin(a)*wob, np.repeat(z[:, None], seg, 1)], -1).reshape(-1, 3)
def tear(t, seg=40, n=18):
    """The same points while it falls: a stretched ball."""
    a = np.linspace(0, 2*math.pi, seg, endpoint=False); th = np.linspace(-math.pi/2, math.pi/2, n); r = .40*np.cos(th); z = .52*np.sin(th)*(1+.10*math.sin(t*1.7))+.5; r = r*(1-.22*np.clip(np.sin(th), 0, 1)); return np.stack([r[:, None]*np.cos(a), r[:, None]*np.sin(a), np.repeat(z[:, None], seg, 1)], -1).reshape(-1, 3)
def flooded(m, F, R1, c1, R2, c2, white=False, paper_=True):
    """Everything within R1(f) of c1 (and within R2(f) of c2) is under blue; the solid marks turn white there instead."""
    nt = m.node_tree; N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = node_kit(m); g = N('ShaderNodeNewGeometry').outputs['Position']; s = N('ShaderNodeSeparateXYZ'); K_(g, s.inputs[0]); w = M('MULTIPLY', M('SUBTRACT', M('ADD', noise(g, 1.3, 5, .7, .6), M('MULTIPLY', noise(g, 9., 4, .8), .35)), .67), 1.8 if not white else 0.); inside = []
    for R, c in ((R1, c1), (R2, c2)):
        v = N('ShaderNodeValue'); bake_value(nt, v.outputs[0].path_from_id('default_value'), F, [float(R(f)) for f in F]); x, y = M('SUBTRACT', s.outputs[0], float(c[0])), M('SUBTRACT', s.outputs[1], float(c[1])); r = M('SQRT', M('ADD', M('MULTIPLY', x, x), M('MULTIPLY', y, y))); inside.append(M('SUBTRACT', v.outputs[0], M('ADD', r, w)))
    e = M('MINIMUM', *inside); k = rng(e, -.05, .06, 0, 1, True); o = next(q for q in nt.nodes if q.type == 'OUTPUT_MATERIAL'); src = o.inputs['Surface'].links[0].from_socket; b = N('ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value = (*lin('#FFFFFF' if white else '#1F5BEA'), 1); b.inputs['Specular IOR Level'].default_value = .2
    if white: b.inputs['Roughness'].default_value = .6
    else:
        K_(rng(e, 0., 5., .12, .85), b.inputs['Roughness']); old = nodes(m).inputs['Normal'].links; K_(old[0].from_socket, b.inputs['Normal']) if old else None; K_(mix_(rng(e, 0., 1.6, 1, 0, True), '#1F5BEA', '#0F3DD0'), b.inputs['Base Color'])
    mx = N('ShaderNodeMixShader'); K_(k, mx.inputs[0]); K_(src, mx.inputs[1]); K_(b.outputs[0], mx.inputs[2]); K_(mx.outputs[0], o.inputs['Surface']); return m
def silk(name='m-silk', hex_='#1C55EE', axis=0):
    """Satin ribbon: threads across, a long sheen."""
    m, k = fresh(name, hex_, rough=.38, spec=.5, sheen=.3, sheen_tint='#9FBCFF')
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; s = [60., 60., 60.]; s[axis] = 2.; t = noise(mapping(P, tuple(s)), 1., 3, .6); s2 = [2., 2., 2.]; s2[axis] = 90.; u = noise(mapping(P, tuple(s2)), 1., 2, .5); K_(bump(M('ADD', M('MULTIPLY', t, .6), M('MULTIPLY', u, .7)), .30, .008), b.inputs['Normal']); b.inputs['Anisotropic'].default_value = .6; K_(mix_(rng(t, .3, .7, 0, 1), '#1746D6', hex_), b.inputs['Base Color']); return m
def graphite(name='m-graphite'):
    m, k = fresh(name, '#23283A', rough=.34, spec=.6, metal=.55)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; t = noise(mapping(P, (9., 1.1, 9.)), 2.2, 5, .7); K_(mix_(rng(t, .35, .65, 0, 1), '#1B2032', '#4A5068'), b.inputs['Base Color']); K_(rng(t, .3, .7, .22, .55), b.inputs['Roughness']); K_(bump(M('ADD', t, M('MULTIPLY', noise(P, 26., 3, .7), .5)), .5, .02), b.inputs['Normal']); return m
def hold(w):
    """Time in the last scene: while the question is asked (36 to 122) everything drifts slowly; one bar later it goes on as before."""
    return w if w <= 36 else mix(36., 58., (w-36)/86.) if w < 122 else w-64.
def fall(t, t0, h=9., n=4.2, up=.35):
    """Height over the sheet of a thing that lands at t0, and springs once."""
    if t < t0: return h*((t0-t)/n)**2
    d = t-t0; return up*math.sin(math.pi*min(d/4., 1.)) if d < 4 else 0.
def build(F):
    FR = list(F); late = FR[len(FR)//2] >= 300; cam = begin(50); s_ = daylight(az=138, el=23, power=8.6, hex_='#FFE9CB', sky_hex='#6F9CFF', sky=.50, angle=.45); _, lv = gobo(s_, (.4, 1.2, 0), 80, (4, 3), (15., 7.6), .8, 22, 5, 9, GOB, 300); lv.matrix_world = lv.matrix_world @ Matrix.Translation((10.8, 0, 0))
    blue_far(); n = 1000; box = (-7.3, 7.3, -11.9, 11.9); X, Y = mesh_xy(box, n); e = edges(X, Y); low = np.where(e > 0, .24*np.clip(e/.10, 0, 1)**.45, -.12); g = gaussian_filter(np.random.default_rng(3).normal(0, 1, X.shape), 26); low = gaussian_filter(low, .8)+g/g.std()*.006*(e > .1)
    title = cached('title', lambda: type_sdf(LINES, box, n)); ZT = pressed(title, .15, .075); bx = (STOP[0]-1.6, STOP[0]+1.6, STOP[1]-1.6, STOP[1]+1.6); XX, YY = mesh_xy(bx, 500); dd = np.hypot(XX-STOP[0], YY-STOP[1])-RS*1.12; pp = cotton('m-cotton', '#FFFFFF', '#F0EEEA', ink=None if late else dict(img=np.stack([dd, dd*0, dd*0], -1), box=bx, head=lambda f: max(-1., (f-HIT)*.25), soak=.55, slow=11., dry=60.), F=FR); o = field('sheet', X, Y, low+(ZT if not late else 0), pp)
    mesh_obj('table', [(-400, -400, 0), (400, -400, 0), (400, 400, 0), (-400, 400, 0)], [(0, 1, 2, 3)], paper('l-bluecard', '#1F5BEA', '#1A50D6', scale=1.), False); white_ = principled('m-hair', '#FFFFFF', rough=.9); lint(70, (-6.3, 6.3, -11, 11), white_, r=.003, z=.24, seed=2)
    inkm = ink_blue('m-ink', '#1546E6', .06, 1.); cap = 40; Q = [(i*cap+j, i*cap+(j+1) % cap, (i+1)*cap+(j+1) % cap, (i+1)*cap+j) for i in range(17) for j in range(cap)]+[tuple(range(17*cap, 18*cap)), tuple(range(cap))[::-1]]; TOP = .235
    area('front', (6, -40, 30), (0, 0, 0), 26, 2600., '#DCE7FF'); area('strip', (10, 44, 26), (0, 0, 0), 40, 5200., '#FFFFFF', 7)
    D = 13*50/18.; TOPV = dict(loc=(0, -.02, D), at=(0, 0, 0), roll=0., lens=50, fstop=9.)
    global WHERE
    if not late:
        T0 = HIT; up_ = lambda f: 40.*((T0-f)/6.4)**1.6 if f < T0 else 0.; S = [tear(f)+[0, 0, up_(f)] if f < T0 else drop_shape(f-T0) for f in FR]; d = mesh_obj('drop', S[0], Q, inkm); d.location = (*STOP, TOP); shape_anim(d, FR, S) if len(FR) > 1 else None; bake_vis(d, FR, [f > T0-8 for f in FR])
        g = np.random.default_rng(11)
        for i in range(7):                                                               # what splashes off it
            a = g.uniform(0, 6.28); r = g.uniform(.75, 1.5); q = ball('spray', g.uniform(.022, .06), inkm, seg=20); T = g.uniform(4, 7); bake(q, FR, [Matrix.Translation((STOP[0]+math.cos(a)*r*min(1, (f-T0)/T), STOP[1]+math.sin(a)*r*min(1, (f-T0)/T), TOP+max(0, 1.1*math.sin(math.pi*clamp((f-T0)/T))))) @ Matrix.Diagonal((1, 1, 1 if f-T0 < T else .4, 1)) for f in FR], [f >= T0 for f in FR])
        WHERE = dict(stop=(d, (0, 0, .2)))
        pc = path_cam([(-3, (0, -.02, D), (0, 0, 0), 0., 50, 9.), (18, (0, -.02, D), (0, 0, 0), 0., 50, 9.), (30, (.3, -1.6, D-2.), (.3, -.2, 0), -1., 50, 9.), (44, (3.2, -11., 13.5), (3.4, -.2, 0.), -5., 48, 11.), (60, (6.6, -6.8, 3.2), (4.8, -.3, .15), -9., 48, 14.), (72, (6.3, -3.1, 1.5), (5.15, -.62, .2), -7., 48, 16.), (81, (STOP[0]+.10, STOP[1]-.52, .60), (STOP[0], STOP[1], .28), 0., 48, 16.)])
        Cam(cam, lambda f: level(pc(f)), FR); return None, lambda f: dict(ev=.16, bloom=.05, vig=.14, contrast=1.13, sat=1.03)
    W_ = lambda f: hold(f-C_); T_ = lambda f: W_(f)+C_-B; P0 = spot('P', K, AT); far = 24.; R1 = lambda f: far*ramp(W_(f), 0, 17)**1.25 if W_(f) < 90 else 99.; R2 = lambda f: 99. if W_(f) < 78 else far*(1-smooth(ramp(W_(f), 78, 98)))**1.2-.0-(1. if W_(f) > 97 else 0); R1_ = lambda f: R1(f) if W_(f) >= 0 else -9.; fl = lambda m, w=False: flooded(m, FR, R1_, P0, R2, STOP, w)
    lines = {i: part(i, K, AT) for i in ('P', 'h-stem', 'h-arch', 'E-top', 'E-bowl')}; r = LR*K; h = .24; dd = np.minimum.reduce([near(P, X, Y)[0]-r for P in lines.values()]+[np.hypot(X-spot(i, K, AT)[0], Y-spot(i, K, AT)[1])-LD*K for i in 'PhE']); ZM = pressed(dd, .15, .075)
    morph(o, X, Y, [(low+ZM, lambda f: smooth(ramp(W_(f), 62, 70))*(1-smooth(ramp(W_(f), 92, 104)))), (low+ZT, lambda f: back(ramp(W_(f), 98, 111), 1.2))], FR); fl(pp)
    down = lambda f: -.34*smooth(ramp(W_(f), 63, 75)); vis = lambda f, t0: T_(f) > t0-5 and W_(f) < 77
    dr = lambda f: TOP+down(f)
    # ink: the dot and the P that runs out of it
    S = []
    for f in FR: t = T_(f); S.append((tear(f)+[0, 0, 26.*((8-t)/5.4)**1.6] if t < 8 else drop_shape(t-8)*(LD*K/RS, LD*K/RS, .8)))
    d = mesh_obj('dot', S[0], Q, fl(ink_blue('m-ink1', '#1546E6', .06, 1.), True)); shape_anim(d, FR, S) if len(FR) > 1 else None; bake(d, FR, [Matrix.Translation((*P0, dr(f))) for f in FR], [vis(f, 7) for f in FR])
    e = lines['P']; q = lambda a_, b_: a_+(a_-b_)/np.linalg.norm(a_-b_)*r; e = np.vstack([q(e[0], e[3]), e, q(e[-1], e[-4])]); P = np.c_[e, np.zeros(len(e))]; L_ = float(np.linalg.norm(np.diff(P, axis=0), axis=1).sum()); ln = Line('P', P, r, d.data.materials[0], FR, lambda f: .02+(L_)*smooth(ramp(T_(f), 9, 25))**.85, tail=lambda f: 0., flat=.62, seg=24, step=.08); ln.o.location = (0, 0, 0); bake(ln.o, FR, [Matrix.Translation((0, 0, dr(f)+.02)) for f in FR], [T_(f) >= 9 and W_(f) < 77 for f in FR])
    # graphite, brass, silk, paper, and the ball from the roof
    def put(o_, c, t0, h0, tilt, n=4.6, spin=0.):
        c = np.asarray(c, float); M = []
        for f in FR:
            t = T_(f); u = max(0., (t0-t)/n); w = settle(t, t0, 1.9, 2.4, 1.) if t >= t0 else 1.; a = tilt*(u if t < t0 else .16*w); M.append(Matrix.Translation((c[0], c[1], dr(f)+fall(t, t0, h0, n))) @ Matrix.Rotation(math.radians(a), 4, 'Y') @ Matrix.Rotation(math.radians(a*.7+spin*u), 4, 'Z') @ Matrix.Translation((-c[0], -c[1], 0)))
        bake(o_, FR, M, [vis(f, t0) for f in FR])
    put(solid_line('stem', lines['h-stem'], r, h, fl(graphite(), True), .15, 9), lines['h-stem'].mean(0), 24, 13., 40)
    br = fl(anodised('m-brassy', '#E9B65C', rough=.17, wear=.08, scale=.8, metal=1., streak=(1, 6, 1), bump=.02), True); put(solid_line('arch', lines['h-arch'], r, h+.04, br, .15, 9), lines['h-arch'].mean(0), 32, 13., -34); c = spot('h', K, AT); put(solid_line('hdot', np.array([c-[1e-4, 0], c+[1e-4, 0]]), LD*K, h+.04, br, .15, 9), c, 35, 10., 60)
    sk = fl(silk(), True); E = lines['E-top']; q = solid_line('bar', E, r, .10, sk, .05); bake(q, FR, [Matrix.Translation((14*(1-out3(ramp(T_(f), 33, 40)))+.16*settle(T_(f), 40, 1.7, 3.), 0, dr(f)+2.4*(1-smooth(ramp(T_(f), 33, 40))))) @ Matrix.Rotation(math.radians(-12*(1-smooth(ramp(T_(f), 33, 40)))), 4, 'Y') for f in FR], [T_(f) >= 32 and W_(f) < 77 for f in FR])
    pw = fl(cotton('m-cotton2', '#FFFFFF', '#F2F0EA', lump=.4), True); q = solid_line('bowl', lines['E-bowl'], r, h, pw, .15, 9); bake(q, FR, [Matrix.Translation((0, 0, dr(f)-.24+.24*back(ramp(T_(f), 38, 47), 2.2))) for f in FR], [T_(f) >= 38 and W_(f) < 77 for f in FR])
    c = spot('E', K, AT); bl = ball('edot', LD*K, fl(coat('m-white', '#F8F9FC', .3), True)); bake(bl, FR, [Matrix.Translation((*c, dr(f)+LD*K*.55+fall(T_(f), 48, 22., 5.2, .5))) for f in FR], [vis(f, 47) for f in FR])
    # the name, raised
    nm = principled('m-name', '#FFFFFF', rough=.6, spec=.2)
    for s, z, y, face, t0 in (('PurpleHat Events', .84, Y_(975), 'AnekLatin-ExpandedSemiBold', 18), ('We compose experiences.', .665, Y_(1045), 'AnekLatin-ExpandedMedium', 23)):
        o_ = text(s, z/TYPE_K, nm, (0, 0, 0), (0, 0, 0), face, .05, 'CENTER', None, .008); bake(o_, FR, [Matrix.Translation((0, y, TOP-.075+.10*back(ramp(W_(f), t0, t0+9), 1.8)-.16*smooth(ramp(W_(f), 58, 66)))) for f in FR], [t0 <= W_(f) < 66 for f in FR])
    # the drop goes back up
    q = mesh_obj('back', tear(0), Q, inkm); bake(q, FR, [Matrix.Translation((*STOP, TOP-.62+.6*smooth(ramp(W_(f), 92, 98))+44*in2(ramp(W_(f), 99, 107)))) for f in FR], [93 <= W_(f) < 108 for f in FR]); WHERE = dict(name=(o_, (0, 0, 0)))
    pc = path_cam([(-3, (-7.6, -5.4, 2.4), (-4.9, .9, .2), -13., 40, 14.), (8, (-6.9, -4.4, 3.), (-4.6, 1.2, .2), -9., 40, 14.), (20, (-4.4, -4.8, 4.), (-2.8, 2.4, .2), -4., 40, 14.), (32, (-.6, -5.2, 5.), (.2, 2.4, .2), 3., 40, 13.), (43, (3.2, -4.8, 6.4), (2.8, 2.2, .2), 6., 40, 12.), (56, (.05, -1.4, 29.), (-.05, .70, 0.), 1.2, 47, 10.), (66, (0, .3, D-5), (0, .75, 0), 0., 50, 9.), (84, (0, .3, D-5.4), (0, .55, 0), 0., 50, 9.), (128, (0, .2, D-4.2), (0, .42, 0), 0., 50, 9.), (146, (-1.6, -9., D-9.), (0, 0., 0), 3., 50, 9.), (162, (.8, -5., D-3.), (.3, -.1, 0), -1.5, 50, 9.), (175, (0, -.02, D), (0, 0, 0), 0., 50, 9.), (192, (0, -.02, D), (0, 0, 0), 0., 50, 9.)])
    Cam(cam, lambda f: level(pc(T_(f))), FR); return None, lambda f: dict(ev=.16, bloom=.05, vig=.14, contrast=1.13, sat=1.03)

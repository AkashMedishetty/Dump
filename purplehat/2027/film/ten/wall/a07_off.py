"""465-570. In front of the facade again, in daylight, no projector: and now it really comes off, block by block, and behind it everything is blue.
570-675. On the hit the blocks fly together: the mark, four metres wide, plaster on blue."""
from ten.wall.things import *
A, B8 = START['a07_off'], START['a08_dark']; BACK = 215.; MZ = 640.; MW = 400.
def blocks():
    g = np.random.default_rng(3); C = []; z = -60.
    for h in (120., 70., 78., 88., 84., 90., 78., 62., 66., 84., 92., 88., 100., 98., 112., 170.):
        x = -480.+g.uniform(-70, 0)
        while x < 480: w = g.uniform(92, 172); C.append([(x, z), (x+w, z), (x+w, z+h), (x, z+h)]); x += w
        z += h
    return C, z
def mark_blocks():
    """The mark as a solid of plaster, 46 cm deep, cut into stones."""
    V, F = [], []; S = {}; D = 46.
    for i, (v, f, kind) in enumerate(flat_mark(MW, 0, MZ)):
        v = np.asarray(v, float); n = len(v); A2 = lambda t: sum(v[t[i]][0]*v[t[(i+1) % len(t)]][1]-v[t[(i+1) % len(t)]][0]*v[t[i]][1] for i in range(len(t))); f = [tuple(t) if A2(t) > 0 else tuple(t)[::-1] for t in f]; E = {(t[i], t[(i+1) % len(t)]) for t in f for i in range(len(t))}; bm = clean(([(x, -D/2, z) for x, z in v]+[(x, D/2, z) for x, z in v], f+[tuple(i+n for i in t[::-1]) for t in f]+[(b, a, a+n, b+n) for a, b in E if (b, a) not in E])); S['m%d' % i] = dump(bm); bm.free()
    g = np.random.default_rng(5); C = []; H = 34.; k = 0; z = MZ-120
    while z < MZ+120:
        x = -MW/2-30-g.uniform(0, 40)
        while x < MW/2+30: w = g.uniform(44, 78); C.append([(x, z), (x+w, z), (x+w, z+H), (x, z+H)]); x += w
        z += H
    return S, C
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(35); M = plasters(); s = day(214, 41, 6.4, sky=1.05); vary(s.data, 'energy', FR, lambda f: 6.4+2.6*ramp(f, B8, B8+2)); G_ = gobo(s, (40, BACK, 640), 1700, (2, 3), (560., 470.), 22, 46, 5, 420, (190, -115), 4200)
    for o in G_:
        if o: G0 = o.matrix_world.copy(); bake(o, FR, [G0 @ Matrix.Translation((0, 470*(1-ramp(f, B8, B8+105)), 0)) for f in FR], [f >= B8 for f in FR])          # the shadow of one bar travels over the mark while we look
    blue = plaster_('w-behind', '#1F5BEA', '#1A50D6', 0, .7, spec=.08); mesh_obj('behind', [(-2600, BACK, -60), (2600, BACK, -60), (2600, BACK, 2600), (-2600, BACK, 2600)], [(0, 1, 2, 3)], blue, False); ground()
    if FR[0] < B8+12:
        C, top = blocks(); S = solids(); Q = cut(S, C, 'blocks4'); g = np.random.default_rng(8)
        order = sorted(range(len(C)), key=lambda i: g.uniform(0, 1)*40+abs(np.mean([p[0] for p in C[i]]))*.02+abs(np.mean([p[1] for p in C[i]])-620)*.035)
        for rank, i in enumerate(order):
            if not Q[i]: continue
            o = piece('block', Q[i], M); c = np.mean(C[i], 0); pv = Vector((c[0], 14, c[1])); t0 = 5+48*(rank/len(order))**.9; ax = Vector((g.normal(0, .5), g.normal(0, .35), g.normal(0, 1))).normalized(); w = g.uniform(.5, 1.25)*(1 if g.random() < .5 else -1); r = Vector((c[0]/300., 0, (c[1]-620)/420.)); r = r.normalized()*max(r.length, .35); v = Vector((r.x*g.uniform(3.2, 6.2), -g.uniform(4.6, 9.5), r.z*g.uniform(2.6, 5.4)+.5)); K = []
            for f in FR: d = max(T_(f)-t0, 0); e = d*d/(d+9.); boost = .034*max(T_(f)-80, 0)**2*(T_(f) > 80); K.append(Matrix.Translation(pv+v*(e+boost)+Vector((0, -6*out3(ramp(d, 0, 5)), 0))) @ Matrix.Rotation(math.radians(w*e*1.5), 4, ax) @ Matrix.Translation(-pv))
            bake(o, FR, K, [T_(f) < 105 for f in FR])
        for j, i, o, x, z, w in title(M[0]):
            n = i+3*j; t0 = 3+n*1.4; v = Vector(((x+w/2)/62.+hash1(n, 1)*1.4-.7, -5.2-3.4*hash1(n, 2), (z-845)/40.+1.1*hash1(n, 3))); ax = Vector((hash1(n, 4)-.5, hash1(n, 5)-.5, hash1(n, 6)-.5)).normalized(); K = []
            for f in FR: d = max(T_(f)-t0, 0); e = d*d/(d+8.); K.append(Matrix.Translation(Vector((x+w/2, -TD/2-.4, z+30))+v*(e+.03*max(T_(f)-66, 0)**2)) @ Matrix.Rotation(math.radians(e*(1.5+2*hash1(n, 7))), 4, ax) @ UP @ Matrix.Translation((-w/2, -30, 0)))
            bake(o, FR, K, [T_(f) < 105 for f in FR])
        big = piece('big', Q[order[7]] if Q[order[7]] else Q[order[8]], M); V = np.array([v.co[:] for v in big.data.vertices]); c = Vector(V.mean(0)); K = []                    # the one that passes the lens
        for f in FR: u = ramp(T_(f), 48, 84); K.append(Matrix.Translation((mix(-330, 420, u), mix(-560, -800, u), mix(1010, 420, u))) @ Matrix.Rotation(math.radians(-40+95*u), 4, Vector((.3, .5, .8)).normalized()) @ Matrix.Scale(1.25, 4) @ Matrix.Translation(-c))
        bake(big, FR, K, [48 < T_(f) < 84 for f in FR])
    if FR[-1] > B8-29:
        ml = plaster_('w-mark', '#FFFFFF', '#F3F5FA', 0, up=.8); nodes(ml).inputs['Emission Color'].default_value = (1, 1, 1, 1); nodes(ml).inputs['Emission Strength'].default_value = .20; MM = [ml, M[1], M[2]]; S, C = mark_blocks(); Q = cut(S, C, 'mark4'); g = np.random.default_rng(2); y0 = BACK-24.
        for c, q in zip(C, Q):
            if not q: continue
            o = piece('stone', q, MM); p = Vector((float(q[0][:, 0].mean()), 0, float(q[0][:, 2].mean()))); d = Vector((p.x/200.+g.normal(0, .5), -g.uniform(1.6, 3.4), (p.z-MZ)/90.+g.normal(0, .5))); ax = Vector(g.normal(0, 1, 3)).normalized(); w = g.uniform(60, 210); late = g.uniform(0, 4.); K = []
            for f in FR:
                t = f-B8; u = 1-clamp((t+27)/(27.-late))  # 1 far away .. 0 at home
                u = clamp(u); e = u**1.55; kn = 5.*math.exp(-t/2.6)*math.cos(t*1.5) if t >= 0 else 0; K.append(Matrix.Translation(p+d*330*e+Vector((0, y0-kn*.6, 0))) @ Matrix.Rotation(math.radians(w*e), 4, ax) @ Matrix.Diagonal((.984, 1, .975, 1)) @ Matrix.Translation(-p))
            bake(o, FR, K, [f > B8-27 for f in FR])
        wh = principled('w-name', '#FFFFFF', rough=.6, spec=.2, emit=.30)
        for s_, sz, z, face, t0 in (('PurpleHat Events', 44., MZ-196, 'AnekLatin-ExpandedSemiBold', 20), ('We compose experiences.', 32.5, MZ-255, 'AnekLatin-ExpandedMedium', 32)):
            W_ = advance(s_, sz, face); n = len(s_.replace(' ', '')); k = 0
            for ch, o, x, w in solid(s_, sz, wh, 3.5, .15, face):
                t1 = t0+k*.75; k += 1; bake(o, FR, [Matrix.Translation((x-w/2-W_/2, BACK+4.5-7.6*back(ramp(f-B8, t1, t1+6), 1.6), z)) @ UP for f in FR], [f-B8 >= t1 for f in FR])
    pc = path_cam([(-3, (-70., -930., 700.), (0, 0, 730.), -2., 35, 11.), (0, (-60., -940., 700.), (0, 0, 730.), -1.8, 35, 11.), (24, (-230., -900., 560.), (10., 0, 730.), -4., 33, 11.), (54, (-120., -1010., 560.), (0., 0, 700.), 0., 32, 11.), (80, (150., -960., 600.), (0., 60, 670.), 3., 32, 11.), (98, (240., -800., 560.), (0., 150, 640.), 4., 32, 11.), (105, (225., -770., 560.), (0., 190, 615.), 3., 32, 11.), (135, (60., -700., 575.), (0., 190, 590.), 0., 32, 11.), (170, (-60., -668., 590.), (0., 190, 588.), -1., 32, 11.), (210, (-130., -640., 600.), (0., 190, 588.), -1.8, 32, 11.), (214, (-134., -640., 600.), (0., 190, 588.), -1.8, 32, 11.)])
    Cam(cam, lambda f: pc(T_(f)), FR); return None, lambda f: dict(bloom=.07, vig=.14, contrast=1.10, clean=.5)

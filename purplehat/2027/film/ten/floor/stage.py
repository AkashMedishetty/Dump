"""The hall and the floor in it. The floor is a product: plates of dark-blue glass, 50 cm, each with an eased edge, a black printed border and a field of small lamps under a diffuser; between them a joint with a rubber seam, at the crossings a steel button. Every plate has its own brightness (the colour of its object), and rings of light can run through all of them."""
from ten.kit import *
T = 50.; GAP = .55
def glass_mat(rings=2):
    """Returns the material and the values that can be animated: rings[i] = dict(x, y, r, w, k)."""
    m, k = fresh('f-glass', '#0B2A8C', rough=.10, spec=.62, coat=.55, coat_rough=.03); b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; tc = N('ShaderNodeTexCoord'); O = tc.outputs['Object']; W = N('ShaderNodeNewGeometry').outputs['Position']; sp = N('ShaderNodeSeparateXYZ'); K_(O, sp.inputs[0]); x, y = sp.outputs[0], sp.outputs[1]; oi = N('ShaderNodeObjectInfo'); rnd = oi.outputs['Random']
    # the lit field: a rounded square inside the black border
    H = 22.7; R = 2.2; q = lambda v: M('MAXIMUM', M('SUBTRACT', M('ABSOLUTE', v), H-R), 0.); ax, ay = M('ABSOLUTE', x), M('ABSOLUTE', y); d = M('SUBTRACT', R, M('SQRT', M('ADD', M('MULTIPLY', q(x), q(x)), M('MULTIPLY', q(y), q(y))))); inside = rng(d, 0., .12, 0, 1); far = M('SUBTRACT', H, M('MAXIMUM', ax, ay)); soft = rng(far, 0., 9., .50, 1., True)
    P_ = 5.6; lamp = M('MULTIPLY', M('COSINE', M('MULTIPLY', x, 2*math.pi/P_)), M('COSINE', M('MULTIPLY', y, 2*math.pi/P_))); un = M('ADD', M('ADD', .93, M('MULTIPLY', lamp, .085)), M('MULTIPLY', M('SUBTRACT', noise(W, .035, 3, .55), .5), .55)); un = M('MULTIPLY', un, M('ADD', .92, M('MULTIPLY', rnd, .14))); field = M('MULTIPLY', M('MULTIPLY', inside, soft), un)
    # rings, drawn on a raster of small lamps
    ws = N('ShaderNodeSeparateXYZ'); K_(W, ws.inputs[0]); px = 2.8; sn = lambda v: M('MULTIPLY', M('ADD', M('FLOOR', M('DIVIDE', v, px)), .5), px); X, Y = sn(ws.outputs[0]), sn(ws.outputs[1]); RG, tot = [], None
    for i in range(rings):
        V = {}
        for n_, v0 in (('x', 0.), ('y', 0.), ('r', 0.), ('w', 14.), ('k', 0.)): v = N('ShaderNodeValue'); v.outputs[0].default_value = v0; v.name = 'ring%d%s' % (i, n_); V[n_] = v
        o = lambda n_: V[n_].outputs[0]; dx, dy = M('SUBTRACT', X, o('x')), M('SUBTRACT', Y, o('y')); e = M('DIVIDE', M('SUBTRACT', M('SQRT', M('ADD', M('MULTIPLY', dx, dx), M('MULTIPLY', dy, dy))), o('r')), o('w')); g = M('MULTIPLY', M('EXPONENT', M('MULTIPLY', M('MULTIPLY', e, e), -1.)), o('k')); tot = g if tot is None else M('ADD', tot, g); RG.append({n_: v.outputs[0].path_from_id('default_value') for n_, v in V.items()})
    dotx, doty = M('SUBTRACT', M('FRACT', M('DIVIDE', ws.outputs[0], px)), .5), M('SUBTRACT', M('FRACT', M('DIVIDE', ws.outputs[1], px)), .5); dot = rng(M('SQRT', M('ADD', M('MULTIPLY', dotx, dotx), M('MULTIPLY', doty, doty))), .30, .52, 1., .45, True)
    mul = lambda c, f: (lambda n_: (K_(c, n_.inputs[0]), K_(f, n_.inputs['Scale']), n_.outputs[0])[2])((lambda n_: (setattr(n_, 'operation', 'SCALE'), n_)[1])(N('ShaderNodeVectorMath'))); add = N('ShaderNodeVectorMath'); add.operation = 'ADD'; rc = N('ShaderNodeCombineXYZ'); [setattr(rc.inputs[i], 'default_value', v) for i, v in enumerate((.62, .80, 1.))]; K_(mul(oi.outputs['Color'], field), add.inputs[0]); K_(mul(rc.outputs[0], M('MULTIPLY', M('MULTIPLY', tot, inside), dot)), add.inputs[1]); K_(add.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.
    # the plate itself: deep blue, black at the border, wiped by hand
    wipe = noise(mapping(W, (.02, .10, .1)), 1., 5, .62, .6); K_(rng(wipe, .35, .7, .05, .15), b.inputs['Roughness']); K_(rng(wipe, .4, .7, .02, .10), b.inputs['Coat Roughness']); K_(mix_(inside, '#05081C', '#1140BE'), b.inputs['Base Color']); m.cycles.emission_sampling = 'NONE'; return m, RG
def plate_mesh(mat):
    h = (T-GAP)/2; out = rounded(2*h, 2*h, .9, 5); P = np.array([(x, y-h) for x, y in out]); n = len(P); d = nrm2(P); pr = [(0, -1.2), (0, -.22), (.05, -.10), (.13, -.03), (.24, 0.)]; V = np.vstack([np.c_[P-d*o, np.full(n, z)] for o, z in pr]); F = [(a*n+i, a*n+(i+1) % n, (a+1)*n+(i+1) % n, (a+1)*n+i) for a in range(4) for i in range(n)]+[tuple(range(4*n, 5*n))]; me = mesh_obj('plate', V, F, mat, True); o = me; me.data.polygons[len(F)-1].use_smooth = False; return o
def nrm2(P): d = np.roll(P, -1, 0)-np.roll(P, 1, 0); n = np.stack([d[:, 1], -d[:, 0]], 1); return n/np.linalg.norm(n, axis=1)[:, None]
def floor_(FR, X, Y, colour, rings=2):
    """Plates with the numbers X x Y (ranges); the middle of plate (i, j) lies at (50 i, 50 j). colour(i, j, f) -> (r, g, b) of its light. Returns the paths of the rings and the node tree."""
    m, RG = glass_mat(rings); base = plate_mesh(m); P = {}
    for i in X:
        for j in Y:
            o = base if not P else link(bpy.data.objects.new('plate', base.data)); g = hash1(i*31+j, 5)-.5; o.location = (T*i, T*j, .025*g); o.rotation_euler = (math.radians(.10*(hash1(i*17+j, 1)-.5)), math.radians(.10*(hash1(i*13+j, 2)-.5)), 0); P[i, j] = o; C = np.array([colour(i, j, f) for f in FR], float)
            o.color = (*C[0], 1.)
            if np.abs(C-C[0]).max() > 1e-4: [bake_value(o, 'color', FR, C[:, c], c) for c in range(3)]
    x0, x1, y0, y1 = T*(min(X)-.5), T*(max(X)+.5), T*(min(Y)-.5), T*(max(Y)+.5); rb = principled('f-seam', '#0A0C16', rough=.6, spec=.3); mesh_obj('bed', [(x0, y0, -.42), (x1, y0, -.42), (x1, y1, -.42), (x0, y1, -.42)], [(0, 1, 2, 3)], rb, False); st = principled('f-steel', '#C9CED8', rough=.24, metal=1.); bt = lathe('button', [(0, .10), (.62, .10), (.80, .04), (.86, -.05), (.86, -.5)], st, 28); bt.data.polygons.foreach_set('use_smooth', [True]*len(bt.data.polygons)); first = True
    for i in list(X)[:-1]:
        for j in list(Y)[:-1]: o = bt if first else link(bpy.data.objects.new('button', bt.data)); first = False; o.location = (T*(i+.5), T*(j+.5), 0)
    return RG, m.node_tree, (x0, x1, y0, y1)
def lamps(FR, tiles, colour, gain=1., most=9):
    """What the lit plates throw upwards on the shoes: one flat lamp on each of them (the plates themselves are not sampled as lamps, that would be dear)."""
    E = {}
    for t in tiles:
        c = np.array([colour(*t, f) for f in FR], float); e = c.max(1)
        if e.max() > .15: E[t] = (c, e)
    for t in sorted(E, key=lambda t: -E[t][1].sum())[:most]:
        c, e = E[t]; h = c[e.argmax()]/e.max(); l = bpy.data.lights.new('up', 'AREA'); l.shape = 'SQUARE'; l.size = 44; l.color = tuple(h); o = link(bpy.data.objects.new('up', l)); o.location = (T*t[0], T*t[1], .06); o.rotation_euler = (math.pi, 0, 0); o.visible_camera = o.visible_glossy = False; w = [float(v)*44*44*math.pi*gain for v in e]; l.energy = w[0]; bake_value(l, 'energy', FR, w)
def windows(s, at_, dist=900., pitch=210., open_=150., bar=5., rows=118., n=9, shift=0., leaves=True, top=420.):
    """The wall the sun comes through: a row of tall windows with thin bars, some branches outside."""
    d = Vector(s['dir']); c = Vector(at_)-d*dist; M = Matrix.Translation(c) @ d.to_track_quat('-Z', 'Y').to_matrix().to_4x4() @ Matrix.Translation((shift, 0, 0)); V, F = [], []
    def box(x0, x1, y0, y1): b = len(V); V.extend([(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)]); F.append((b, b+1, b+2, b+3))
    for i in range(-n, n+1):
        x = i*pitch; box(x+open_/2, x+pitch-open_/2, -900, 900); box(x-bar/2, x+bar/2, -900, 900); [box(x-open_/2, x+open_/2, j*rows-bar/2, j*rows+bar/2) for j in range(-5, 6)]
    m = principled('gobo', '#000000'); o = mesh_obj('window', V, F, m, False); o.matrix_world = M; shade_only(o)
    if leaves:
        g = np.random.default_rng(4); V, F = [], []; a = np.linspace(0, 2*math.pi, 13)[:-1]
        for k in range(150): br = k % 5; u = g.uniform(0, 1); x = (br-2)*330+u*120+g.normal(0, 9); y = 120-u*150+g.normal(0, 12); r = g.uniform(8, 15); th = g.uniform(-1.3, .8); e = np.stack([np.cos(a)*r, np.sin(a)*r*.32*(1-.4*np.cos(a))], 1) @ np.array([[math.cos(th), math.sin(th)], [-math.sin(th), math.cos(th)]]); b = len(V); V.extend([(x+p, y+q, 30.) for p, q in e]); F.append(tuple(range(b, b+12)))
        l = mesh_obj('leaves', V, F, m, False); l.matrix_world = M; shade_only(l)
def boxes(B, mat, name='box', smooth_=False):
    V, F = [], []
    for x0, x1, y0, y1, z0, z1 in B: b = len(V); V += [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]; F += [tuple(b+i for i in q) for q in ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
    return mesh_obj(name, V, F, mat, smooth_)
def hall(day, FR, ext):
    """A bright room round the floor: an electric-blue wall with tall openings, white pillars and beams, a window front at the end. day(f): 1 daylight, 0 the lamps are out."""
    x0, x1, y0, y1 = ext; wall_ = paper('f-wall', '#1F5BEA', '#1A50D6', scale=.02, rough=.8); wh = paper('f-white-wall', '#F2F4F8', '#E4E8F0', scale=.02, rough=.8); con = principled('f-screed', '#C9D2E6', rough=.28, spec=.4, coat=.2); Y = 620.; H = 520.
    sky = glow('f-sky', '#DCEAFF', FR, lambda f: .05+1.25*day(f)); sky.cycles.emission_sampling = 'NONE'; sky_e = sky; ghost = lambda o: (setattr(o, 'visible_shadow', False), setattr(o, 'visible_diffuse', False), o)[2]; fr = coat('f-frame', '#F5F7FB', .4, .05)
    mesh_obj('ground', [(-3000, -2000, -9), (3000, -2000, -9), (3000, 2000, -9), (-3000, 2000, -9)], [(0, 1, 2, 3)], con, False); alu_ = principled('f-steel', '#C9CED8', rough=.24, metal=1.); boxes([(x0-3, x1+3, y0-3, y0, -9, .1), (x0-3, x1+3, y1, y1+3, -9, .1), (x0-3, x0, y0, y1, -9, .1), (x1, x1+3, y0, y1, -9, .1)], alu_, 'trim')
    B, W, G = [], [], []
    for i in range(-9, 10): cx = i*330.; B.append((cx-105, cx+105, Y, Y+30, -9, H)); W += [(cx+105, cx+225, Y+2, Y+30, 400, H), (cx+100, cx+108, Y-6, Y+34, -9, 408), (cx+222, cx+230, Y-6, Y+34, -9, 408), (cx+100, cx+230, Y-6, Y+34, 400, 408), (cx+163, cx+167, Y+8, Y+14, -9, 404), (cx+105, cx+225, Y+8, Y+14, 128, 132), (cx+105, cx+225, Y+8, Y+14, 264, 268)]; G.append((cx+105, cx+225, Y+40, Y+42, -9, 404))
    boxes(B, wall_, 'wall'); boxes(W, fr, 'frames'); ghost(boxes(G, sky, 'sky'))
    P = [(i*330.-40-12, i*330.-40+12, 470, 494, -9, H) for i in range(-9, 10)]; boxes(P, wh, 'pillars'); ghost(mesh_obj('ceiling', [(-3000, -2000, H), (-3000, 700, H), (3000, 700, H), (3000, -2000, H)], [(0, 1, 2, 3)], wh, False)); ghost(boxes([(i*165.-9, i*165.+9, -900, Y, H-34, H) for i in range(-18, 19)], wh, 'beams'))
    for X, sg in ((x0-420, 1), (x1+520, -1)):                                                    # the two ends: windows from floor to ceiling
        a = X; e = boxes([(a-sg*30, a-sg*28, -900, Y, -9, H)], sky, 'end'); ghost(e); ghost(boxes([(min(a, a+sg*7), max(a, a+sg*7), y-4, y+4, -9, H) for y in range(-900, 621, 95)]+[(min(a, a+sg*7), max(a, a+sg*7), -900, Y, z-3, z+3) for z in (150, 300, 440)], fr, 'grid')); ghost(boxes([(a-sg*20, a+sg*10, -900, Y, -9, 62)], wall_, 'parapet'))

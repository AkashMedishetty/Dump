"""270-360: out through the window: a parapet with a row of clay lamps close to the lens, then roofs, balconies, water tanks, the lake, the towers: light by light, to the horizon, under a blue dusk. No fireworks. Here 1 unit is 1 metre."""
from ten.diwali.things import *
A = START['d04_city']; BOUNCES = (4, 1); SEA = 0.
FOG, SKYT = '#3F6FD6', '#0B2C9A'
def fogged(nt, shader, far=1500., power=1.):
    """Dusk haze: what is far away turns into the light of the sky."""
    N, K_, M = mathkit(nt); cd = N('ShaderNodeCameraData'); f = M('SUBTRACT', 1., M('EXPONENT', M('MULTIPLY', cd.outputs['View Distance'], -1./far))); e, mx, o = N('ShaderNodeEmission'), N('ShaderNodeMixShader'), next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); e.inputs[0].default_value = (*lin(FOG), 1); e.inputs[1].default_value = .62*power; K_(f, mx.inputs[0]); K_(shader, mx.inputs[1]); K_(e.outputs[0], mx.inputs[2]); K_(mx.outputs[0], o.inputs[0])
def facade(name, base, FR, t_of, far=1500., cell=(1.7, 3.2), win=(.50, .52), lit=.62, k=3.2):
    """Plaster with windows. Every window is its own: some dark, some with a curtain, each one with its own moment (the building's T and a little more)."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; m.cycles.emission_sampling = 'NONE'; b = nodes(m); N, K_, M = mathkit(nt); uv = N('ShaderNodeSeparateXYZ'); K_(N('ShaderNodeTexCoord').outputs['UV'], uv.inputs[0]); a = N('ShaderNodeAttribute'); a.attribute_name = 'T'; tb = a.outputs['Fac']; a2 = N('ShaderNodeAttribute'); a2.attribute_name = 'R'; rb = a2.outputs['Fac']
    u, v = M('DIVIDE', uv.outputs[0], cell[0]), M('DIVIDE', uv.outputs[1], cell[1]); iu, iv = M('FLOOR', u), M('FLOOR', v); fu, fv = M('FRACT', u), M('FRACT', v); c = N('ShaderNodeCombineXYZ'); K_(iu, c.inputs[0]); K_(iv, c.inputs[1]); K_(rb, c.inputs[2]); w = N('ShaderNodeTexWhiteNoise'); K_(c.outputs[0], w.inputs[0]); sp = N('ShaderNodeSeparateColor'); K_(w.outputs['Color'], sp.inputs[0]); r1, r2, r3 = sp.outputs[0], sp.outputs[1], sp.outputs[2]
    wx = M('ADD', win[0]*.62, M('MULTIPLY', r3, win[0]*.55)); inx = M('LESS_THAN', M('ABSOLUTE', M('SUBTRACT', fu, .5)), M('MULTIPLY', wx, .5)); iny = M('LESS_THAN', M('ABSOLUTE', M('SUBTRACT', fv, .52)), win[1]*.5); pane = M('MULTIPLY', inx, iny); mull = M('GREATER_THAN', M('ABSOLUTE', M('SUBTRACT', fu, .5)), .022); pane2 = M('MULTIPLY', pane, mull); on = M('LESS_THAN', r1, lit); va = N('ShaderNodeValue'); va.name = 'NOW'; T = M('ADD', tb, M('MULTIPLY', r2, 11.)); al = alive(nt, T, 1e6, va.outputs[0], 2., .9); cur = M('ADD', .35, M('MULTIPLY', M('FRACT', M('MULTIPLY', r3, 7.3)), .9)); grad = M('ADD', .55, M('MULTIPLY', fv, .7))
    mixc = N('ShaderNodeMix'); mixc.data_type = 'RGBA'; mixc.inputs[6].default_value = (1., .50, .14, 1); mixc.inputs[7].default_value = (1., .76, .46, 1); K_(r3, mixc.inputs['Factor']); K_(mixc.outputs[2], b.inputs['Emission Color']); K_(M('MULTIPLY', M('MULTIPLY', M('MULTIPLY', pane2, on), M('MULTIPLY', al, cur)), M('MULTIPLY', grad, k)), b.inputs['Emission Strength'])
    P = N('ShaderNodeTexCoord').outputs['Object']; ns = N('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = .35; ns.inputs['Detail'].default_value = 7; K_(P, ns.inputs['Vector']); cb = N('ShaderNodeMix'); cb.data_type = 'RGBA'; h = lin(base); cb.inputs[6].default_value = (*[x*.62 for x in h], 1); cb.inputs[7].default_value = (*h, 1); K_(ns.outputs[0], cb.inputs['Factor']); cd = N('ShaderNodeMix'); cd.data_type = 'RGBA'; K_(pane, cd.inputs['Factor']); K_(cb.outputs[2], cd.inputs[6]); cd.inputs[7].default_value = (.006, .014, .05, 1); K_(cd.outputs[2], b.inputs['Base Color']); K_(M('SUBTRACT', .82, M('MULTIPLY', pane, .74)), b.inputs['Roughness']); fogged(nt, b.outputs[0], far); bake_value(nt, va.outputs[0].path_from_id('default_value'), FR, [float(t_of(f)) for f in FR]); return m
def plain(name, hex_, far=1500., rough=.7, **k): m = principled(name, hex_, rough=rough, **k); fogged(m.node_tree, nodes(m).outputs[0], far); return m
def houses(name, B, mat, top=None):
    """Many houses as one mesh: B = [(x, y, w, d, h, z0, turn, T), ...]; walls carry metres as uv."""
    V, F, UV, T, R = [], [], [], [], []; g = np.random.default_rng(len(B))
    for x, y, w, d, h, z0, a, t in B:
        c, s = math.cos(a), math.sin(a); C = [(-w/2, -d/2), (w/2, -d/2), (w/2, d/2), (-w/2, d/2)]; r = g.uniform(0, 900); u0 = g.uniform(0, 40)
        for i in range(4):
            p, q = C[i], C[(i+1) % 4]; L_ = math.hypot(q[0]-p[0], q[1]-p[1]); b = len(V)
            for (px, py), z, u, v in ((p, 0, 0, 0), (q, 0, L_, 0), (q, h, L_, h), (p, h, 0, h)): V.append((x+px*c-py*s, y+px*s+py*c, z0+z)); UV.append((u0+u+i*31, v)); T.append(t); R.append(r)
            F.append((b, b+1, b+2, b+3))
        b = len(V)
        for px, py in C: V.append((x+px*c-py*s, y+px*s+py*c, z0+h)); UV.append((0, 0)); T.append(1e6); R.append(r)
        F.append((b, b+1, b+2, b+3))
    o = mesh_obj(name, V, F, mat, False); u = o.data.uv_layers.new(name='uv'); u.data.foreach_set('uv', np.array(UV, np.float32).ravel())
    for nm, v in (('T', T), ('R', R)): o.data.attributes.new(nm, 'FLOAT', 'POINT').data.foreach_set('value', np.array(v, np.float32))
    return o
def boxes(name, B, mat):
    """Plain boxes as one mesh: (x, y, z, sx, sy, sz, turn)."""
    V, F = [], []
    for x, y, z, sx, sy, sz, a in B:
        c, s = math.cos(a), math.sin(a); b = len(V); V += [(x+(px*c-py*s), y+(px*s+py*c), z+pz) for pz in (-sz/2, sz/2) for px, py in ((-sx/2, -sy/2), (sx/2, -sy/2), (sx/2, sy/2), (-sx/2, sy/2))]; F += [tuple(b+i for i in q) for q in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
    return mesh_obj(name, V, F, mat, False)
def sky(k=.55):
    w = world('#5F92FF', None, k); nt = w.node_tree; N, K_, M = mathkit(nt); tc, sp = N('ShaderNodeTexCoord'), N('ShaderNodeSeparateXYZ'); K_(tc.outputs['Generated'], sp.inputs[0]); c = N('ShaderNodeValToRGB'); E = c.color_ramp.elements; E[0].position, E[0].color = .0, (*lin('#7FA8F2'), 1); E[1].position, E[1].color = .55, (*lin(SKYT), 1); e = E.new(.14); e.color = (*lin('#3E74E2'), 1); mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.2, 1.2, 9.); K_(tc.outputs['Generated'], mp.inputs[0]); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 2.; n.inputs['Detail'].default_value = 6; K_(mp.outputs[0], n.inputs['Vector']); K_(M('ADD', sp.outputs[2], M('MULTIPLY', M('SUBTRACT', n.outputs[0], .5), .16)), c.inputs[0]); K_(c.outputs[0], nt.nodes['Background'].inputs[0]); return w
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(28); cam.data.clip_start = .02; sky(); g = np.random.default_rng(17); far_T = lambda y: 14+50*(max(y, 0)/1700.)**.55
    water = principled('c-water', '#04123E', rough=.05, spec=.6, coat=1., coat_rough=.02); b = nodes(water); nt = water.node_tree; N, K_, M = mathkit(nt); mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.10, .34, 1.); K_(N('ShaderNodeTexCoord').outputs['Object'], mp.inputs[0]); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.; n.inputs['Detail'].default_value = 5; K_(mp.outputs[0], n.inputs['Vector']); bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = .35; bp.inputs['Distance'].default_value = .5; K_(n.outputs[0], bp.inputs['Height']); K_(bp.outputs[0], b.inputs['Normal']); K_(bp.outputs[0], b.inputs['Coat Normal']); fogged(nt, b.outputs[0], 2600., .8); plane('lake', -4000, 4000, 120, 1150, SEA, water); plane('land', -5000, 5000, 1150, 6000, SEA+.5, plain('c-land', '#0B1C52'))
    # our own roof: the parapet and its lamps
    lime = paper('c-lime', '#EDF1FA', '#C9D4EC', scale=30., rough=.9); rbox('parapet', 16., .34, 1.0, .03, lime, loc=(0, 1.55, 20.5)); rbox('coping', 16., .44, .07, .015, lime, loc=(0, 1.55, 21.03)); root = empty('row', (0, 1.52, 21.066)); root.scale = (.01,)*3; X = np.arange(-300, 301, 21.)+g.normal(0, 1.4, 29); TP_ = 2.+9.*(X+300)/600.*.9+g.uniform(0, 1., 29)-9.; before = set(bpy.data.objects); eye_cm = lambda f: tuple((np.array(fn(f)['loc'])-[0, 1.52, 21.066])*100)
    pc = path_cam([(-3, (-.80, 1.06, 21.150), (.10, 2.0, 21.18), 5., 32, 4., (-.42, 1.5, 21.1)), (12, (-.50, 1.10, 21.175), (.30, 2.2, 21.25), 2., 31, 4., (-.1, 1.5, 21.1)), (25, (-.10, 1.30, 21.42), (.7, 6., 21.75), 0., 27, 4., (.4, 6., 21.2)), (44, (.6, 12., 21.0), (1.2, 60., 20.6), -3., 24, 8., (0, 70, 20)), (66, (1.5, 58., 21.5), (0., 260., 22.), -1.5, 25, 8., (0, 400, 20)), (93, (3., 150., 25.), (-12., 600., 27.), 0., 27, 8., (0, 700, 20))]); fn = lambda f: pc(T_(f)); Cam(cam, fn, FR)
    lamps(FR, T_, np.c_[X, g.normal(0, 1.5, 29)], TP_, eye_cm, turn=g.normal(math.pi, .5, 29)*0+g.normal(0, .5, 29))
    for o in set(bpy.data.objects)-before:
        if o.parent is None and o.type == 'MESH' and o is not root: o.parent = root
    glow_ = area('warmth', (-.2, 1.2, 21.6), (0, 1.6, 21.0), 1.6, 1., '#FFB04A', .3); glow_.visible_glossy = False; bake_value(glow_.data, 'energy', FR, [5.*smooth(ramp(T_(f), -9, 7)) for f in FR])
    # the street we fly out of: tall houses on both sides, with balconies, tanks, wires
    f1 = [facade('c-f%d' % i, h, FR, T_, 420., cell=c, win=w, lit=l_, k=2.1) for i, (h, c, w, l_) in enumerate((('#C9D6F2', (1.75, 3.3), (.50, .48), .50), ('#4C77DE', (1.5, 3.1), (.46, .46), .46), ('#8FA6DC', (2.05, 3.4), (.52, .50), .54)))]; B = [[], [], []]; bal, tank, strg, Ts, rail = [], [], [], [], []
    for s in (-1, 1):
        y = 5.
        while y < 116:
            w = g.uniform(9, 15); h = g.uniform(25, 41); x = s*(7.6+g.uniform(0, 2.2)); d = g.uniform(10, 14); t = 16+y*.22; k = int(g.integers(3)); B[k].append((x+s*d/2, y+w/2, d, w, h, 0, 0, t)); fl_ = int(h//3.3)
            for j in range(2, fl_):
                if g.random() < .72: z = j*3.3-.3; bw = w*g.uniform(.45, .85); yc = y+w/2+g.uniform(-.6, .6); bal.append((x-s*.55, yc, z, 1.1, bw, .16, 0)); rail += [(x-s*1.08, yc, z+1.02, .05, bw, .06, 0)]+[(x-s*1.08, yc-bw/2+q, z+.55, .025, .025, .95, 0) for q in np.arange(0, bw, .19)]; q = np.arange(-bw/2+.2, bw/2, g.uniform(.42, .62)); sg = g.uniform(.05, .35); strg += [(x-s*1.12, yc+a_, z+1.05-sg*(1-(2*(a_ % (bw/2))/(bw/2)-1)**2)) for a_ in q]; Ts += [t+j*.7+i*.12 for i in range(len(q))]
            for _ in range(3): tank.append((x+s*g.uniform(1.5, d-1), y+g.uniform(1, w-1), h+g.uniform(.8, 1.4), g.uniform(1.1, 1.7), g.uniform(1.1, 1.7), g.uniform(1.6, 2.4), g.uniform(0, 1)))
            q = np.arange(0, w if g.random() < .4 else 0, .8); strg += [(x-s*.05, y+a_, h+.12) for a_ in q]; Ts += [t+8+i*.1 for i in range(len(q))]; y += w+g.uniform(.15, 1.6)
    for k in range(3): houses('row%d' % k, B[k], f1[k])
    con = plain('c-con', '#AEBFE8', 900.); boxes('balc', bal, con); boxes('rail', rail, plain('c-iron', '#0A1848', 900.)); boxes('tanks', tank, plain('c-tank', '#22418F', 900.)); wire = plain('c-wire', '#071338', 900.)
    for j in range(13):                                                              # lights across the street
        y = 13+j*7.6; z0, z1 = g.uniform(17.5, 25), g.uniform(17.5, 25); u = np.linspace(0, 1, 34); xs = -8.5+17*u; zs = z0+(z1-z0)*u-g.uniform(1.2, 2.4)*4*u*(1-u); yy = y+3.*u*g.uniform(-1, 1); tube('w', np.c_[xs, yy, zs+.09], .012, wire, 5, 1); strg += list(np.c_[xs, yy, zs]); Ts += list(20+j*2.2+u*4)
    points('lights', strg, .042, WARM, Ts, FR, T_, k=26., seg=8)
    # the street far below: wet, with rows of lamps along the kerbs and light on it
    road = plane('road', -60, 60, -30, 118, .02, principled('c-road', '#0A1A50', rough=.18)); gy = np.arange(-10, 116, .8); PL = np.array([(s*x_+g.normal(0, .08), y_) for s in (-1, 1) for x_ in (3.4, 5.2) for y_ in gy]); TL_ = 14+PL[:, 1]*.24+g.uniform(0, 2, len(PL)); gr = Glow(road, (-60., 60.), (-30., 118.), .25, base='#0A1C58', rough=.12, near=.20, w=(.5, 1.6, 5.)); points('kerb', np.c_[PL, np.full(len(PL), .12)], .07, WARM, TL_, FR, T_, k=26., seg=6); boxes('walls', [(s*74, 44, 12, 96, 150, 24, 0) for s in (-1, 1)], plain('c-back', '#142F86', 420.))
    # beyond the water
    f2 = [facade('c-g%d' % i, h, FR, T_, fa, cell=c, win=w, lit=l_, k=k_) for i, (h, fa, c, w, l_, k_) in enumerate((('#5F80CC', 1500., (3.4, 3.4), (.62, .56), .55, 5.), ('#3E61B8', 1500., (3.2, 3.5), (.70, .60), .62, 6.)))]; C = [[], []]; tops, Tt = [], []
    for row, (y0, n_, hm, ws) in enumerate(((1160, 210, 14, 16), (1235, 190, 20, 20), (1340, 170, 28, 24), (1500, 150, 38, 30), (1800, 120, 62, 34), (2300, 110, 95, 42))):
        for x in np.linspace(-1500-row*260, 1500+row*260, n_): h = hm*g.lognormal(0, .42); w = ws*g.uniform(.6, 1.35); y = y0+g.uniform(-22, 22); t = far_T(y)+g.uniform(0, 9)+abs(x)*.004; C[int(g.random() < .5)].append((x+g.uniform(-6, 6), y, w, w*.8, h, 0, g.uniform(-.25, .25), t)); (g.random() < .5) and (tops.append((x, y-w*.45, h+1.5)), Tt.append(t+4))
    for k in range(2): houses('far%d' % k, C[k], f2[k])
    sh = np.arange(-1300, 1300, 9.); L_ = [(x, 1148+g.uniform(-1, 1), 3.4) for x in sh]; points('shore', L_, .95, WARM, 40+np.abs(sh)*.011+g.uniform(0, 1.5, len(sh)), FR, T_, k=16., seg=6); points('tops', tops, 1.1, GOLD, Tt, FR, T_, k=14., seg=6); q = g.uniform(-1, 1, (1500, 3)); points('spray', np.c_[q[:, 0]*1700, 1160+np.abs(q[:, 1])*900, 3+np.abs(q[:, 2])**2*26], .85, WARM, 44+g.uniform(0, 26, 1500), FR, T_, k=9., seg=5)
    bo = g.uniform(-1, 1, (70, 2)); P_ = np.c_[bo[:, 0]*260, 300+(bo[:, 1]+1)*330, np.full(70, .9)]; points('boats', P_, .34, GOLD, 34+P_[:, 1]*.04+g.uniform(0, 6, 70), FR, T_, k=22., seg=6)
    s_ = sun('dusk', Vector((.35, .75, -.55)), .30, '#7FA6FF', 20.); fill = sun('back', Vector((-.2, .9, -.35)), .5, '#5D8CFF', 30.)
    def each(f): t = T_(f); gr.show(PL, np.clip((t-TL_)/3., 0, 1), None, 0., f/24.)
    return each, lambda f: dict(bloom=.10, thr=1.0, vig=.16, contrast=1.10, sat=1.05, ev=.1)

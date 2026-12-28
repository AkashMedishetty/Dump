"""492-528. The goal of the year, seen from behind the net: the ball stretches it towards the lens, water stands in the air, the keeper is too late, the whole stadium has its arms up."""
from ten.small.people import *
from ten.small.stuff import *
A = START['s06_ball']; T_ = lambda f: f-A; BOUNCES = (6, 2, 3, 6, 12); C = Vector((0, 0, 1.62)); R = .1135
def net():
    r0 = .086; y0 = math.sqrt(R*R-r0*r0); s = r0/y0; D = .46
    def P(u, v):
        r = np.hypot(u, v); q = r*(1-.30*np.exp(-r/.42)); y = np.where(q < r0, np.sqrt(np.maximum((R+.003)**2-np.minimum(q, r0)**2, 0)), -D+(y0+D)*np.exp(-(q-r0)*s/(y0+D)))+.012*np.sin(u*9+v*4)*(1-np.exp(-r*2)); k = q/np.maximum(r, 1e-6); return np.stack([C.x+u*k, C.y+y, C.z+v*k], -1)
    L = []; n = 150; st = .098; U = np.arange(-20, 21)*st+.031; W = np.arange(-17, 11)*st+.02; t = np.linspace(-1, 1, n)
    for u in U: L.append(P(np.full(n, u), -1.60+(t+1)*.5*2.6))
    for w in W: L.append(P(t*2.0, np.full(n, w)))
    m = principled('cord', '#E9EBEC', rough=.55, sheen=.3); c = bpy.data.curves.new('net', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = .0019; c.bevel_resolution = 2
    for Q in L: s_ = c.splines.new('POLY'); s_.points.add(len(Q)-1); s_.points.foreach_set('co', np.concatenate([Q, np.ones((len(Q), 1))], 1).ravel())
    c.materials.append(m); link(bpy.data.objects.new('net', c)); K = P(*[a.ravel() for a in np.meshgrid(U, W)]); drops(K, np.full(len(K), .0042), m, 'knots', 1, .1); return P
def stands(g):
    """Four thousand rows of arms: every spectator is a head, a chest and two raised fists, as points."""
    X, H, C_ = [], [], []; cloth = np.float32([lin(h) for h in ('#C41E24', '#E9E9E9', '#1D4ED8', '#F2C200', '#15181E', '#B3121A', '#F4F4F4', '#0E8A4A', '#E0601C')]); skin_ = np.float32([lin(h) for h in ('#F0C9A4', '#C98F62', '#8A5836', '#5B3822')])
    for ax, n in ((0, 330), (1, 250), (-1, 250)):
        for i in range(46):
            u = np.arange(n)*.5-n*.25+g.normal(0, .07, n); d, z = 52+.82*i, 1.5+.52*i+.10*(i > 20)*2; k = g.random(n) > .05; u = u[k]; m = len(u); p = np.stack([u, np.full(m, -d), np.full(m, z)], 1) if ax == 0 else np.stack([np.full(m, ax*(44+.82*i)), -u*.8-32, np.full(m, z)], 1); up = np.abs(g.normal(0, .22, m)); p[:, 2] += up; c = cloth[g.choice(9, m, p=(.22, .16, .16, .12, .10, .08, .08, .04, .04))]; s = skin_[g.integers(0, 4, m)]
            X += [p+[0, 0, 1.02], p+[0, 0, .62], p+[0, 0, 1.42]]; H += [np.full(m, .26), np.full(m, .20), np.full(m, .125)]; C_ += [c, c*.6, s]
            for q in (-.26, .26): a = g.random(m) > .35; e = p+(np.array([q, 0, 0]) if ax == 0 else np.array([0, q, 0]))+np.stack([0*u, 0*u, 1.60+.25*g.random(m)], 1); X.append(e[a]); H.append(np.full(a.sum(), .085)); C_.append(s[a])
    cloud('crowd', np.concatenate(X), np.concatenate(H), np.concatenate(C_), None, .8); dk = principled('conc', '#23262B', rough=.9); np_mesh('rake', [[-90, -51.5, .8], [90, -51.5, .8], [90, -92, 26.5], [-90, -92, 26.5]], [[0, 1, 2, 3]], dk); [np_mesh('rake', [[s*43.5, -90, .8], [s*43.5, 20, .8], [s*84, 20, 26.5], [s*84, -90, 26.5]], [[0, 1, 2, 3]], dk) for s in (-1, 1)]; np_mesh('roof', [[-100, -70, 37], [100, -70, 37], [100, -110, 44], [-100, -110, 44], [-100, -70, 35], [100, -70, 35]], [[0, 1, 2, 3], [0, 1, 5, 4]], principled('roof', '#14161A', rough=.6)); fl = emission('flash', '#FFFFFF', 260.); Q = np.concatenate(X[0::5][:46]); q = Q[g.integers(0, len(Q), 26)]; drops(q+[0, .3, .6], np.full(26, .11), fl, 'flashes', 4, 0.)
    for i in range(16): w = g.uniform(2.4, 4.4); b = g.uniform(-60, 60); k = g.integers(8, 40); d, z = 52+.82*k-.8, 1.5+.52*k+2.0; u, v = np.meshgrid(np.linspace(0, 1, 14), np.linspace(0, 1, 9), indexing='ij'); I = np.arange(126).reshape(14, 9); np_mesh('flag', np.stack([b+u*w, -d+.45*np.sin(u*7+i)*u, z+v*w*.62+.22*np.sin(u*5+i*2)*u], -1).reshape(-1, 3), np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 4), principled('flag%d' % (i % 5), ('#C41E24', '#F2C200', '#1D4ED8', '#F1F1F1', '#0E8A4A')[i % 5], rough=.7), smooth=True)
def keeper():
    def fn(a):
        [bend(a, b, (0, 1, 0), d) for b, d in (('Bip01 Spine', -5), ('Bip01 Spine1', -7), ('Bip01 Neck', 10))]
        for s, y in (('L', 1), ('R', -1)): S = boneat(a, 'Bip01 %s UpperArm' % s).to_translation(); reach(a, 'Bip01 %s UpperArm' % s, 'Bip01 %s Forearm' % s, 'Bip01 %s Hand' % s, S+Vector((y*.02-.05, -.17-.10*y, .66)), (y, .3, 0)); aim_bone(a, 'Bip01 %s Hand' % s, 'Bip01 %s Finger2' % s, (0, -.25, 1))
        reach(a, 'Bip01 L Thigh', 'Bip01 L Calf', 'Bip01 L Foot', boneat(a, 'Bip01 L Thigh').to_translation()+Vector((.16, .20, -.74)), (.2, -1, 0)); reach(a, 'Bip01 R Thigh', 'Bip01 R Calf', 'Bip01 R Foot', boneat(a, 'Bip01 R Thigh').to_translation()+Vector((-.12, -.12, -.55)), (.1, -1, .2)); [aim_bone(a, 'Bip01 %s Foot' % s, 'Bip01 %s Toe0' % s, (0, -.35, -1)) for s in 'LR']
    o = person('Sports_Male_02', 'm_cheer_04', 30, key='-dive', fn=fn, ground=False, wet=.4)
    for m in o.data.materials:
        if 'body' in m.name:                                                                 # his own shirt: one colour, no print
            nt, b, N, K = nodes_of(m); s = b.inputs['Base Color'].links[0].from_socket; h, x = N('ShaderNodeHueSaturation'), N('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs['Factor'].default_value = 1.; sp, mk = N('ShaderNodeSeparateColor'), N('ShaderNodeMapRange'); sp.mode = 'HSV'; K(s, sp.inputs[0]); K(sp.outputs[1], mk.inputs[0]); [setattr(mk.inputs[i+1], 'default_value', v) for i, v in enumerate((.22, .34, 0., 1.))]; h.inputs['Saturation'].default_value = 0.; h.inputs['Value'].default_value = 1.; K(s, h.inputs['Color']); x.inputs[6].default_value = (1, 1, 1, 1); x.inputs[7].default_value = (*lin('#F07A12'), 1); fin = N('ShaderNodeMix'); fin.data_type = 'RGBA'; K(mk.outputs[0], fin.inputs['Factor']); K(x.outputs[2], fin.inputs[6]); K(s, fin.inputs[7]); K(fin.outputs[2], b.inputs['Base Color'])
    e = empty('dive', (-1.02, -1.35, 1.28)); o.parent = e; o.location = (0, 0, -1.05); e.rotation_euler = (math.radians(4), math.radians(66), math.radians(-168+180)); return e
def build(F):
    FR = list(F); g = np.random.default_rng(3); cam = begin(30); cam.data.clip_start = .01; cam.data.clip_end = 400; world('#0A1220', None, .35); P = net(); stands(g); keeper()
    b = leather_ball(); b.location = C
    for f in FR: t = T_(f); b.rotation_euler = (math.radians(20+t*1.1), math.radians(-35+t*.7), math.radians(10+t*.4)); b.keyframe_insert('rotation_euler', frame=f)
    gr = principled('grass', '#2C5A1E', rough=.9, bump=(40, .6, .02)); nt, bs, N, K = nodes_of(gr); tc, w, r_ = N('ShaderNodeTexCoord'), N('ShaderNodeTexWave'), N('ShaderNodeMix'); w.wave_type = 'BANDS'; w.bands_direction = 'Y'; w.inputs['Scale'].default_value = .055; r_.data_type = 'RGBA'; K(tc.outputs['Object'], w.inputs['Vector']); K(w.outputs['Fac'], r_.inputs['Factor']); r_.inputs[6].default_value = (*lin('#143410'), 1); r_.inputs[7].default_value = (*lin('#33632A'), 1); sh = N('ShaderNodeMapRange'); K(w.outputs['Fac'], sh.inputs[0]); [setattr(sh.inputs[i+1], 'default_value', v) for i, v in enumerate((.42, .58, 0., 1.))]; K(sh.outputs[0], r_.inputs['Factor']); mo = None
    for sc_, lo_, hi_ in ((.45, .82, 1.16), (5., .62, 1.32), (26., .50, 1.45)):                  # patches, tufts, blades
        z_, q_ = N('ShaderNodeTexNoise'), N('ShaderNodeMapRange'); z_.inputs['Scale'].default_value = sc_; z_.inputs['Detail'].default_value = 6; K(tc.outputs['Object'], z_.inputs['Vector']); K(z_.outputs[0], q_.inputs[0]); [setattr(q_.inputs[i+1], 'default_value', v) for i, v in enumerate((.34, .66, lo_, hi_))]
        if mo is None: mo = q_
        else: m_ = N('ShaderNodeMath'); m_.operation = 'MULTIPLY'; K(mo.outputs[0], m_.inputs[0]); K(q_.outputs[0], m_.inputs[1]); mo = m_
    vs = N('ShaderNodeVectorMath'); vs.operation = 'SCALE'; K(r_.outputs[2], vs.inputs[0]); K(mo.outputs[0], vs.inputs['Scale']); K(vs.outputs[0], bs.inputs['Base Color']); bs.inputs['Specular IOR Level'].default_value = .05; bs.inputs['Sheen Weight'].default_value = .0; np_mesh('pitch', [[-60, -52, 0], [60, -52, 0], [60, 20, 0], [-60, 20, 0]], [[0, 1, 2, 3]], gr); wh = principled('line', '#E4E7E6', rough=.8); [np_mesh('ln', [[x0, y0, .006], [x1, y0, .006], [x1, y1, .006], [x0, y1, .006]], [[0, 1, 2, 3]], wh) for x0, y0, x1, y1 in ((-20, -2.12, 20, -2.), (-9.2, -7.6, 9.2, -7.48), (-9.2, -7.6, -9.08, -2), (9.08, -7.6, 9.2, -2), (-20.2, -18.6, 20.2, -18.48))]; po = principled('post', '#EFF1F2', rough=.18, coat=1.); tube('post', [(-4.9, -2.0, 0), (-4.9, -2.0, 2.44), (2.42, -2.0, 2.44), (2.42, -2.0, 0)], .060, po, 28, 6)
    # what the ball had on it: rain and grass, thrown on through the net
    n = 1900; d = g.normal(size=(n, 3)); d[:, 1] = np.abs(d[:, 1])*.9+.15; d /= np.linalg.norm(d, axis=1)[:, None]; r = R*1.05+.62*g.random(n)**1.9; X = d*r[:, None]; X[:, 2] -= .10*r*r; w = drops(X, .0009+.0044*g.random(n)**2.6, name='spray', seed=5); w.location = C; w.visible_shadow = False; m = 90; k = g.normal(size=(m, 3)); k[:, 1] = np.abs(k[:, 1])*.7; k /= np.linalg.norm(k, axis=1)[:, None]; q = k*(R+.04+.42*g.random(m)[:, None]); e = g.normal(size=(m, 3)); e /= np.linalg.norm(e, axis=1)[:, None]; l = g.uniform(.012, .034, m)[:, None]; bl = ribbons('blades', q, q+e*l*.5+g.normal(0, .004, (m, 3)), q+e*l, g.uniform(.0009, .0017, m), principled('blade', '#4F8E2A', rough=.5)); bl.location = C
    for o in (w, bl):
        for f in FR: o.scale = (1+.0042*(T_(f)-16),)*3; o.keyframe_insert('scale', frame=f)
    lamp = emission('flood', '#F4F8FF', 420.)
    for x in (-37, 33):
        L = [[x+(i-3)*.95, -71, 39.5+j*.95] for i in range(7) for j in range(5)]; drops(np.array(L), np.full(len(L), .30), lamp, 'bank', 1, 0.); area('fl', (x, -70, 41), (0, 0, 1.4), 2.6, 52000, '#F1F6FF')
    sun('front', Vector((-.46, -.78, -.52)), 1.9, '#F3F7FF', .6); k_ = area('kick', (1.6, 1.1, .5), (0, .05, 1.6), .25, 9., '#FFFFFF'); k_.visible_glossy = False
    def fn(f): t = T_(f); u = float(spline(t, [(-3, -.04), (4, .11), (18, .52), (32, .90), (39, 1.08)])); a = math.radians(124-66*u); r = 1.02-.14*math.sin(math.pi*min(max(u, 0), 1)); return dict(loc=(C.x+r*math.cos(a), C.y+r*math.sin(a), 1.40+.36*u), at=(C.x-.02, C.y-.05, C.z+.02), lens=27, fstop=5.6, focus=(C.x, C.y+.10, C.z), roll=-9+15*u)
    Cam(cam, fn, FR); return None, lambda f: dict(HARD, ev=.15)
def wet_(m):
    b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if b: b.inputs['Coat Weight'].default_value = .8; b.inputs['Coat Roughness'].default_value = .06

"""468-580: good company. For the first time the lens leaves the table: it is one of many. Three hundred blue glasses are lifted and touch, a wave through the hall.
580-756: seen from above the white tables are the mark. Then the lens falls on to the last round table: white cloth, one glass, the card."""
from ten.company.things import *
from phe3d.stage import nolight
from phe3d.core import LOGO
A, B = START['c07_good'], START['c08_mark']; BOUNCES = (4, 2); K = 100./12.; HW = 100.; SP = 60.6; HT = 75.; P2 = lambda x, y: np.array([(x-LOGO['width']/2)*K, -(y-LOGO['height']/2)*K]); END_ = P2(426.24, 147.09)
def table(P, name, mat, g, z0=0.):
    """A long table under its cloth along a path (closed = a round one): flat top at z = 0, folds down to the floor."""
    if len(P) == 1: a = np.linspace(0, 2*math.pi, 220, endpoint=False); O = P[0]+106.*np.stack([np.cos(a), np.sin(a)], 1)
    else:
        T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; n = np.stack([-T[:, 1], T[:, 0]], 1); cap = lambda c, t, m: [c+HW*(m*math.cos(q)+t*math.sin(q)) for q in np.linspace(0, math.pi, 30)[1:-1]]; O = np.vstack([P-n*HW, cap(P[-1], T[-1], -n[-1]), (P+n*HW)[::-1], cap(P[0], -T[0], n[0])])
    O, _ = along(np.vstack([O, O[:1]]), 9.); O = O[:-1]; m = len(O); d = np.roll(O, -1, 0)-np.roll(O, 1, 0); d /= np.linalg.norm(d, axis=1)[:, None]; nn = np.stack([d[:, 1], -d[:, 0]], 1); u = np.arange(m)*9.; w = np.sin(u*2*math.pi/47+g.uniform(0, 6))*.6+np.sin(u*2*math.pi/31+g.uniform(0, 6))*.4; V = []; F = []
    for z, k in ((0, 0), (-1.2, .1), (-14, .45), (-40, .8), (-HT+1, 1.)): q = O+nn*(1.2*(z < 0)+k*5.5*(w+.4))[:, None]; V += [(*p, z) for p in q]
    for j in range(4): F += [(j*m+i, (j+1)*m+i, (j+1)*m+(i+1) % m, j*m+(i+1) % m) for i in range(m)]
    from mathutils.geometry import tessellate_polygon as tp
    F += [t for t in tp([[Vector((*p, 0)) for p in O]])]; o = mesh_obj(name, V, F, mat, True); o.location.z = z0; f = o.data.polygons; f.foreach_set('use_smooth', [i < 4*m for i in range(len(f))]); return O
def far_glass():
    """The same glass for the many: tint and mirror instead of real refraction."""
    V, F, Kd, S = tumbler_mesh(WATER, seg=2); M = []
    for k, (c, e) in enumerate((('#2F66F5', .10), ('#9CBDFF', .30), ('#FFFFFF', 0), ('#FFFFFF', 0), ('#CFE0FF', .2), ('#BFD4FF', .3))):
        m = bpy.data.materials.new('c-far%d' % k); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L_ = nt.nodes.new, nt.links.new; t, g, x, f, o, em, ad = (N('ShaderNode'+q) for q in ('BsdfTransparent', 'BsdfGlossy', 'MixShader', 'LayerWeight', 'OutputMaterial', 'Emission', 'AddShader')); t.inputs[0].default_value = (*[v**.8 for v in lin(c)], 1); g.inputs['Roughness'].default_value = .06; f.inputs[0].default_value = .35; em.inputs[0].default_value = (*lin('#3F7BFF'), 1); em.inputs[1].default_value = e; L_(f.outputs['Fresnel'], x.inputs[0]); L_(t.outputs[0], x.inputs[1]); L_(g.outputs[0], x.inputs[2]); L_(x.outputs[0], ad.inputs[0]); L_(em.outputs[0], ad.inputs[1]); L_(ad.outputs[0], o.inputs[0]); M.append(nolight(m))
    o = mesh_obj('far', V, F, M, False); o.data.polygons.foreach_set('material_index', Kd); o.data.polygons.foreach_set('use_smooth', S); me = o.data; bpy.data.objects.remove(o); return me
def glow_disc(col, k, n=64):
    a = np.linspace(0, 2*math.pi, 25)[:-1]; m = bpy.data.materials.new('c-pool'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L_ = nt.nodes.new, nt.links.new; tc, gr, mp, e, tr, ad, o, pw = (N('ShaderNode'+q) for q in ('TexCoord', 'TexGradient', 'Mapping', 'Emission', 'BsdfTransparent', 'AddShader', 'OutputMaterial', 'Math')); gr.gradient_type = 'SPHERICAL'; pw.operation = 'MULTIPLY'; L_(tc.outputs['Object'], gr.inputs[0]); L_(gr.outputs[1], pw.inputs[0]); L_(gr.outputs[1], pw.inputs[1]); ml = N('ShaderNodeMath'); ml.operation = 'MULTIPLY'; ml.inputs[1].default_value = k; L_(pw.outputs[0], ml.inputs[0]); e.inputs[0].default_value = (*lin(col), 1); L_(ml.outputs[0], e.inputs[1]); L_(e.outputs[0], ad.inputs[0]); L_(tr.outputs[0], ad.inputs[1]); L_(ad.outputs[0], o.inputs[0]); q = mesh_obj('pool', [(math.cos(t), math.sin(t), 0) for t in a], [tuple(range(24))], nolight(m), False); me = q.data; bpy.data.objects.remove(q); return me
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(34); deep_rays(8, 8);  g = np.random.default_rng(6); s = daylight(az=118, el=39, power=5.4, hex_='#FFF3DC', sky_hex='#5E8CFF', sky=.40, angle=.8); lift_ = lambda f: smooth(ramp(T_(f), 26, 74)); bake_value(s.data, 'energy', FR, [mix(2.5, 5.4, lift_(f)) for f in FR]); bg = bpy.context.scene.world.node_tree; bake_value(bg, bg.nodes['Background'].inputs[1].path_from_id('default_value'), FR, [mix(.22, .40, lift_(f)) for f in FR])
    fl, k = fresh('c-carpet', '#1F5BEA', rough=.85, spec=.1, sheen=.3, sheen_tint='#6E9BFF')
    if k: b, N, K_, M_, rng, noise, mix_, mapping, attr, bump, flakes = k; P_ = N('ShaderNodeNewGeometry').outputs['Position']; K_(mix_(rng(noise(P_, .0016, 3, .55), .35, .7, 0, 1, True), '#1C55E6', '#2260EE'), b.inputs['Base Color'])
    mesh_obj('floor', [(-9000, -14000, -HT), (9000, -14000, -HT), (9000, 9000, -HT), (-9000, 9000, -HT)], [(0, 1, 2, 3)], fl, False)
    YW = 3700.; mesh_obj('far', [(-9000, YW, -HT), (9000, YW, -HT), (9000, YW, 3600), (-9000, YW, 3600)], [(0, 1, 2, 3)], coat('c-wall7', '#123CC8', .7, .05, spec=.2), False).visible_shadow = False
    from ten.company import c06_gold as G6                                                   # the gold of the awards goes on, as tall fans of light on the far wall
    w0 = G6.WALL; G6.WALL = YW-1.
    for j in range(9): G6.thrown(G6.fan(40+j, wide=.34), (j-4)*980., FR, lambda f: .52, 1900., -HT)
    G6.WALL = w0
    for o_ in bpy.data.objects:                                                             # the wall steps back while the lens rises, or it would stand in the last picture
        if o_.name.split('.')[0] in ('far', 'fan'): bake(o_, FR, [Matrix.Translation((0, 900*smooth(ramp(T_(f), 92, 140)), 0)) for f in FR])
    ln = linen('c-linen7', crease=66., wrinkle=1.1, weave_=.8); SEATS = []; CAND = []; LINES = {st['id']: along(np.array([P2(*p) for p in st['pts']]), 9.)[0] for st in LOGO['strokes']}
    def away(p, own, r):                                                                     # not inside another table
        return all(np.hypot(*(L-p).T).min() > r for k_, L in LINES.items() if k_ != own) and all(own == 'dot' or np.hypot(*(P2(q['x'], q['y'])-p)) > r+6 for q in LOGO['dots'])
    for ii, st in enumerate(LOGO['strokes']):
        P, u = along(np.array([P2(*p) for p in st['pts']]), 9.); O = table(P, 'table', ln, g, -.12*ii); C, q = along(np.vstack([O, O[:1]]), 1.); n = int(round(q[-1]/SP)); n += n % 2; T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
        
        for i in range(n):
            j = int((i+.5)/n*(len(C)-1)); e = np.array([T[j, 1], -T[j, 0]])
            if away(C[j]+e*22, st['id'], HW+16): SEATS.append((C[j], e, T[j], i))
        [CAND.append(P[int(v)]) for v in np.linspace(8, len(P)-9, max(2, int(u[-1]/80))) if ii < 2 or away(P[int(v)], st['id'], HW+30)]
    for d_ in LOGO['dots']:
        c = P2(d_['x'], d_['y']); table([c], 'round', ln, g); last = np.hypot(*(c-END_)) < 5
        for i in range(8 if not last else 0): a = 2*math.pi*i/8; e = np.array([math.cos(a), math.sin(a)]); SEATS.append((c+106*e, e, np.array([-e[1], e[0]]), i))
        if not last: CAND.append(c)
    while len(SEATS) > 298: q = next(k for k in range(len(SEATS)-1, 0, -1) if SEATS[k][3] % 2 and SEATS[k-1][3] == SEATS[k][3]-1 and SEATS[k][3] > 9); del SEATS[q-1:q+1]          # with the glass in front and the one on the last table: 300
    global COUNT; COUNT = len(SEATS); print('glasses', COUNT+2)
    me = far_glass(); ch = chair((0, 0, -9000), 0, wood=principled('c-frame', '#16258C', rough=.4, coat=.4)); kids = list(ch.children); spark = emission('c-spark', '#EAF2FF', 26.); nolight(spark); sp_ = mesh_obj('sp', *ball_part((0, 0, 0), 1., (1, 1, 1), 6, 8), spark); sme = sp_.data; bpy.data.objects.remove(sp_)
    c0 = P2(219.5, 100); WAVE = lambda p: 40+np.hypot(*(p-HOME))/46.
    for c_, e, t_, i in SEATS:
        R = Matrix.Rotation(math.atan2(-e[1], -e[0])-math.pi/2, 4, 'Z')
        for q in kids: put(q.data, Matrix.Translation((*(c_+e*24), -HT)) @ R @ q.matrix_basis)
        p = c_-e*30; sg = 1 if i % 2 == 0 else -1; mid = p+t_*33*sg; h = WAVE(mid); M = []; k0 = hash1(i, 3)
        for f in FR:
            t = T_(f); up_ = smooth(ramp(t, h-13, h-2))*(1-smooth(ramp(t, h+9, h+24))); to = in2(ramp(t, h-10, h))*(1-smooth(ramp(t, h+7, h+22))); rb = .9*math.exp(-(t-h)/3.)*math.sin((t-h)*1.2) if t > h else 0; pos = p+t_*sg*(33-4.6+0*rb)*to-t_*sg*rb; M.append(Matrix.Translation((*pos, 24*up_+.02)) @ Matrix.Rotation(math.radians(9*to), 4, Vector((-t_[1]*sg*-1, t_[0]*sg*-1, 0))) @ Matrix.Rotation(k0*6, 4, 'Z'))
        o = put(me); o.visible_shadow = True; bake(o, FR, M)
        if i % 2 == 0:
            z = [max(1e-3, 2.6*math.exp(-max(0, T_(f)-h)/3.)*(T_(f) >= h-.5)) for f in FR]; q = put(sme); bake(q, FR, [Matrix.Translation((*mid, 34.)) @ Matrix.Scale(v, 4) for v in z], [h-1 <= T_(f) < h+14 for f in FR])
    pool = glow_disc('#FFBE55', .42); pn = pool.materials[0].node_tree; e_ = next(q for q in pn.nodes if q.type == 'EMISSION'); [bake_value(pn, e_.inputs[0].path_from_id('default_value'), FR, [mix(a_, b_, smooth(ramp(T_(f), 92, 140))) for f in FR], k_) for k_, (a_, b_) in enumerate(zip(lin('#FFBE55'), lin('#FF9A1C')))]; ml_ = next(q for q in pn.nodes if q.type == 'MATH' and not q.inputs[1].is_linked); bake_value(pn, ml_.inputs[1].path_from_id('default_value'), FR, [mix(.42, .80, smooth(ramp(T_(f), 100, 150))*(1-smooth(ramp(T_(f), 262, 274)))) for f in FR])
    if FR[-1] >= A+92:                                                                        # the evening goes on over the mark: a soft cloud shadow travels across it, and the candles glow in it
        cm_ = bpy.data.materials.new('c-cloud'); cm_.use_nodes = True; nt = cm_.node_tree; nt.nodes.clear(); N_, L_ = nt.nodes.new, nt.links.new; tc, nz, mr, mx, tr, o_ = (N_('ShaderNode'+q) for q in ('TexCoord', 'TexNoise', 'MapRange', 'Mix', 'BsdfTransparent', 'OutputMaterial')); mx.data_type = 'RGBA'; nz.inputs['Scale'].default_value = .00030; nz.inputs['Detail'].default_value = 2.; mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs[1].default_value = .47; mr.inputs[2].default_value = .62; L_(tc.outputs['Object'], nz.inputs['Vector']); L_(nz.outputs[0], mr.inputs[0]); L_(mr.outputs[0], mx.inputs['Factor']); bake_value(nt, mr.inputs[4].path_from_id('default_value'), FR, [smooth(ramp(T_(f), 92, 130)) for f in FR]); mx.inputs[6].default_value = (1, 1, 1, 1); mx.inputs[7].default_value = (.42, .52, .72, 1); L_(mx.outputs[2], tr.inputs[0]); L_(tr.outputs[0], o_.inputs[0]); q_ = Vector(s['dir']); H_ = 11000.; c_ = shade_only(mesh_obj('cloud', [(-26000, -26000, 0), (26000, -26000, 0), (26000, 26000, 0), (-26000, 26000, 0)], [(0, 1, 2, 3)], cm_, False)); bake(c_, FR, [Matrix.Translation((-q_.x/-q_.z*H_+62.*(T_(f)-190), -q_.y/-q_.z*H_-18.*(T_(f)-190), H_)) for f in FR])
    wax = emission('c-flame', '#FFD08A', 14.); nolight(wax); cm = merged('candle', [(*tube_part((0, 0, 0), (0, 0, 5), 2.6, 16), 0), (*ball_part((0, 0, 6.6), 1.0, (1, 1, 1.9), 6, 8), 1)], [emission('c-votive', '#FFB865', 1.6), wax]); cme = cm.data; bpy.data.objects.remove(cm)
    for p in CAND: put(cme, Matrix.Translation((*p, 0))); q = put(pool, Matrix.Translation((*p, .35)) @ Matrix.Scale(56., 4)); q.visible_shadow = q.visible_diffuse = False
    # the last table is the first one
    ct = tent(size=1.76); ct.location = (END_[0]-4., END_[1]+1.5, 0); ct.rotation_euler = (0, 0, math.radians(7)); g1 = tumbler((END_[0]+7.9, END_[1]-3.6, 0)); throw(s, (END_[0]+7.9, END_[1]-3.6, 0), z=.2); global WHERE; hx = tumbler((HOME[0], HOME[1], 0)); throw(s, (HOME[0], HOME[1], 0), z=.2); WHERE = dict(mark0=(g1, (0, 0, 0)))
    for x, y, a in ((-17, 130, -64), (24, 132, -112)):
        for q in kids: put(q.data, Matrix.Translation((END_[0]+x, END_[1]+y, -HT)) @ Matrix.Rotation(math.radians(a-90), 4, 'Z') @ q.matrix_basis)
    # target x, y, z; distance; pitch (0 along the table, 90 straight down); turn; lens
    hs = HOME; mc = np.array([0., -1040.])
    KEY = [(-3, hs[0]+2, hs[1]+8, 7., 30., 5., 6., 40), (12, hs[0], hs[1]+16, 9., 58., 8., 3., 38), (34, hs[0]-10, hs[1]+90, 10., 230., 12., -4., 34), (50, hs[0]-10, hs[1]+40, 0., 520., 20., -6., 33), (64, hs[0]-10, hs[1]-270, 0., 900., 27., -7., 32), (90, 40., -960., 0., 2500., 42., -5., 32), (112, 0., -1250., 0., 4900., 64., -2., 33), (132, 0., -1080., 0., 8800., 88.5, 0., 35), (142, 0., mc[1], 0., 9500., 89.9, 0., 35), (248, 0., mc[1], 0., 9050., 89.9, 0., 35), (260, END_[0]*.55, END_[1]*.8-250, 0., 5600., 89., 1., 35), (274, END_[0]+2, END_[1]-6, 0., 560., 80., 5., 36), (285, END_[0]+3.6, END_[1]-1, 0., 34., 60., 10., 40), (290, END_[0]+3.6, END_[1], 0., 12., 52., 12., 40)]
    def fn(f):
        t = T_(f); v = [float(spline(t, [(k[0], k[i]) for k in KEY])) for i in (1, 2, 3)]; D = math.exp(float(spline(t, [(k[0], math.log(k[4])) for k in KEY]))); p, y = (math.radians(float(spline(t, [(k[0], k[i]) for k in KEY]))) for i in (5, 6)); at_ = Vector(v); R = Matrix.Rotation(y, 3, 'Z'); d = R @ Vector((0, math.cos(p), -math.sin(p))); return dict(loc=tuple(at_-d*D), at=tuple(at_), up=tuple(R @ Vector((0, math.sin(p), math.cos(p)))), roll=0., lens=float(spline(t, [(k[0], k[7]) for k in KEY])), fstop=8., focus=D if t < 6 or t > 277 else D)
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.13, thr=1.05, vig=.14, contrast=1.10, sat=1.05, ev=.12+.30*smooth(ramp(T_(f), 270, 284)))
HOME = P2(155., 158.)+np.array([0, 40.])                                                      # where the lens leaves: near the foot of the h (set below from the mark itself)
_h = np.array(next(q for q in LOGO['strokes'] if q['id'] == 'h-stem')['pts']); HOME = P2(*_h[np.argmax(_h[:, 1])])+np.array([0., 60.])

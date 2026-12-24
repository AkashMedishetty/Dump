"""Granite, and the land it makes. Everything of the film stands in one landscape; 1 unit = 1 cm.
The mark lies round (0, 0), the standing stones round (4200, 0), the great boulders round (0, 3600). Up in a picture from above is +y."""
from ten.kit import *
from room.night import chords
from remember.things import shape_anim
C_DATE, C_ROCK = (4200., 0.), (0., 3300.); CXB = 4200.
def vor(N, K, vec, scale, feature='F1', rnd=1.):
    n = N('ShaderNodeTexVoronoi'); n.feature = feature; n.inputs['Scale'].default_value = scale; n.inputs['Randomness'].default_value = rnd; K(vec, n.inputs['Vector']); return n
def granite(name='g-rock', wet=None, streak=0., crack=.0016, haze=None):
    """Deccan granite, weathered: feldspar, quartz and mica as real crystals, rust, lichen in crusts, black water streaks on the flanks, joints that go right through."""
    m, k = fresh(name, '#8C8580', rough=.82, spec=.32)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; g = N('ShaderNodeNewGeometry'); P = g.outputs['Position']; big = noise(P, .0035, 4, .62); mid = noise(P, .028, 5, .68); fine = noise(P, .35, 3, .7)
    def warp(v, amt, sc):
        q = N('ShaderNodeTexNoise'); q.inputs['Scale'].default_value = sc; q.inputs['Detail'].default_value = 1; K_(v, q.inputs['Vector']); s = N('ShaderNodeVectorMath'); s.operation = 'SCALE'; s.inputs['Scale'].default_value = amt; K_(q.outputs['Color'], s.inputs[0]); a = N('ShaderNodeVectorMath'); K_(v, a.inputs[0]); K_(s.outputs[0], a.inputs[1]); return a.outputs[0]
    c = mix_(rng(big, .36, .66, 0, 1, True), '#625E62', '#948A84'); c = mix_(M('MULTIPLY', rng(mid, .46, .70, 0, 1, True), .42), c, '#B39C88'); c = mix_(M('MULTIPLY', rng(noise(P, .009, 3, .7, 1.), .54, .72, 0, 1, True), .50), c, '#A8693F')          # iron in the skin of the rock
    Pw = warp(warp(P, .55, 1.7), .22, 5.5); v = vor(N, K_, Pw, 1.15); sp = N('ShaderNodeSeparateColor'); K_(v.outputs['Color'], sp.inputs[0]); r1, r2 = sp.outputs[0], sp.outputs[1]; v2 = vor(N, K_, Pw, 2.7); s2 = N('ShaderNodeSeparateColor'); K_(v2.outputs['Color'], s2.inputs[0]); r3 = s2.outputs[0]          # big crystals, and small ones between them: no straight edges
    c = mix_(M('MULTIPLY', rng(r1, .58, .70, 0, 1), .42), c, '#CFC3B6'); c = mix_(M('MULTIPLY', rng(r1, .38, .24, 0, 1), .42), c, '#77737A'); c = mix_(M('MULTIPLY', rng(r3, .17, .13, 0, 1), .80), c, '#1D1B22'); c = mix_(M('MULTIPLY', rng(r2, .86, .94, 0, 1), .45), c, '#C99A7C'); c = mix_(M('MULTIPLY', rng(r3, .90, .94, 0, 1), .45), c, '#E8E2DA')
    # lichen: crusts with frayed edges, pale and grey-green, some orange, some black
    l1 = noise(P, .020, 6, .76, .8); l2 = noise(P, .034, 6, .78, .6); lm = M('MULTIPLY', rng(l1, .575, .600, 0, 1, True), rng(fine, .30, .52, .25, 1, True)); c = mix_(M('MULTIPLY', lm, .82), c, '#C3C6B4'); lo = M('MULTIPLY', rng(l2, .655, .675, 0, 1, True), rng(fine, .34, .5, .3, 1, True)); c = mix_(M('MULTIPLY', lo, .85), c, '#C0752B'); lb = M('MULTIPLY', rng(l2, .372, .350, 0, 1, True), .72); c = mix_(lb, c, '#2A282C')
    stn = M('MULTIPLY', rng(noise(P, .0042, 6, .70, .9), .53, .60, 0, 1, True), .60); c = mix_(stn, c, '#2E2B33')                         # where rain stands and dries: a dark skin
    if streak:                                                                               # rain has run down here for a long time
        s = noise(mapping(P, (1., 1., .055)), .016, 6, .66, .3); sn = N('ShaderNodeSeparateXYZ'); K_(g.outputs['Normal'], sn.inputs[0]); up = rng(sn.outputs[2], .82, .25, 0, 1, True); st = M('MULTIPLY', M('MULTIPLY', rng(s, .50, .62, 0, 1, True), up), streak); c = mix_(st, c, '#1E1C22')
    h = M('ADD', M('MULTIPLY', mid, 1.6), M('ADD', M('MULTIPLY', fine, .38), M('MULTIPLY', M('ADD', M('ADD', M('MULTIPLY', r1, .8), M('MULTIPLY', r3, .7)), M('MULTIPLY', lm, 1.2)), .10)))
    if crack:
        e = vor(N, K_, warp(P, 190., .0042), crack, 'DISTANCE_TO_EDGE', 1.).outputs['Distance']; gap = rng(noise(P, .0019, 3, .5), .44, .56, 0, 1, True); j = M('MULTIPLY', rng(M('ADD', e, M('MULTIPLY', M('SUBTRACT', fine, .5), .005)), .0012, .0052, 1, 0, True), gap); c = mix_(M('MULTIPLY', j, .92), c, '#15131A'); h = M('SUBTRACT', h, M('MULTIPLY', j, 2.6))
    if wet: w = wet(k, P); c = mix_(M('MULTIPLY', w, .62), c, '#17151C'); K_(rng(w, 0, 1, .82, .22), b.inputs['Roughness'])
    K_(c, b.inputs['Base Color']); K_(bump(h, .85, 1.15), b.inputs['Normal'])
    if haze:                                                                                 # the air between here and the horizon
        nt = m.node_tree; o = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); cd = N('ShaderNodeCameraData'); e = N('ShaderNodeEmission'); e.inputs[0].default_value = (*lin(haze[0]), 1); e.inputs[1].default_value = haze[1]; mx = N('ShaderNodeMixShader'); K_(rng(cd.outputs['View Distance'], 1500., 12000., 0., haze[2], True), mx.inputs[0]); K_(b.outputs[0], mx.inputs[1]); K_(e.outputs[0], mx.inputs[2]); K_(mx.outputs[0], o.inputs['Surface'])
    return m
def boulder(name, R, seed, mat, sub=6, rough=1., p=2.6, flat=0., loc=(0, 0, 0), rot=(0, 0, 0)):
    """A core stone: a block whose corners a hundred million years have rounded. R: half its size in x, y, z. p: how square it still is."""
    import bmesh; from mathutils import noise as mn
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.); g = np.random.default_rng(seed); o3 = Vector(g.uniform(-50, 50, 3)); cuts = [(Vector(g.normal(0, 1, 3)).normalized(), g.uniform(.80, .97)) for _ in range(9)]
    for v in bm.verts:
        d = v.co.normalized(); s = (abs(d.x)**p+abs(d.y)**p+abs(d.z)**p)**(-1/p); q = d*s
        for n, t in cuts:                                                                    # faces where it once broke, softened
            e = q.dot(n)-t
            if e > 0: q = q-n*e*.80
        u = q*1.1+o3; f = .115*mn.noise(u*.9)+.060*mn.noise(u*2.1+o3)+.026*mn.noise(u*4.7)+.008*mn.noise(u*10.)+.003*mn.noise(u*23.); q = q*(1+rough*f)
        if flat and q.z < -1+flat: q.z = -1+flat
        v.co = (q.x*R[0], q.y*R[1], q.z*R[2])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); me.materials.append(mat); o = link(bpy.data.objects.new(name, me)); o.location = loc; o.rotation_euler = rot; return o
def ground(mat, x0, x1, y0, y1, n, m, amp=1., hole=None, name='ground', fn=None):
    """Bare rock, nearly flat, with shallow hollows. hole (x0, x1, y0, y1): left free."""
    from mathutils import noise as mn
    X, Y = np.meshgrid(np.linspace(x0, x1, n), np.linspace(y0, y1, m), indexing='ij'); Z = np.array([[10*mn.noise(Vector((x*.0016, y*.0016, 3.)))+3.5*mn.noise(Vector((x*.008, y*.008, 7.)))+1.2*mn.noise(Vector((x*.03, y*.03, 1.))) for y in Y[0]] for x in X[:, 0]])*amp
    if fn: Z = fn(X, Y, Z)
    F = [tuple(f) for f in grid(n, m)]
    if hole: c = np.array([[(X[i, j]+X[i+1, j])/2, (Y[i, j]+Y[i, j+1])/2] for i in range(n-1) for j in range(m-1)]); keep = ~((c[:, 0] > hole[0]) & (c[:, 0] < hole[1]) & (c[:, 1] > hole[2]) & (c[:, 1] < hole[3])); F = [f for f, k in zip(F, keep) if k]
    return mesh_obj(name, np.stack([X, Y, Z], -1).reshape(-1, 3), F, mat, True)
def grass(spots, mat, seed=1, h=(9, 26), n=26):
    """Dry tufts that grow in the joints."""
    g = np.random.default_rng(seed); V, F = [], []
    for x, y, z in spots:
        for _ in range(n):
            a, L_, w = g.uniform(0, 6.28), g.uniform(*h), g.uniform(.16, .34); le = g.uniform(.15, .75); d = np.array([math.cos(a), math.sin(a), 0]); s = np.array([-d[1], d[0], 0]); b0 = np.array([x, y, z])+d*g.uniform(0, 3.)+s*g.uniform(-2, 2); b = len(V)
            for i, u in enumerate((0, .35, .7, 1.)): c = b0+d*le*L_*u*u+np.array([0, 0, L_*(u-.22*le*u*u)]); V += [c-s*w*(1-u*.94), c+s*w*(1-u*.94)]
            F += [(b+2*i, b+2*i+1, b+2*i+3, b+2*i+2) for i in range(3)]
    return mesh_obj('grass', V, F, mat, False)
# ------------------------------------------------------------------ the hours: sun and sky
DAWN = dict(band=0.75, sun=0., sunhex='#FF9A48', top='#0A35C8', mid='#2C66EE', low='#F2A869', sky=.80, glow=.9, haze='#5D86E0')
RAY = dict(band=0.5, sun=9., sunhex='#FF9E4E', top='#1048DE', mid='#4A86F6', low='#FFC27E', sky=.42, glow=1.2, haze='#8FA9E8')
MORN = dict(band=0.25, sun=9., sunhex='#FFC98C', top='#1650E2', mid='#5A93F8', low='#E9D8C6', sky=.40, glow=.5, haze='#A9C0EE')
DAY = dict(band=0.16, sun=6.4, sunhex='#FFE2BC', top='#1F5BEA', mid='#6CA0FA', low='#CFE0FA', sky=.40, glow=.2, haze='#B4CBF4')
NIGHT = dict(band=0.3, sun=0., sunhex='#FF9A48', top='#0729A8', mid='#1C4FDC', low='#7FA0F0', sky=.62, glow=.6, haze='#3E68D0')
_c = lambda h: np.array(lin(h)) if isinstance(h, str) else np.asarray(h)
def blend(a, b, u): return {k: _c(a[k])*(1-u)+_c(b[k])*u if isinstance(a[k], str) or not np.isscalar(a[k]) else mix(a[k], b[k], u) for k in a}
def hours(f, K):
    """K: [(frame, hour), ...]"""
    if f <= K[0][0]: return blend(K[0][1], K[0][1], 0)
    for (a, x), (b, y) in zip(K[:-1], K[1:]):
        if f <= b: return blend(x, y, smooth((f-a)/(b-a)))
    return blend(K[-1][1], K[-1][1], 0)
def to_sun(az, el): a, e = math.radians(az), math.radians(el); return Vector((math.cos(a)*math.cos(e), math.sin(a)*math.cos(e), math.sin(e)))
def daytime(FR, mood, where, soft=.53):
    """mood(f) -> an hour; where(f) -> (azimuth of the sun, 0 = +x, 90 = +y; its height), in degrees. A sun, and a sky that knows where it stands."""
    Q = [mood(f) for f in FR]; S = [to_sun(*where(f)) for f in FR]; w = world('#FFFFFF', None, 1.); nt = w.node_tree; bg = nt.nodes['Background']; N, K = nt.nodes.new, nt.links.new
    def M(op, a, b=None): n = N('ShaderNodeMath'); n.operation = op; [K(v, n.inputs[i]) if hasattr(v, 'links') else setattr(n.inputs[i], 'default_value', v) for i, v in enumerate((a, b)) if v is not None]; return n.outputs[0]
    def rgb(key): n = N('ShaderNodeRGB'); [bake_value(nt, n.outputs[0].path_from_id('default_value'), FR, [float(q[key][i]) for q in Q], i) for i in range(3)]; return n.outputs[0]
    def mx(f, a, b): n = N('ShaderNodeMix'); n.data_type = 'RGBA'; n.clamp_factor = True; K(f, n.inputs['Factor']); K(a, n.inputs[6]); K(b, n.inputs[7]); return n.outputs[2]
    g = N('ShaderNodeTexCoord').outputs['Generated']; sp = N('ShaderNodeSeparateXYZ'); K(g, sp.inputs[0]); z = sp.outputs[2]; d = N('ShaderNodeVectorMath'); d.operation = 'DOT_PRODUCT'; K(g, d.inputs[0]); [bake_value(nt, d.inputs[1].path_from_id('default_value'), FR, [s[i] for s in S], i) for i in range(3)]; dt = M('MAXIMUM', d.outputs['Value'], 0.)
    def ss(x, a, b): r = N('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHSTEP'; r.inputs[1].default_value = a; r.inputs[2].default_value = b; K(x, r.inputs[0]); return r.outputs[0]
    c = mx(ss(z, .02, .62), rgb('mid'), rgb('top')); gl = N('ShaderNodeValue'); bake_value(nt, gl.outputs[0].path_from_id('default_value'), FR, [float(q['glow']) for q in Q]); band = N('ShaderNodeValue'); bake_value(nt, band.outputs[0].path_from_id('default_value'), FR, [float(q['band']) for q in Q]); band = band.outputs[0]; near = M('MULTIPLY', M('MULTIPLY', M('SUBTRACT', 1., ss(z, -.02, .30)), M('ADD', band, M('MULTIPLY', M('POWER', dt, 3.), .9))), gl.outputs[0]); c = mx(near, c, rgb('low')); lp = N('ShaderNodeLightPath'); gy = N('ShaderNodeRGBToBW'); K(c, gy.inputs[0]); lum = N('ShaderNodeMix'); lum.data_type = 'RGBA'; lum.inputs['Factor'].default_value = 1.; lum.blend_type = 'MULTIPLY'; lum.inputs[6].default_value = (1.45, 1.75, 2.35, 1); K(gy.outputs[0], lum.inputs[7]); soft_ = mx(M('MULTIPLY', M('SUBTRACT', 1., lp.outputs['Is Camera Ray']), .50), c, lum.outputs[2]); K(soft_, bg.inputs[0])          # to the eye the sky is electric blue; the rock gets a quieter light from it; st = N('ShaderNodeValue'); bake_value(nt, st.outputs[0].path_from_id('default_value'), FR, [float(q['sky']) for q in Q]); K(M('MULTIPLY', st.outputs[0], M('ADD', 1., M('MULTIPLY', lp.outputs['Is Camera Ray'], .55))), bg.inputs[1])
    s = sun('key', (0, 0, -1), 1., '#FFFFFF', soft); bake(s, FR, [(-d_).to_track_quat('-Z', 'Y').to_matrix().to_4x4() for d_ in S]); bake_value(s.data, 'energy', FR, [float(q['sun']) for q in Q]); [bake_value(s.data, 'color', FR, [float(q['sunhex'][i]) for q in Q], i) for i in range(3)]; return s

EVE = dict(band=.6, sun=7., sunhex='#FFA050', top='#0F42CC', mid='#3F78F0', low='#FFB070', sky=.36, glow=1.1, haze='#8FA9E8')
# ------------------------------------------------------------------ the whole land
RA, RB, RC = (-700, 700, 895, 2700), (CXB-1700, CXB+1700, -1700, 1700), (-1000, 1000, -1250, 900)
def cached(name, fn):
    q = '/opt/phe/cache/formation-%s.npz' % name
    if not os.path.exists(q): V, F = fn(); np.savez(q+'.%d.npz' % os.getpid(), V=np.asarray(V, np.float32), F=np.asarray(F, np.int32)); os.replace(q+'.%d.npz' % os.getpid(), q)
    z = np.load(q); return z['V'], z['F']
def sheet(name, mat, R, n, m, amp, holes=()):
    from mathutils import noise as mn
    def make():
        X, Y = np.meshgrid(np.linspace(R[0], R[1], n), np.linspace(R[2], R[3], m), indexing='ij'); Z = np.array([[10*mn.noise(Vector((x*.0016, y*.0016, 3.)))+3.5*mn.noise(Vector((x*.008, y*.008, 7.)))+1.2*mn.noise(Vector((x*.03, y*.03, 1.))) for y in Y[0]] for x in X[:, 0]])*amp; F = grid(n, m); D = np.full(X.shape, 1e9)
        for q in (RA, RB, RC): dx = np.maximum(np.maximum(q[0]-X, X-q[1]), 0); dy = np.maximum(np.maximum(q[2]-Y, Y-q[3]), 0); ins = np.minimum(np.minimum(X-q[0], q[1]-X), np.minimum(Y-q[2], q[3]-Y)); D = np.minimum(D, np.where(ins > 0, ins, np.hypot(dx, dy)))
        D = np.clip(D/220., 0, 1); Z = Z*D*D*(3-2*D); c = np.stack([X, Y], -1).reshape(-1, 2)[F].mean(1); keep = np.ones(len(F), bool)
        for h in holes: keep &= ~((c[:, 0] > h[0]+60) & (c[:, 0] < h[1]-60) & (c[:, 1] > h[2]+60) & (c[:, 1] < h[3]-60))
        return np.stack([X, Y, Z-(.25 if holes else 0.)], -1).reshape(-1, 3), F[keep]
    V, F = cached('%s-%d-%d' % (name, n, m), make); o = mesh_obj(name, V[:1], [], mat); me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], F.tolist()); me.update(); me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); me.materials.append(mat); o.data = me; return o
MARK_W, WET = 1300., -9.
def outline_():
    """The outlines of the mark: rings of points, from the brand's own geometry."""
    out = []
    for V, F, kind in flat_mark(MARK_W, 0, 0):
        E = {}
        for f in F:
            for i in range(len(f)): E[f[i], f[(i+1) % len(f)]] = 1
        nx = {a: b for a, b in E if (b, a) not in E}
        while nx:
            a = next(iter(nx)); q = [a]
            while q[-1] in nx: b = nx.pop(q[-1]); q.append(b)
            out.append((np.array([V[i] for i in q[:-1]]), kind))
    return out
def land(mat, matc=None, marks=True):
    sheet('far', mat, (-9000, 15000, -9000, 15000), 170, 170, .6, (RA, RB, RC)); sheet('a', mat, RA, 420, 540, 1.); sheet('b', mat, RB, 200, 200, .10)
    c = matc or mat
    if marks:
        o = cut_sheet('c', [(RC[0], RC[2]), (RC[1], RC[2]), (RC[1], RC[3]), (RC[0], RC[3])], [q[::-1] for q, k in outline_()], 24., [c, c]); o.rotation_euler = (-math.pi/2, 0, 0); o.rotation_euler = (math.pi/2, 0, 0); o.matrix_basis = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1)))
        mesh_obj('bed', [(RC[0], RC[2], -23), (RC[1], RC[2], -23), (RC[1], RC[3], -23), (RC[0], RC[3], -23)], [(0, 1, 2, 3)], principled('g-bed', '#1A1A24', rough=.6), False)
    else: mesh_obj('c', [(RC[0], RC[2], 0), (RC[1], RC[2], 0), (RC[1], RC[3], 0), (RC[0], RC[3], 0)], [(0, 1, 2, 3)], c, False)
def scatter(m, spots, seed=9):
    """Loose core stones: [(x, y, size), ...]"""
    g = np.random.default_rng(seed); me = [boulder('st%d' % i, (1, .88, .74), 60+i, m, 5, 1., 2.5) for i in range(5)]
    for o in me: o.hide_render = True
    for i, (x, y, s) in enumerate(spots): o = link(bpy.data.objects.new('stone', me[i % 5].data)); o.location = (x, y, s*.42); o.scale = (s, s*g.uniform(.8, 1.1), s*g.uniform(.75, 1.)); o.rotation_euler = (g.uniform(-.3, .3), g.uniform(-.3, .3), g.uniform(0, 6.28))
def hills(m, cx, cy, r0, r1, n, seed, a0=0, a1=360, size=(200, 620), shade=True):
    g = np.random.default_rng(seed); me = [boulder('far%d' % i, (1, .9, .78), 40+i, m, 5, 1.1, 2.6) for i in range(5)]; k = 0
    for o in me: o.hide_render = True
    for i in range(n):
        a = math.radians(g.uniform(a0, a1)); r = g.uniform(r0, r1); s = g.uniform(*size)*(1+r/9000.); x, y = cx+r*math.cos(a), cy+r*math.sin(a)
        for z, q in ((s*.5, s),)+(((s*1.55, s*.62),) if g.random() < .5 else ()): o = link(bpy.data.objects.new('far', me[k % 5].data)); k += 1; o.visible_shadow = shade; o.location = (x, y, z); o.scale = (q, q, q*g.uniform(.8, 1.1)); o.rotation_euler = (g.uniform(-.2, .2), g.uniform(-.2, .2), g.uniform(0, 6.28))

# ------------------------------------------------------------------ water in the mark
T0 = {'P': 0, 'h-stem': 9, 'h-arch': 14, 'E-top': 20, 'E-bowl': 23}; DUR = {'P': 15, 'h-stem': 8, 'h-arch': 9, 'E-top': 8, 'E-bowl': 12}
def water(FR, now, shine):
    """Water runs through the strokes, one after the other, and fills the three pools last. now(f): frames since it began; shine(f): how much light of the sky it holds."""
    from remember.floor import path
    k = MARK_W/840.; Q = {i: path(i, 4.) for i in T0}; pts, t = [], []
    for i, (u, q, *_ ) in Q.items(): pts.append(np.asarray(q)*k); t.append(T0[i]+DUR[i]*np.asarray(u)/u[-1])
    pts, t = np.vstack(pts), np.concatenate(t); m = bpy.data.materials.new('g-water'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K = nt.nodes.new, nt.links.new
    def M(op, *a): n = N('ShaderNodeMath'); n.operation = op; [K(v, n.inputs[i]) if hasattr(v, 'links') else setattr(n.inputs[i], 'default_value', v) for i, v in enumerate(a)]; return n.outputs[0]
    def val(fn): n = N('ShaderNodeValue'); bake_value(nt, n.outputs[0].path_from_id('default_value'), FR, [float(fn(f)) for f in FR]); return n.outputs[0]
    P = N('ShaderNodeNewGeometry').outputs['Position']; at = N('ShaderNodeAttribute'); at.attribute_name = 'arr'; tm = val(now); mv = N('ShaderNodeVectorMath'); K(P, mv.inputs[0]); cx = N('ShaderNodeCombineXYZ'); K(M('MULTIPLY', tm, 1.1), cx.inputs[2]); K(cx.outputs[0], mv.inputs[1])
    def noise(sc, dt): n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = dt; K(mv.outputs[0], n.inputs['Vector']); return n.outputs[0]
    age = M('ADD', M('SUBTRACT', tm, at.outputs['Fac']), M('MULTIPLY', M('SUBTRACT', noise(.05, 3), .5), 3.)); on = N('ShaderNodeMapRange'); on.inputs[1].default_value = -.15; on.inputs[2].default_value = .15; K(age, on.inputs[0]); foam = N('ShaderNodeMapRange'); foam.interpolation_type = 'SMOOTHSTEP'; foam.inputs[1].default_value = 3.2; foam.inputs[2].default_value = 0.; K(age, foam.inputs[0])
    b = N('ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value = (*lin('#06247E'), 1); b.inputs['Roughness'].default_value = .05; b.inputs['Specular IOR Level'].default_value = .6; bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = .55; bp.inputs['Distance'].default_value = 1.6; K(M('ADD', noise(.045, 3), M('MULTIPLY', noise(.16, 3), .35)), bp.inputs['Height']); K(bp.outputs[0], b.inputs['Normal']); sh = val(shine)
    glint = N('ShaderNodeMapRange'); glint.interpolation_type = 'SMOOTHSTEP'; glint.inputs[1].default_value = .035; glint.inputs[2].default_value = 0.; glint.inputs[4].default_value = .62; K(M('ABSOLUTE', M('SUBTRACT', noise(.034, 2), .5)), glint.inputs[0])          # lines of light on moving water
    e = N('ShaderNodeEmission'); mxc = N('ShaderNodeMix'); mxc.data_type = 'RGBA'; mxc.clamp_factor = True; mxc.inputs[6].default_value = (*lin('#2F6BFF'), 1); mxc.inputs[7].default_value = (*lin('#F4F8FF'), 1); K(M('MULTIPLY', sh, .9), mxc.inputs['Factor']); K(mxc.outputs[2], e.inputs[0]); K(M('ADD', M('MULTIPLY', M('MULTIPLY', sh, M('ADD', .82, M('MULTIPLY', noise(.02, 2), .36))), 1.55), M('ADD', M('MULTIPLY', foam.outputs[0], 1.3), M('MULTIPLY', M('SUBTRACT', 1., sh), glint.outputs[0]))), e.inputs[1])
    ad, tr, mx, o = N('ShaderNodeAddShader'), N('ShaderNodeBsdfTransparent'), N('ShaderNodeMixShader'), N('ShaderNodeOutputMaterial'); K(b.outputs[0], ad.inputs[0]); K(e.outputs[0], ad.inputs[1]); K(on.outputs[0], mx.inputs[0]); K(tr.outputs[0], mx.inputs[1]); K(ad.outputs[0], mx.inputs[2]); K(mx.outputs[0], o.inputs[0])
    for d, (V, F, kind) in enumerate(flat_mark(MARK_W, 0, 0)):
        V = np.asarray(V, float)
        if kind == 'dot': arr = np.full(len(V), 33.+3.*d)+np.hypot(*(V-V.mean(0)).T)*.0
        else:
            import bmesh                                                                      # finer, so that the front of the water runs evenly
            bm = bmesh.new(); vs = [bm.verts.new((*p, 0)) for p in V]; [bm.faces.new([vs[i] for i in f]) for f in F]
            for _ in range(5):
                E = [q for q in bm.edges if q.calc_length() > 26]
                if not E: break
                bmesh.ops.subdivide_edges(bm, edges=E, cuts=1); bmesh.ops.triangulate(bm, faces=bm.faces[:])
            bm.verts.index_update(); V = np.array([v.co[:2] for v in bm.verts]); F = [[v.index for v in f.verts] for f in bm.faces]; bm.free(); arr = np.array([t[np.argmin(((pts-p)**2).sum(1))] for p in V])
        o_ = mesh_obj('water', [(x, y, WET) for x, y in V], F, m, False); a = o_.data.attributes.new('arr', 'FLOAT', 'POINT'); a.data.foreach_set('value', arr.astype(np.float32)); o_.visible_shadow = False
def wet_rim(done):
    """A material hook: rock that drinks. Dark round the channels, frayed; done: a list that gets the socket for how wet it is (0..1)."""
    from scipy.ndimage import distance_transform_edt as edt
    n = 1000; im = Image.new('L', (n, n), 0); d = ImageDraw.Draw(im)
    for V, F, kind in flat_mark(MARK_W, 0, 0): [d.polygon([((V[i][0]+1000)*n/2000, (1000-V[i][1])*n/2000) for i in f], fill=255) for f in F]
    D = edt(np.asarray(im) < 128)*2.; pic = picture('wet', np.clip(1-D/70., 0, 1).astype(np.float32))
    def hook(k, P):
        b, N, K_, M, rng, noise, *_ = k; mp = N('ShaderNodeMapping'); mp.vector_type = 'POINT'; mp.inputs['Scale'].default_value = (1/2000., 1/2000., 1); mp.inputs['Location'].default_value = (.5, .5, 0); K_(P, mp.inputs[0]); tx = N('ShaderNodeTexImage'); tx.image = pic; tx.extension = 'CLIP'; K_(mp.outputs[0], tx.inputs[0]); v = N('ShaderNodeValue'); done.append(v); return M('MULTIPLY', rng(M('ADD', tx.outputs[0], M('MULTIPLY', M('SUBTRACT', noise(P, .045, 6, .7), .5), .75)), .52, .68, 0, 1, True), v.outputs[0])
    return hook

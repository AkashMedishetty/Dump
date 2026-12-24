"""What "First, this." is made of: a washed blue stone floor, white rice flour that falls as grains and lies as a slightly uneven line, and the gifts. 1 unit = 1 cm, up on the floor is +y."""
from ten.kit import *
from ten.ugadi.things import fast, grid_faces, cached as _c
from remember.things import shape_anim
from scipy.ndimage import gaussian_filter, gaussian_filter1d
from scipy.spatial import cKDTree
from ten.ganesh import kolam
CACHE = '/opt/phe/cache/ganesh'; os.makedirs(CACHE, exist_ok=True); G = 981/576.                        # cm a frame, a frame
def kept(key, fn):
    p = '%s/%s.npz' % (CACHE, key)
    if not os.path.exists(p): d = fn(); q = '%s.%d.npz' % (p, os.getpid()); np.savez(q, **d); os.replace(q, p)
    return dict(np.load(p))
def attr_(o, name, v): a = o.data.attributes.new(name, 'FLOAT', 'POINT'); a.data.foreach_set('value', np.asarray(v, np.float32).ravel())
def out_of(m): return next(q for q in m.node_tree.nodes if q.type == 'OUTPUT_MATERIAL')
def flour(name, F, now, wash, hex_='#FFFFFF'):
    """Rice flour. It is there from the moment 'T' of each place on, and until the water has passed it (wash(f): y of the front)."""
    m, k = fresh(name, hex_, rough=1., spec=.03)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; nt = m.node_tree; P = N('ShaderNodeNewGeometry').outputs['Position']; g = noise(P, 26., 3, .75); c = noise(P, 4., 4, .6); K_(mix_(rng(g, .30, .62, 0, 1, True), '#D9DDE8', hex_), b.inputs['Base Color']); K_(bump(M('ADD', g, M('MULTIPLY', c, .8)), 1., .060), b.inputs['Normal'])
    v = N('ShaderNodeValue'); bake_value(nt, v.outputs[0].path_from_id('default_value'), F, [float(now(f)) for f in F]); w = N('ShaderNodeValue'); bake_value(nt, w.outputs[0].path_from_id('default_value'), F, [float(wash(f)) for f in F]); s = N('ShaderNodeSeparateXYZ'); K_(P, s.inputs[0]); cover = M('GREATER_THAN', M('ADD', M('MULTIPLY', noise(P, 34., 3, .8), .72), M('MULTIPLY', noise(P, 7., 3, .6), .42)), M('ADD', .30, M('MULTIPLY', attr('E'), .42))); on = M('GREATER_THAN', M('ADD', v.outputs[0], M('MULTIPLY', M('SUBTRACT', g, .5), .8)), attr('T')); dry = M('LESS_THAN', s.outputs[1], M('ADD', w.outputs[0], M('MULTIPLY', M('SUBTRACT', noise(P, .35, 4, .7), .5), 9.)))
    tr, mx = N('ShaderNodeBsdfTransparent'), N('ShaderNodeMixShader'); K_(M('MULTIPLY', M('MULTIPLY', on, dry), cover), mx.inputs[0]); K_(tr.outputs[0], mx.inputs[1]); K_(b.outputs[0], mx.inputs[2]); K_(mx.outputs[0], out_of(m).inputs['Surface']); return m
OCT = np.array([(1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float); OCF = np.array([(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)])
def grains(P, r, seed=1):
    """Grains as small uneven stones at P (n, 3) with radius r (n). Returns points (n*6, 3)."""
    g = np.random.default_rng(seed); n = len(P); a = g.uniform(0, 6.28, n); s = g.uniform(.6, 1.2, (n, 1, 3)); O = OCT[None]*s; c, d = np.cos(a)[:, None], np.sin(a)[:, None]; X = np.stack([O[..., 0]*c-O[..., 1]*d, O[..., 0]*d+O[..., 1]*c, O[..., 2]], -1); return (P[:, None]+X*np.asarray(r)[:, None, None]).reshape(-1, 3)
def grain_faces(n): return (OCF[None]+np.arange(n)[:, None, None]*6).reshape(-1, 3)
def mound(P, u, w, h, seed=1, m=15, wander=.05, core=.50, even=1.):
    """A poured line along P (n, 2): rounded, never quite straight, never quite even. Returns points and faces."""
    g = np.random.default_rng(seed); n = len(P); sm = lambda s: (lambda q: q/q.std())(gaussian_filter1d(g.normal(0, 1, n), s, mode='wrap')); t = np.gradient(P, axis=0); t /= np.maximum(np.linalg.norm(t, axis=1), 1e-9)[:, None]; N = np.stack([-t[:, 1], t[:, 0]], 1); W = np.asarray(w)*(1+even*(.10*sm(9)+.07*sm(2.5))); H = np.asarray(h)*(1+even*(.14*sm(7)+.10*sm(2))); C = P+N*(wander*sm(28))[:, None]; v = np.linspace(-1, 1, m); e = .035*g.normal(0, 1, (n, m)); ed = np.abs(v) > .95
    X = C[:, None]+N[:, None]*((v[None]*(1+ed*even*.10*g.normal(0, 1, (n, m))))*W[:, None])[..., None]; q = np.abs(v)/core; Z = H[:, None]*np.where(q < 1, np.maximum(1-q**2, 0)**.9*(1+e*2.6), 0)+.010*np.maximum(1-np.abs(v[None])**4, 0)+.003; E = np.broadcast_to(np.clip((np.abs(v)-core*.80)/(1-core*.80), 0, 1), (n, m)); return np.concatenate([X, Z[..., None]], -1).reshape(-1, 3), grid_faces(n, m), E.ravel()
def stone(F, wash, damp, name='g-stone'):
    """The floor: electric-blue stone slabs, oiled by many feet, freshly washed; in shallow places the water still stands and mirrors the sky."""
    m, k = fresh(name, '#1F5BEA', rough=.42, spec=.5)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; nt = m.node_tree; P = N('ShaderNodeNewGeometry').outputs['Position']; s = N('ShaderNodeSeparateXYZ'); K_(P, s.inputs[0]); x, y = s.outputs[0], s.outputs[1]
    cl = noise(P, .045, 7, .62, .8); sp_ = noise(P, 2.4, 5, .72); fl = noise(P, 11., 3, .8); c = mix_(rng(cl, .32, .70, 0, 1, True), '#1546D8', '#2B69F4'); c = mix_(rng(sp_, .60, .74, 0, .5, True), c, '#0E34B4'); c = mix_(rng(fl, .69, .76, 0, .55), c, '#8FB2FF')
    J = lambda q, pitch, off: M('ABSOLUTE', M('SUBTRACT', M('MODULO', M('ADD', q, 1000.+off), pitch), pitch/2)); j = M('MINIMUM', J(x, 62., 0.), J(y, 62., 14.)); joint = rng(j, .10, .26, 1, 0, True); c = mix_(M('MULTIPLY', joint, .75), c, '#0A2A98')
    big = noise(P, .30, 6, .70, 1.4); c = mix_(rng(big, .52, .70, 0, .38, True), c, '#1140CC'); vein = M('ABSOLUTE', M('SUBTRACT', noise(P, .085, 7, .66, 1.6), .5)); c = mix_(rng(vein, .002, .011, .16, 0, True), c, '#7FA6FF')
    running, damp_ = max(F) > 456, min(F) < 100 or max(F) > 456                              # water costs half the frame: only where some stands
    if running:
        v = N('ShaderNodeValue'); bake_value(nt, v.outputs[0].path_from_id('default_value'), F, [float(wash(f)) for f in F]); front = M('ADD', v.outputs[0], M('MULTIPLY', M('SUBTRACT', noise(P, .35, 4, .7), .5), 9.)); past = rng(M('SUBTRACT', y, front), -.6, .8, 0, 1, True); milk = M('MULTIPLY', M('MULTIPLY', past, rng(M('SUBTRACT', y, front), 0, 34., 1, 0, True)), rng(noise(mapping(P, (1., .22, 1.)), .5, 5, .7, 2.), .40, .72, .15, 1., True)); c = mix_(M('MULTIPLY', milk, .85), c, '#E4ECFF')          # the water takes the flour with it, in milky streaks
    if damp_: dv = N('ShaderNodeValue'); bake_value(nt, dv.outputs[0].path_from_id('default_value'), F, [float(damp(f)) for f in F]); dn = M('ADD', M('MULTIPLY', noise(P, .05, 5, .6), .85), M('MULTIPLY', noise(P, .9, 4, .7), .15)); film = rng(M('ADD', dn, dv.outputs[0]), .92, 1.0, 0, 1, True); film = M('MULTIPLY', past, film) if running else film
    pud = rng(M('ADD', noise(P, .028, 5, .55), M('MULTIPLY', noise(P, .3, 3, .6), .10)), .615, .66, 0, 1, True); wet = M('MAXIMUM', pud, film) if damp_ else pud; c = mix_(M('MULTIPLY', wet, .28), c, '#0C36C4')
    if damp_: tm = N('ShaderNodeValue'); bake_value(nt, tm.outputs[0].path_from_id('default_value'), F, [(f if f < 456 else f-504)*.035 for f in F]); cv = N('ShaderNodeCombineXYZ'); K_(x, cv.inputs[0]); K_(y, cv.inputs[1]); K_(M('MULTIPLY', tm.outputs[0], 9.), cv.inputs[2]); r1 = M('ABSOLUTE', M('SUBTRACT', noise(cv.outputs[0], .11, 2, .5, 1.1), .5)); net = M('MULTIPLY', M('POWER', M('SUBTRACT', 1., M('MINIMUM', M('MULTIPLY', r1, 9.), 1.)), 5.), M('MULTIPLY', film, rng(M('SUBTRACT', y, front), 2., 130., 1., .10, True) if running else .10)); c = mix_(M('MULTIPLY', net, .75), c, '#CFE2FF')
    K_(c, b.inputs['Base Color']); K_(rng(wet, 0, 1, .46, .045), b.inputs['Roughness']); K_(M('ADD', .10, M('MULTIPLY', wet, .55)), b.inputs['Coat Weight']); K_(rng(wet, 0, 1, .22, .02), b.inputs['Coat Roughness']); K_(rng(wet, 0, 1, .22, .5), b.inputs['Specular IOR Level'])
    h = M('ADD', M('ADD', M('MULTIPLY', sp_, .5), M('MULTIPLY', fl, .25)), M('MULTIPLY', joint, -3.)); nb = N('ShaderNodeBump'); nb.inputs['Distance'].default_value = .03; K_(M('SUBTRACT', .55, M('MULTIPLY', wet, .48)), nb.inputs['Strength']); K_(h, nb.inputs['Height']); nn = bump(M('MULTIPLY', M('MULTIPLY', noise(mapping(P, (1., .45, 1.)), .55, 4, .6, .6), film), rng(M('SUBTRACT', y, front), 0., 90., 1., .12) if running else .12), .42, .6, nb.outputs[0]) if damp_ else nb.outputs[0]; K_(nn, b.inputs['Normal']); K_(nn, b.inputs['Coat Normal']); return m

def sky_(low='#A9CBFF', high='#2563EB', k=.95):
    """What the lens and the wet stone see of the sky: pale over the wall, electric blue above. The light in the shade stays as it is."""
    nt = bpy.context.scene.world.node_tree; bg = next(q for q in nt.nodes if q.type == 'BACKGROUND'); N, K_ = nt.nodes.new, nt.links.new; tc, sp = N('ShaderNodeTexCoord'), N('ShaderNodeSeparateXYZ'); K_(tc.outputs['Generated'], sp.inputs[0]); mr = N('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs[1].default_value = .0; mr.inputs[2].default_value = .55; K_(sp.outputs[2], mr.inputs[0]); mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (*lin(low), 1); mx.inputs[7].default_value = (*lin(high), 1); K_(mr.outputs[0], mx.inputs['Factor']); b = N('ShaderNodeBackground'); b.inputs[1].default_value = k; K_(mx.outputs[2], b.inputs[0]); lp = N('ShaderNodeLightPath'); a = N('ShaderNodeMath'); a.operation = 'MAXIMUM'; K_(lp.outputs['Is Camera Ray'], a.inputs[0]); K_(lp.outputs['Is Glossy Ray'], a.inputs[1]); m = N('ShaderNodeMixShader'); K_(a.outputs[0], m.inputs[0]); K_(bg.outputs[0], m.inputs[1]); K_(b.outputs[0], m.inputs[2]); K_(m.outputs[0], next(q for q in nt.nodes if q.type == 'OUTPUT_WORLD').inputs[0])
def lime(name='g-lime', hi='#F7F8FA', lo='#C9D6EE'):
    """Whitewash on an old wall: brushed on by hand every year, a little worn near the floor."""
    m, k = fresh(name, '#F6F6F4', rough=.95, spec=.05)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; a = noise(mapping(P, (.25, .25, .05)), 1., 6, .7); c = noise(P, .06, 5, .6, .8); K_(mix_(rng(c, .45, .75, 0, .6, True), hi, lo), b.inputs['Base Color']); K_(bump(M('ADD', a, M('MULTIPLY', c, 1.6)), .5, .8), b.inputs['Normal']); return m
def court(y=-175., far=250.):
    """The yard: a whitewashed house with a step, a blue plinth, a blue door and barred windows. The walls keep no sun out."""
    w0 = lime(); w1 = lime('g-lime2', '#A9BCE8', '#8299D6'); bl = coat('g-door', '#1C4FE0', .45, .08, spec=.35); st = paper('g-step', '#1F5BEA', '#1748CE', scale=.12); dk = principled('g-dark', '#0B1E66', rough=.8); O = []
    def box(x0, x1, y0, y1, z0, z1, m, r=1.): O.append(rbox('b', x1-x0, y1-y0, z1-z0, r, m, loc=((x0+x1)/2, (y0+y1)/2, (z0+z1)/2)))
    for sg, yy in ((1, y), (-1, far)):
        w = w0 if sg > 0 else w1; d = -sg; f = lambda a, b: (min(yy+d*a, yy+d*b), max(yy+d*a, yy+d*b))
        box(-500, 500, *f(12, 60), -1, 420, w, 2); box(-500, 500, *f(9, 60), -1, 34, bl, 2); box(-150, 150, *f(-32, 14), -1, 15, w, 2.5)
        for x in (-230, 230):
            box(x-46, x+46, *f(8.5, 20), 92, 230, dk); [box(x+q-1.2, x+q+1.2, *f(5, 9), 92, 230, bl, .5) for q in range(-40, 41, 11)]; box(x-54, x+54, *f(4, 14), 84, 92, w, 1.5)
        box(-62, 62, *f(8, 20), 15, 235, bl, 1.5); [box(sx*30-24, sx*30+24, *f(5, 9), z0, z1, bl, 1.5) for sx in (-1, 1) for z0, z1 in ((30, 92), (104, 168), (180, 224))]; [box(sx*(66)-5, sx*66+5, *f(3, 14), 13, 244, w, 1.5) for sx in (-1, 1)]
    for sx in (-1, 1): box(min(sx*260, sx*300), max(sx*260, sx*300), y, far, -1, 300, w, 2)
    for o in O: o.visible_shadow = False
    return O

def boughs(s, spots, dist=95., F=None, T=None):
    """Shadows of a neem tree over the yard: thin twigs with narrow leaves on both sides, stirred by a little wind. spots: (x, y, direction in degrees, length)."""
    d = Vector(s['dir']); q = d.to_track_quat('-Z', 'Y').to_matrix().to_4x4(); m = principled('gobo', '#000000'); out = []
    for k, (x, y, a, L) in enumerate(spots):
        g = np.random.default_rng(40+k); V, Q = [], []; n = int(L/2.6); p = np.zeros(2); th = math.radians(a)
        for i in range(n):
            th += g.normal(0, .07); e = np.array([math.cos(th), math.sin(th)]); r = p+e*2.6; nn = np.array([-e[1], e[0]])*.22*(1.3-i/n); b = len(V); V += [(*(p-nn), 0), (*(p+nn), 0), (*(r+nn), 0), (*(r-nn), 0)]; Q.append((b, b+1, b+2, b+3)); p = r
            for sd in (-1, 1):
                l = g.uniform(5.5, 9.); ph = th+sd*g.uniform(.6, 1.1); u = np.array([math.cos(ph), math.sin(ph)]); w = np.array([-u[1], u[0]])*l*.14; t = np.linspace(0, 1, 7); o = np.sin(math.pi*t**.8); b = len(V); V += [(*(p+u*l*ti+w*oi), g.uniform(-3, 3)*0) for ti, oi in zip(t, o)]+[(*(p+u*l*ti-w*oi), 0) for ti, oi in zip(t[::-1], o[::-1])]; Q.append(tuple(range(b, b+14)))
        o = mesh_obj('bough', V, Q, m, False); shade_only(o); c = Vector((x, y, 0))-d*dist; fr = F or [0]; bake(o, fr, [Matrix.Translation(c) @ q @ Matrix.Rotation(math.radians(1.6*math.sin((T(f) if T else 0)*2*math.pi/126.+k)), 4, 'Z') for f in fr]); out.append(o)
    return out

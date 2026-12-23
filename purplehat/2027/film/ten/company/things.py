"""The things on the table of "In good company.": the blue cut glass, linen, silver, china, bread, water. 1 unit = 1 cm."""
from ten.kit import *
from remember.things import weave
from ten.company.caustic import light_map
BLUE_, DEEP = '#1F5BEA', '#0B2FB0'
# ------------------------------------------------------------------ the glass
HG, WATER = 9.6, 6.9; NC = 10; RO = lambda z: 3.30+.80*(z/HG)**.85                          # height, water line, cuts round it, outer radius
def tumbler_mesh(water=WATER, nc=NC, seg=8):
    """Points, faces, kind of face (0 blue skin, 1 cut facet, 2 inside dry, 3 inside wet, 4 water, 5 base cut), smooth or not. All faces look outwards."""
    V, F, K, S = [], [], [], []; na = 2*nc; z0, z1, rows = .75, 5.85, 4; dz = (z1-z0)/rows; dep = .27
    def P(r, a, z): V.append((r*math.cos(a), r*math.sin(a), z)); return len(V)-1
    def f(q, k, s=False):
        F.append(tuple(q)); K.append(k); S.append(s)
    A = [math.pi*i/nc for i in range(na)]
    deep = {(i, j): P(RO(z0+j*dz)-dep, A[i], z0+j*dz) for j in range(rows+1) for i in range(na) if (i+j) % 2 == 0 or j in (0, rows)}
    for j in range(1, rows):                                                                 # truncated pyramids: a small blue flat on top, four bright flanks
        for i in range(na):
            if (i+j) % 2 == 0: continue
            z = z0+j*dz; k = .34; da = math.pi/nc; R, T, L, B = (P(RO(z), A[i]+da*k, z), P(RO(z+dz*k), A[i], z+dz*k), P(RO(z), A[i]-da*k, z), P(RO(z-dz*k), A[i], z-dz*k)); r, t, l, b = deep[(i+1) % na, j], deep[i, j+1], deep[(i-1) % na, j], deep[i, j-1]
            f((R, T, L, B), 0); f((r, t, T, R), 1); f((t, l, L, T), 1); f((l, b, B, L), 1); f((b, r, R, B), 1)
    for j, sg in ((0, 1), (rows, -1)):                                                       # the row at the rim of the pattern
        for i in range(na):
            if (i+j) % 2 == 0: continue
            a, b, c = deep[(i-1) % na, j], deep[(i+1) % na, j], deep[i, j+sg]; m = deep[i, j]
            f((a, m, c) if sg > 0 else (m, a, c), 1); f((m, b, c) if sg > 0 else (b, m, c), 1)
    def ring(r, z, n, off=0.): return [P(r, 2*math.pi*(q+off)/n, z) for q in range(n)]
    n = na*seg; lo = []                                                                      # smooth wall above, down to the groove
    for i in range(na):
        for q in range(seg): u = q/seg; a, b = V[deep[i, rows]], V[deep[(i+1) % na, rows]]; V.append(tuple(a[c]*(1-u)+b[c]*u for c in range(3))); lo.append(len(V)-1)
    prof = [(RO(z1+.30), z1+.30), (RO(z1+.42)+.03, z1+.42)]+[(RO(z)+.03, z) for z in np.linspace(z1+.8, HG-.16, 7)]+[(RO(HG)-.02, HG-.05), (RO(HG)-.10, HG), (RO(HG)-.20, HG-.02), (RO(HG)-.27, HG-.10)]
    R_ = [lo]+[ring(r, z, n) for r, z in prof]; stitch = lambda a, b, k, s=True: [f((a[q], a[(q+1) % len(a)], b[(q+1) % len(b)], b[q]), k, s) for q in range(len(a))]
    stitch(R_[0], R_[1], 1, False); [stitch(R_[i], R_[i+1], 0) for i in range(1, len(R_)-1)]
    ri = lambda z: RO(z)-.50+.23*smooth((z-5.2)/2.6); zb = 1.55; dry = [ring(ri(z), z, n) for z in np.linspace(HG-.45, water, 6)]; stitch(R_[-1], dry[0], 2); [stitch(dry[i], dry[i+1], 2) for i in range(5)]
    wet = [ring(ri(z), z, n) for z in np.linspace(water, zb+.7, 7)[1:]]+[ring(ri(zb+.7)-.7+.7*math.cos(a), zb+.7-.7*math.sin(a), n) for a in np.linspace(0, math.pi/2, 6)[1:]]; wet = [dry[-1]]+wet; [stitch(wet[i], wet[i+1], 3) for i in range(len(wet)-1)]; c = P(0, 0, zb); [f((wet[-1][q], wet[-1][(q+1) % n], c), 3, True) for q in range(n)]
    if water < HG-.6: w = ring(ri(water), water+.07, n); w2 = ring(ri(water)-.16, water, n); stitch(w, w2, 4); c = P(0, 0, water); [f((w2[q], w2[(q+1) % n], c), 4, True) for q in range(n)]
    b0 = [deep[i, 0] for i in range(na)]; b1 = [P(RO(.40), A[i], .40) for i in range(na)]; b2 = [P(RO(0)-.05, A[i], .0) for i in range(na)]; b3 = [P(RO(0)-.45, A[i], .0 if i % 2 else .02) for i in range(na)]; b4 = [P(2.35, A[i], .10 if i % 2 else .62) for i in range(na)]; c = P(0, 0, .30)
    for x, y, k in ((b1, b0, 1), (b2, b1, 0), (b3, b2, 5), (b4, b3, 5)): stitch(x, y, k, False)
    [f((b4[(i+1) % na], b4[i], c), 5) for i in range(na)]
    return np.array(V), F, np.array(K), np.array(S)
TINT = {0: '#3A72FF', 1: '#7FA8FF', 2: '#FFFFFF', 3: '#FFFFFF', 4: '#FFFFFF', 5: '#C4D8FF'}; IOR = {0: 1.52, 1: 1.52, 2: 1.52, 3: 1.143, 4: 1.333, 5: 1.52}
def glass_mats():
    M = []
    for k in range(6):
        m = principled('c-glass%d' % k, TINT[k], rough=0., trans=1., ior=IOR[k], spec=.5); M.append(m)
    return M
_CACHE = {}
def tumbler(loc=(0, 0, 0), parent=None, name='tumbler', water=WATER, rot=0., bright=1.):
    """The blue glass. It throws no plain shadow: throw() lays the traced light on the table."""
    key = ('t', water); me = _CACHE.get(key)
    try: me and me.name
    except ReferenceError: me = None
    if me is None:
        V, F, K, S = tumbler_mesh(water); o = mesh_obj(name, V, F, glass_mats(), False); o.data.polygons.foreach_set('material_index', K); o.data.polygons.foreach_set('use_smooth', S); _CACHE[key] = o.data
    else: o = link(bpy.data.objects.new(name, me))
    o.parent = parent; o.location = loc; o.rotation_euler = (0, 0, rot); o.visible_shadow = False; return o
def tri(F): return [(q[0], q[i], q[i+1]) for q in F for i in range(1, len(q)-1)], [i for i, q in enumerate(F) for _ in range(len(q)-2)]
def throw(s, loc=(0, 0, 0), water=WATER, lift=0., z=.10, k=1.7, name='throw'):
    """The light and shadow that the sun s throws through a glass standing at loc: a sheet close above the table that only shadow rays see."""
    d = Vector(s['dir']); el = round(math.degrees(math.asin(-d.z)), 1); V, F, K, S = tumbler_mesh(water); T, ix = tri(F); a, box = light_map(V, T, [IOR[K[i]] for i in ix], [lin(TINT[K[i]]) for i in ix], el, key='w%gb' % water, lift=lift)
    if k != 1: a = np.where(a > 1, 1+(a-1)*k, a)
    h, w = a.shape[:2]; im = bpy.data.images.new('c-light', w, h, alpha=False, float_buffer=True, is_data=True); q = np.ones((h, w, 4), np.float32); q[..., :3] = a; q[[0, -1]] = 1; q[:, [0, -1]] = 1; im.pixels.foreach_set(q.ravel()); im.update(); m = bpy.data.materials.new('c-throw'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K_ = nt.nodes.new, nt.links.new; t, b, o_ = N('ShaderNodeTexImage'), N('ShaderNodeBsdfTransparent'), N('ShaderNodeOutputMaterial'); t.image = im; t.extension = 'EXTEND'; K_(t.outputs[0], b.inputs[0]); K_(b.outputs[0], o_.inputs[0])
    x0, y0, x1, y1 = box; off = z/math.tan(math.radians(el)); o = mesh_obj(name, [(x0-off, y0, z), (x1-off, y0, z), (x1-off, y1, z), (x0-off, y1, z)], [(0, 1, 2, 3)], m, False); u = o.data.uv_layers.new(name='uv'); u.data.foreach_set('uv', np.array([0, 0, 1, 0, 1, 1, 0, 1], np.float32)); shade_only(o); o.location = loc; o.rotation_euler = (0, 0, math.atan2(d.y, d.x)); return o
def deep_rays(n=9, t=9):
    """Rays may go through front and back of the glass."""
    c = bpy.context.scene.cycles; c.max_bounces = n; c.transmission_bounces = t; c.glossy_bounces = 4; c.transparent_max_bounces = 12
# ------------------------------------------------------------------ linen
def linen(name='c-linen', hex_='#FBFAF7', low='#EFEDE8', weave_=1., crease=0., wrinkle=1., through=0.):
    """Heavy white table linen: threads, soft wrinkles, and the sharp folds of the cupboard every `crease` cm."""
    m, k = fresh(name, hex_, rough=.82, spec=.16, sheen=.18, sheen_tint='#FFFFFF')
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; sp = N('ShaderNodeSeparateXYZ'); K_(P, sp.inputs[0]); x, y = sp.outputs[0], sp.outputs[1]; fr = 2*math.pi/.11
    th = M('MULTIPLY', M('SINE', M('MULTIPLY', x, fr)), M('SINE', M('MULTIPLY', y, fr))); slub = M('ADD', noise(mapping(P, (.35, 9., 1.)), 1., 3, .6), noise(mapping(P, (9., .35, 1.)), 1., 3, .6)); h = M('MULTIPLY', M('ADD', M('MULTIPLY', th, .30), M('MULTIPLY', slub, .55)), .035*weave_)
    if wrinkle: h = M('ADD', h, M('MULTIPLY', noise(P, .055, 4, .55, .8), 1.5*wrinkle))
    if crease:
        for c in (x, y): q = M('ABSOLUTE', M('SUBTRACT', M('PINGPONG', M('ADD', c, crease*.37), crease), crease*.5)); h = M('ADD', h, M('MULTIPLY', rng(q, 0, .55, 1, 0, True), .085)); h = M('ADD', h, M('MULTIPLY', rng(q, 0, 7., 1, 0, True), .22))
    K_(mix_(rng(slub, .75, 1.25, 0, 1, True), low, hex_), b.inputs['Base Color']); K_(bump(h, 1., 1.), b.inputs['Normal'])
    if through:
        nt = m.node_tree; o = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); tr, mx = N('ShaderNodeBsdfTranslucent'), N('ShaderNodeMixShader'); tr.inputs[0].default_value = (*lin(hex_), 1); mx.inputs[0].default_value = through; K_(b.outputs[0], mx.inputs[1]); K_(tr.outputs[0], mx.inputs[2]); K_(mx.outputs[0], o.inputs['Surface'])
    return m
def round_cloth(R, drop, mat, waves=13, amp=3.2, seg=520, parent=None, seed=1, name='cloth'):
    """A round table under its cloth: flat on top, soft folds below the edge."""
    g = np.random.default_rng(seed); a = np.linspace(0, 2*math.pi, seg, endpoint=False); ph = g.uniform(0, 6.28, 4); w = .62*np.sin(waves*a+ph[0]+.8*np.sin(2*a+ph[1]))+.38*np.sin((waves+5)*a+ph[2]); w = np.sign(w)*np.abs(w)**.8; V, F = [(0, 0, 0)], []; S = [(R*u, 0., 0.) for u in (.25, .5, .75, .92)]+[(R-1.2+1.2*math.sin(t), -1.2*(1-math.cos(t)), .02*t) for t in np.linspace(0, math.pi/2, 7)]+[(R+.02*d, -d, smooth(d/22.)) for d in np.linspace(3, drop, 16)]
    for r, z, k in S: rr = r+k*amp*(w+.25)*(.55+.45*(-z/drop)); V += list(zip(rr*np.cos(a), rr*np.sin(a), np.full(seg, z)))
    F += [(0, 1+i, 1+(i+1) % seg) for i in range(seg)]; F += [(1+j*seg+i, 1+(j+1)*seg+i, 1+(j+1)*seg+(i+1) % seg, 1+j*seg+(i+1) % seg) for j in range(len(S)-1) for i in range(seg)]; return mesh_obj(name, V, F, mat, True, parent)
def long_cloth(W, y0, y1, drop, mat, name='cloth', step=2.5, amp=2.6, seed=2, end=True, z=0.):
    """A long table under its cloth, along y, from y0 to y1; folds hang at both sides (and at the far end)."""
    g = np.random.default_rng(seed); ph = g.uniform(0, 6.28, 6); prof = [(-W/2+1.-1.*math.sin(t), -1.*(1-math.cos(t)), 0) for t in np.linspace(math.pi/2, 0, 6)]; side = [(-W/2-.02*d, -d, smooth(d/20.)) for d in np.linspace(drop, 3, 12)]; L_ = side+prof+[(-W/2*u, 0, 0) for u in (.8, .5, .2, 0, -.2, -.5, -.8)]; L_ = L_+[(-x, z_, k) for x, z_, k in (side+prof)[::-1]]; ys = np.arange(y0, y1+step/2, step); V, F = [], []; m = len(L_)
    for y in ys:
        for x, z_, k in L_: s = -1 if x < 0 else 1; f_ = math.sin(y*.36+ph[0]+s+.9*math.sin(y*.071+ph[1]))*.6+math.sin(y*.55+ph[2]+2*s)*.4; V.append((x+s*k*amp*(f_+.3)*(.5+.5*-z_/drop), y, z+z_))
    F = [(i*m+j, i*m+j+1, (i+1)*m+j+1, (i+1)*m+j) for i in range(len(ys)-1) for j in range(m-1)]
    if end:                                                                                    # the far end falls down too
        xs = np.linspace(-W/2, W/2, 60); b = len(V); ds = [0, .3, 1.]+list(np.linspace(3, drop, 10))
        for d in ds:
            for x in xs: V.append((x, y1+(.6 if d > .5 else 0)+smooth(d/20.)*amp*(math.sin(x*.4+ph[3])*.7+.3)*(.5+.5*d/drop), z-d))
        F += [(b+i*60+j, b+i*60+j+1, b+(i+1)*60+j+1, b+(i+1)*60+j) for i in range(len(ds)-1) for j in range(59)]
    return mesh_obj(name, V, F, mat, True)
def tent(w=11.5, h=14.5, a=13., parent=None, lines=("In", "good", "company."), size=2.15, x0=None, lead=1.12, th=.07, top=.80, mat=None):
    """A folded card on the table, its face towards -y. Words in indigo, printed."""
    root = empty('tent', (0, 0, 0), parent); pp = mat or paper('c-card', '#FFFFFF', '#F6F5F2', scale=1.4, rough=.8); ra = math.radians(a); ik = principled('c-ink', '#1B0850', rough=.5, spec=.3)
    for s in (1, -1):
        o = empty('leaf', (0, 0, h*math.cos(ra)), root); o.rotation_euler = (ra*(-1 if s > 0 else 1), 0, 0); rbox('card', w, th, h, .03, pp, 2, (0, 0, -h/2), o)
        if s > 0:
            for i, l in enumerate(lines): t = text(l, size/TYPE_K, ik, ((x0 if x0 is not None else -w/2+1.0), -th/2-.012, -h*(1-top)-size*lead*i*1.0), (math.pi/2, 0, 0), 'AnekLatin-ExpandedExtraBold', .006, 'LEFT', o); t.data.align_y = 'TOP_BASELINE'
    return root
# ------------------------------------------------------------------ a chair of bent wood
def chair(loc, face, seat='#1C55EE', wood=None, parent=None):
    """A bentwood chair: hoop back, round cushion in blue. face: direction (degrees) in which one sits."""
    root = empty('chair', loc, parent); root.rotation_euler = (0, 0, math.radians(face-90)); w = wood or walnut('c-bent', '#6B3F23', '#371C0E', axis=2, rough=.28); hs = 46.
    T = [(tube_mesh(P, r, 18, 5)) for P, r in ((bez((-18, -17, 0), (-17.5, -17.5, hs), (-18, -21, 70), (-13, -23.5, 86), (0, -24.6, 90), (13, -23.5, 86), (18, -21, 70), (17.5, -17.5, hs), (18, -17, 0), n=14), 1.45), (bez((-12, -18.6, hs+2), (-12, -21, 66), (-8, -22.8, 78), (0, -23.4, 81.5), (8, -22.8, 78), (12, -21, 66), (12, -18.6, hs+2), n=12), 1.0), ([(-17, 17, 0), (-15.5, 15, hs-1)], 1.5), ([(17, 17, 0), (15.5, 15, hs-1)], 1.5), ([(20.5*math.cos(t), 20.5*math.sin(t), hs-1.5) for t in np.linspace(0, 2*math.pi, 48)], 1.7))]
    merged('frame', [(v, f, 0) for v, f in T], [w], True, root); lathe('cushion', [(0, 4.6), (12, 4.4), (17, 3.6), (19.4, 2.0), (19.8, .6), (19.2, -.4), (0, -.6)], velvet('c-seat', seat, '#8FB4FF'), 64, root, (0, 0, hs)); return root
def window_card(loc, to, w=50., h=70., k=7., hex_='#FFF6EA', panes=(2, 3), gap=.12):
    """A bright window that only glass, water and silver can see: the highlight in every drop."""
    m = emission('c-window', hex_, k); V, F = [], []; nx, ny = panes; cw, ch = w/nx, h/ny
    for i in range(nx):
        for j in range(ny): b = len(V); x0, y0 = -w/2+i*cw, -h/2+j*ch; g = gap*min(cw, ch)/2; V += [(x0+g, y0+g, 0), (x0+cw-g, y0+g, 0), (x0+cw-g, y0+ch-g, 0), (x0+g, y0+ch-g, 0)]; F.append((b, b+1, b+2, b+3))
    o = mesh_obj('window-card', V, F, m, False); o.location = loc; aim(o, to); o.visible_camera = o.visible_diffuse = o.visible_shadow = False; return o
def ring_of_light(FR, z_of, k_of, hex_='#BFD6FF'):
    """A ring of light that runs through the cut glass: a band at height z_of(f), strength k_of(f). For all glasses of the scene."""
    for i in (0, 1, 5):
        m = principled('c-glass%d' % i, TINT[i], rough=0., trans=1., ior=IOR[i], spec=.5); nt = m.node_tree; b = nodes(m); N, K = nt.nodes.new, nt.links.new; tc, sp = N('ShaderNodeTexCoord'), N('ShaderNodeSeparateXYZ'); K(tc.outputs['Object'], sp.inputs[0]); v = []
        for fn in (z_of, k_of): n = N('ShaderNodeValue'); bake_value(nt, n.outputs[0].path_from_id('default_value'), FR, [float(fn(f)) for f in FR]); v.append(n.outputs[0])
        def M(op, a, c=None):
            q = N('ShaderNodeMath'); q.operation = op; K(a, q.inputs[0])
            if c is not None: K(c, q.inputs[1]) if hasattr(c, 'links') else setattr(q.inputs[1], 'default_value', c)
            return q.outputs[0]
        d = M('MULTIPLY', M('SUBTRACT', sp.outputs[2], v[0]), 1.5); e = M('MULTIPLY', M('EXPONENT', M('MULTIPLY', M('MULTIPLY', d, d), -1.)), v[1]); b.inputs['Emission Color'].default_value = (*lin(hex_), 1); K(e, b.inputs['Emission Strength'])
def water_mat(name='c-water', hex_='#F2F8FF'): return principled(name, hex_, rough=0., trans=1., ior=1.333, spec=.5)
def lime(parent=None, R=2.35, th=.42):
    """A slice of lime: real segments, pith, zest."""
    w = 512; y, x = np.mgrid[0:w, 0:w]; x, y = (x+.5)/w*2-1, (y+.5)/w*2-1; r, a = np.hypot(x, y), np.arctan2(y, x); g = np.random.default_rng(2); q = a/(2*math.pi)*9; e = np.abs(q-np.round(q))*2*math.pi/9*r; from scipy.ndimage import gaussian_filter as gf; n = gf(g.normal(0, 1, (w, w)), 1.2)*2.2; c = np.cos(a*46+3*np.sin(r*9))*.5+.5; flesh = np.array(lin('#A9CF3A'))*(.75+.35*c+.12*n)[..., None]; pith = np.array(lin('#F1F6D8')); zest = np.array(lin('#3F8F1E')); k = np.clip((e-.022)/.02, 0, 1)*np.clip((.84-r)/.02, 0, 1)*np.clip((r-.07)/.03, 0, 1); im = pith*(1-k[..., None])+flesh*k[..., None]; z = np.clip((r-.945)/.02, 0, 1)[..., None]; im = np.clip(im*(1-z)+zest*z, 0, 1)
    I = bpy.data.images.new('lime', w, w, alpha=False, float_buffer=True, is_data=True); p = np.ones((w, w, 4), np.float32); p[..., :3] = im; I.pixels.foreach_set(p.ravel()); I.update(); m = principled('c-lime', '#FFFFFF', rough=.16, spec=.5, coat=.6, sss=.35, sss_radius=(.6, .8, .2)); nt = m.node_tree; b = nodes(m); t = nt.nodes.new('ShaderNodeTexImage'); t.image = I; nt.links.new(t.outputs[0], b.inputs['Base Color'])
    A = np.linspace(0, 2*math.pi, 72, endpoint=False); P = [(R-.07, 0), (R, .08), (R, th-.08), (R-.07, th)]; V = [(rr*math.cos(t_), rr*math.sin(t_), z_-th/2) for rr, z_ in P for t_ in A]; F = [(j*72+i, j*72+(i+1) % 72, (j+1)*72+(i+1) % 72, (j+1)*72+i) for j in range(3) for i in range(72)]+[tuple(range(72))[::-1], tuple(range(216, 288))]; o = mesh_obj('lime', V, F, m, False, parent); me = o.data; u = me.uv_layers.new(name='uv'); co = np.array([[v.co.x/R*.5+.5, v.co.y/R*.5+.5] for v in me.vertices]); u.data.foreach_set('uv', co[[l.vertex_index for l in me.loops]].ravel().astype(np.float32)); return o
def mint(size=2.4, seed=0, parent=None):
    """One mint leaf: toothed edge, ribs, a little curl."""
    m, k = fresh('c-mint', '#2F7A34', rough=.42, spec=.45, sss=.15)
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; K_(mix_(rng(noise(N('ShaderNodeTexCoord').outputs['Object'], 2.6, 4, .6), .35, .7, 0, 1, True), '#1F6428', '#58A845'), b.inputs['Base Color'])
    nu, nv = 40, 17; V = []; g = np.random.default_rng(seed)
    for i in range(nu):
        u = i/(nu-1); w = .36*math.sin(math.pi*u**.8)**.8*(1+.07*(((i*.33) % 1)-.5)*2)
        for j in range(nv): v = (j/(nv-1)-.5)*2; rib = .035*abs(math.sin((u*8+abs(v)*1.6)*math.pi))**.6; V.append(((u-.5)*size, v*w*size, size*(.10*math.sin(u*3+seed)-.16*(u-.5)**2+.10*v*v-rib+.03*(1-min(1, abs(v)*7))*-1)))
    return mesh_obj('mint', V, [(i*nv+j, (i+1)*nv+j, (i+1)*nv+j+1, i*nv+j+1) for i in range(nu-1) for j in range(nv-1)], m, True, parent)
# ------------------------------------------------------------------ silver, china, bread
def loft(S, n=20, sq=.72):
    """A bar through sections (x, y, z, half width, half height), its cross-section a soft rectangle."""
    a = np.linspace(0, 2*math.pi, n, endpoint=False); c, s = np.cos(a), np.sin(a); ex, ez = np.sign(c)*np.abs(c)**sq, np.sign(s)*np.abs(s)**sq; V = []; F = []
    for x, y, z, w, h in S: V += [(x+w*p, y, z+h*q) for p, q in zip(ex, ez)]
    F = [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(len(S)-1) for j in range(n)]+[tuple(range(n))[::-1], tuple(range((len(S)-1)*n, len(S)*n))]; return np.array(V), F
def silver_mat(): return anodised('c-silver', '#E9EBF0', rough=.10, wear=.05, scale=.7, metal=1., streak=(1, 1, 1), bump=.008)
def silver(kind):
    """Fork, knife or spoon lying along y, handle towards -y, 20 cm. One mesh, to be instanced."""
    key = 'silver-'+kind; me = _CACHE.get(key)
    try: me and me.name; ok = me is not None
    except ReferenceError: ok = False
    if ok: return me
    han = [(0, y, .32+.10*math.sin((y+10)*.32), w, h) for y, w, h in ((-10.4, .10, .06), (-10.3, .55, .10), (-9.8, .85, .13), (-8.6, .86, .15), (-6., .58, .17), (-2.5, .36, .19), (1., .28, .20), (3., .27, .19))]; P = []
    if kind == 'knife': P.append((*loft(han[:-1]+[(0, 1.8, .34, .42, .20), (0, 2.2, .34, .95, .10), (.0, 6., .34, 1.0, .07), (-.1, 9., .34, .85, .06), (-.35, 10.6, .34, .5, .05), (-.7, 11.4, .34, .10, .04)]), 0))
    elif kind == 'fork':
        P.append((*loft(han+[(0, 4., .42, .5, .15), (0, 5., .55, 1.05, .12), (0, 6.1, .62, 1.24, .10), (0, 6.6, .62, 1.24, .09)]), 0))
        for i in range(4): x = -1.02+.68*i; P.append((*loft([(x, 6.3, .62, .21, .09), (x, 8., .66, .19, .09), (x, 9.8, .86, .16, .08), (x, 10.9, 1.10, .06, .04)], 12), 0))
    else:
        nu, nv = 22, 15; V = []; F = []
        for sg in (0, 1):
            b = len(V)
            for i in range(nu):
                u = i/(nu-1); y = 3.6+u*7.; w = 2.0*math.sin(math.pi*min(1, max(0, u))**.86)**.62
                for j in range(nv): v = (j/(nv-1)-.5)*2; d = math.sqrt(max(0, 1-v*v))*math.sin(math.pi*u)**.6; V.append((v*w, y, .95-.62*d-.10*sg))
            F += [((b+i*nv+j, b+(i+1)*nv+j, b+(i+1)*nv+j+1, b+i*nv+j+1) if not sg else (b+i*nv+j, b+i*nv+j+1, b+(i+1)*nv+j+1, b+(i+1)*nv+j)) for i in range(nu-1) for j in range(nv-1)]
        P.append((*loft(han+[(0, 4.2, .70, .34, .16)]), 0)); P.append((np.array(V), F, 0))
    o = merged(key, P, [silver_mat()], True); _CACHE[key] = o.data; bpy.data.objects.remove(o); return _CACHE[key]
def put(me, M=None, name='i', parent=None):
    o = link(bpy.data.objects.new(name, me), parent)
    if M is not None: o.matrix_basis = M
    return o
def plate_(R=14., rim='#1C55EE', name='plate'):
    """White china with a wide rim and one thin blue line."""
    key = 'plate%g%s' % (R, rim); me = _CACHE.get(key)
    try:
        if me and me.name: return me
    except ReferenceError: pass
    w = principled('c-china', '#FDFDFC', rough=.09, coat=.8, coat_rough=.03, spec=.5); b = principled('c-line'+rim, rim, rough=.12, coat=.8, coat_rough=.03); k = R/14.; prof = [(0, .55), (7.6, .55), (8.6, .68), (9.3, 1.05), (9.9, 1.30), (12.9, 1.72), (13.05, 1.75), (13.45, 1.82), (13.6, 1.84), (13.95, 1.86), (14., 1.76), (13.7, 1.62), (9.7, 1.0), (8.2, .25), (8.0, 0), (7.4, 0), (7.3, .25), (0, .25)]; o = lathe('plate', [(r*k, z*k) for r, z in prof], [w, b], 96); m = len(prof)-1; o.data.polygons.foreach_set('material_index', [1 if i % m == 6 else 0 for i in range(len(o.data.polygons))]); me = o.data; bpy.data.objects.remove(o); _CACHE[key] = me; return me
def crust(name='c-crust'):
    m, k = fresh(name, '#C07A34', rough=.55, spec=.3)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; sp = N('ShaderNodeSeparateXYZ'); K_(N('ShaderNodeNewGeometry').outputs['Normal'], sp.inputs[0]); n1, n2 = noise(P, .5, 5, .6), noise(P, 5., 5, .7); at_ = attr('open'); c = mix_(rng(M('ADD', n1, M('MULTIPLY', sp.outputs[2], .25)), .35, .85, 0, 1, True), '#D2A063', '#8A4E22'); c = mix_(rng(n2, .56, .74, 0, .85, True), c, '#F6EAD4'); K_(mix_(at_, c, '#F3D9A6'), b.inputs['Base Color']); K_(bump(M('ADD', M('MULTIPLY', n2, .5), n1), .55, .12), b.inputs['Normal']); return m
def roll_(seed=1, L=1.35, R=3.4):
    """A crusty bread roll, scored along the top."""
    from mathutils import noise as mn
    nu, nv = 60, 72; V, F, O = [], [], []
    for i in range(nu):
        th = math.pi*(i+.5)/nu
        for j in range(nv):
            a = 2*math.pi*j/nv; d = np.array([math.sin(th)*math.cos(a), math.sin(th)*math.sin(a), math.cos(th)]); n = mn.fractal(Vector(d*1.6+seed*7.), .9, 2., 4); r = R*(1+.10*n); x, y, z = d[0]*r*L, d[1]*r, d[2]*r*.74; cut = math.exp(-((y+.10*x-.2*math.sin(x))/.42)**2)*(z > 0)*smooth((3.4-abs(x))/1.6); z += .55*(abs(y) < 1.6)*(1-cut)*math.exp(-(y/1.1)**2)*(z > 0)-.42*cut; V.append((x, y, max(z, -R*.55)+R*.55)); O.append(cut)
    F = [(i*nv+j, (i+1)*nv+j, (i+1)*nv+(j+1) % nv, i*nv+(j+1) % nv) for i in range(nu-1) for j in range(nv)]+[tuple(range(nv)), tuple(range((nu-1)*nv, nu*nv))[::-1]]; o = mesh_obj('roll', V, F, crust(), True); at_ = o.data.attributes.new('open', 'FLOAT', 'POINT'); at_.data.foreach_set('value', np.array(O, np.float32)); me = o.data; bpy.data.objects.remove(o); return me
def napkin_(hex_='#1F5BEA', W=9.5, L=15.):
    """A napkin folded in three, soft at the folds, lying on a plate."""
    me = _CACHE.get('nap'+hex_)
    try:
        if me and me.name: return me
    except ReferenceError: pass
    P = []; m = linen('c-nap'+hex_, hex_, '#1A4FD6' if hex_ != '#FFFFFF' else '#EFEDE8', wrinkle=.35)
    for k, (w, l, z, s) in enumerate(((W, L, .0, 0), (W-.5, L-.3, .55, .3), (W-1.1, L-.6, 1.1, -.2))):
        nx, ny = 26, 40; V = []; F = []
        for lay in (0, 1):
            for i in range(nx):
                for j in range(ny): x, y = (i/(nx-1)-.5)*w+s, (j/(ny-1)-.5)*l; e = min(1, (w/2-abs(x-s))/.5); V.append((x, y, z+.06+lay*.46*math.sqrt(max(0, 1-(1-e)**2))*(1+.10*math.sin(y*.7+k))+.05*math.sin(x*.8+y*.35+k)))
        g = lambda lay, i, j: (lay*nx+i)*ny+j
        for i in range(nx-1):
            for j in range(ny-1): F += [(g(1, i, j), g(1, i+1, j), g(1, i+1, j+1), g(1, i, j+1)), (g(0, i, j), g(0, i, j+1), g(0, i+1, j+1), g(0, i+1, j))]
        for i in range(nx-1): F += [(g(0, i, 0), g(0, i+1, 0), g(1, i+1, 0), g(1, i, 0)), (g(0, i+1, ny-1), g(0, i, ny-1), g(1, i, ny-1), g(1, i+1, ny-1))]
        P.append((np.array(V), F, 0))
    o = merged('napkin', P, [m], True); me = o.data; bpy.data.objects.remove(o); _CACHE['nap'+hex_] = me; return me
def jug_(hex_='#1C55EE'):
    """A big glazed jug, white inside. Its lip points to +x, the handle to -x. 24 cm."""
    gl = principled('c-glaze', hex_, rough=.10, coat=1., coat_rough=.02, spec=.5); wh = principled('c-inner', '#FFFFFF', rough=.2, coat=.5); seg = 96; prof = [(0, .3), (5.2, .3), (5.5, 0), (6.2, .1), (6.8, .8), (8.2, 4.5), (8.6, 8.), (8.0, 12.), (6.4, 16.), (5.5, 19.), (5.6, 21.5), (6.3, 24.), (6.2, 24.25), (5.9, 24.2), (5.2, 21.5), (5.1, 19.), (6.0, 16.), (7.6, 12.), (8.1, 8.), (6., 2.), (0, 1.6)]; V, F, m = [], [], len(prof)
    for k in range(seg):
        a = 2*math.pi*k/seg; d = math.exp(-(((a+math.pi) % (2*math.pi)-math.pi)/.36)**2)
        for r, z in prof: q = smooth((z-18.5)/5.5)*d; V.append(((r+2.6*q)*math.cos(a), (r+2.6*q)*math.sin(a)*(1-.25*q), z+.9*q))
    F = [(k*m+i, ((k+1) % seg)*m+i, ((k+1) % seg)*m+i+1, k*m+i+1) for k in range(seg) for i in range(m-1)]; MI = [0 if i < 12 else 1 for k in range(seg) for i in range(m-1)]; hv, hf = tube_mesh(bez((-5.4, 0, 22), (-9.5, 0, 23), (-13., 0, 18.5), (-12., 0, 12), (-8.2, 0, 7.5), n=14), .95, 20, 5); b = len(V); V += [tuple(p) for p in hv]; F += [tuple(i+b for i in q) for q in hf]; MI += [0]*len(hf); o = mesh_obj('jug', V, F, [gl, wh], True); o.data.polygons.foreach_set('material_index', MI); return o
def stream(FR, way, r, mat, name='pour', seg=14):
    """Pouring water: way(f) -> points; r: radius at the lip, thinner as it falls, always a little alive."""
    S = []; n = 46
    for f in FR:
        P, u = along(way(f), .1); q = np.linspace(0, u[-1], n); C = np.stack([np.interp(q, u, P[:, i]) for i in range(3)], 1); T = np.gradient(C, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1), 1e-9)[:, None]; X = np.cross(T, [0, 1., 0]); X /= np.maximum(np.linalg.norm(X, axis=1), 1e-9)[:, None]; Y = np.cross(T, X); s = q/max(u[-1], 1e-6); w = r*(1-.45*s**.6)*(1+.14*np.sin(q*1.7-f*2.1)+.08*np.sin(q*3.9-f*3.3)); a = np.linspace(0, 2*math.pi, seg, endpoint=False); S.append((C[:, None]+(w[:, None]*np.cos(a)*(1+.25*np.sin(q*.9))[:, None])[..., None]*X[:, None]+(w[:, None]*np.sin(a))[..., None]*Y[:, None]).reshape(-1, 3))
    o = mesh_obj(name, S[0], [(i*seg+j, i*seg+(j+1) % seg, (i+1)*seg+(j+1) % seg, (i+1)*seg+j) for i in range(n-1) for j in range(seg)], mat, True); shape_anim(o, FR, S); o.visible_shadow = False; return o

def evening(top='#2B66EE', mid='#8DB6FF', low='#FFE2BC', k=.8, clouds=1.):
    """An evening sky: deep blue above, pale towards the land, thin clouds that still have the sun."""
    w = bpy.data.worlds.new('eve'); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; N, K = nt.nodes.new, nt.links.new; tc, sp, cr = N('ShaderNodeTexCoord'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeValToRGB'); K(tc.outputs['Generated'], sp.inputs[0]); K(sp.outputs[2], cr.inputs[0]); e = cr.color_ramp.elements; e[0].position, e[1].position = 0., .62; e[0].color, e[1].color = (*lin(low), 1), (*lin(top), 1); q = e.new(.16); q.color = (*lin(mid), 1); mp, nz, mr, mx = N('ShaderNodeMapping'), N('ShaderNodeTexNoise'), N('ShaderNodeMapRange'), N('ShaderNodeMix'); mx.data_type = 'RGBA'; mp.inputs['Scale'].default_value = (1.1, 1.1, 7.); mp.inputs['Rotation'].default_value = (.10, .16, .3); nz.inputs['Scale'].default_value = 2.2; nz.inputs['Detail'].default_value = 7; nz.inputs['Roughness'].default_value = .58; nz.inputs['Distortion'].default_value = .5; K(tc.outputs['Generated'], mp.inputs[0]); K(mp.outputs[0], nz.inputs['Vector']); mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs[1].default_value = .50; mr.inputs[2].default_value = .74; mr.inputs[4].default_value = .75*clouds; K(nz.outputs[0], mr.inputs[0]); K(mr.outputs[0], mx.inputs['Factor']); K(cr.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*lin('#FFF1DE'), 1); K(mx.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = k

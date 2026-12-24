"""Everything that stands on the stage of "The lamp.": fire in the scene, the brass lamp with its five wicks, silk, marigolds, matches, a candle, the lighter, the floor. 1 unit = 1 cm."""
from ten.kit import *
from ten.lamp import fire as FI
FLAME = '#FFAE45'; DEEP = '#0B2FA8'
# ------------------------------------------------------------------ fire in the scene
def light_picture(name, w, h): im = bpy.data.images.new(name, w, h, alpha=True, float_buffer=True, is_data=True); im.alpha_mode = 'CHANNEL_PACKED'; return im
def put_picture(im, a): im.pixels.foreach_set(np.ascontiguousarray(a[::-1], np.float32).ravel()); im.update()
def fire_mat(name, im, k=1.):
    """Gives its light and covers a little; casts none itself: a lamp beside it does that, without grain."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K_ = nt.nodes.new, nt.links.new; t = N('ShaderNodeTexImage'); t.image = im; t.extension = 'CLIP'; t.interpolation = 'Cubic'; e, tr, ad, o, iv = N('ShaderNodeEmission'), N('ShaderNodeBsdfTransparent'), N('ShaderNodeAddShader'), N('ShaderNodeOutputMaterial'), N('ShaderNodeMath'); iv.operation = 'SUBTRACT'; iv.inputs[0].default_value = 1.; K_(t.outputs[1], iv.inputs[1]); K_(iv.outputs[0], tr.inputs[0]); K_(t.outputs[0], e.inputs[0]); e.inputs[1].default_value = k; K_(e.outputs[0], ad.inputs[0]); K_(tr.outputs[0], ad.inputs[1]); K_(ad.outputs[0], o.inputs[0]); return m
def pane(name, w, h, foot, mat, parent=None):
    """An upright sheet for a picture: its foot (0..1 from below) lies in the origin, it looks along -y."""
    o = mesh_obj(name, [(-w/2, 0, -foot*h), (w/2, 0, -foot*h), (w/2, 0, (1-foot)*h), (-w/2, 0, (1-foot)*h)], [(0, 1, 2, 3)], mat, False, parent); u = o.data.uv_layers.new(name='uv'); u.data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1]); o.visible_shadow = o.visible_diffuse = False; return o
def upright(p, eye, tilt=0.):
    """Stands at p and turns about its own height towards the lens."""
    d = Vector(eye)-Vector(p); return Matrix.Translation(p) @ Matrix.Rotation(math.atan2(d.x, -d.y), 4, 'Z') @ Matrix.Rotation(math.radians(tilt), 4, 'Y')
class Flames:
    """Flames of a set: add(name, H cm, at(f) -> place, how(f) -> dict for fire.flame or None). Every frame gets its own picture. eye(f): where the lens is."""
    def __init__(s, F, eye): s.F, s.eye, s.L = list(F), eye, []
    def add(s, name, H, at_, how, px=448, k=1., lamp=1., seed=0., r=.7, up_=.42):
        im = light_picture(name, px, px); o = pane(name, H*FI.SPAN, H*FI.SPAN, FI.FOOT, fire_mat(name, im, k)); at_ = at_ if callable(at_) else (lambda f, p=at_: p); bake(o, s.F, [upright(at_(f), s.eye(f)) for f in s.F]); l = bpy.data.lights.new(name, 'POINT'); l.color = lin(FLAME); l.shadow_soft_size = r; q = link(bpy.data.objects.new(name+'-l', l)); q.visible_camera = q.visible_glossy = False; E, M = [], []
        for f in s.F:
            h = how(f); p = Vector(at_(f)); hh = 0 if not h else h.get('h', 1.); E.append(0. if not h else lamp*(hh**1.5)*h.get('power', 1.)*max(h.get('soot', 1.), .03)*(1+.10*FI.wob(0, f/24., seed, w=(3.1, 7.3, 11.)))); le = h.get('lean', 0.) if h else 0.; M.append(Matrix.Translation(p+Vector((0, 0, up_*H*max(hh, .2)*(1-.6*abs(le))))))
        bake(q, s.F, M); bake_value(l, 'energy', s.F, E); s.L.append((im, px, seed, how, o)); return o, q
    def each(s, f):
        for im, px, seed, how, o in s.L:
            h = how(f); o.hide_render = not h
            if h: put_picture(im, FI.flame(px, f/24., seed, **h))
def film_pane(name, A, W, H, foot, k=1., tint=(1, 1, 1)):
    """A run of pictures (n, h, w) of smoke, or (n, h, w, 4) of fire, on a pane. Returns the pane and show(i)."""
    h, w = A.shape[1:3]; im = light_picture(name, w, h); o = pane(name, W, H, foot, fire_mat(name, im, 1.))
    def show(i):
        i = int(i); o.hide_render = not 0 <= i < len(A)
        if o.hide_render: return
        a = A[i]
        if a.ndim == 2: a = np.dstack([a*k*tint[0], a*k*tint[1], a*k*tint[2], a*.75])
        put_picture(im, np.clip(a, 0, 40))
    return o, show
SMOKE = (.40, .58, 1.)
def vtube(name, P, r, mat, seg=16, cap=4, parent=None):
    """A tube whose thickness changes along the way."""
    P, r = np.asarray(P, float), np.asarray(r, float); R = float(r.mean())*.5; V, F = tube_mesh(P, R, seg, cap); V = np.array(V); n = len(P)
    for i in range(n+2*cap): k = min(max(i-cap, 0), n-1); V[i*seg:(i+1)*seg] = P[k]+(V[i*seg:(i+1)*seg]-P[k])*r[k]/R
    V[-2], V[-1] = P[0]+(V[-2]-P[0])*r[0]/R, P[-1]+(V[-1]-P[-1])*r[-1]/R; return mesh_obj(name, V, F, mat, True, parent)
# ------------------------------------------------------------------ metal, cloth, flowers
def old_brass(name='p-brass', hex_='#D79B3C', rough=.17, low='#6E4313', s=1.):
    """Turned brass that is polished before every opening: fine rings from the lathe, brown where the cloth does not reach (attribute 'cav'), fingerprints, a film of oil."""
    m, k = fresh(name, hex_, metal=1., rough=rough)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; a = N('ShaderNodeAttribute'); a.attribute_name = 'cav'; cav = a.outputs['Fac']; big = noise(P, .16*s, 6, .62); hand = noise(P, .55*s, 7, .66, 1.2); fine = noise(P, 9.*s, 4, .7); ring = noise(mapping(P, (.02, .02, 7.*s)), 1., 4, .7); d = M('MULTIPLY', cav, rng(fine, .25, .7, .55, 1., True))
    K_(mix_(d, mix_(rng(big, .38, .68, 0, .38, True), hex_, '#B8742A'), low), b.inputs['Base Color']); K_(M('ADD', M('ADD', rng(hand, .42, .66, rough-.08, rough+.17), M('MULTIPLY', d, .30)), M('MULTIPLY', rng(fine, .5, .75, 0, 1, True), .05)), b.inputs['Roughness']); K_(bump(M('ADD', M('MULTIPLY', ring, .55), M('ADD', M('MULTIPLY', hand, .35), M('MULTIPLY', fine, .10))), .11, .035/s), b.inputs['Normal']); return m
def turned(name, prof, mat, seg=128, parent=None, warp=None, r=.0):
    """A lathe with its hollows marked: 'cav' is 1 where the outline is a groove. warp(a, r, z) -> r, z bends it."""
    P = np.asarray(prof, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(len(P)*6, int(d[-1]/.28)); u = np.linspace(0, d[-1], n); u = np.unique(np.concatenate([u, d, d-.05, d+.05]).clip(0, d[-1])); Q = np.stack([np.interp(u, d, P[:, i]) for i in (0, 1)], 1); from scipy.ndimage import gaussian_filter1d as g1
    Q = np.stack([np.interp(np.linspace(0, d[-1], int(d[-1]/.13)), u, Q[:, i]) for i in (0, 1)], 1); Q = np.stack([g1(Q[:, i], 2.1, mode='nearest') for i in (0, 1)], 1); big = np.stack([g1(Q[:, i], 14, mode='nearest') for i in (0, 1)], 1); T = np.gradient(big, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]+1e-9; nrm = np.stack([T[:, 1], -T[:, 0]], 1); cav = np.clip(-((Q-big)*nrm).sum(1)/.35, 0, 1); a = np.linspace(0, 2*math.pi, seg, endpoint=False); m = len(Q); V = []
    for t in a:
        for x, z in Q: x, z = warp(t, x, z) if warp else (x, z); V.append((x*math.cos(t), x*math.sin(t), z))
    o = mesh_obj(name, V, [(k*m+i, ((k+1) % seg)*m+i, ((k+1) % seg)*m+i+1, k*m+i+1) for k in range(seg) for i in range(m-1)], mat, True, parent); at_ = o.data.attributes.new('cav', 'FLOAT', 'POINT'); at_.data.foreach_set('value', np.tile(cav, seg).astype(np.float32)); return o
def bead(r, z, h, n=7): t = np.linspace(-math.pi/2, math.pi/2, n); return [(r+h*.5*math.cos(a), z+h*.5+h*.5*math.sin(a)) for a in t]
WICKZ, WICKR, OILZ = 93.6, 16.1, 91.6; WA = [math.radians(-90+72*i) for i in range(5)]                          # where the five flames stand
def wick_at(i, r=WICKR, z=WICKZ): a = WA[i % 5]; return (r*math.cos(a), r*math.sin(a), z)
def samai(parent=None, charred=0.):
    """The lamp: a wide foot, a turned stem, a bowl with five lips, a finial. 1.2 m."""
    root = empty('samai', (0, 0, 0), parent); br = old_brass(); f = [(0, 0), (18.4, 0), (18.8, .5), (18.6, 1.2)]+bead(17.6, 1.4, 1.1)+[(16.6, 2.8), (15.2, 3.3), (14.6, 3.9)]+bead(13.8, 4.1, .8)+[(12.4, 5.3), (9.2, 6.6), (6.4, 8.4), (4.6, 10.8), (3.7, 12.6)]+bead(4.0, 12.9, 1.0)+[(3.2, 14.2), (2.7, 15.4), (3.3, 17.2), (4.5, 19.2), (4.9, 21.2), (4.4, 23.2), (3.1, 25.2)]+bead(3.2, 25.6, .7)+bead(3.5, 26.5, 1.1)+bead(3.1, 27.8, .7)+[(2.5, 29.), (2.2, 32), (2.05, 37), (2.1, 42), (2.4, 45.5)]+bead(2.7, 46., .7)+[(2.6, 47.), (3.5, 48.6), (4.1, 50.6), (3.6, 52.8), (2.6, 54.4)]+bead(2.7, 54.8, .7)+bead(3.0, 55.7, 1.)+bead(2.6, 56.9, .6)+[(2.1, 58), (1.95, 62), (1.95, 68), (2.2, 72.5)]+bead(2.5, 73., .6)+[(2.5, 74), (3.4, 75.6), (3.9, 77.3), (3.3, 79.2), (2.4, 80.4)]+bead(2.7, 80.8, .7)+[(2.5, 82.), (3.0, 83.4), (4.6, 84.8), (5.6, 85.7), (3.0, 87.)]
    turned('stem', f, br, 144, root)
    def lips(a, r, z):
        k = max(0., math.cos(2.5*(a-WA[0])) if False else 0.); q = min(abs((a-w+math.pi) % (2*math.pi)-math.pi) for w in WA); s = math.exp(-(q/.17)**2); u = clamp((r-8.)/6.4); return r*(1+.20*s*u**2.2), z-.42*s*u**3
    bowl = [(4.6, 84.8), (7.4, 85.6), (10.4, 87.2), (12.6, 89.4), (13.7, 91.8), (14.2, 93.1), (14.6, 93.35), (14.7, 93.65), (14.4, 93.85), (13.9, 93.7), (13.4, 93.1), (12.7, 91.8), (11.4, 89.9), (8.8, 88.3), (5.4, 87.6), (0, 87.4)]; turned('bowl', bowl, br, 300, root, lips)
    top = [(3.6, 87.4), (3.3, 88.6)]+bead(2.9, 89.2, .8)+[(2.2, 90.6), (1.8, 92.5), (1.7, 95), (1.9, 97.4)]+bead(2.2, 97.8, .7)+[(2.4, 98.8), (4.4, 99.7), (5.5, 100.5), (5.7, 100.9), (5.4, 101.2), (3.4, 101.5), (2.2, 102.1)]+bead(2.1, 102.4, .6)+[(1.8, 103.3), (2.6, 104.6), (3.2, 106.3), (3.0, 108.), (2.0, 109.4)]+bead(2.0, 109.7, .6)+bead(1.7, 110.5, .5)+[(1.3, 111.3), (1.7, 112.4), (1.9, 113.6), (1.55, 115.2), (.9, 117.2), (.35, 119.2), (.12, 120.2), (0, 120.4)]; turned('finial', top, br, 112, root)
    oil = principled('p-oil', '#6B3C06', rough=.02, spec=.6, coat=1., coat_rough=.01); g = 200; V = [(0, 0, OILZ)]
    for k in range(g): a = 2*math.pi*k/g; r, _ = lips(a, 12.9, 0); V.append((r*math.cos(a), r*math.sin(a), OILZ+.03))
    mesh_obj('oil', V, [(0, 1+k, 1+(k+1) % g) for k in range(g)], oil, True, root)
    for i in range(5): wick(root, i)
    return root
def cotton():
    m, k = fresh('p-cotton', '#F2EADB', rough=.9, sss=.3, sss_radius=(1, .7, .4))
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; K_(bump(noise(P, 14., 5, .7), .7, .03), b.inputs['Normal'])
    return m
def char_mat():
    m, k = fresh('p-char', '#0B0705', rough=.95)
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; K_(bump(noise(P, 9., 5, .7), .9, .05), b.inputs['Normal'])
    return m
def wick(root, i):
    """Twisted cotton that lies in its lip, the end dark from the last time."""
    a = WA[i]; g = np.random.default_rng(i); P = bez((6.5, 0, OILZ+.1), (9.5, .4*g.normal(), OILZ+.35), (13., 0, OILZ+.9), (15.2, 0, WICKZ-.25), (WICKR, 0, WICKZ+.10), n=12); R = Matrix.Rotation(a, 4, 'Z'); P = np.array([(R @ Vector(p))[:] for p in P]); u = np.linspace(0, 1, len(P)); r = .34*(1+.10*np.sin(u*46)); k = int(len(P)*.86); vtube('wick', P[:k+1], r[:k+1], cotton(), 16, 3, root); vtube('burnt', P[k:], r[k:]*.93, char_mat(), 14, 4, root)
def silk(w=900., h=420., y=95., z0=0., seed=3, name='p-silk', hex_='#0F4FDC', fold=5.2, pitch=17., n=(1000, 60), wind=None, F=None, gather=0.):
    """Heavy deep-blue silk that hangs in folds."""
    m, k = fresh(name, hex_, rough=.30, spec=.7, sheen=.45, sheen_tint='#86AEFF')
    if k:
        b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; b.inputs['Anisotropic'].default_value = .55; slub = noise(mapping(P, (.05, 1., 3.)), 1.2, 5, .7); K_(mix_(rng(slub, .35, .85, 0, .7, True), hex_, '#0C44C8'), b.inputs['Base Color']); K_(rng(noise(P, .06, 5, .6), .3, .7, .24, .38), b.inputs['Roughness']); K_(bump(M('ADD', slub, M('MULTIPLY', noise(P, .5, 4, .6), .5)), .07, .10), b.inputs['Normal'])
    nx, nz = n; x = np.linspace(-w/2, w/2, nx); z = np.linspace(0, h, nz); X, Z = np.meshgrid(x, z); g = np.random.default_rng(seed); ph = np.interp(x, np.linspace(-w/2, w/2, int(w/pitch)+2), np.cumsum(g.uniform(.55, 1.5, int(w/pitch)+2)))*2*math.pi*.5*1.; am = np.interp(x, np.linspace(-w/2, w/2, 40), g.uniform(.55, 1.35, 40)); s = np.sin(ph+.25*np.sin(Z*.013+ph*.31)); Y = fold*am*(np.sign(s)*np.abs(s)**.75)+1.2*np.sin(X*.04+Z*.02+seed)+.6*fold*np.sin(ph*.37+Z*.004); V = np.stack([X, y+Y, z0+Z], -1).reshape(-1, 3); return mesh_obj('silk', V, [(j*nx+i, j*nx+i+1, (j+1)*nx+i+1, (j+1)*nx+i) for j in range(nz-1) for i in range(nx-1)], m, True)
def petal_mat(name, hex_, deep, through=.35):
    m, k = fresh(name, hex_, rough=.62, spec=.25)
    if k:
        b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; a = N('ShaderNodeAttribute'); a.attribute_name = 'tip'; P = N('ShaderNodeTexCoord').outputs['Object']; c = mix_(M('MULTIPLY', a.outputs['Fac'], 1.), deep, hex_); K_(c, b.inputs['Base Color']); K_(bump(noise(P, 5., 3, .6), .25, .03), b.inputs['Normal']); nt = m.node_tree; o = next(q for q in nt.nodes if q.type == 'OUTPUT_MATERIAL'); tr, mx = N('ShaderNodeBsdfTranslucent'), N('ShaderNodeMixShader'); K_(c, tr.inputs[0]); mx.inputs[0].default_value = through; K_(b.outputs[0], mx.inputs[1]); K_(tr.outputs[0], mx.inputs[2]); K_(mx.outputs[0], o.inputs['Surface'])
    return m
def bloom_mesh(name, mat, R=2.5, rings=9, seed=1, frill=.35, width=.62, cup=.55, flat=.72, per=2.399, count=130, nu=5, nv=5, round_=0.):
    """A full flower: petals from the outside in, each one curled and frilled its own way."""
    g = np.random.default_rng(seed); V, F, T = [], [], []
    for q in range(count):
        u = (q+.5)/count; a = q*per; el = (1-u)**.62*0+u**.8*math.pi*.5; L_ = R*(.95-.42*u)*g.uniform(.9, 1.08); w = R*width*(1-.45*u)*g.uniform(.85, 1.15); c, s = math.cos(a), math.sin(a); ce, se = math.cos(el*.98), math.sin(el*.98); b = len(V); p1, p2 = g.uniform(0, 6.28, 2)
        for i in range(nu):
            x = i/(nu-1)
            for j in range(nv):
                y = (j/(nv-1)-.5)*2; ww = w*math.sin(math.pi*min(1, .16+.62*x))**.8*.5; out = L_*x*(1-round_*abs(y)**2.6*x); ww = ww if not round_ else w*.5*math.sin(math.pi*(.12+.46*x))**.7; up_ = cup*R*.30*(y*y)*x+frill*R*.10*x*x*math.sin(5.*y+p1)+frill*R*.07*x*x*math.sin(11*y+p2)-R*.16*x*x*(1-u); lx, ly, lz = out*ce-up_*se, y*ww, (out*se+up_*ce)*flat; V.append((lx*c-ly*s, lx*s+ly*c, lz)); T.append(clamp(x*1.2))
        F += [(b+i*nv+j, b+(i+1)*nv+j, b+(i+1)*nv+j+1, b+i*nv+j+1) for i in range(nu-1) for j in range(nv-1)]
    o = mesh_obj(name, V, F, mat, True); at_ = o.data.attributes.new('tip', 'FLOAT', 'POINT'); at_.data.foreach_set('value', np.array(T, np.float32)); return link_out(o)
def marigolds(**k): return [bloom_mesh('mari%d' % i, petal_mat('p-mari%d' % (i % 2), ('#FF9A0A', '#FFB91C')[i % 2], ('#C24A02', '#E07A06')[i % 2]), 2.6, seed=i+1, count=120, **k) for i in range(4)]
def pompons():
    """Marigolds for a string: full all round, a hundred and fifty ruffled petals each."""
    out = []
    for q in range(3):
        g = np.random.default_rng(70+q); V, F, T = [], [], []; n, nu, nv = 150, 4, 5
        for i in range(n):
            z = 1-2*(i+.5)/n; r = math.sqrt(1-z*z); a = i*2.39996; d = np.array([r*math.cos(a), r*math.sin(a), z]); d += g.normal(0, .10, 3); d /= np.linalg.norm(d); up_ = np.array([0, 0, 1.])*(1 if z >= 0 else -1); t = up_-d*(up_ @ d); t = t/(np.linalg.norm(t)+1e-6); w = np.cross(d, t); L_ = g.uniform(1.85, 2.25); p1, p2 = g.uniform(0, 6.28, 2); b = len(V)
            for j in range(nu):
                x = j/(nu-1); rr = L_*(.45+.55*x)
                for k in range(nv): y = (k/(nv-1)-.5)*2; ww = (.30+.42*x)*(1-.12*(x > .9)); V.append(d*(rr-.16*y*y*x+.10*x*math.sin(6*y+p1))+w*(y*ww)+t*(-.45*x*x+.16*x*math.sin(5*y+p2))); T.append(x)
            F += [(b+j*nv+k, b+(j+1)*nv+k, b+(j+1)*nv+k+1, b+j*nv+k+1) for j in range(nu-1) for k in range(nv-1)]
        o = mesh_obj('pompon', np.array(V)*np.array([1, 1, .86]), F, petal_mat('p-mari%d' % (q % 2), ('#FF9A0A', '#FFB91C')[q % 2], ('#C24A02', '#E07A06')[q % 2]), True); at_ = o.data.attributes.new('tip', 'FLOAT', 'POINT'); at_.data.foreach_set('value', np.clip(np.array(T, np.float32)*1.25, 0, 1)); out.append(link_out(o))
    return out
def strew(M_, P, parent=None, seed=5, size=(.85, 1.15), up=None):
    """Flowers at the points P, each looking its own way (up: list of directions)."""
    g = np.random.default_rng(seed); out = []
    for i, p in enumerate(P):
        o = link(bpy.data.objects.new('fl', M_[int(g.integers(len(M_)))]), parent); d = Vector(up[i]) if up is not None else Vector((g.normal(0, .5), g.normal(0, .5), 1)); o.matrix_basis = Matrix.Translation(p) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Rotation(g.uniform(0, 6.28), 4, 'Z') @ Matrix.Scale(g.uniform(*size), 4); out.append(o)
    return out
def foot_garland(M_, r=22.5):
    P, U = [], []
    for j, (rr, z, n) in enumerate(((r, 2.1, 30), (r+3.6, 1.9, 34), (r+1.7, 4.6, 31))):
        for i in range(n): a = 2*math.pi*(i+.37*j)/n; P.append((rr*math.cos(a), rr*math.sin(a), z)); U.append((math.cos(a)*(.9 if j < 2 else .3), math.sin(a)*(.9 if j < 2 else .3), .8))
    return strew(M_, P, seed=8, up=U)
def only(light, objs, name='only'):
    """This light reaches these things and nothing else, so it cannot be seen in the floor."""
    c = bpy.data.collections.new(name)
    def walk(o):
        if o.type == 'MESH' and o.name not in c.objects: c.objects.link(o)
        for k in o.children: walk(k)
    [walk(o) for o in objs]; light.light_linking.receiver_collection = c; light.visible_glossy = True
# ------------------------------------------------------------------ small things
def match_stick(burnt=0.):
    """A match along +z: its head at the origin, 4.6 cm of aspen below."""
    root = empty('match'); w, k = fresh('p-aspen', '#E3C08E', rough=.6, sss=.15)
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; g_ = noise(mapping(P, (26., 26., 1.6)), 1., 5, .7); K_(mix_(rng(g_, .35, .7, 0, 1, True), '#EBCB9C', '#B98C55'), b.inputs['Base Color']); K_(bump(g_, .5, .012), b.inputs['Normal'])
    s = rbox('stick', .215, .215, 4.7, .02, w, loc=(0, 0, -2.45), parent=root)
    def hm(name, hex_, low, rough):
        m, k = fresh(name, hex_, rough=rough, spec=.3)
        if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; n = noise(P, 11., 6, .72); K_(mix_(rng(n, .35, .66, 0, 1, True), low, hex_), b.inputs['Base Color']); K_(bump(n, .9, .05), b.inputs['Normal'])
        return m
    prof = [(0, .22), (.09, .20), (.155, .10), (.175, -.03), (.165, -.18), (.14, -.34), (.118, -.44)]; h1 = lathe('head', prof, hm('p-head', '#1E49C8', '#123099', .62), 48, root); h2 = lathe('coal', [(r*.86+.012*math.sin(z*40), z*.93) for r, z in prof], hm('p-coal', '#0C0807', '#241610', .95), 48, root); bs = rbox('burnt', .222, .222, 1.15, .02, hm('p-burnt', '#140C08', '#3A2110', .95), loc=(0, 0, -.72), parent=root); return root, h1, h2, bs
def match_box(root=None):
    """A box of matches, 5.4 x 3.6 x 1.5, its striking side looks to -y; middle of that side at the origin."""
    root = root or empty('box'); c = paper('p-boxcard', '#F4F2EA', '#E2DCCB', scale=2.2, rough=.8); bl = coat('p-boxblue', '#1C55EE', .45, .03, spec=.3); rbox('sleeve', 5.4, 3.6, 1.52, .035, bl, loc=(0, 1.8, 0), parent=root); st, k = fresh('p-strike', '#2A1712', rough=.95, spec=.2)
    if k:
        b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; v = N('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 9.; K_(P, v.inputs['Vector']); d = rng(v.outputs['Distance'], .12, .52, 1, 0, True); scr = noise(mapping(P, (.5, 1., 11.)), 1.4, 6, .74); K_(mix_(rng(scr, .52, .66, 0, 1, True), mix_(d, '#5A3A2C', '#1C0E0B'), '#A88468'), b.inputs['Base Color']); K_(bump(M('ADD', d, M('MULTIPLY', noise(P, 26., 4, .7), .5)), .9, .05), b.inputs['Normal'])
    mesh_obj('strip', [(-2.68, -.012, -.56), (2.68, -.012, -.56), (2.68, -.012, .56), (-2.68, -.012, .56)], [(0, 1, 2, 3)], st, False, root); rbox('tray', .06, 3.4, 1.36, .02, c, loc=(2.70, 1.8, 0), parent=root); return root
def candle():
    """A white candle in a brass holder with a ring to hold it. Wick tip in the origin."""
    root = empty('candle'); wx = principled('p-wax', '#F6F0E2', rough=.42, sss=.8, sss_radius=(1.6, .9, .45), spec=.45, coat=.2, coat_rough=.25); wx.node_tree.nodes; next(n for n in wx.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Subsurface Scale'].default_value = .6; g = np.random.default_rng(6); seg = 96; prof = [(0, -1.25), (.55, -1.22), (.92, -1.02), (1.08, -.86), (1.16, -.95), (1.18, -1.3), (1.18, -9.), (1.2, -15.5)]; prof = [(np.interp(u, range(8), [p[0] for p in prof]), np.interp(u, range(8), [p[1] for p in prof])) for u in np.linspace(0, 7, 71)]; V = []
    dr = [(g.uniform(0, 6.28), g.uniform(2., 9.), g.uniform(.10, .2)) for _ in range(9)]
    for k in range(seg):
        a = 2*math.pi*k/seg
        for r, z in prof:
            e = 0
            if z < -.9 and r > 1.:
                for a0, L_, w in dr: d = abs((a-a0+math.pi) % (2*math.pi)-math.pi); q = -1.-L_; e = max(e, .15*math.exp(-(d/w)**2)*(1 if z > q else math.exp(-((z-q)/.22)**2))*(1.5 if abs(z-q) < .4 else 1))
            zz = z+(.10*math.sin(a*2+1)+.06*math.sin(a*3) if -1.3 < z < -.8 and r > .9 else 0); V.append(((r+e)*math.cos(a), (r+e)*math.sin(a), zz))
    m = len(prof); mesh_obj('wax', V, [(k*m+i, ((k+1) % seg)*m+i, ((k+1) % seg)*m+i+1, k*m+i+1) for k in range(seg) for i in range(m-1)], wx, True, root); tube('cw', bez((0, 0, -1.4), (.02, 0, -.7), (.05, 0, -.2), (.16, 0, 0), n=8), .075, char_mat(), 12, 3, root); br = old_brass('p-brass2', '#D9A044', .15)
    turned('holder', [(0, -15.5), (1.25, -15.4), (1.28, -12.6)]+bead(1.42, -12.8, .5)+[(1.62, -12.9), (1.55, -13.4), (1.5, -15.2), (2.1, -15.8), (4.4, -16.1), (6.2, -15.7), (6.8, -15.1), (7.0, -15.2), (6.9, -15.6), (6.2, -16.4), (4., -16.9), (0, -17)], br, 128, root); tube('ringh', [(6.9+1.5*math.cos(a), 0, -15.9+1.5*math.sin(a)) for a in np.linspace(math.pi*.93, -math.pi*.93, 40)], .24, br, 16, 5, root); return root
def lighter():
    """A slim brass lighter, 1.7 x .95 x 5.6, standing; the flame's place is (0, 0, 6.35). Returns root, the lid's root, the wheel."""
    root = empty('lighter'); br, k = fresh('p-lighter', '#DDA648', metal=1., rough=.2)
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; l = noise(mapping(P, (.5, .5, 34.)), 1., 4, .7); h = noise(P, 1.1, 6, .66); scr = noise(mapping(P, (7., 7., .8)), 1.3, 8, .8, 1.); K_(M('ADD', rng(M('ADD', M('MULTIPLY', l, .5), M('MULTIPLY', h, .5)),   .30, .70, .15, .27), M('MULTIPLY', rng(scr, .64, .70, 0, 1, True), .10)), b.inputs['Roughness']); K_(bump(M('ADD', l, M('MULTIPLY', scr, .4)), .10, .01), b.inputs['Normal'])
    st = chrome('p-steel', '#C9CCD4', .16); dark = principled('p-dark', '#15100C', rough=.6); rbox('body', 1.7, .95, 4.1, .16, br, loc=(0, 0, 2.05), parent=root); rbox('seam', 1.6, .85, .3, .05, dark, loc=(0, 0, 4.1), parent=root); rbox('insert', 1.44, .72, .5, .06, st, loc=(0, 0, 4.35), parent=root); ch = rbox('chimney', .92, .6, 1.15, .1, st, loc=(.12, 0, 5.1), parent=root)
    for x in (-.22, .12, .46):
        for z in (4.95, 5.35): q = lathe('hole', [(0, 0), (.10, 0)], dark, 20, root); q.location = (x, -.304, z); q.rotation_euler = (math.pi/2, 0, 0)
    wh = knurl('wheel', .34, .34, st, n=26, rows=5, depth=.05, chamfer=.03, parent=root); wh.rotation_euler = (math.pi/2, 0, 0); wh.location = (-.56, .17, 5.0); tube('lw', [(.12, 0, 5.2), (.12, 0, 5.72)], .11, char_mat(), 12, 3, root); hg = empty('hinge', (.85, 0, 4.2), root); lid = rbox('lid', 1.7, .95, 1.75, .16, br, loc=(-.85, 0, .9), parent=hg); return root, hg, wh
FIREAT = (.12, 0, 5.72)
def chairs(FR, y0, lean=None, seat=None, rows=15, cols=20, x0=0., gap=54., deep=78., aisle=0., skip=None):
    """Three hundred folding chairs that look towards +y. lean(f, i, j): degrees forward; seat(f, i, j): degrees the seat is lifted."""
    from remember.hero import parts, pose; w, bl, wh, ft = coat('p-tube', '#F4F6FA', .28, .02, spec=.5), coat('p-seatb', '#1A55EA', .34, .03, spec=.5), coat('p-seatw', '#F1F4FA', .34, .03, spec=.5), principled('p-foot', '#10183A', rough=.6); P = parts()
    out = []; me = []; V = np.array(P[0][0]); al = math.atan2(25., -6.); mid = np.array([-15.5, 56.])+.62*np.array([-6., 25.]); pl = [((np.mean(V[list(f), 0])/22.6)**2+((np.mean(V[list(f), 2])-mid[1])/10.1)**2) < 1 for f in P[0][1]]
    for n, (V, F_, mi) in (('frame', P[0]), ('frameb', (P[0][0], P[0][1], [1 if q else m for q, m in zip(pl, P[0][2])])), ('legs', P[1]), ('seatb', P[2]), ('seatw', P[2])): o = mesh_obj(n, V, F_, (w, wh if n == 'seatw' else bl, ft, w)); o.data.polygons.foreach_set('material_index', mi); me.append(link_out(o))
    for i in range(rows):
        for j in range(cols):
            if skip and skip(i, j): continue
            x = x0+(j-(cols-1)/2)*gap+(aisle if j >= cols/2 else -aisle)/2+(hash1(i*20+j, 1)-.5)*3; y = y0-i*deep+(hash1(i*20+j, 2)-.5)*3; B = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians((hash1(i*20+j, 3)-.5)*4), 4, 'Z'); r = empty('chair'); L_ = [lean(f, i, j) if lean else 0. for f in FR]; bake(r, FR, [B @ pose(0., lean=math.radians(a))[0] for a in L_])
            for m in ((me[1], me[2], me[3]) if hash1(i*20+j, 9) < .62 else (me[0], me[2], me[4])):
                o = link(bpy.data.objects.new('c', m), r)
                if m in me[3:] and seat: bake(o, FR, [Matrix.Translation((0, -19., 45.)) @ Matrix.Rotation(math.radians(seat(f, i, j)), 4, 'X') @ Matrix.Translation((0, 19., -45.)) for f in FR])
            out.append(r)
    return out
def polished(name='p-floor', hex_='#0B2070', rough=.10):
    """The stage: dark-blue lacquer that mirrors, with the traces of rehearsals in it."""
    m, k = fresh(name, hex_, rough=rough, spec=.55, coat=.6, coat_rough=.04)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; n = noise(P, .02, 7, .64); s = noise(P, .5, 7, .7, 1.4); K_(rng(M('ADD', M('MULTIPLY', n, .5), M('MULTIPLY', s, .5)), .36, .66, rough-.05, rough+.14), b.inputs['Roughness']); K_(rng(n, .35, .68, .02, .14), b.inputs['Coat Roughness']); K_(mix_(rng(n, .35, .65, 0, 1, True), hex_, '#0E2B96'), b.inputs['Base Color']); K_(bump(noise(P, .035, 3, .5), .05, .35), b.inputs['Normal']); return m
def plane(name, x0, x1, y0, y1, z, mat): return mesh_obj(name, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(0, 1, 2, 3)], mat, False)
def cards(k=1., c=(0, 0, 80)):
    """White and gold cards that only metal sees."""
    P = Place((0, 0, 0), 90)
    for l, w, h, e, hx in (((-120, -90, 95), 46, 190, 3.4, '#FFF1DC'), ((95, -130, 120), 16, 200, 4.2, '#FFFFFF'), ((150, 30, 100), 60, 170, 2.6, '#FFC98A'), ((-60, 60, 230), 130, 60, 2.6, '#9CC0FF'), ((-20, -170, 20), 90, 26, 1.2, '#6FA0FF')): mirror(P, l, c, w, h, e*k, hx)
def strings(F=None, wind=None, xs=((-31., 34.), (33., 30.), (-58., 50.), (62., 52.)), top=236., n=44, low=112.):
    """Marigolds on strings, hanging from above on both sides of the lamp. wind(f, u): sideways push at the height u (0 top, 1 end)."""
    M_ = pompons(); g = np.random.default_rng(3); th = principled('p-thread', '#F3E9D0', rough=.8)
    for k, (x, y) in enumerate(xs):
        N = int((top-low-(8 if k % 2 else 0))/3.35); P0 = np.array([(x+g.normal(0, .12), y, top-i*3.35) for i in range(N)]); u = np.linspace(0, 1, N); W_ = lambda f, u=u: (np.array([wind(f, v) for v in u]) if wind else np.zeros(N))*(1 if k % 2 else .85)
        for i, o in enumerate(strew(M_, P0, seed=20+k, size=(.90, 1.06), up=[(g.normal(0, .25), g.normal(0, .25), 1) for _ in range(N)])):
            if wind: B = o.matrix_basis.copy(); bake(o, F, [Matrix.Translation((W_(f)[i], -.35*W_(f)[i], abs(W_(f)[i])*.12)) @ B for f in F])
def chairs(FR, y0, lean=None, seat=None, rows=15, cols=20, x0=0., gap=54., deep=78., aisle=0., skip=None):
    """Three hundred folding chairs that look towards +y. lean(f, i, j): degrees forward; seat(f, i, j): degrees the seat is lifted."""
    from remember.hero import parts, pose; w, bl, wh, ft = coat('p-tube', '#F4F6FA', .28, .02, spec=.5), coat('p-seatb', '#1A55EA', .34, .03, spec=.5), coat('p-seatw', '#F1F4FA', .34, .03, spec=.5), principled('p-foot', '#10183A', rough=.6); P = parts()
    out = []; me = []; V = np.array(P[0][0]); al = math.atan2(25., -6.); mid = np.array([-15.5, 56.])+.62*np.array([-6., 25.]); pl = [((np.mean(V[list(f), 0])/22.6)**2+((np.mean(V[list(f), 2])-mid[1])/10.1)**2) < 1 for f in P[0][1]]
    for n, (V, F_, mi) in (('frame', P[0]), ('frameb', (P[0][0], P[0][1], [1 if q else m for q, m in zip(pl, P[0][2])])), ('legs', P[1]), ('seatb', P[2]), ('seatw', P[2])): o = mesh_obj(n, V, F_, (w, wh if n == 'seatw' else bl, ft, w)); o.data.polygons.foreach_set('material_index', mi); me.append(link_out(o))
    for i in range(rows):
        for j in range(cols):
            if skip and skip(i, j): continue
            x = x0+(j-(cols-1)/2)*gap+(aisle if j >= cols/2 else -aisle)/2+(hash1(i*20+j, 1)-.5)*3; y = y0-i*deep+(hash1(i*20+j, 2)-.5)*3; B = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians((hash1(i*20+j, 3)-.5)*4), 4, 'Z'); r = empty('chair'); L_ = [lean(f, i, j) if lean else 0. for f in FR]; bake(r, FR, [B @ pose(0., lean=math.radians(a))[0] for a in L_])
            for m in ((me[1], me[2], me[3]) if hash1(i*20+j, 9) < .62 else (me[0], me[2], me[4])):
                o = link(bpy.data.objects.new('c', m), r)
                if m in me[3:] and seat: bake(o, FR, [Matrix.Translation((0, -19., 45.)) @ Matrix.Rotation(math.radians(seat(f, i, j)), 4, 'X') @ Matrix.Translation((0, 19., -45.)) for f in FR])
            out.append(r)
    return out
def polished(name='p-floor', hex_='#0B2070', rough=.10):
    """The stage: dark-blue lacquer that mirrors, with the traces of rehearsals in it."""
    m, k = fresh(name, hex_, rough=rough, spec=.55, coat=.6, coat_rough=.04)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; n = noise(P, .02, 7, .64); s = noise(P, .5, 7, .7, 1.4); K_(rng(M('ADD', M('MULTIPLY', n, .5), M('MULTIPLY', s, .5)), .36, .66, rough-.05, rough+.14), b.inputs['Roughness']); K_(rng(n, .35, .68, .02, .14), b.inputs['Coat Roughness']); K_(mix_(rng(n, .35, .65, 0, 1, True), hex_, '#0E2B96'), b.inputs['Base Color']); K_(bump(noise(P, .035, 3, .5), .05, .35), b.inputs['Normal']); return m
def plane(name, x0, x1, y0, y1, z, mat): return mesh_obj(name, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(0, 1, 2, 3)], mat, False)
def cards(k=1., c=(0, 0, 80)):
    """White and gold cards that only metal sees."""
    P = Place((0, 0, 0), 90)
    for l, w, h, e, hx in (((-120, -90, 95), 46, 190, 3.4, '#FFF1DC'), ((95, -130, 120), 16, 200, 4.2, '#FFFFFF'), ((150, 30, 100), 60, 170, 2.6, '#FFC98A'), ((-60, 60, 230), 130, 60, 2.6, '#9CC0FF'), ((-20, -170, 20), 90, 26, 1.2, '#6FA0FF')): mirror(P, l, c, w, h, e*k, hx)
def strings(F=None, wind=None, xs=((-31., 34.), (33., 30.), (-58., 50.), (62., 52.)), top=236., n=44, low=112.):
    """Marigolds on strings, hanging from above on both sides of the lamp. wind(f, u): sideways push at the height u (0 top, 1 end)."""
    M_ = pompons(); g = np.random.default_rng(3); th = principled('p-thread', '#F3E9D0', rough=.8)
    for k, (x, y) in enumerate(xs):
        N = n-4*(k > 1); st = (top-low-(8 if k % 2 else 0))/N; P0 = np.array([(x, y, top-i*st) for i in range(N)]); u = np.linspace(0, 1, N); W_ = lambda f: (np.array([wind(f, v) for v in u]) if wind else np.zeros(N))*(1 if k % 2 else .85)
        for i, o in enumerate(strew(M_, P0, seed=20+k, size=(.74, .92), up=[(g.normal(0, .3), g.normal(-.15, .3), 1 if (q % 5) else -1) for q in range(N)])):
            o.matrix_basis = o.matrix_basis @ Matrix.Diagonal((1, 1, 1.75, 1))
            if wind: B = o.matrix_basis.copy(); bake(o, F, [Matrix.Translation((W_(f)[i], -.35*W_(f)[i], abs(W_(f)[i])*.12)) @ B for f in F])
def stage(silk_y=95., k=1., lamp=True, wide=900., flowers=True, high=420., card=True):
    """Lamp, silk, floor, marigolds, and the light of the evening: blue from above, gold along the edge. k: how bright the evening is."""
    r = samai() if lamp else None; silk(wide, high, y=silk_y); plane('floor', -2600, 2600, -3000, silk_y+20, 0, polished()); flowers and foot_garland(marigolds()); world('#2A62E0', None, .34*k); card and cards(.5+.5*k)
    area('grazer', (-170, 5, 330), (10, silk_y, 95), 40, 420000.*k, '#6FA4FF', 200, 90); area('grazer2', (200, 0, 300), (70, silk_y, 70), 40, 300000.*k, '#5C96FF', 160, 90)
    area('fl', (0, -150, 300), (0, 40, 170), 60, 160000.*k, '#FFE0AC').data.spread = math.radians(70); area('keyw', (-120, -110, 210), (0, 0, 85), 45, 130000.*k, '#FFDDB0'); area('rim', (130, 60, 170), (0, 0, 90), 25, 110000.*k, '#FFC27A', 90); area('stripl', (-70, -50, 100), (0, 0, 80), 8, 22000.*k, '#DCE8FF', 120); return r
def test_lamp(): begin(60); stage(); return dict(loc=(30, -260, 95), at=(0, 0, 66), lens=60, fstop=4., focus=(0, 0, 90))
def test_bowl(): begin(60); stage(); return dict(loc=(16, -70, 112), at=(0, 0, 95), lens=55, fstop=8., focus=(0, -12, 93))

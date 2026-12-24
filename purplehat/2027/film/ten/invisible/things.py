"""Things of "Invisible.": every set is built once, with a front and a back. 1 unit = 1 cm, the front looks towards -y."""
from ten.kit import *
from reels.kit import link_out
from ten.invisible import edit as E
BIG, SEMI, MED = 'AnekLatin-ExpandedExtraBold', 'AnekLatin-ExpandedSemiBold', 'AnekLatin-ExpandedMedium'
def now(f):
    """(side, t): 'p' the front, t frames since the shot began, 'b' the back, 'q' the way back round. The rewind runs through the front backwards."""
    for s, a, b in E.CUTS:
        if a <= f < b or (s == 'p0' and f >= b): break
    else: s, a, b = E.CUTS[0]
    if f < 0: return 'p', f
    if s == 'p0': return 'p', f-E.END
    if s[0] == 'p': return 'p', min(f, E.FREEZE)-a
    if s[0] == 'r': return 'r', 54*(1-(f-a+.5)/(b-a))
    return s[0], f-a
def times(FR):
    """The side and the time of every frame of a block. A block never crosses a cut, but its margins may."""
    m = FR[len(FR)//2]; sd = now(m)[0]; s, a, b = next(c for c in E.CUTS if c[1] <= m < c[2]); T = {}
    for f in FR:
        if sd == 'p': T[f] = (f-E.END) if s == 'p0' else min(f, E.FREEZE)-a
        elif sd == 'r': T[f] = 54*(1-(f-a+.5)/(b-a))
        else: T[f] = f-a
    return sd, T
def quad(name, P, mat, parent=None): return mesh_obj(name, P, [(0, 1, 2, 3)], mat, False, parent)
def floor_(hex_, x=2500, y0=-2500, y1=2500, rough=.12, z=0., name='g-floor', vein=None):
    m, k = fresh(name+hex_, hex_, rough=rough, spec=.5, coat=.5, coat_rough=.04)
    if k:
        b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; K_(rng(noise(P, .02, 5, .62), .35, .7, rough*.6, rough*1.7), b.inputs['Roughness'])
        if vein: K_(mix_(rng(M('ABSOLUTE', M('SUBTRACT', noise(P, .006, 8, .66, 1.8), .5)), .0, .030, 1, 0, True), hex_, vein), b.inputs['Base Color'])
    return quad('floor', [(-x, y0, z), (x, y0, z), (x, y1, z), (-x, y1, z)], m)
def gold_(): return anodised('g-gold', '#E8B65C', rough=.16, wear=.06, scale=.3, metal=1., streak=(1, 1, 1), bump=.004)
def steel_(): return anodised('g-steel', '#C9D0DE', rough=.28, wear=.12, scale=.4, metal=1., streak=(1, 9, 1), bump=.02)
def drape(w, h, y, x0=0., z0=0., folds=16, amp=9., seed=1, mat=None, move=None, FR=None, name='drape'):
    """A curtain of heavy velvet with soft folds."""
    v = mat or velvet('g-velvet', '#1140D0', '#9CBCFF'); nu, nv = folds*12, 14; u, k = np.linspace(0, 1, nu), np.linspace(0, 1, nv); U, K_ = np.meshgrid(u, k, indexing='ij'); g = np.random.default_rng(seed); ph = np.cumsum(1+.5*np.sin(np.arange(nu)*.17+seed)); ph = ph/ph[-1]*folds*2*math.pi
    def shape(s=0.): Y = amp*(.7+.5*(1-K_))*np.sin(ph[:, None]+.6*np.sin(K_*2+seed)+.35*math.sin(s)*(1-K_))+amp*.5*np.sin(ph[:, None]*.31+seed)*(1-K_); X = (U-.5)*w+amp*.35*np.cos(ph)[:, None]; return np.stack([x0+X, y+Y, z0+h*K_], -1).reshape(-1, 3)
    o = mesh_obj(name, shape(move(FR[0]) if move else 0.), [(i*nv+j, (i+1)*nv+j, (i+1)*nv+j+1, i*nv+j+1) for i in range(nu-1) for j in range(nv-1)], v, True); move and shape_anim(o, FR, [shape(move(f)) for f in FR]); return o
def bokeh(n, box, seed=1, r=(3., 7.), mix_gold=.6, k=7.):
    """Lamps far away, out of focus."""
    g = np.random.default_rng(seed); a, b = emission('g-bk1', '#FFC060', k), emission('g-bk2', '#7FAEFF', k*.8)
    for i in range(n): o = ball('lampion', g.uniform(*r), a if g.random() < mix_gold else b, tuple(g.uniform(box[2*j], box[2*j+1]) for j in range(3)), 14); o.visible_diffuse = o.visible_shadow = False
def strip_(p, w, l, rot, mat, z=0., parent=None, seed=0):
    """A torn strip of cloth tape on a floor."""
    g = np.random.default_rng(seed); n = 7; e = lambda: g.uniform(-.35, .35, n); a, b = -l/2+e(), l/2+e(); V = [(a[i], (i/(n-1)-.5)*w, 0) for i in range(n)]+[(b[i], (i/(n-1)-.5)*w, 0) for i in range(n)]; o = mesh_obj('strip', V, [(i, n+i, n+i+1, i+1) for i in range(n-1)], mat, False, parent); so = o.modifiers.new('s', 'SOLIDIFY'); so.thickness = .06; o.matrix_basis = Matrix.Translation((p[0], p[1], z+.05)) @ Matrix.Rotation(math.radians(rot), 4, 'Z'); return o
def tapes(): 
    m, k = fresh('g-tape', '#F7F8FB', rough=.55, spec=.3)
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; K_(bump(M('ADD', M('SINE', M('MULTIPLY', N('ShaderNodeSeparateXYZ').outputs[0], 1.)), noise(P, 1.6, 5, .7)), .35, .06), b.inputs['Normal'])
    return m
def chair214(FR, M, fold=0.):
    """The folding chair with the number on its back (the one of "The clicker.")."""
    from remember.things import cast
    from remember.hero import Hero, pose, A1, A2
    C = cast('blue'); H = Hero(dict(white=C['white'], seat=C['blue'], foot=principled('g-rubber', '#10183A', rough=.6), word=C['on'])); p = pose(fold, 0., 0., 0.); [setattr(o, 'matrix_basis', M @ p[i]) for i, o in enumerate(H.ob)]; u = (A2-A1)/np.linalg.norm(A2-A1); mid = A1+(A2-A1)*.62; n = Vector((0, u[1], -u[0])); up = Vector((0, u[0], u[1])); x = Vector((-1, 0, 0)); N_ = Matrix((x, up, n)).transposed().to_4x4(); N_.translation = Vector((0, mid[0], mid[1]))+n*(-.98)-up*2.05; t = text('214', 6.6, principled('g-num', '#1B0A55', rough=.5), (0, 0, 0), (0, 0, 0), BIG, .05, 'CENTER', H.ob[0]); t.matrix_local = N_; return H
def roll_on_edge(D=12.6, w=4.8, hex_='#1C55EE'):
    """A roll of tape that stands on its rim: axis along y, resting on z = 0."""
    r = tape_roll((0, 0, 0), D/2, D/2*.70, w, hex_, 'g-roll'); q = empty('edge'); r.parent = q; r.matrix_basis = Matrix.Translation((0, w/2, D/2)) @ Matrix.Rotation(math.pi/2, 4, 'X'); return q
def vary_(data, FR, fn, path='energy'): bake_value(data, path, list(FR), [float(fn(f)) for f in FR])

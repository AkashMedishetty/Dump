"""Flowers for "Flower by flower.": marigold, chrysanthemum, gunugu (silver cockscomb, its tip dipped in blue), butterfly pea, the pumpkin blossom for the top; leaf, brass plate, lamp, and the tower. 1 unit = 1 cm.
Every flower looks along +z, its middle at the origin. A kind has a few meshes, each grown petal by petal; all the rest are instances."""
from ten.kit import *
GA = math.pi*(3-math.sqrt(5))
def petal_grid(nu, nv): return np.meshgrid(np.linspace(0, 1, nu), np.linspace(-1, 1, nv), indexing='ij')          # u: from the foot to the edge, v: across
def grown(name, P, mat):
    """P: list of (points (nu, nv, 3), shade 0..1, tint 0..1). One mesh; u, shade and tint go along as a colour."""
    V, Q, C, b = [], [], [], 0
    for p, s, t in P:
        nu, nv = p.shape[:2]; V.append(p.reshape(-1, 3)); i = np.arange(nu*nv).reshape(nu, nv)+b; Q.append(np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)); u = np.repeat(np.linspace(0, 1, nu), nv); C.append(np.stack([u, np.full_like(u, s), np.full_like(u, t), np.ones_like(u)], 1)); b += nu*nv
    V, Q, C = np.vstack(V).astype(np.float32), np.vstack(Q).astype(np.int32), np.vstack(C).astype(np.float32); me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(Q.size); me.loops.foreach_set('vertex_index', Q.ravel()); me.polygons.add(len(Q)); me.polygons.foreach_set('loop_start', np.arange(0, Q.size, 4, dtype=np.int32)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.ones(len(Q), bool)); a = me.color_attributes.new('grow', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', C.ravel()); me.materials.append(mat); return me
def petal_mat(name, foot, edge, tip=None, through=.42, rough=.62, hue=.04, veins=14., sheen=.25):
    """A petal: darker at the foot, light at the edge, fine veins, the sun shines through. Every flower a little different."""
    m, k = fresh(name, edge, rough=rough, spec=.22, sheen=sheen, sheen_tint=edge)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; nt = m.node_tree; a = N('ShaderNodeAttribute'); a.attribute_name = 'grow'; sp = N('ShaderNodeSeparateColor'); K_(a.outputs['Color'], sp.inputs[0]); u, s, t = sp.outputs[0], sp.outputs[1], sp.outputs[2]
    c = mix_(rng(u, .05, .75, 0, 1, True), foot, edge)
    if tip: c = mix_(rng(u, .72, .97, 0, 1, True), c, tip)
    oi = N('ShaderNodeObjectInfo').outputs['Random']; h = N('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = 1.; K_(M('ADD', .5-hue/2, M('MULTIPLY', M('ADD', M('MULTIPLY', oi, .6), M('MULTIPLY', t, .4)), hue)), h.inputs['Hue']); K_(M('ADD', .86, M('ADD', M('MULTIPLY', s, .30), M('MULTIPLY', oi, .10))), h.inputs['Value']); K_(c, h.inputs['Color']); c = h.outputs[0]
    K_(c, b.inputs['Base Color']); o = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); tr, mx = N('ShaderNodeBsdfTranslucent'), N('ShaderNodeMixShader'); K_(c, tr.inputs[0]); mx.inputs[0].default_value = through; K_(b.outputs[0], mx.inputs[1]); K_(tr.outputs[0], mx.inputs[2]); K_(mx.outputs[0], o.inputs['Surface']); return m
def place_petal(X, Y, Z, az, tilt, foot, z0):
    """A petal drawn lying along +x with its face up, lifted by tilt (0 flat, pi/2 upright), its foot at distance foot from the axis, turned to az."""
    c, s = math.cos(tilt), math.sin(tilt); x = foot+X*c-Z*s; z = z0+X*s+Z*c; ca, sa = math.cos(az), math.sin(az); return np.stack([x*ca-Y*sa, x*sa+Y*ca, z], -1)
def marigold(seed, mat, R=2.5, n=170):
    """A full ball of ruffled petals: the outer ones lie flat, the inner ones stand, lean in and curl over each other."""
    g = np.random.default_rng(seed); U, V = petal_grid(7, 9); P = []
    for i in range(n):
        q = (i+.5)/n; th = 1.78*math.sqrt(q)                                                   # angle of the petal's edge from the axis
        az = i*GA+g.normal(0, .12); c_ = math.exp(-(q/.16)**2); L_ = R*(.60+.16*g.random()); w = R*(.27-.06*c_)*(1+.35*g.random()); wave_ = g.uniform(0, 6.28); r = R*(.98+.05*g.normal())
        W = w*np.clip(U*1.5, .16, 1)**.8*(1-.18*U**6); X = L_*U*(1-.13*V**2*U+.05*U*np.sin(V*11+wave_)); Y = V*W; Z = .20*w*V**2*U+w*.34*U**2*np.sin(V*4.6+wave_)*(.5+.5*np.abs(V))+w*.17*U**3*np.sin(V*10.5+wave_*2.3)-.24*L_*U**3*(.4+g.random())+c_*.75*L_*U**2*(.6+.5*g.random())
        d = np.array([math.sin(th), math.cos(th)]); foot = d*(r-L_*.93)
        P.append((place_petal(X, Y, Z, az, math.pi/2-th+.5*c_*g.random(), foot[0]+.10*R*c_, foot[1]*.80-.15*R), .30+.70*q+g.normal(0, .08), g.random()))
    return grown('marigold', P, mat)
def mum(seed, mat, R=2.7, n=170):
    """A white chrysanthemum: long narrow spoons, the outer ones hang, the inner ones close over the heart."""
    g = np.random.default_rng(seed); U, V = petal_grid(8, 4); P = []
    for i in range(n):
        q = (i+.5)/n; az = i*GA+g.normal(0, .07); L_ = R*(.30+.72*q**.75)*(.93+.14*g.random()); w = R*(.060+.045*q)*(1+.2*g.random()); tilt = 1.46-1.50*q**.85+g.normal(0, .05); curl = 1.05*(1-q)+.12
        W = w*np.clip(np.sin(np.pi*np.clip(U*.80+.10, 0, 1)), 0, 1)**.6; X = L_*U*(1-.12*curl*U); Y = V*W; Z = .62*W*V**2+L_*(.40*curl*U**2.2-.16*q*np.sin(np.pi*U)*0-.13*q*U**2)
        P.append((place_petal(X, Y, Z, az, tilt, R*.10*math.sqrt(q), R*.02+.10*R*(1-q)), .35+.65*q+g.normal(0, .08), g.random()))
    return grown('mum', P, mat)
def gunugu(seed, mat, L_=6.4, n=300):
    """Silver cockscomb: a slim spike of dry papery scales, lying along +z; the tip has been dipped in blue."""
    g = np.random.default_rng(seed); V, P = petal_grid(4, 3)[1], []; U = petal_grid(4, 3)[0]
    for i in range(n):
        q = (i+.5)/n; az = i*GA; z = L_*(q*.95-.42); r = .84*(1-q)**.42*np.clip(q*9+.25, 0, 1); l = .82*(1-.35*q)*(.85+.3*g.random()); w = .26*(1-.3*q); W = w*np.sin(np.pi*np.clip(U*.86+.12, 0, 1)); X = l*U; Y = V*W; Z = .55*W*V**2-.10*l*U**2
        p = place_petal(X, Y, Z, az, 1.02+.36*q+g.normal(0, .07), r*.62, z); b = grown_u(p, q); P.append((p, b, g.random()))
    return grown_dip('gunugu', P, mat)
def grown_u(p, q): return q
def grown_dip(name, P, mat): return grown(name, P, mat)
def dip_mat(name='b-gunugu', silver='#F3F0EA', dye='#0B3BD8'):
    m = petal_mat(name, '#D9D2C6', silver, None, .30, .5, .015, 0, .3); nt = m.node_tree; sp = next(n for n in nt.nodes if n.type == 'SEPARATE_COLOR'); h = next(n for n in nt.nodes if n.type == 'HUE_SAT'); src = h.inputs['Color'].links[0].from_socket; N, K_ = nt.nodes.new, nt.links.new
    r = N('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHSTEP'; r.inputs[1].default_value = .50; r.inputs[2].default_value = .72; K_(sp.outputs[1], r.inputs[0]); x = N('ShaderNodeMix'); x.data_type = 'RGBA'; K_(r.outputs[0], x.inputs['Factor']); K_(src, x.inputs[6]); x.inputs[7].default_value = (*lin(dye), 1); K_(x.outputs[2], h.inputs['Color']); return m
def pea(seed, mat, R=2.3):
    """Butterfly pea: one wide round standard, finely pleated, with a pale throat; two wings folded over it."""
    g = np.random.default_rng(seed); U, V = petal_grid(18, 41); P = []; ph = g.uniform(0, 6.28)
    a = V*1.45; r = R*1.95*U*(1.-.07*np.abs(V)**3+.018*np.sin(V*23+ph)*U**3-.09*np.exp(-(V/.07)**2)*U**5); X = r*np.cos(a*(.62+.38*(1-U)))-R*.95; Y = r*np.sin(a)*.84; Z = .26*R*U**2.5*(.6+.4*np.abs(V))+.045*R*U**2*np.sin(V*7+ph)+.030*R*U**3*np.sin(V*19+ph*2)+.012*R*U*np.sin(V*48)-.12*R*np.exp(-(V/.10)**2)*(1-U**3)-.16*R*np.clip(U-.82, 0, 1)**1.2*4*(.5+.5*np.sin(V*5+ph))
    P.append((np.stack([X, Y, Z], -1), .85, g.random())); U, V = petal_grid(10, 7)
    for s in (-1, 1): l = R*.84; W = R*.27*np.sin(np.pi*np.clip(U*.82+.10, 0, 1))**.8; X = -R*.74+l*U; Y = s*R*.17*np.sin(np.pi*U*.8)+V*W; Z = R*(.14+.22*np.sin(np.pi*U*.9))+.30*W*V*s-.12*R*V**2; P.append((np.stack([X, Y, Z], -1), .62, g.random()))
    return grown('pea', P, mat)
def pumpkin(seed, mat, R=5.2):
    """The big yellow pumpkin blossom that crowns the tower: a deep star of five pleated lobes with a thick stamen."""
    g = np.random.default_rng(seed); n, m = 240, 30; a = np.linspace(0, 2*np.pi, n+1); u = np.linspace(0, 1, m); U, A = np.meshgrid(u, a, indexing='ij'); lobe = np.abs(np.cos(2.5*A)); f1, f2 = g.uniform(0, 6, 2); r = R*(.10+U**1.2*(.50+.52*lobe**.7)); Z = R*(.78*U**.6-.50*U**4*(.35+.65*lobe)); Z = Z+.11*R*U*np.cos(5*A)*(1-U*.3)+.030*R*U**2*np.sin(17*A+f1+3*U)+.022*R*U**1.5*np.sin(41*A+f2-5*U)+.05*R*U**5*np.sin(9*A+f2)-R*.1; r = r*(1+.025*U**3*np.sin(31*A+f1))
    P = [(np.stack([r*np.cos(A), r*np.sin(A), Z], -1), .85, .5)]; U, A = np.meshgrid(np.linspace(0, 1, 14), np.linspace(0, 2*np.pi, 19), indexing='ij'); rr = R*.105*np.sqrt(np.clip(1-U**3, 0, 1))*(1+.05*np.sin(6*A+U*9)); P.append((np.stack([rr*np.cos(A), rr*np.sin(A), R*(-.05+.52*U)], -1), .9, 1.)); return grown('pumpkin', P, mat)
def kinds():
    """The meshes of every kind, made once per scene."""
    gold = petal_mat('b-gold', '#E87400', '#FFB000', '#FFD23A', .40); orange = petal_mat('b-orange', '#C43A00', '#F96A00', '#FF9A1E', .40); white = petal_mat('b-white', '#F0EBC0', '#FFFDF6', None, .36, .55, .0); blue_ = petal_mat('b-pea', '#FFF6C8', '#1746F2', '#0A2CCB', .42, .5, .012); yel = petal_mat('b-pumpkin', '#F2A000', '#FFC400', '#FFDC4A', .5, .5, .01)
    r = next(n for n in blue_.node_tree.nodes if n.type == 'MAP_RANGE'); r.inputs[1].default_value = .16; r.inputs[2].default_value = .42
    return dict(gold=[marigold(i, gold) for i in range(5)], orange=[marigold(20+i, orange, 2.4) for i in range(4)], white=[mum(40+i, white) for i in range(5)], gunugu=[gunugu(60+i, dip_mat()) for i in range(4)], pea=[pea(80+i, blue_) for i in range(5)], top=[pumpkin(99, yel)], bed=[leaf('bed', 1., 1., leaf_mat(), i, (36, 21)) for i in range(3)])
def put_(me, M, parent=None, coll=None, name='flower'):
    o = bpy.data.objects.new(name, me); (coll or bpy.context.scene.collection).objects.link(o); o.parent = parent; o.matrix_world = M; return o
def stance(p, d, spin=0., s=1.):
    """Matrix of a flower at p that looks along d."""
    return Matrix.Translation(p) @ Vector(d).to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Rotation(spin, 4, 'Z') @ Matrix.Scale(s, 4)

# ------------------------------------------------------------------ what they stand on
def leaf_mat(): return petal_mat('b-leaf', '#1E5A22', '#3F8A2C', None, .30, .42, .02, 0, .1)
def leaf(name, L_, W_, mat, seed=1, grid=(70, 41)):
    """One broad leaf along +x: a fold along the midrib, raised side veins, a wavy rim."""
    g = np.random.default_rng(seed); U, V = petal_grid(*grid); w = W_/2*np.sin(np.pi*np.clip(U, 0, 1)**.72)**.85*(1+.03*np.sin(U*46+V*2)); X = L_*(U-.5)+.05*L_*V**2*(1-U); Y = V*w; vein = np.abs(np.sin((U*8.5-np.abs(V)*1.5)*np.pi))**14; Z = .10*W_*np.abs(V)**1.3+.028*W_*np.sin(U*13+V*4)*np.abs(V)+.012*W_*vein*(1-np.abs(V))-.03*W_*np.exp(-(V/.035)**2)
    me = grown(name, [(np.stack([X, Y, Z], -1), .5, .5)], mat); a = me.color_attributes['grow']; c = np.empty(len(me.vertices)*4, np.float32); a.data.foreach_get('color', c); c = c.reshape(-1, 4); c[:, 0] = (.62-.35*np.abs(V)+.5*vein*(1-np.abs(V))*.8+.9*np.exp(-(V/.05)**2)).ravel(); a.data.foreach_set('color', c.ravel()); return me
def tray(R=33., mat=None):
    """The brass plate (tambalam): flat floor, two turned grooves, a raised lip with a rolled edge."""
    m = mat or brass('b-brass', '#E8B04A', .20); return turned_('plate', [(0, .45), (R*.30, .45), (R*.305, .36), (R*.315, .36), (R*.32, .45), (R*.86, .45), (R*.865, .33), (R*.875, .33), (R*.88, .45), (R*.905, .5), (R*.93, .9), (R*.955, 2.0), (R*.975, 2.5), (R*.99, 2.62), (R, 2.5), (R*1.003, 2.25), (R*.99, 2.05), (R*.972, 1.8), (R*.945, .5), (R*.92, .08), (R*.90, 0), (0, 0)], m, 256)
# ------------------------------------------------------------------ the tower: ring on ring. (kind, how many, radius, height, how far they look up, size)
RINGS = (('gold', 32, 27.0, 2.9, 34, 1.10), ('gunugu', 64, 23.4, 6.4, 38, .95), ('white', 28, 21.4, 10.4, 34, 1.02), ('pea', 28, 18.2, 14.2, 40, 1.10), ('orange', 20, 15.6, 18.2, 36, 1.10), ('gunugu', 40, 12.2, 22.0, 42, .88), ('white', 16, 10.4, 25.8, 40, .98), ('pea', 12, 7.4, 29.4, 46, 1.0), ('gold', 8, 4.4, 32.6, 52, .92))
TOP = (0, 0, 35.2); SECOND = dict(gunugu=(-.9, 1.7, 1), white=(-1.6, 1.7, 14), pea=(-1.5, 1.7, 14))          # a second row, half hidden behind the first: how far in, how far up, steeper by
def spots(seed=0):
    """Every flower of the tower: (ring, number in it, kind, which mesh, matrix)."""
    out = []
    for r, (k, n, R, z, el, s) in enumerate(RINGS):
        for row in range(2 if k in SECOND else 1):
            dr, dz, de = SECOND[k] if row else (0, 0, 0)
            for i in range(n):
                h = lambda j: hash1(i*1.37+r*17.1+seed*5.3+row*7.7, j)-.5; a = 2*math.pi*(i+(r % 2+row)*.5)/n+h(1)*.05; e = math.radians(el+de+h(2)*12); p = (math.cos(a)*(R+dr+h(3)*.5), math.sin(a)*(R+dr+h(3)*.5), z+dz+h(4)*.5); d = (math.cos(a+h(5)*.16)*math.cos(e), math.sin(a+h(5)*.16)*math.cos(e), math.sin(e)); out.append((r, i, k, int(hash1(i+r*31+seed+row*3, 6)*97), stance(p, d, (h(7)*6.28 if k != 'pea' else math.pi/2+h(7)*.4), s*(1+h(8)*.14))))
    return out
def rosettes(seed=0):
    """Under every ring a star of leaves, a little wider than the ring: (ring, matrix with the leaf's foot in the middle, length 1)."""
    out = []
    for r, (k, n, R, z, el, s) in enumerate(RINGS):
        m = max(7, int(R*.62)); L_ = R+(3.4 if r == 0 else 2.7)
        for i in range(m): a = 2*math.pi*(i+.5*(r % 2))/m+(hash1(i+r*9+seed, 1)-.5)*.16; dip = .05+.10*hash1(i+r*5, 2); out.append((r, Matrix.Translation((0, 0, z-1.4+.05*(i % 5))) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(dip, 4, 'Y') @ Matrix.Diagonal((L_*(.94+.12*hash1(i+r, 3)), 1.15*L_*2*math.pi/m*1.35, L_*.8, 1)) @ Matrix.Translation((.5, 0, 0))))
    return out
def core_(coll=None):
    """What the flowers are stuck into: packed green leaves, only seen in the gaps."""
    m = principled('b-core', '#17431B', rough=.8); o = turned_('core', [(24.5, .5), (22.6, 4), (19.6, 8), (17.2, 12), (14.2, 16), (11.6, 19.8), (9.0, 23.6), (6.4, 27.2), (3.6, 31), (1.6, 33.4), (0, 33.6)], m, 96); return o
def tower(name, K, seed=0, rings=RINGS, lamp=False):
    """A whole one as a collection, to be set down as often as needed."""
    c = bpy.data.collections.new(name); [put_(K[k][w % len(K[k])], M, None, c) for r, i, k, w, M in spots(seed)]; [put_(K['bed'][i % 3], M, None, c) for i, (r, M) in enumerate(rosettes(seed))]; put_(K['top'][0], stance(TOP, (0, 0, 1), seed), None, c); o = core_(); bpy.context.scene.collection.objects.unlink(o); c.objects.link(o); return c
def drop_in(c, M, parent=None):
    o = bpy.data.objects.new(c.name, None); o.instance_type = 'COLLECTION'; o.instance_collection = c; link(o, parent); o.matrix_world = M; return o

# ------------------------------------------------------------------ fire and water
def flame(name='b-flame', k=26.):
    """The flame of an oil lamp: white-gold at the foot, orange at the tip."""
    m = emission(name, '#FFC46A', k); nt = m.node_tree; e = next(q for q in nt.nodes if q.type == 'EMISSION'); N, K_ = nt.nodes.new, nt.links.new; g = N('ShaderNodeSeparateXYZ'); K_(N('ShaderNodeTexCoord').outputs['Object'], g.inputs[0]); r = N('ShaderNodeMapRange'); r.inputs[1].default_value = .2; r.inputs[2].default_value = 2.6; K_(g.outputs[2], r.inputs[0]); x = N('ShaderNodeMix'); x.data_type = 'RGBA'; x.inputs[6].default_value = (*lin('#FFE0A0'), 1); x.inputs[7].default_value = (*lin('#FF8A1C'), 1); K_(r.outputs[0], x.inputs['Factor']); K_(x.outputs[2], e.inputs[0]); return m
def diya(coll, s=1., at_=(0, 0, 0), mats=None):
    """A small brass lamp with its flame, foot at at_."""
    from phe3d import core as C
    b, fl = mats; P = [(0, 0), (1.0, 0), (1.5, .3), (2.0, 1.0), (2.05, 1.15), (1.9, 1.1), (1.4, .5), (0, .4)]; o = turned_('diya', P, b, 40); f = turned_('flame', [(0, .1), (.34, .45), (.46, .85), (.36, 1.45), (.16, 2.1), (0, 2.75)], fl, 20)
    for q, z in ((o, 0), (f, .8)): bpy.context.scene.collection.objects.unlink(q); coll.objects.link(q); q.location = (at_[0], at_[1], at_[2]+z*s); q.scale = (s, s, s)
    f.visible_shadow = False; return f
def water(name, F, base='#03104A', rough=.045, big=.022, small=.10, k=.35, size=4000., speed=.012, at=float):
    """Still, dark water with a slow swell and a fine shiver."""
    m, h = fresh(name, base, rough=rough, spec=.8); b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = h; P = N('ShaderNodeTexCoord').outputs['Object']; out = []
    for sc, amp in ((big, 1.), (small, .22)):
        n = N('ShaderNodeTexNoise'); n.noise_dimensions = '4D'; n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = 3; K_(mapping(P, (1., 1.9, 1.)), n.inputs['Vector']); bake_value(m.node_tree, n.inputs['W'].path_from_id('default_value'), list(F), [float(at(f)*speed*(1 if amp == 1. else 1.8)) for f in F]); out.append(M('MULTIPLY', n.outputs[0], amp))
    K_(bump(M('ADD', *out), k, 3.), b.inputs['Normal']); q = size; return mesh_obj('water', [(-q, -q, 0), (q, -q, 0), (q, q, 0), (-q, q, 0)], [(0, 1, 2, 3)], m, False)

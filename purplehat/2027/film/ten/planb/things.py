"""The world of "Plan B is a plan.": one garden, built once, life size. 1 unit = 1 cm. The table stands along y, its middle in the origin.
-y: a white garden wall, and behind it the cloud. +y: two steps and the glasshouse. The evening sun comes from the left of anyone who walks to the glasshouse."""
from ten.company.things import *
from ten.company import things as CO
from ten.planb import cloud as CL
from room.kit import tube_part, ball_part
AZ, EL = 152., 21.; HT, TW, TL = 76., 96., 430.; PITCH = 78.; ROW = [(-2+i)*PITCH for i in range(5)]                       # the table: height, width, length; where one sits
GY, FL = 950., 32.; GW, GL, EAVE, RIDGE = 400., 1250., 340., 560.; DW, DH = 76., 262.                                    # the glasshouse: front, floor; half width, length, heights over the floor; half a door, its height
WALLY = -900.; HEAD = Vector((0, -TL/2-44, 0))                                                                          # the garden wall; the chair at the head of the table
def N3(m): nt = m.node_tree; return nt, nt.nodes.new, nt.links.new, next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'), None)
def thin(m, col, k=.5):
    """Lets light through: mixes a principled material with a translucent one."""
    nt, N, K, o = N3(m); b = nodes(m); t, x = N('ShaderNodeBsdfTranslucent'), N('ShaderNodeMixShader'); K(col, t.inputs[0]) if hasattr(col, 'links') else setattr(t.inputs[0], 'default_value', (*lin(col), 1)); x.inputs[0].default_value = k; K(b.outputs[0], x.inputs[1]); K(t.outputs[0], x.inputs[2]); K(x.outputs[0], o.inputs['Surface']); return m
def link_(o): me = o.data; bpy.data.objects.remove(o); return me
# ------------------------------------------------------------------ green
def green(name, a, b_, c_, k=.45, rough=.45):
    m, h = fresh(name, a, rough=rough, spec=.35)
    if not h: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = h; at_ = N('ShaderNodeAttribute'); at_.attribute_name = 'tint'; oi = N('ShaderNodeObjectInfo'); sp = N('ShaderNodeSeparateColor'); K_(at_.outputs['Color'], sp.inputs[0]); big = noise(N('ShaderNodeNewGeometry').outputs['Position'], .009, 4, .6); c = mix_(sp.outputs[0], a, b_); c = mix_(M('MULTIPLY', sp.outputs[1], .8), c, c_); c = mix_(rng(big, .35, .65, 0, .42, True), c, a); K_(c, b.inputs['Base Color']); return thin(m, c, k)
def tinted(o, T, n):
    a = o.data.attributes.new('tint', 'FLOAT_COLOR', 'POINT'); q = np.ones((len(T)*n, 4), np.float32); q[:, :3] = np.repeat(T, n, 0); a.data.foreach_set('color', q.ravel()); return o
def grass_patch(seed, S=80., n=5200, h=(4.2, 8.5)):
    """A piece of mown lawn: blades with a fold and a bend."""
    g = np.random.default_rng(seed); x, y = g.uniform(-S/2, S/2, (2, n)); H = g.uniform(*h, n); H *= 1+.35*(g.random(n) < .05); a = g.uniform(0, 2*math.pi, n); d = np.stack([np.cos(a), np.sin(a)], 1); s = np.stack([-np.sin(a), np.cos(a)], 1); l = g.uniform(.12, .75, n)[:, None]*H[:, None]; w = g.uniform(.13, .26, n)[:, None]; P = np.stack([x, y], 1); R = []
    for u, k in ((0, 1.), (.38, .95), (.72, .66)): c = P+d*l*u**1.9; z = H*u*(1-.10*u*l[:, 0]/H); R += [np.c_[c-s*w*k, z], np.c_[c+s*w*k, z]]
    R.append(np.c_[P+d*l, H*(1-.28*(l[:, 0]/H)**1.5)]); V = np.stack(R, 1); T = np.stack([g.uniform(0, 1, n), (g.random(n) < .10)*g.uniform(.5, 1, n), 0*x], 1); i = np.arange(n)[:, None]*7; F = np.vstack([i+[0, 1, 3, 2], i+[2, 3, 5, 4]]).tolist()+(i+[4, 5, 6]).tolist(); o = mesh_obj('grass', V.reshape(-1, 3), F, green('g-grass', '#4C8A28', '#93C445', '#D6BE62', .55), False); return link_(tinted(o, T, 7))
def lawn(x0=-640, x1=640, y0=-900, y1=GY-70, keep=None, seed=2):
    m, h = fresh('g-soil', '#2F5A1E', rough=.95, spec=.1)
    if h: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = h; P = N('ShaderNodeTexCoord').outputs['Object']; K_(mix_(rng(noise(P, .5, 5, .7), .35, .65, 0, 1, True), '#21471A', '#4C7F2B'), b.inputs['Base Color'])
    mesh_obj('soil', [(-4000, -4000, 0), (4000, -4000, 0), (4000, 4000, 0), (-4000, 4000, 0)], [(0, 1, 2, 3)], m, False); ME = [grass_patch(i) for i in range(4)]; g = np.random.default_rng(seed); S = 77.
    for x in np.arange(x0+S/2, x1, S):
        for y in np.arange(y0+S/2, y1, S):
            r = int(g.integers(0, 4)); me = ME[int(g.integers(0, 4))]
            if keep is None or keep(x, y): put(me, Matrix.Translation((x, y, -.4)) @ Matrix.Rotation(r*math.pi/2, 4, 'Z') @ Matrix.Scale(1+.12*g.uniform(-1, 1), 4, (0, 0, 1)), 'lawn')
def leaves_(P, U, L_, seed, name, mat, W=.42):
    """Folded leaves: at P, growing along U (unit), length L_."""
    g = np.random.default_rng(seed); n = len(P); r = g.normal(0, 1, (n, 3)); S = np.cross(U, r); S /= np.linalg.norm(S, axis=1)[:, None]; Q = np.cross(S, U); l = np.asarray(L_).reshape(-1, 1)*np.ones((n, 1)); w = l*W*.5; V = np.stack([P, P+U*l*.32+S*w*.9+Q*l*.07, P+U*l*.70+S*w*.72+Q*l*.05, P+U*l-Q*l*.10, P+U*l*.70-S*w*.72+Q*l*.05, P+U*l*.32-S*w*.9+Q*l*.07, P+U*l*.5-Q*l*.02], 1); i = np.arange(n)[:, None]*7; F = np.vstack([i+[0, 1, 6], i+[1, 2, 6], i+[2, 3, 6], i+[3, 4, 6], i+[4, 5, 6], i+[5, 0, 6]]).tolist(); o = mesh_obj(name, V.reshape(-1, 3), F, mat, False); T = np.stack([g.uniform(0, 1, n), (g.random(n) < .05)*1., 0*w[:, 0]], 1); return tinted(o, T, 7)
def hedge_tile(seed, S=62., n=1500):
    """A piece of clipped hedge, its face towards +z."""
    g = np.random.default_rng(seed); P = np.c_[g.uniform(-S/2, S/2, (n, 2)), -np.abs(g.normal(0, 4.5, n))+g.uniform(0, 1.6, n)]; U = g.normal(0, .55, (n, 3))+[0, 0, .8]; U /= np.linalg.norm(U, axis=1)[:, None]; return link_(leaves_(P, U, g.uniform(3.2, 5.4, n), seed, 'hedge', green('g-hedge', '#1C4A1C', '#4E8A2C', '#9DB84A', .35, .34), .50))
_H = {}
def hedge(x0, x1, y0, y1, h, seed=1, faces='xXyYt'):
    """A clipped hedge as a block; faces: which sides carry leaves."""
    k = 'h'
    try: ME = _H[k]; ME[0].name
    except (KeyError, ReferenceError): ME = _H[k] = [hedge_tile(s) for s in range(3)]
    core = principled('g-dark', '#0B1E0E', rough=1., spec=0.); b = rbox('core', x1-x0-8, y1-y0-8, h-4, 3, core, 2, ((x0+x1)/2, (y0+y1)/2, h/2-2)); g = np.random.default_rng(seed); S = 60.
    def side(o, u, v, n, lu, lv):
        for a in np.arange(S/2-4, lu+S*.3, S*.93):
            for c in np.arange(S/2-6, lv+S*.2, S*.93): p = Vector(o)+Vector(u)*min(a, lu-S/2+3)+Vector(v)*min(c, lv-S/2+3); R = Matrix((Vector(u), Vector(v), Vector(n))).transposed().to_4x4(); put(ME[int(g.integers(0, 3))], Matrix.Translation(p+Vector(n)*g.uniform(-1.2, 1.8)) @ R @ Matrix.Rotation(int(g.integers(0, 4))*math.pi/2, 4, 'Z'), 'hedge')
    if 'y' in faces: side((x0, y0, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0), x1-x0, h)
    if 'Y' in faces: side((x1, y1, 0), (-1, 0, 0), (0, 0, 1), (0, 1, 0), x1-x0, h)
    if 'x' in faces: side((x0, y1, 0), (0, -1, 0), (0, 0, 1), (-1, 0, 0), y1-y0, h)
    if 'X' in faces: side((x1, y0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0), y1-y0, h)
    if 't' in faces: side((x0, y0, h), (1, 0, 0), (0, 1, 0), (0, 0, 1), x1-x0, y1-y0)
def tree_mesh(seed, n=9000, r=230., leaf=26.):
    g = np.random.default_rng(seed); C = g.normal(0, 1, (46, 3)); C /= np.linalg.norm(C, axis=1)[:, None]; C *= r*g.uniform(.35, 1., (46, 1))*[1, 1, .8]; q = g.normal(0, 1, (n, 3)); q /= np.linalg.norm(q, axis=1)[:, None]; P = C[g.integers(0, 46, n)]+q*r*.34*g.uniform(.6, 1., (n, 1)); U = q*.6+g.normal(0, .4, (n, 3))+[0, 0, -.35]; U /= np.linalg.norm(U, axis=1)[:, None]; return link_(leaves_(P, U, leaf*g.uniform(.7, 1.3, n), seed, 'tree', green('g-tree', '#1F4F22', '#5E9632', '#B7BE4E', .45, .35), .34))
def tree(me, x, y, h, k=1., a=0., shade=True):
    o = put(me, Matrix.Translation((x, y, h)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Scale(k, 4), 'tree'); o.visible_shadow = shade; tube('trunk', bez((x+8, y, 0), (x-5, y+6, h*.4), (x+6, y, h), n=8), 13*k, principled('g-bark', '#5B4130', rough=.9), 14, 2)
# ------------------------------------------------------------------ the wall and the cloud behind it
def plaster(name='g-plaster', a='#F8F6F2', b_='#DCD8CE'):
    m, h = fresh(name, a, rough=.9, spec=.15)
    if h: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = h; P = N('ShaderNodeTexCoord').outputs['Object']; n1 = noise(mapping(P, (1, 1, .35)), .013, 7, .66); n2 = noise(P, .35, 6, .7); K_(mix_(rng(n1, .42, .68, 0, .8, True), a, b_), b.inputs['Base Color']); K_(bump(M('ADD', M('MULTIPLY', n2, .5), M('MULTIPLY', n1, 2.)), .5, .7), b.inputs['Normal'])
    return m
def garden_wall():
    p = plaster(); co = plaster('g-coping', '#F6F3EC', '#CFCABD'); w = rbox('wall', 2600, 30, 224, 1.5, p, 3, (0, WALLY-15, 112))
    for i in range(-17, 18): rbox('coping', 74.6, 44, 9, 2.2, co, 4, (i*75.2, WALLY-15, 228.5+.6*hash1(i, 2)))
    for x in (-420, 420): rbox('pier', 54, 48, 262, 2, p, 3, (x, WALLY-13, 131)); rbox('cap', 68, 62, 12, 3, co, 4, (x, WALLY-13, 267)); ball('ball', 19, co, (x, WALLY-13, 290), 48)
def cloud(FR=None, at=lambda f: (40., -1560., 60.), w=1750., k=.36):
    """The cloud on a sheet that looks along +y; at: middle of its foot."""
    a = CL.paint(lo=(.010, .026, .125), hi=(.034, .092, .37), gold=(1.25, .60, .26), k=k); h, w_ = a.shape[:2]; im = bpy.data.images.new('cloud', w_, h, alpha=True, float_buffer=True, is_data=True); im.alpha_mode = 'STRAIGHT'; im.pixels.foreach_set(a[:, ::1].astype(np.float32).ravel()); im.update()
    m = bpy.data.materials.new('g-cloud'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K = nt.nodes.new, nt.links.new; t, e, tr, x, o = (N('ShaderNode'+q) for q in ('TexImage', 'Emission', 'BsdfTransparent', 'MixShader', 'OutputMaterial')); t.image = im; t.extension = 'CLIP'; K(t.outputs[0], e.inputs[0]); K(t.outputs[1], x.inputs[0]); K(tr.outputs[0], x.inputs[1]); K(e.outputs[0], x.inputs[2]); K(x.outputs[0], o.inputs[0]); H = w*h/w_
    s = mesh_obj('cloud', [(w/2, 0, 0), (-w/2, 0, 0), (-w/2, 0, H), (w/2, 0, H)], [(0, 1, 2, 3)], m, False); u = s.data.uv_layers.new(name='uv'); u.data.foreach_set('uv', np.array([0, 0, 1, 0, 1, 1, 0, 1], np.float32)); s.visible_shadow = s.visible_diffuse = False
    if FR: bake(s, FR, [Matrix.Translation(at(f)) for f in FR])
    else: s.location = at(0)
    return s
# ------------------------------------------------------------------ the furniture
def blue_wood(name='g-chairblue'): return coat(name, '#1A53EC', .20, .05, spec=.5)
def chair_set():
    c = CO.chair((0, 0, -9999), 90, '#1C55EE', blue_wood()); K = [(q.data, q.matrix_basis.copy()) for q in c.children]
    for q in list(c.children)+[c]: bpy.data.objects.remove(q)
    return K
def chair_at(K, FR=None, Ms=None, M=None, vis=None):
    """One chair. Its own frame: it stands on z = 0, one sits looking to +y."""
    r = empty('chair')
    for me, m in K: o = put(me, m, 'chair', r); vis is not None and bake_vis(o, FR, vis)
    if Ms is not None: bake(r, FR, Ms)
    else: r.matrix_basis = M or Matrix()
    return r
def seat_M(i):
    """Where chair i stands at dinner: 0..4 left, 5..9 right, 10 at the head."""
    if i == 10: return Matrix.Translation(HEAD)
    s = -1 if i < 5 else 1; return Matrix.Translation((s*(TW/2+22), ROW[i % 5], 0)) @ Matrix.Rotation(math.radians(90*s), 4, 'Z')
def flame_shape(k=1.): return [(0, 0), (.22, .12), (.42, .55), (.46, 1.0), (.36, 1.7), (.17, 2.6), (.05, 3.3), (0, 3.6)]
def clear(name='g-clear', tint='#FFFFFF', k=1., rough=0., mist=None):
    """Thin glass: see through, a mirror towards its edge. Cheap, and it throws no shadow."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K = nt.nodes.new, nt.links.new; f, g, t, x, o, mu, p5 = N('ShaderNodeLayerWeight'), N('ShaderNodeBsdfGlossy'), N('ShaderNodeBsdfTransparent'), N('ShaderNodeMixShader'), N('ShaderNodeOutputMaterial'), N('ShaderNodeMath'), N('ShaderNodeMath'); f.inputs[0].default_value = .5; p5.operation = 'POWER'; p5.inputs[1].default_value = 4.; mu.operation = 'MULTIPLY_ADD'; mu.inputs[1].default_value = .85*k; mu.inputs[2].default_value = .06*k; mu.use_clamp = True; g.inputs['Roughness'].default_value = rough; t.inputs[0].default_value = (*lin(tint), 1); K(f.outputs['Facing'], p5.inputs[0]); K(p5.outputs[0], mu.inputs[0]); K(mu.outputs[0], x.inputs[0]); K(t.outputs[0], x.inputs[1]); K(g.outputs[0], x.inputs[2]); K(x.outputs[0], o.inputs[0])
    if mist: FR, fn, c = mist; e, a, nz, mr, mu2 = N('ShaderNodeEmission'), N('ShaderNodeAddShader'), N('ShaderNodeTexNoise'), N('ShaderNodeMapRange'), N('ShaderNodeMath'); e.inputs[0].default_value = (*lin(c), 1); nz.inputs['Scale'].default_value = .012; nz.inputs['Detail'].default_value = 5; K(N('ShaderNodeTexCoord').outputs['Object'], nz.inputs[0]); mr.inputs[1].default_value = .3; mr.inputs[2].default_value = .7; mr.inputs[3].default_value = .35; K(nz.outputs[0], mr.inputs[0]); mu2.operation = 'MULTIPLY'; K(mr.outputs[0], mu2.inputs[0]); K(mu2.outputs[0], e.inputs[1]); bake_value(nt, mu2.inputs[1].path_from_id('default_value'), FR, [float(fn(f)) for f in FR]); K(x.outputs[0], a.inputs[0]); K(e.outputs[0], a.inputs[1]); K(a.outputs[0], o.inputs[0])
    return m
def join_(a, b):
    P = [([v.co[:] for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons], 0) for o in (a, b)]; m = a.data.materials[0]; o = merged('joined', P, [m]); [bpy.data.objects.remove(q) for q in (a, b)]; return o
def hat_mesh(m, ring):
    """A hurricane glass: the hat of a candle. 25 high."""
    P = [(4.9, .3), (5.1, 1.2), (5.9, 5.), (6.3, 9.), (6.0, 13.), (5.1, 17.), (4.5, 20.), (4.6, 23.), (5.3, 25.), (5.15, 25.05), (4.42, 23.), (4.32, 20.), (4.92, 17.), (5.8, 13.), (6.1, 9.), (5.7, 5.), (4.9, 1.2)]
    a = turned('hat', P, m, 72, 2); b = turned_('foot', [(4.6, 0), (5.5, 0), (5.6, .25), (5.5, .55), (5.1, .7), (4.7, .7), (4.6, 0)], ring, 72); c = tube('lip', [(5.24*math.cos(q), 5.24*math.sin(q), 25.) for q in np.linspace(0, 2*math.pi, 60)], .16, ring, 10, 2); c.data.transform(Matrix()); b = join_(b, c); return link_(a), link_(b)
class Table:
    """The table and everything on it, below one root (its feet on z = 0). Functions of the frame:
    hat(f, i): 0 the glass stands beside its candle .. 1 it sits on it, taut(f): 0 loose cloth .. 1 tight, fold(f, i): cutlery at place i apart 0 .. 1 together, lit(f): flames."""
    def __init__(s, FR, M=None, hat=lambda f, i: 0., taut=lambda f: 0., fold=lambda f, i: 0., sunny=None, rock=None, glasses_=True, lean=lambda f: 0., tm=float):
        s.root = R = empty('table'); FR = list(FR); g = np.random.default_rng(5)
        if M: bake(R, FR, [M(f) for f in FR])
        wd = walnut('g-leg', '#7A4A2A', '#3B1F10', axis=2); ln = linen('g-linen', wrinkle=.55, through=.12); T_ = .4
        for x in (-TW/2+7, TW/2-7):
            for y in (-TL/2+9, 0, TL/2-9): o = lathe('leg', [(0, 0), (1.9, 0), (2.1, .4), (2.3, 6), (3.6, HT-6), (3.6, HT-2), (0, HT-2)], wd, 28, R, (x, y, 0))
        rbox('frame', TW-10, TL-12, 8, .5, walnut('g-frame', axis=1), 3, (0, 0, HT-6.5), R)
        # the cloth
        nx, ny = 97, 185; drop = 25.; hw, hl = TW/2, TL/2; u = np.linspace(-hw-drop, hw+drop, nx); v = np.linspace(-hl-drop, hl+drop, ny); U, V_ = np.meshgrid(u, v); ox, oy = np.maximum(np.abs(U)-hw, 0), np.maximum(np.abs(V_)-hl, 0); o_ = np.hypot(ox, oy); th = np.arctan2(oy*np.sign(V_), ox*np.sign(U)+1e-9); k = np.clip(o_/14., 0, 1)**2*(3-2*np.clip(o_/14., 0, 1)); per = np.where(oy > ox, U, V_)
        w1 = .6*np.sin(per*.30+1.3*np.sin(per*.05+1.))+.4*np.sin(per*.53+2.)
        def S(t, f):
            q = 1-t; br = .35*np.sin(per*.09-f*.11)*(1-.6*t); r = np.where(o_ > 0, .6+.04*o_+k*(2.6*q+.55)*(w1+.55+br), 0); z = -np.maximum(o_-.3, 0)*(1-.02*q); bump_ = .16*q*np.sin(U*.17+V_*.11)*np.sin(V_*.06+1.)*(o_ <= 0); return np.stack([np.clip(U, -hw, hw)+np.cos(th)*r, np.clip(V_, -hl, hl)+np.sin(th)*r, HT+z+bump_], -1).reshape(-1, 3)
        F = [(i*nx+j, i*nx+j+1, (i+1)*nx+j+1, (i+1)*nx+j) for i in range(ny-1) for j in range(nx-1)]; o = mesh_obj('cloth', S(taut(FR[0]), FR[0]), F, ln, True, R); len(FR) > 1 and shape_anim(o, FR, [S(taut(f), f) for f in FR]); md = o.modifiers.new('s', 'SUBSURF'); md.levels = md.render_levels = 1
        # what lies on it
        s.top = P = empty('top', (0, 0, HT+.1), R); pl, nap = plate_(13.6), napkin_('#1F5BEA'); fk, kn = silver('fork'), silver('knife'); s.glass = []; rk = rock or (lambda f, i: (0., 0.))
        for i in range(11):
            if i == 10: m = Matrix.Translation((0, -TL/2+21, 0))
            else: sd = -1 if i < 5 else 1; m = Matrix.Translation((sd*(TW/2-19), ROW[i % 5], 0)) @ Matrix.Rotation(math.radians(90*sd), 4, 'Z')
            put(pl, m, 'plate', P); put(nap, m @ Matrix.Translation((0, 0, 1.0)) @ Matrix.Scale(.86, 4), 'napkin', P)
            for me, x0, x1, a in ((fk, -17.6, -1.5, -5), (kn, 17.2, 1.4, 4)):
                o = put(me, None, 'silver', P)
                def pose(f, x0=x0, x1=x1, a=a, m=m, i=i): e = smooth(fold(f, i)); h = 2.9*smooth(ramp(e, .05, .30)); return m @ Matrix.Translation((mix(x0, x1, e), 0, h)) @ Matrix.Rotation(math.radians(a*e), 4, 'Z')
                bake(o, FR, [pose(f) for f in FR]) if len(FR) > 1 else setattr(o, 'matrix_basis', pose(FR[0]))
            if glasses_:
                p = m @ Vector((14.5, 16.5, 0)); t = tumbler((0, 0, 0), P, rot=i*.7); s.glass.append(t); base = Matrix.Translation(p) @ Matrix.Rotation(i*.7, 4, 'Z'); q = [Matrix.Translation(p) @ Matrix.Rotation(rk(f, i)[0], 4, 'X') @ Matrix.Rotation(rk(f, i)[1], 4, 'Y') @ Matrix.Rotation(i*.7, 4, 'Z') for f in FR]; bake(t, FR, q)
                if sunny: w = throw(sunny, tuple(p), k=1.8, z=.25); w.parent = P
        # candles down the middle, each with its hat beside it
        br = brass('g-brass', '#E0AE55', .16); wx = principled('g-wax', '#F8F3E8', rough=.45, sss=.6, sss_radius=(1.6, .9, .45), spec=.4); hm = hat_mesh(clear('g-hat', '#F1F6FF', 1.7), br); fl = emission('g-flame', '#FFC46A', 1.); s.candle, s.hats = [], []; e_ = next(q for q in fl.node_tree.nodes if q.type == 'EMISSION'); nt, N, K_, _ = N3(fl); sp, mr, cr = N('ShaderNodeSeparateXYZ'), N('ShaderNodeMapRange'), N('ShaderNodeValToRGB'); K_(N('ShaderNodeTexCoord').outputs['Object'], sp.inputs[0]); mr.inputs[2].default_value = 3.6; K_(sp.outputs[2], mr.inputs[0]); K_(mr.outputs[0], cr.inputs[0]); E = cr.color_ramp.elements; E[0].color = (1.2, .8, .9, 1); E[1].color = (9., 2.6, .35, 1); q = E.new(.28); q.color = (16., 9.5, 3.6, 1); q = E.new(.7); q.color = (15., 6.6, 1.5, 1); K_(cr.outputs[0], e_.inputs[0])
        for i in range(4):
            y = ROW[0]+PITCH/2+i*PITCH; zc = 8.+2.2*hash1(i, 5); c = empty('candle', (0, y, 0), P); turned_('stick', [(0, 0), (4.1, 0), (4.2, .25), (3.9, .5), (1.7, .7), (1.5, 1.3), (1.7, 1.9), (1.62, 2.1), (1.35, 2.1), (0, 2.1)], br, 48, c); turned_('wax', [(0, 2), (1.22, 2), (1.2, 2+zc-.25), (1.05, 2+zc), (.7, 1.9+zc), (0, 1.7+zc)], wx, 40, c); tube('wick', [(0, 0, 1.7+zc), (.05, 0, 2.6+zc)], .07, principled('g-wick', '#1A1210', rough=.9), 8, 2, c); o = turned('flame', flame_shape(), fl, 24, 1, parent=c); o.visible_shadow = False; s.candle.append(o); B_ = Matrix.Translation((0, 0, 2.1+zc))
            bake(o, FR, [B_ @ Matrix.Rotation(lean(f)+.07*math.sin(tm(f)*.9+i*2.1), 4, 'X') @ Matrix.Rotation(.05*math.sin(tm(f)*1.27+i), 4, 'Y') @ Matrix.Diagonal((1, 1, 1+.10*math.sin(tm(f)*1.7+i*1.3)+.06*math.sin(tm(f)*2.9+i*3), 1)) for f in FR])
            h = empty('hat', (0, 0, 0), P); [put(q, None, 'hat', h) for q in hm]; s.hats.append(h); side = 13.5
            def hp(f, i=i, y=y):
                u = clamp(hat(f, i)); e = smooth(u); arc = 31*math.sin(math.pi*min(1, u*1.0))**.8 if 0 < u < 1 else 0; return Matrix.Translation((0, y+side*(1-smooth(ramp(u, .28, .62))), max(.05, arc))) @ Matrix.Rotation(math.radians(9*math.sin(math.pi*u*2)), 4, 'X')
            bake(h, FR, [hp(f) for f in FR])
        j = jug_(); j.parent = P; j.location = (2, ROW[2]-1, .1); j.rotation_euler = (0, 0, 1.9); s.jug = j
# ------------------------------------------------------------------ the glasshouse
def tiles_(x0, x1, y0, y1, z, S=40.):
    m, h = fresh('g-tile', '#F7F8FB', rough=.12, coat=.5, coat_rough=.05, spec=.5)
    if h: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = h; sp = N('ShaderNodeSeparateXYZ'); P = N('ShaderNodeTexCoord').outputs['Object']; K_(P, sp.inputs[0]); u, v = M('DIVIDE', M('ADD', sp.outputs[0], S/2), S), M('DIVIDE', sp.outputs[1], S); c = M('FLOORED_MODULO', M('ADD', M('FLOOR', u), M('FLOOR', v)), 2.); e = M('MAXIMUM', *[M('GREATER_THAN', M('ABSOLUTE', M('SUBTRACT', M('FRACT', q), .5)), .491) for q in (u, v)]); q = mix_(c, '#1E57E8', '#F4F5F8'); K_(mix_(e, q, '#A9B4CC'), b.inputs['Base Color']); K_(rng(noise(P, .06, 6, .65), .35, .7, .08, .26), b.inputs['Roughness'])
    return mesh_obj('floor', [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(0, 1, 2, 3)], m, False)
def bar(p, q, w, d=None):
    """A square bar from p to q (points, faces): w wide, d deep."""
    p, q = np.asarray(p, float), np.asarray(q, float); t = (q-p)/np.linalg.norm(q-p); a = np.cross(t, (0, 1., 0) if abs(t[1]) < .9 else (1., 0, 0)); a /= np.linalg.norm(a); b = np.cross(t, a); d = d or w; V = [e+a*w/2*i+b*d/2*j for e in (p, q) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; return np.array(V), [(3, 2, 1, 0), (4, 5, 6, 7)]+[(i, (i+1) % 4, 4+(i+1) % 4, 4+i) for i in range(4)]
def door_leaf(s, mats, parent):
    """One leaf of the door; hinge in the origin, it reaches to -s*x when shut."""
    W = DW+.4; f = lambda x: -s*x; P = [(*bar((f(x), 0, 2), (f(x), 0, DH-2), 8, 5.4), 0) for x in (4, W-4)]+[(*bar((f(0), 0, z), (f(W), 0, z), 8 if z > 100 else 16, 4.6), 0) for z in (10.5, DH-6.5)]+[(*bar((f(0), 0, z), (f(W), 0, z), 3, 4), 0) for z in (84, 146, 206)]+[(*bar((f(W/2), 0, 10), (f(W/2), 0, DH-6), 3, 3.5), 0)]; o = merged('leaf', P, [mats[0]], False, parent); md = o.modifiers.new('b', 'BEVEL'); md.width = .5; md.segments = 2; md.limit_method = 'ANGLE'
    mesh_obj('pane', [(f(4), 0, 12), (f(W-4), 0, 12), (f(W-4), 0, DH-8), (f(4), 0, DH-8)], [(0, 1, 2, 3)], mats[1], False, parent)
    for y in (-1, 1): tube('handle', bez((f(W-5), y*2.4, 96), (f(W-5), y*7., 98), (f(W-5), y*7., 116), (f(W-5), y*2.4, 118), n=8), 1.1, mats[2], 16, 5, parent)
def glasshouse(FR, door=lambda f: 1., pane=None, plants=True, lit=1., panes=True):
    """door(f): 1 open .. 0 shut (both leaves), or a pair. pane: the material of the glass."""
    wh = principled('g-white', '#F6F7FA', rough=.32, spec=.5, coat=.3, coat_rough=.15); gl = pane or clear('g-pane', '#F2F7FF', 1.); br = brass('g-brass2', '#E0AE55', .15); y0, y1 = GY, GY+GL; z = lambda h: FL+h; P = []; roof = lambda x: EAVE+(RIDGE-EAVE)*(1-abs(x)/GW); xs = [-GW, -316, -234, -DW-6, DW+6, 234, 316, GW]; ys = np.linspace(y0, y1, 15); B_ = lambda *a: P.append((*bar(*a), 0))
    for y in (y0, y1):
        for x in xs: B_((x, y, z(0)), (x, y, z(roof(x))), 9 if abs(x) in (GW, DW+6) else 6, 9.6)
        for h in (62, EAVE): [B_((a, y, z(h)), (b, y, z(h)), 8, 8) for a, b in (((-GW, -DW-6), (DW+6, GW)) if h < DH else ((-GW, GW),))]
        for h in (200,): [B_((a, y, z(h)), (b, y, z(h)), 4, 5) for a, b in ((-GW, -DW-6), (DW+6, GW))]
        B_((-DW-6, y, z(DH+5)), (DW+6, y, z(DH+5)), 9, 8.4); [B_((s*GW, y, z(EAVE)), (0, y, z(RIDGE)), 10, 10) for s in (-1, 1)]; r = DW+2; arc = [(r*math.cos(a), y, z(DH+9+r*.86*math.sin(a))) for a in np.linspace(0, math.pi, 21)]; [B_(p, q, 5, 6) for p, q in zip(arc[:-1], arc[1:])]; [B_((14*math.cos(a), y, z(DH+9+12*math.sin(a))), (r*math.cos(a), y, z(DH+9+r*.86*math.sin(a))), 3, 4) for a in np.linspace(0, math.pi, 7)[1:-1]]
    for s in (-1, 1):
        for i, y in enumerate(ys): B_((s*GW, y, z(0)), (s*GW, y, z(EAVE)), 6 if i % 2 else 9, 7); B_((s*GW, y, z(EAVE)), (0, y, z(RIDGE)), 5 if i % 2 else 8, 8)
        for h in (62, 200, EAVE): B_((s*GW, y0, z(h)), (s*GW, y1, z(h)), 5 if h == 200 else 9, 7)
        B_((s*GW*.5, y0, z(roof(GW*.5))), (s*GW*.5, y1, z(roof(GW*.5))), 5, 7)
    B_((0, y0-8, z(RIDGE)), (0, y1+8, z(RIDGE)), 11, 11); [P.append((*ball_part((0, y, z(RIDGE+17)), 8, n=12, m=18), 0)) for y in (y0, y1)]; o = merged('house', P, [wh], False); md = o.modifiers.new('b', 'BEVEL'); md.width = .6; md.segments = 2; md.limit_method = 'ANGLE'
    pl = plaster('g-plinth', '#F4F3F0', '#DAD8D2'); [rbox('plinth', GW-DW-10, 22, 62, 1.5, pl, 3, (s*(GW+DW+10)/2, y0, z(31))) for s in (-1, 1)]; [rbox('plinth', 22, GL, 62, 1.5, pl, 3, (s*GW, (y0+y1)/2, z(31))) for s in (-1, 1)]; rbox('plinth', 2*GW, 22, 62, 1.5, pl, 3, (0, y1, z(31)))
    st = plaster('g-step', '#EFEDE8', '#C9C5BA'); rbox('step', 330, 76, 16, 1.6, st, 4, (0, y0-44, 8)); rbox('step', 2*GW+40, GL+60, 16, 1.6, st, 4, (0, (y0+y1)/2+16, 8)); rbox('step', 270, 60, 16, 1.6, st, 4, (0, y0-14, 24)); rbox('base', 2*GW+20, GL+16, 15.8, 1., st, 4, (0, (y0+y1)/2+4, 24)); tiles_(-GW+8, GW-8, y0-2, y1, FL+.15)
    if panes:
        V, F = [], []
        def quad(*q): b = len(V); V.extend(q); F.append((b, b+1, b+2, b+3) if len(q) == 4 else (b, b+1, b+2))
        for y in (y0, y1): quad((-GW, y, z(62)), (-DW-6, y, z(62)), (-DW-6, y, z(EAVE)), (-GW, y, z(EAVE))); quad((DW+6, y, z(62)), (GW, y, z(62)), (GW, y, z(EAVE)), (DW+6, y, z(EAVE))); quad((-DW-6, y, z(DH+8)), (DW+6, y, z(DH+8)), (DW+6, y, z(EAVE)), (-DW-6, y, z(EAVE))); quad((-GW, y, z(EAVE)), (GW, y, z(EAVE)), (0, y, z(RIDGE)))
        for s in (-1, 1): quad((s*GW, y0, z(62)), (s*GW, y1, z(62)), (s*GW, y1, z(EAVE)), (s*GW, y0, z(EAVE))); quad((s*GW, y0, z(EAVE)), (s*GW, y1, z(EAVE)), (0, y1, z(RIDGE)), (0, y0, z(RIDGE)))
        mesh_obj('panes', V, F, gl, False)
    doors = []
    for s in (-1, 1):
        d = empty('door', (s*(DW+1), y0, FL)); door_leaf(s, (wh, gl, br), d); doors.append(d)
        def op(f, s=s): q = door(f); q = q if isinstance(q, (int, float)) else q[0 if s < 0 else 1]; return Matrix.Translation((s*(DW+1), y0, FL)) @ Matrix.Rotation(s*math.radians(168*q), 4, 'Z')
        bake(d, FR, [op(f) for f in FR])
    if plants: orangery()
    return doors
def pot_tree(seed, n=2600, r=48.):
    """A lemon tree in a blue pot: trunk, round crown, fruit. Parts as meshes."""
    g = np.random.default_rng(seed); q = g.normal(0, 1, (n, 3)); q /= np.linalg.norm(q, axis=1)[:, None]; P = q*r*(g.uniform(.45, 1.05, (n, 1))*(1+.10*np.sin(q[:, :1]*7+seed)*np.cos(q[:, 1:2]*6)))*[1, 1, .95]+[0, 0, 158]; U = q*.7+g.normal(0, .6, (n, 3)); U /= np.linalg.norm(U, axis=1)[:, None]; a = leaves_(P, U, g.uniform(8, 13, n), seed, 'lemon', green('g-lemon', '#1D5526', '#4F9434', '#A7C04C', .35, .28), .45)
    L_ = [(*ball_part(p*[1, 1, 1], 3.6, (1, 1, 1.25), 10, 14), 0) for p in (q[:16]*r*1.0*[1, 1, .95]+[0, 0, 156])]; b = merged('lemons', L_, [principled('g-lemonfruit', '#F4C21E', rough=.35, spec=.5)]); c = tube('stem', bez((0, 0, 40), (2, 1, 80), (-1, 0, 125), n=8), 2.6, principled('g-bark', '#5B4130', rough=.9), 14, 2); d = turned_('pot', [(0, 0), (19, 0), (20, 1), (27, 40), (30, 41), (30.6, 43), (30.6, 49), (29.5, 50.5), (27.5, 50), (26, 45), (0, 44)], coat('g-pot', '#1C55EE', .25, .04), 64); return [link_(x) for x in (a, b, c, d)]
def orangery():
    A = [pot_tree(k) for k in (1, 2)]; g = np.random.default_rng(3)
    for s in (-1, 1):
        for i, y in enumerate(np.arange(GY+95, GY+GL-60, 178)):
            for me in A[(i+(s > 0)) % 2]: put(me, Matrix.Translation((s*(GW-74), y, FL)) @ Matrix.Rotation(g.uniform(0, 6), 4, 'Z') @ Matrix.Scale(g.uniform(.95, 1.12), 4), 'pot')
# ------------------------------------------------------------------ bulbs on a string
def festoon(FR, ways, n, name='bulbs', k=lambda f: 9., r=2.6, wire=.32):
    """A string with n bulbs. ways(f): points of the wire; the bulbs keep their distance along it."""
    th = principled('g-wire', '#16122C', rough=.6); bu = glow(name, '#FFBF60', FR, k); m = 90; S, B_ = [], []
    for f in FR: P, u = along(np.asarray(ways(f), float), 1.); q = np.linspace(0, u[-1], m); S.append(np.stack([np.interp(q, u, P[:, i]) for i in range(3)], 1)); B_.append(np.stack([np.interp((np.arange(n)+.5)/n*u[-1], u, P[:, i]) for i in range(3)], 1))
    a = np.linspace(0, 2*math.pi, 6, endpoint=False); ring = lambda C: (C[:, None]+wire*np.stack([np.cos(a), 0*a, np.sin(a)], 1)[None]+wire*.7*np.stack([0*a, np.cos(a), 0*a], 1)[None]).reshape(-1, 3); o = mesh_obj('wire', ring(S[0]), [(i*6+j, i*6+(j+1) % 6, (i+1)*6+(j+1) % 6, (i+1)*6+j) for i in range(m-1) for j in range(6)], th, True); shape_anim(o, FR, [ring(c) for c in S]) if len(FR) > 1 else None
    b0, f0 = ball_part((0, 0, -5.4), r, (1, 1, 1.22), 12, 18); c0, g0 = tube_part((0, 0, .3), (0, 0, -3.4), .95, 14)
    for nm, (v, F), mt in (('bulb', (b0, f0), bu), ('cap', (c0, g0), th)):
        Q = lambda C: (C[:, None]+v[None]).reshape(-1, 3); o = mesh_obj(nm, Q(B_[0]), [tuple(i+j*len(v) for i in q) for j in range(n) for q in F], mt, True); shape_anim(o, FR, [Q(c) for c in B_]) if len(FR) > 1 else None
        if nm == 'bulb': o.visible_diffuse = o.visible_shadow = False
def sag(p, q, d, n=40): u = np.linspace(0, 1, n)[:, None]; P = np.array(p, float)*(1-u)+np.array(q, float)*u; P[:, 2] -= 4*d*(u*(1-u))[:, 0]; return P
def post(x, y, h=300):
    wd = walnut('g-post', '#8A5530', '#4A2A15', axis=2); turned_('post', [(0, 0), (3.6, 0), (3.4, h-4), (2.6, h), (0, h)], wd, 28, None, (x, y, 0)); ball('knob', 3.6, brass('g-brass', '#E0AE55', .16), (x, y, h+2), 32)
# ------------------------------------------------------------------ light, and the whole garden
def golden(sky=.62, k=1., az=AZ, top='#5B90F6', mid='#FFE6C4', low='#FFC078'):
    s = daylight(az=az, el=EL, power=7.4*k, hex_='#FFD092', sky_hex='#4F86F5', sky=sky, angle=.6, low='#FFD9AE'); evening(top=top, mid=mid, low=low, k=.86, clouds=.8); return s
def garden(FR, front=True, back_=True, keep=None, trees=True, sides=(-1, 1)):
    """front: the side with the wall and the cloud; back_: the side of the glasshouse."""
    lawn(keep=keep)
    if front:
        garden_wall(); hedge(-610, 610, WALLY+6, WALLY+70, 92, 3, 'Yt')
    for s in sides: hedge(s*640-40, s*640+40, WALLY+80, GY+200, 128, 5+s, 'Xt' if s < 0 else 'xt')
    if trees:
        T = [tree_mesh(k) for k in (1, 2)]
        for i, (x, y, h, k) in enumerate(((-1000, -1050, 330, 1.35), (1080, -980, 300, 1.25), (-980, -300, 360, 1.3), (1020, 260, 350, 1.4), (-1050, 900, 380, 1.5), (980, 1200, 380, 1.4), (-420, 2650, 420, 1.7), (420, 2700, 400, 1.6), (0, 2900, 430, 1.8))):
            if (front and y < 500) or (back_ and y > -400): tree(T[i % 2], x, y, h, k, i*1.3, x > -900 and -900 < y < 2000)
def storm(s, FR, k, dim=.62):
    """From the golden evening to the rain: k(f) 0..1. The sun goes, the sky closes to a deep blue."""
    e0 = s.data.energy; bake_value(s.data, 'energy', FR, [e0*(1-clamp(k(f)))**2 for f in FR]); w = bpy.context.scene.world; nt = w.node_tree; bg = nt.nodes['Background']; old = bg.inputs[0].links[0].from_socket; N, K = nt.nodes.new, nt.links.new; cr, x, tc, sp = N('ShaderNodeValToRGB'), N('ShaderNodeMix'), N('ShaderNodeTexCoord'), N('ShaderNodeSeparateXYZ'); x.data_type = 'RGBA'; K(tc.outputs['Generated'], sp.inputs[0]); K(sp.outputs[2], cr.inputs[0]); E = cr.color_ramp.elements; E[0].color = (*lin('#8CABEA'), 1); E[1].color = (*lin('#3558B8'), 1); E[1].position = .55; mp, nz, y = N('ShaderNodeMapping'), N('ShaderNodeTexNoise'), N('ShaderNodeMix'); mp.inputs['Scale'].default_value = (1.3, 1.3, 4.6); nz.inputs['Scale'].default_value = 2.4; nz.inputs['Detail'].default_value = 8; nz.inputs['Roughness'].default_value = .60; nz.inputs['Distortion'].default_value = .7; K(tc.outputs['Generated'], mp.inputs[0]); K(mp.outputs[0], nz.inputs[0]); mr = N('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs[1].default_value = .28; mr.inputs[2].default_value = .74; mr.inputs[4].default_value = .85; K(nz.outputs[0], mr.inputs[0]); y.data_type = 'RGBA'; K(mr.outputs[0], y.inputs['Factor']); K(cr.outputs[0], y.inputs[6]); y.inputs[7].default_value = (*lin('#9FB8EE'), 1); K(old, x.inputs[6]); K(y.outputs[2], x.inputs[7]); K(x.outputs[2], bg.inputs[0]); b0 = bg.inputs[1].default_value; act = nt
    bake_value(nt, x.inputs['Factor'].path_from_id('default_value'), FR, [clamp(k(f)) for f in FR]); bake_value(nt, bg.inputs[1].path_from_id('default_value'), FR, [mix(b0, dim, clamp(k(f))) for f in FR])
# ------------------------------------------------------------------ how they walk
def ground(y): return 0. if y < GY-80 else 16. if y < GY-42 else FL
def hopped(u, H=9., air=.62):
    """One hop a beat. u: beats since the start -> (hops made, height, pitch in degrees)."""
    n = math.floor(u); v = u-n; a = clamp(v/air); w = max(0., v-air)*14; return n+a*a*(3-2*a)*.35+a*.65, H*4*a*(1-a), 5.5*math.sin(2*math.pi*a)*(1-.3*a)-(2.6*math.exp(-w/1.6)*math.cos(w*1.5) if v > air else 0)
def pace(x, y0, step, u, yaw=0., H=9., dh=0.):
    """A chair that hops along +y: at beat u it has made u hops of step cm. It takes stairs like everybody."""
    n, z, p = hopped(u, H); y = y0+n*step; a = y0+math.floor(u)*step; g0, g1 = ground(a), ground(a+step); q = n-math.floor(u); gz = mix(g0, g1, smooth(min(1, q*1.6))); z += (6 if g1 > g0 else 0)*4*q*(1-q); return Matrix.Translation((x, y, gz+z+dh)) @ Matrix.Rotation(math.radians(yaw), 4, 'Z') @ Matrix.Rotation(math.radians(-p), 4, 'X')
# ------------------------------------------------------------------ rain
def rain(FR, box, n, v=46., seed=1, t0=None, w=.10, L_=(9., 26.), k=1.5, keep=None, name='rain'):
    """Straight, heavy rain in the box (x0, x1, y0, y1, z0, z1): one mesh of thin streaks that falls v cm a frame. t0: the first drops leave the top then."""
    g = np.random.default_rng(seed); x0, x1, y0, y1, z0, z1 = box; H = z1-z0; a, b = FR[0], FR[-1]; run_ = v*(b-a+1); tot = H+run_; m_ = int(n*tot/H); P = np.c_[g.uniform(x0, x1, m_), g.uniform(y0, y1, m_), g.uniform(0, tot, m_)+z0]                        # at frame a this much hangs over the scene
    if t0 is not None: P = P[(P[:, 2]-z1) > v*(t0-a)-H*.9]
    if keep is not None: P = P[keep(P[:, 0], P[:, 1])]
    m_ = len(P); l = g.uniform(*L_, m_); r = w*g.uniform(.6, 1.5, m_); c = np.array([(math.cos(t), math.sin(t)) for t in (0, 2.1, 4.2)]); V = np.empty((m_, 5, 3)); sl = .03
    for i in range(3): V[:, i] = P+np.c_[r*c[i, 0], r*c[i, 1], l*.18]
    V[:, 3] = P; V[:, 4] = P+np.c_[l*sl, 0*l, l]; i = np.arange(m_)[:, None]*5; F = np.vstack([i+q for q in ([0, 1, 4], [1, 2, 4], [2, 0, 4], [1, 0, 3], [2, 1, 3], [0, 2, 3])]).tolist(); m = bpy.data.materials.get('g-rain')
    if not m:
        m = bpy.data.materials.new('g-rain'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K = nt.nodes.new, nt.links.new; e, t, x, o, gl, y = (N('ShaderNode'+q) for q in ('Emission', 'BsdfTransparent', 'MixShader', 'OutputMaterial', 'BsdfGlass', 'MixShader')); e.inputs[0].default_value = (*lin('#A9C8FF'), 1); e.inputs[1].default_value = .85*k; x.inputs[0].default_value = .62; y.inputs[0].default_value = .45; gl.inputs['IOR'].default_value = 1.33; gl.inputs['Roughness'].default_value = 0.; K(e.outputs[0], y.inputs[1]); K(gl.outputs[0], y.inputs[2]); K(t.outputs[0], x.inputs[1]); K(y.outputs[0], x.inputs[2]); K(x.outputs[0], o.inputs[0])
    o = mesh_obj(name, V.reshape(-1, 3), F, m, True); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; bake(o, FR, [Matrix.Translation((-sl*v*(f-a), 0, -v*(f-a))) for f in FR]); return o
class Splashes:
    """Where rain hits: little crowns of drops, new ones every frame. spots(g, n) -> points (n, 3). life in frames."""
    def __init__(s, spots, n, seed=2, life=5, r=.16, up=3.2, out=1.5, t0=-1e9, k=1., drops=7, name='splash'):
        s.g = np.random.default_rng(seed); s.N = N_ = n*life; s.life, s.t0 = life, t0; T_ = 64; s.P = spots(s.g, n*T_).reshape(T_, n, 3); s.D = drops; s.a = s.g.uniform(0, 2*math.pi, (T_, n, drops)); s.u = s.g.uniform(.5, 1.25, (T_, n, drops)); s.o = s.g.uniform(.4, 1.3, (T_, n, drops)); s.q = s.g.uniform(.5, 1.2, (T_, n, drops))*r; s.up, s.out = up, out; b = np.array([(1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float); s.b = b; f = np.array([(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)]); M_ = N_*drops; F = (np.arange(M_)[:, None, None]*6+f[None]).reshape(-1, 3)
        m = principled('g-splash', '#CFE0FF', rough=.08, spec=.8, emit=.55*k, emit_hex='#9CC0FF'); s.ob = mesh_obj(name, np.zeros((M_*6, 3)), F.tolist(), m, True); s.ob.visible_shadow = False
    def __call__(s, f):
        L = []
        for a in range(s.life):
            f0 = f-a; i = int(f0) % 64
            if f0 < s.t0: L.append(np.full(s.P[0].shape[:1]+(s.D, 6, 3), -9999.)); continue
            t = (a+.45)/s.life; r = s.out*s.o[i]*t*1.6; z = s.up*s.u[i]*4*t*(1-t)*.9+.05; c = s.P[i][:, None]+np.stack([np.cos(s.a[i])*r, np.sin(s.a[i])*r, z], -1); L.append(c[:, :, None]+s.b[None, None]*(s.q[i]*(1-.55*t))[..., None, None])
        V = np.concatenate(L).reshape(-1, 3); s.ob.data.vertices.foreach_set('co', V.astype(np.float32).ravel()); s.ob.data.update()
def wet(m, FR=None, k=lambda f: 1., rough=.06):
    """A material gets a film of water."""
    b = nodes(m); b.inputs['Coat Roughness'].default_value = rough; b.inputs['Coat IOR'].default_value = 1.4
    if FR and len(FR) > 1: bake_value(m.node_tree, b.inputs['Coat Weight'].path_from_id('default_value'), FR, [float(k(f)) for f in FR])
    else: b.inputs['Coat Weight'].default_value = 1.
def dinner(FR, y=1330., chairs_=range(10), tm=float):
    """The table inside, set, its ten chairs round it, and the bulbs over it."""
    Table(FR, M=lambda f: Matrix.Translation((0, y, FL)), hat=lambda f, i: 1., fold=lambda f, i: 0., taut=lambda f: 1., tm=tm); K = chair_set(); [chair_at(K, M=Matrix.Translation((0, y, FL)) @ seat_M(i)) for i in chairs_]
    for i, q in enumerate(np.arange(GY+110, GY+GL-60, 175)): festoon([FR[0]], lambda f, q=q: np.vstack([sag((s_*(GW-20), q, FL+330), (s_*0+(GW-20 if s_ < 0 else 0)*0, q, FL+330), 34)[::s_ and 1] if s_ < 0 else sag((0, q, FL+330), (GW-20, q, FL+330), 34) for s_ in (-1, 1)]), 16, name='inbulbs%d' % i, k=lambda f: 14.)
def spill(p=1.):
    """Warm light that falls out of the house on the lawn."""
    o = area('spill', (0, GY-22, FL+230), (0, 0, -120), 560, 9000000*p, '#FFBE66', 300); o.visible_camera = o.visible_glossy = False
def warm(FR, k=lambda f: 1., p=1., y=1330.):
    """The light inside: lamps under the roof that nobody sees."""
    for i, (x, yy, s, e, to) in enumerate(((0, y-150, 220, 1500000, 40), (0, y+250, 260, 1900000, 40), (0, y+700, 260, 1900000, 40), (0, GY+60, 130, 450000, -120))):
        o = area('warm', (x, yy, FL+300), (x, yy+(to-40)*.6, FL), s, 1., '#FFBE66'); o.visible_camera = o.visible_glossy = False; bake_value(o.data, 'energy', FR, [e*p*float(k(f)) for f in FR])

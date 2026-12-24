"""0-56: an old iron lock on a blue gate, rain on it, morning sun. It springs open; the chain runs out through the bars, faster and faster, and falls.
490-504: the last chair has become the lock again: the lens draws back from its bolt and is where it was."""
from ten.independence.things import *
A, Z_ = START['i01_lock'], START['i06_again']; BOUNCES = (5, 2); OPEN = 14; GO = 19
def iron(name='i-iron', hex_='#3A4152', rust=.5, rough=.42):
    """Old forged iron: dark, polished at the edges by hands, rust in the corners."""
    m, k = fresh(name, hex_, rough=rough, metal=1., spec=.5)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; g = N('ShaderNodeNewGeometry'); n1, n2 = noise(P, .7, 6, .65), noise(P, 5., 5, .7); edge = rng(g.outputs['Pointiness'], .52, .60, 0, 1, True); r = M('MULTIPLY', rng(M('ADD', M('MULTIPLY', n1, .6), M('MULTIPLY', n2, .4)), .50, .66, 0, 1, True), rust); c = mix_(edge, hex_, '#AEB6C6'); c = mix_(r, c, '#7A4322'); K_(c, b.inputs['Base Color']); K_(M('SUBTRACT', 1., M('MULTIPLY', r, .9)), b.inputs['Metallic']); K_(rng(n2, .3, .7, rough-.12, rough+.18), b.inputs['Roughness']); K_(bump(M('ADD', M('MULTIPLY', n2, .5), n1), .35, .05), b.inputs['Normal']); return m
def gate_paint(name='i-gate', hex_='#1C55EE'):
    """Thick gloss paint on iron, coat over coat."""
    m, k = fresh(name, hex_, rough=.24, coat=.8, coat_rough=.06, spec=.5)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; n1, n2 = noise(P, .5, 4, .6), noise(P, 3.2, 5, .7); K_(mix_(rng(n1, .35, .7, 0, 1, True), hex_, '#1746CC'), b.inputs['Base Color']); K_(rng(n2, .35, .7, .16, .40), b.inputs['Roughness']); K_(bump(M('ADD', n1, M('MULTIPLY', n2, .35)), .30, .10), b.inputs['Normal']); return m
def lock(F, spring):
    """The padlock, 8 cm wide: a forged body, brass round the keyhole, a shackle that jumps. spring(f): 0 shut, 1 open. Origin: middle of the shackle's bow."""
    root = empty('lock'); ir = iron('i-lockiron', '#454D60', .45, .34); br = brass('i-lockbrass', '#D9A24C', .22); P = []
    for t in np.linspace(0, 2*math.pi, 120, endpoint=False): x = 4.0*math.copysign(abs(math.cos(t))**.55, math.cos(t)); z = 3.7*math.copysign(abs(math.sin(t))**.62, math.sin(t)); P.append((x*(1 if z > 0 else 1-.10*(-z/3.7)**2), z))
    body = slab(P, -1.5, 1.5, .55, ir, 'body', root, 7); body.rotation_euler = (math.pi/2, 0, 0); body.location = (0, 0, -7.0); rim = slab([(x*.84, z*.84) for x, z in P], 1.35, 1.74, .16, ir, 'face', root); rim.rotation_euler = (math.pi/2, 0, 0); rim.location = (0, 0, -7.)
    for x, z in ((-2.6, -4.6), (2.6, -4.6), (-2.35, -9.2), (2.35, -9.2)): b = ball('rivet', .30, br, (x, -1.72, z), 24, root); b.scale = (1, .6, 1)
    o = turned_('escutcheon', [(0, 0), (1.35, 0), (1.45, .08), (1.35, .22), (1.05, .28), (.95, .20), (0, .20)], br, 64, root, (0, -1.70, -6.9), 'y'); o.rotation_euler = (math.pi/2, 0, 0); k = principled('i-hole', '#05060C', rough=.9, spec=.1); h = turned_('hole', [(0, 0), (.30, 0)], k, 32, root, (0, -1.93, -6.65), 'y'); h.rotation_euler = (math.pi/2, 0, 0); mesh_obj('slot', [(-.13, -1.935, -6.7), (.13, -1.935, -6.7), (.20, -1.935, -7.55), (-.20, -1.935, -7.55)], [(0, 1, 2, 3)], k, False, root)
    sh = empty('shackle', (0, 0, 0), root); st = iron('i-steel', '#8D96A8', .22, .24); R = 2.15; tube('bow', [(-R, 0, -4.6), (-R, 0, -1.8)]+[(R*math.cos(a), 0, R*math.sin(a)-1.3) for a in np.linspace(math.pi, 0, 30)]+[(R, 0, -1.8), (R, 0, -3.6)], .62, st, 28, 6, sh)
    bake(sh, F, [Matrix.Translation((0, 0, 1.9*spring(f))) @ Matrix.Translation((-R, 0, 0)) @ Matrix.Rotation(math.radians(74*max(0, spring(f)-.35)/.65), 4, 'Z') @ Matrix.Translation((R, 0, 0)) for f in F]); return root
def link_mesh():
    r, L, R = .36, 1.25, .98; P = [(R*math.cos(a), L+R*math.sin(a), 0) for a in np.linspace(0, math.pi, 14)]+[(R*math.cos(a), -L+R*math.sin(a), 0) for a in np.linspace(math.pi, 2*math.pi, 14)]; P = np.array(P+[P[0]]); P, _ = along(P, .35); n = len(P)-1; P = P[:n]; T = np.roll(P, -1, 0)-np.roll(P, 1, 0); T /= np.linalg.norm(T, axis=1)[:, None]; Z = np.array([0, 0, 1.]); N = np.cross(T, Z); a = np.linspace(0, 2*math.pi, 16, endpoint=False); V = (P[:, None]+r*(np.cos(a)[None, :, None]*N[:, None]+np.sin(a)[None, :, None]*Z)).reshape(-1, 3); F = [(i*16+j, i*16+(j+1) % 16, ((i+1) % n)*16+(j+1) % 16, ((i+1) % n)*16+j) for i in range(n) for j in range(16)]; o = mesh_obj('link', V, F, iron('i-chain', '#9AA3B4', .30, .28), True); me = o.data; bpy.data.objects.remove(o); return me
PITCH = 3.0
def drops_on(boxes, n, seed=3, name='rain'):
    """Rain on painted iron: beads, some of them drawn out by their own weight. boxes: (x0, x1, y of the face, z0, z1)."""
    g = np.random.default_rng(seed); w = principled('i-rain', '#FFFFFF', rough=0., trans=1., ior=1.333, spec=.5); parts = []
    for x0, x1, y, z0, z1 in boxes:
        for _ in range(n): r = min(.42, g.lognormal(-2.05, .55)); x, z = g.uniform(x0+.1, x1-.1), g.uniform(z0, z1); parts.append((*ball_part((x, y-.02*r, z), r, (1, .55, 1.+.5*(r > .22)), 8, 12), 0))
    o = merged(name, parts, [w], True); o.visible_shadow = False; return o
def bars(mat, xs, z0, z1, w=2.4, parent=None, rails=(18.,), span=None):
    for x in xs: o = rbox('bar', w, w, z1-z0, .28, mat, 3, (x, 0, (z0+z1)/2), parent)
    for z in rails: rbox('rail', span[1]-span[0], 1.6, 5.2, .3, mat, 3, ((span[0]+span[1])/2, 0, z), parent)
def build(F):
    FR = list(F); t_ = lambda f: f if f < 300 else -.01; cam = begin(50); deep_rays_(); s = daylight(az=212, el=24, power=6.6, hex_='#FFE2B0', sky_hex='#7FA8FF', sky=.40, angle=.5); dawn(s, k=.55, glow_=0.)
    gobo(s, (0, 0, -6), 60, (2, 2), (34., 34.), 1.4, 34, 4, 18, (6, 8), 300); gp = gate_paint()
    bars(gp, (-37.3, -26.5, -15.7, -4.6, 4.6, 15.7, 26.5, 37.3), -80, 90, rails=(19., -41.), span=(-90, 90)); [rbox('stile', 3.4, 3.4, 170, .4, gp, 3, (x, 0, 5)) for x in (-4.6, 4.6)]
    # behind the bars: the meadow in the sun, far out of focus
    m = bpy.data.materials.new('i-beyond'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K = nt.nodes.new, nt.links.new; tc, sp, cr, e, o_, nz, ad = (N('ShaderNode'+q) for q in ('TexCoord', 'SeparateXYZ', 'ValToRGB', 'Emission', 'OutputMaterial', 'TexNoise', 'Math')); K(tc.outputs['Object'], sp.inputs[0]); ml = N('ShaderNodeMath'); ml.operation = 'MULTIPLY_ADD'; ml.inputs[1].default_value = 1/900.; ml.inputs[2].default_value = .5; K(sp.outputs[2], ml.inputs[0]); nz.inputs['Scale'].default_value = .02; K(tc.outputs['Object'], nz.inputs['Vector']); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = .035; K(nz.outputs[0], ad.inputs[0]); K(ml.outputs[0], ad.inputs[2]); K(ad.outputs[0], cr.inputs[0]); q = cr.color_ramp.elements; q[0].position, q[1].position = .20, .95; q[0].color, q[1].color = (*lin('#2B5F48'), 1), (*lin('#2F74F2'), 1)
    for p, c in ((.44, '#6E9A62'), (.51, '#C9D6A6'), (.57, '#FFF0D2'), (.66, '#A9CBFF')): w = q.new(p); w.color = (*lin(c), 1)
    K(cr.outputs[0], e.inputs[0]); e.inputs[1].default_value = 1.0; K(e.outputs[0], o_.inputs[0]); mesh_obj('beyond', [(-900, 700, -450), (900, 700, -450), (900, 700, 450), (-900, 700, 450)], [(0, 1, 2, 3)], m, False)
    # the lock: springs, swings, falls
    d = lambda f: t_(f)-OPEN; sp_ = lambda f: 0. if d(f) < 0 else min(1.25, 1-math.exp(-d(f)/1.1)*math.cos(d(f)*1.4)); L = lock(FR, sp_); M = []
    for f in FR:
        t = t_(f); u = max(0, t-GO); sw = .8*math.sin(t*.16) if t < OPEN else 7*math.exp(-d(f)/7.)*math.sin(d(f)*.9); M.append(Matrix.Translation((1.1*u*.35, -3.6-.55*u, 1.4-.42*u*u)) @ Matrix.Rotation(math.radians(-3.+sw-4.5*u), 4, 'Y') @ Matrix.Rotation(math.radians(-8+7.*u), 4, 'X') @ Matrix.Rotation(math.radians(7), 4, 'Z'))
    bake(L, FR, M, [t_(f) < GO+15 for f in FR]); rain = drops_on([(-3.2, 3.2, -1.95, -10., -4.2)], 46, 9, 'rain-lock'); rain.parent = L
    # the chain: round both stiles, and out it goes
    turn = lambda s_: [(6.9*s_, -1.4, 0), (8.1*s_, .8, .3), (6.9*s_, 3.0, .6)]
    C = bez((-58, -4.4, 46), (-34, -4.0, 26), (-17, -3.4, 9.), (-7.4, -3.3, 3.2), (0, -3.4, 1.6), (6.6, -3.2, 1.0), (8.6, .2, -.6), (5.0, 3.4, -1.8), (-4.0, 3.5, -2.6), (-8.4, .4, -4.0), (-6.4, -3.4, -6.4), (1.0, -4.2, -11.), (4.2, -4.6, -22.), (4.6, -4.8, -44.), (4.6, -4.8, -90.), (4.6, -4.8, -240.), n=30); C, U = along(C, .25); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; me = link_mesh(); run_ = lambda t: 0. if t < GO-3 else .030*(t-GO+3)**2.5; NL = int(U[-1]/PITCH); s0 = 0.
    for i in range(int(172/PITCH)):
        M, vis = [], []; u0 = 24+i*PITCH
        for f in FR:
            t = t_(f); g = run_(t); u = u0+g; w = math.exp(-g/60.); p = np.array([np.interp(u, U, C[:, q]) for q in range(3)]); q_ = np.array([np.interp(u, U, T[:, q]) for q in range(3)]); jit = .5*math.sin(i*2.3+t*2.1)*min(1, g/20.); p = p+np.array([jit, -.5*abs(jit), .4*jit]); y = Vector(q_).normalized(); x = y.cross(Vector((0, 1, .2))).normalized(); z = x.cross(y); R = Matrix((x, y, z)).transposed().to_4x4(); M.append(Matrix.Translation(p) @ R @ Matrix.Rotation(math.pi/2*(i % 2)+.35+.25*math.sin(i*1.7+g*.1), 4, 'Y')); vis.append(u < U[-1]-3)
        o = link(bpy.data.objects.new('link', me)); bake(o, FR, M, vis)
    drops_on([(x-1.1, x+1.1, -1.24, -30, 30) for x in (-15.7, 15.7)], 60); drops_on([(x-1.5, x+1.5, -1.74, -34, 34) for x in (-4.6, 4.6)], 110, 5); drops_on([(-30, 30, -.84, 16.6, 21.4)], 150, 7)
    c = bpy.data.objects['window-card'] if 'window-card' in bpy.data.objects else None; card_((-34, -60, 34), (0, 0, -4), 40, 56, 6.); area('front', (30, -70, 10), (0, 0, -4), 40, 16000., '#BFD4FF')
    P0 = ((3.2, -40., -2.6), (.3, 0, -4.4), 0., 50, 8., (0, -4., -6.))
    a = path_cam([(-3, *P0), (12, (2.6, -38.2, -2.8), (.2, 0, -4.4), 0., 50, 8., (0, -4., -6.)), (24, (-3., -42., -1.), (.2, 0, -3.4), -2.5, 44, 8., (0, -4., -3.)), (40, (-7., -50., 3.), (.6, 0, -1.), -3., 40, 8., (0, -3., 0.)), (59, (-1., -58., 4.), (0, 0, 1.), 0., 40, 8., (0, 0., 0.))])
    b = path_cam([(-3, (4.4, -9., -6.6), (-1., -2., -6.9), 9., 50, 11., (0, -2.6, -6.9)), (4, (3.9, -24., -4.6), (0, 0, -5.4), 3., 50, 9., (0, -3.6, -6.4)), (9, (3.24, -39.7, -2.66), (.29, 0, -4.42), .15, 50, 8., (0, -4., -6.)), (14, (3.1741, -39.1216, -2.6976), (.2697, 0, -4.4), 0., 50, 8., (0, -4., -6.)), (17, (3.04, -38.76, -2.735), (.2476, 0, -4.4), 0., 50, 8., (0, -4., -6.))])
    global WHERE; WHERE = dict(lock=(L, (0, 0, -7))); Cam(cam, lambda f: a(f) if f < 300 else b(f-Z_), FR); return None, lambda f: dict(bloom=.10, vig=.14, contrast=1.10, sat=1.05)
def deep_rays_():
    c = bpy.context.scene.cycles; c.max_bounces = 7; c.transmission_bounces = 6; c.glossy_bounces = 4
def card_(*a):
    from ten.company.things import window_card
    return window_card(*a)

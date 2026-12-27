"""Things for the frozen street: water and coffee that hang in the air, sparks, a bicycle, umbrellas, sheets of paper, wet ground. Everything stands still, so it is worked out once and kept."""
from ten.small.world import *
from scipy.ndimage import gaussian_filter
def cyl(name, r, h, mat, loc=(0, 0, 0), seg=32, r2=None, parent=None):
    """A plain cylinder along z (r2: other radius at the top)."""
    a = np.arange(seg)*2*math.pi/seg; r2 = r if r2 is None else r2; V = [(q*math.cos(b), q*math.sin(b), z) for q, z in ((r, -h/2), (r2, h/2)) for b in a]; F = [(i, (i+1) % seg, seg+(i+1) % seg, seg+i) for i in range(seg)]+[tuple(range(seg))[::-1], tuple(range(seg, 2*seg))]; o = mesh_obj(name, V, F, mat, smooth=False, parent=parent); o.location = loc; return o
def liquid(key, P, r=.0045, vox=.0045, mat=None, blur=1.0, level=.32):
    """A skin of water round a cloud of points (each with its own weight)."""
    c = CACHE+'liq-%s.npz' % key
    if not os.path.exists(c):
        from skimage.measure import marching_cubes
        Q, w = P; lo = Q.min(0)-.03; n = np.ceil((Q.max(0)+.03-lo)/vox).astype(int); g = np.zeros(n, np.float32); i = np.floor((Q-lo)/vox-.5); f = (Q-lo)/vox-.5-i; i = i.astype(int)
        for d in np.ndindex(2, 2, 2): k = np.prod([np.where(d[a], f[:, a], 1-f[:, a]) for a in range(3)], 0); np.add.at(g, tuple(np.clip(i+np.array(d), 0, n-1).T), np.float32(k*w))
        g = gaussian_filter(np.minimum(g, 3.), blur*r/vox); V, F, N, _ = marching_cubes(np.minimum(g, 1.2), level); np.savez(c, V=np.float32(V*vox+lo+vox*.5), F=np.int32(F)); print(key, 'water', n, len(V), flush=True)
    z = np.load(c); return np_mesh(key, z['V'], z['F'][:, ::-1], mat or fluid(), smooth=True)
def fluid(name='h2o', tint='#EAF6FF', ior=1.333, rough=.0):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*lin(tint), 1); b.inputs['Transmission Weight'].default_value = 1.; b.inputs['Roughness'].default_value = rough; b.inputs['IOR'].default_value = ior; return m
def sheet(o, d, side, up, age, n, seed, vl=(1.0, 3.0), vz=(1.2, 3.6), v=6., g=9.81, hole=.55, spread=.35):
    """Water thrown up by a wheel: every point has an age; the older it is, the further out it flew and the more holes it has."""
    r = np.random.default_rng(seed); a = age*r.random(n)**.75; e = r.random(n); k = .5+.5*np.sin(e*5+a*9); vl_, vz_ = vl[0]+(vl[1]-vl[0])*e**1.2, vz[0]+(vz[1]-vz[0])*(1-(e-.45)**2*2.2)*(.9+.1*k); o, d, side, up = map(lambda q: np.asarray(q, float), (o, d, side, up)); P = o-d*(v*a)[:, None]*spread+side*(vl_*a)[:, None]+up*(vz_*a-g*a*a/2)[:, None]; P = P+(curl(P*1., 5.5, seed)*.022+curl(P*1., 17., seed+1)*.006)*(a/age)[:, None]
    q = np.stack([e*3.1, a*22, np.full(n, seed*3.7)], 1); h = .5+.5*vnoise(q, 2.2, seed)+.35*vnoise(q, 6.5, seed+2); w = ss(h, hole*(a/age)*1.35-.05, hole*(a/age)*1.35+.16); keep = (w > .02) & (P[:, 2] > .004); return P[keep], (.62*w*(1.15-.45*a/age))[keep]
def drops(P, r, mat=None, name='drops', seed=0, sq=.12):
    """Little balls of water at P."""
    g = np.random.default_rng(seed); u = np.linspace(0, math.pi, 8)[1:-1]; v = np.arange(10)*math.pi/5; b = np.array([[0, 0, 1.]]+[[math.sin(a)*math.cos(c), math.sin(a)*math.sin(c), math.cos(a)] for a in u for c in v]+[[0, 0, -1.]]); q = [(0, 1+i, 1+(i+1) % 10) for i in range(10)]+[t for j in range(5) for i in range(10) for t in ((1+j*10+i, 1+(j+1)*10+i, 1+(j+1)*10+(i+1) % 10), (1+j*10+i, 1+(j+1)*10+(i+1) % 10, 1+j*10+(i+1) % 10))]+[(51+(i+1) % 10, 51+i, 61) for i in range(10)]; n = len(P); s = np.asarray(r)[:, None]*(1+g.normal(0, sq, (n, 3))); return np_mesh(name, (np.asarray(P)[:, None]+b[None]*s[:, None]).reshape(-1, 3), (np.array(q)[None]+np.arange(n)[:, None, None]*62).reshape(-1, 3), mat or fluid(), smooth=True)
def ribbons(name, A, B, C, w, mat, up=None):
    """Thin bright streaks, bent: from A over B to C (flat strips crossed at a right angle, so they are seen from everywhere)."""
    n = len(A); t = np.linspace(0, 1, 5)[None, :, None]; P = (1-t)**2*A[:, None]+2*t*(1-t)*B[:, None]+t*t*C[:, None]; d = C-A; d /= np.linalg.norm(d, axis=1)[:, None]+1e-9; u = np.cross(d, [.3, .2, 1.]); u /= np.linalg.norm(u, axis=1)[:, None]+1e-9; v = np.cross(d, u); k = np.array([.35, .8, 1., .8, .15])[None, :, None]; W = np.asarray(w)[:, None, None]*k; V = np.concatenate([P-u[:, None]*W, P+u[:, None]*W, P-v[:, None]*W, P+v[:, None]*W], 1).reshape(-1, 3); q = np.concatenate([[[i, i+1, i+6, i+5], [i+10, i+11, i+16, i+15]] for i in range(4)]); return np_mesh(name, V, (q[None]+np.arange(n)[:, None, None]*20).reshape(-1, 4), mat)
def sparks(o, d, n=1300, seed=1, reach=(.25, 2.2), cone=.32, k=60.):
    g = np.random.default_rng(seed); o, d = np.asarray(o, float), np.asarray(d, float); d /= np.linalg.norm(d); D = d+g.normal(0, cone, (n, 3))*np.array([1, 1, .8]); D /= np.linalg.norm(D, axis=1)[:, None]; v = g.uniform(5, 13, n); t = g.random(n)**.8*(reach[1]/9.); dt = g.uniform(.004, .011, n)*(1+t*3); f = lambda s: o+D*(v*s*(1-.9*s))[:, None]+np.array([0, 0, -4.905])*(s*s)[:, None]; A, B, C = f(t), f(t+dt/2), f(t+dt); L = []
    for i, (h, c, e) in enumerate((('#FFF3D0', 1.5, 0.), ('#FFC15A', 1., .07), ('#FF7A1E', .7, .15))): s = (t >= e) & (t < (.07, .15, 9.)[i]); s = s & (C[:, 2] > .01); L.append(ribbons('spark', A[s], B[s], C[s], g.uniform(.0004, .0010, s.sum()), emission('spark%d' % i, h, k*c)))
    b = g.choice(n, n//14, False); m = 7; X = np.repeat(C[b], m, 0); E = g.normal(size=(len(X), 3)); E /= np.linalg.norm(E, axis=1)[:, None]; l = g.uniform(.01, .045, len(X))[:, None]; s = X[:, 2] > .03; L.append(ribbons('burst', X[s], (X+E*l*.5)[s], (X+E*l)[s], np.full(s.sum(), .0004), emission('spark1', '#FFC15A', k))); return L
def umbrella(name, hex_='#101216', r=.56, h=.20, wet=.6, root=None):
    """Canopy with eight taut fields, ribs, stick and hook. Origin: the hand on the stick; the top is .74 above."""
    o = root or empty(name); n, m = 64, 14; a = np.linspace(0, 2*math.pi, n, endpoint=False); s = np.linspace(0, 1, m); A_, S = np.meshgrid(a, s, indexing='ij'); c = np.abs(((A_*8/(2*math.pi)) % 1)-.5)*2; e = 1-(1-c**2.2)*.085*S**2.2; R = r*S*e; Z = .74-h*(S**2.1)*(1+.10*(1-c)*S)+.012*np.sin(A_*8)*0; V = np.stack([R*np.cos(A_), R*np.sin(A_), Z], -1).reshape(-1, 3); i = np.arange(n*m).reshape(n, m); j = np.roll(i, -1, 0); Q = np.stack([i[:, :-1], i[:, 1:], j[:, 1:], j[:, :-1]], -1).reshape(-1, 4); cloth = bpy.data.materials.get('umb-'+hex_) or principled('umb-'+hex_, hex_, rough=.42, coat=wet, coat_rough=.12, sheen=.2); k = np_mesh('canopy', V, Q, cloth, smooth=True); k.parent = o; st = principled('steel', '#B9BEC6', rough=.22, metal=1.); wd = principled('grip', '#2B1A10', rough=.35, coat=.5)
    for q in range(8): b = 2*math.pi*(q+.5)/8+math.pi/8; P = [(r*x*math.cos(b), r*x*math.sin(b), .74-h*x**2.1-.006) for x in np.linspace(.03, 1.02, 9)]; tube('rib', P, .0017, st, 6, 2, o); tube('strut', [(.012*math.cos(b), .012*math.sin(b), .50), (r*.5*math.cos(b), r*.5*math.sin(b), .74-h*.5**2.1-.008)], .0015, st, 6, 2, o)
    tube('stick', [(0, 0, -.06), (0, 0, .80)], .0055, st, 12, 2, o); tube('hook', [(0, 0, -.02), (0, 0, -.10), (0, .012, -.135), (0, .04, -.15), (0, .068, -.135), (0, .078, -.105)], .0105, wd, 12, 6, o); return o
def paper(n, box, seed=0, size=(.21, .297)):
    """Sheets of paper caught by the wind."""
    g = np.random.default_rng(seed); O = []; m = bpy.data.materials.get('paper')
    if not m:
        p = CACHE+'page.png'
        if not os.path.exists(p):
            from PIL import ImageDraw
            im = PI.new('L', (840, 1188), 246); d = ImageDraw.Draw(im); y = 90; d.rectangle((90, y, 430, y+34), fill=40); y += 90
            while y < 1080: w = 660 if g.random() > .22 else int(g.uniform(200, 560)); x = 90; [d.rectangle((90+a, y, 90+min(a+b, w), y+11), fill=int(g.uniform(70, 120))) for a, b in [(k*58+int(g.uniform(0, 8)), int(g.uniform(28, 50))) for k in range(12)] if a < w]; y += 27 if g.random() > .12 else 60
            im.save(p)
        m = bpy.data.materials.new('paper'); m.use_nodes = True; nt = m.node_tree; b = next(q for q in nt.nodes if q.type == 'BSDF_PRINCIPLED'); t = nt.nodes.new('ShaderNodeTexImage'); t.image = img(p); nt.links.new(t.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .6; b.inputs['Transmission Weight'].default_value = 0.; b.inputs['Subsurface Weight'].default_value = .25
    u, v = np.meshgrid(np.linspace(-.5, .5, 12), np.linspace(-.5, .5, 16), indexing='ij'); i = np.arange(12*16).reshape(12, 16); Q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); uv = np.stack([u+.5, v+.5], -1).reshape(-1, 2)[Q.ravel()]
    for k in range(n): a, b, c = g.uniform(-1, 1, 3); z = .05*(a*np.sin(u*3.4+b*3)+b*np.cos(v*4.2+c*3)+.6*c*np.sin((u+v)*5)); s = np_mesh('sheet', np.stack([u*size[0], v*size[1], z], -1).reshape(-1, 3), Q, m, uv, smooth=True); s.location = [g.uniform(*q) for q in box]; s.rotation_euler = g.uniform(-math.pi, math.pi, 3); O.append(s)
    return O
def wheel(root, R=.335, spokes=32, name='wheel', rim='#0D0E11', turn=0.):
    o = empty(name); o.parent = root; ru = principled('tyre', '#121315', rough=.7, coat=.35, coat_rough=.15); al = principled('rim'+rim, rim, rough=.25, metal=.8); st = principled('spoke', '#C9CED6', rough=.18, metal=1.)
    def tor(R_, r, mat, sy=1., n=128, m=16): a, b = np.meshgrid(np.arange(n)*2*math.pi/n, np.arange(m)*2*math.pi/m, indexing='ij'); V = np.stack([(R_+r*np.cos(b))*np.cos(a), r*sy*np.sin(b), (R_+r*np.cos(b))*np.sin(a)], -1).reshape(-1, 3); i = np.arange(n*m).reshape(n, m); Q = np.stack([i, np.roll(i, -1, 0), np.roll(np.roll(i, -1, 0), -1, 1), np.roll(i, -1, 1)], -1).reshape(-1, 4); q = np_mesh('ring', V, Q, mat, smooth=True); q.parent = o; return q
    tor(R-.017, .017, ru); tor(R-.040, .011, al, 1.1)
    # tread: little blocks round the tyre
    n = 90; a = np.repeat(np.arange(n)*2*math.pi/n, 3); y = np.tile([-.009, 0, .009], n); C = np.stack([(R-.0005-np.abs(y)*.35)*np.cos(a), y, (R-.0005-np.abs(y)*.35)*np.sin(a)], 1); bx = np.array([[x, q, z] for x in (-.0045, .0045) for q in (-.0032, .0032) for z in (-.0012, .0016)]); T = np.stack([-np.sin(a), 0*a, np.cos(a)], 1); N = np.stack([np.cos(a), 0*a, np.sin(a)], 1); V = C[:, None]+T[:, None]*bx[None, :, :1]+np.array([0, 1, 0])*bx[None, :, 1:2]+N[:, None]*bx[None, :, 2:]; f = np.array([[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [1, 5, 7, 3], [0, 2, 6, 4]]); t = np_mesh('tread', V.reshape(-1, 3), (f[None]+np.arange(len(C))[:, None, None]*8).reshape(-1, 4), ru); t.parent = o
    for k in range(spokes): a = 2*math.pi*k/spokes+turn; b = a+(.55 if k % 4 < 2 else -.55); s = -1 if k % 2 else 1; tube('spoke', [(.021*math.cos(b), s*.028, .021*math.sin(b)), ((R-.046)*math.cos(a), 0, (R-.046)*math.sin(a))], .0010, st, 6, 1, o)
    c = cyl('hub', .017, .072, al, (0, 0, 0), 24)
    if c: c.parent = o; c.rotation_euler = (math.pi/2, 0, 0)
    return o
def bicycle(col='#14161B', crank=-20.):
    """x: forward, z: up, the wheels stand on the ground. The front lamp is on."""
    r = empty('bike'); fr = principled('frame', col, rough=.28, coat=1., coat_rough=.08, metal=.3); bl = principled('black', '#0B0C0E', rough=.5); al = principled('alu', '#AEB4BD', rough=.25, metal=1.); T = lambda P, w, m=fr: tube('t', P, w, m, 14, 3, r); H = .335; wheel(r, H, name='rear', turn=.1).location = (0, 0, H); wheel(r, H, name='front', turn=.4).location = (1.02, 0, H)
    T([(.42, 0, .275), (.275, 0, .80)], .016); T([(.275, 0, .785), (.80, 0, .85)], .0165); T([(.842, 0, .745), (.42, 0, .275)], .0195); T([(.795, 0, .885), (.848, 0, .725)], .020); T([(.275, 0, .79), (.243, 0, .935)], .0135, al)
    for s in (-1, 1): T([(.42, s*.028, .275), (.20, s*.055, .30), (0, s*.062, H)], .0095); T([(.275, s*.014, .785), (.12, s*.05, .54), (0, s*.062, H)], .0075); T([(.848, s*.030, .735), (.872, s*.052, .66), (.94, s*.054, .49), (1.02, s*.054, H)], .0105)
    T([(.790, 0, .90), (.785, 0, .945), (.875, 0, .985)], .014, al); T([(.875, -.30, 1.0), (.872, -.16, .992), (.878, 0, .985), (.872, .16, .992), (.875, .30, 1.0)], .0115, bl); [T([(.875, s*.20, .997), (.875, s*.302, 1.)], .0165, principled('gripr', '#17181B', rough=.85)) for s in (-1, 1)]; [T([(.892, s*.185, .985), (.945, s*.225, .955), (.945, s*.285, .945)], .0042, al) for s in (-1, 1)]; [T([(.90, s*.18, .985), (.985, s*.10, .99), (.93, s*.02, .84), (.90, 0, .70)], .0024, bl) for s in (-1, 1)]
    u, v = np.meshgrid(np.linspace(0, 1, 26), np.linspace(-1, 1, 15), indexing='ij'); w = .019+.058*np.clip((.62-u)/.62, 0, 1)**.7; V = np.stack([.10+.27*u, v*w, .955-.030*np.abs(v)**2.6-.016*np.sin(u*math.pi)+.010*(1-u)], -1).reshape(-1, 3); i = np.arange(26*15).reshape(26, 15); sd = np_mesh('saddle', V, np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4), bl, smooth=True); so = sd.modifiers.new('s', 'SOLIDIFY'); so.thickness = .024; so.offset = -1.; sd.parent = r
    c = math.radians(crank); ax = np.array([.42, 0, .275]); P = []
    for s in (-1, 1): e = ax+np.array([math.cos(c)*.17*s, s*.085, math.sin(c)*.17*s]); T([tuple(ax+np.array([0, s*.055, 0])), tuple(e-np.array([0, s*.012, 0]))], .0095, al); rbox('pedal', .095, .10, .020, .004, bl, 3, tuple(e+np.array([0, s*.045, 0])), r); P.append(Vector(e+np.array([0, s*.045, .012])))
    a = np.linspace(0, 2*math.pi, 90); cg = [(.42+.092*math.cos(x), -.045, .275+.092*math.sin(x)) for x in a]; T(cg, .0045, al); [T([(.42, -.045, .275), (.42+.09*math.cos(x), -.045, .275+.09*math.sin(x))], .006, al) for x in np.arange(5)*2*math.pi/5]; T([(.42+.02, -.045, .275+.093), (0, -.045, H+.042)], .0038, bl); T([(.42+.02, -.045, .275-.093), (0, -.045, H-.042)], .0038, bl); T([(.042*math.cos(x), -.045, H+.042*math.sin(x)) for x in a], .005, al)
    lamp = cyl('lamp', .026, .06, bl, (.955, 0, 1.0), 24)
    if lamp: lamp.rotation_euler = (0, math.pi/2, 0); lamp.parent = r
    f = ball('beam', .021, emission('beam', '#FFF4DE', 90.), (.984, 0, 1.0), 20, r); f.scale = (.35, 1, 1); q = ball('tail', .018, emission('tail', '#FF1D14', 40.), (.215, 0, .86), 16, r); q.scale = (.5, 1.1, 1.3); return r, P

def street(size=60., wet=.6, ripple=True):
    """Asphalt after an hour of rain: rough where it is high, a mirror where water stands, rings where drops have just hit."""
    m = pbr('street', 'asphalt_02', '2k', 2.6, 1.2, tint=(.62, .66, .74), coords='obj') if False else None; m = bpy.data.materials.new('street'); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); N, K = nt.nodes.new, nt.links.new; tc = N('ShaderNodeTexCoord'); D = '/opt/phe/cache/ph/tex/asphalt_02/'; import glob; F = glob.glob(D+'*'); f = lambda *k: next((p for p in F if any(q in os.path.basename(p).lower() for q in k)), None)
    mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1/2.6,)*3; K(tc.outputs['Object'], mp.inputs[0])
    def T(p, data): n = N('ShaderNodeTexImage'); n.image = img(p, data); K(mp.outputs[0], n.inputs[0]); return n
    c, r, h = T(f('diff', 'col'), False), T(f('rough', 'arm'), True), T(f('nor_gl', 'nor'), True)
    def noise(scale, det=3., rough=.55): n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = det; n.inputs['Roughness'].default_value = rough; K(tc.outputs['Object'], n.inputs['Vector']); return n.outputs[0]
    def rng(x, a, b_, c_, d): n = N('ShaderNodeMapRange', ); n.clamp = True; n.interpolation_type = 'SMOOTHSTEP'; K(x, n.inputs[0]); [setattr(n.inputs[i+1], 'default_value', v) for i, v in enumerate((a, b_, c_, d))]; return n.outputs[0]
    def mth(op, x, y): n = N('ShaderNodeMath'); n.operation = op; [K(v, n.inputs[i]) if hasattr(v, 'links') else setattr(n.inputs[i], 'default_value', v) for i, v in enumerate((x, y)) if v is not None]; return n.outputs[0]
    pud = rng(noise(.42, 2.5), .50-.10*wet, .60-.08*wet, 0., 1.); dk = N('ShaderNodeMix'); dk.data_type = 'RGBA'; dk.blend_type = 'MULTIPLY'; dk.inputs['Factor'].default_value = 1.; K(c.outputs[0], dk.inputs[6]); mm = N('ShaderNodeMix'); mm.data_type = 'RGBA'; K(pud, mm.inputs['Factor']); mm.inputs[6].default_value = (.34, .37, .43, 1); mm.inputs[7].default_value = (.15, .165, .20, 1); K(mm.outputs[2], dk.inputs[7]); K(dk.outputs[2], b.inputs['Base Color'])
    K(mth('MULTIPLY', rng(pud, 0, 1, 1., 0.), mth('ADD', mth('MULTIPLY', r.outputs[0], .30), .04)), b.inputs['Roughness']); b.inputs['Coat Weight'].default_value = .5; b.inputs['Coat Roughness'].default_value = .05; nm = N('ShaderNodeNormalMap'); K(h.outputs[0], nm.inputs[1]); K(rng(pud, 0., .8, .9, .0), nm.inputs[0])
    if ripple:
        v = N('ShaderNodeTexVoronoi'); v.voronoi_dimensions = '2D'; v.feature = 'F1'; v.inputs['Scale'].default_value = 3.4; v.inputs['Randomness'].default_value = 1.; K(tc.outputs['Object'], v.inputs['Vector']); s = v.outputs['Distance']; w = mth('MULTIPLY', mth('SINE', mth('MULTIPLY', s, 118.), None), rng(s, .02, .30, 1., 0.)); w2 = noise(9., 2.); hgt = mth('ADD', mth('MULTIPLY', w, .10), mth('MULTIPLY', w2, .22)); bp = N('ShaderNodeBump'); bp.inputs['Distance'].default_value = .010; K(pud, bp.inputs['Strength']); K(hgt, bp.inputs['Height']); K(nm.outputs[0], bp.inputs['Normal']); K(bp.outputs[0], b.inputs['Normal'])
    else: K(nm.outputs[0], b.inputs['Normal'])
    return np_mesh('street', [[-size, -size, 0], [size, -size, 0], [size, size, 0], [-size, size, 0]], [[0, 1, 2, 3]], m)
def bokeh(L, name='lights'):
    """Far lights: (x, y, z, radius, colour, strength)."""
    for x, y, z, r, h, k in L: ball(name, r, emission('b'+h, h, k), (x, y, z), 14)

def leather_ball(name='ball', R=.1115, white='#E6E8EA', dark='#0E58F2', n=260):
    """A football of twelve dark and twenty white panels, with real seams and grained, wet leather."""
    import itertools; ph = (1+5**.5)/2; I = np.array([p for a, b in itertools.product((-1, 1), repeat=2) for p in ((0, a, b*ph), (a, b*ph, 0), (b*ph, 0, a))], float); I /= np.linalg.norm(I, axis=1)[:, None]; T = [(I[i]+I[j]+I[k]) for i, j, k in itertools.combinations(range(12), 3) if min(I[i]@I[j], I[j]@I[k], I[i]@I[k]) > .4]; H = np.array(T); H /= np.linalg.norm(H, axis=1)[:, None]; u, v = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, n), indexing='ij'); u, v = np.tan(u*math.pi/4), np.tan(v*math.pi/4); V, Q = [], []
    for k in range(6): a = [u, v, np.ones_like(u)*(1 if k % 2 else -1)]; p = np.stack([a[(j-k//2) % 3] for j in range(3)], -1).reshape(-1, 3); i = np.arange(n*n).reshape(n, n)+k*n*n; q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); V.append(p); Q.append(q)
    V = np.concatenate(V); V /= np.linalg.norm(V, axis=1)[:, None]; a = np.arccos(np.clip(V@I.T, -1, 1))-.0; b = np.arccos(np.clip(V@H.T, -1, 1))-.055; D = np.concatenate([a, b], 1); o = np.argsort(D, 1)[:, :2]; d = np.take_along_axis(D, o, 1); s = d[:, 1]-d[:, 0]; pent = (o[:, 0] < 12)*1.; g = np.exp(-(s/.030)**2); puff = 1-np.exp(-(s/.16)); rr = R*(1-.020*g+.008*puff); ob = np_mesh(name, V*rr[:, None], np.concatenate(Q), None, smooth=True)
    for k, x in (('pent', pent), ('seam', g)): at = ob.data.attributes.new(k, 'FLOAT', 'POINT'); at.data.foreach_set('value', np.float32(x))
    m = principled('leather', white, rough=.34, coat=.75, coat_rough=.07); nt, bs, N, K = nodes_of(m); A1, A2 = N('ShaderNodeAttribute'), N('ShaderNodeAttribute'); A1.attribute_name, A2.attribute_name = 'pent', 'seam'; x, y = N('ShaderNodeMix'), N('ShaderNodeMix'); x.data_type = y.data_type = 'RGBA'; K(A1.outputs['Fac'], x.inputs['Factor']); x.inputs[6].default_value = (*lin(white), 1); x.inputs[7].default_value = (*lin(dark), 1); K(x.outputs[2], y.inputs[6]); K(A2.outputs['Fac'], y.inputs['Factor']); y.inputs[7].default_value = (*lin('#1A1C20'), 1); K(y.outputs[2], bs.inputs['Base Color']); tc, vo, bp = N('ShaderNodeTexCoord'), N('ShaderNodeTexVoronoi'), N('ShaderNodeBump'); vo.inputs['Scale'].default_value = 420.; K(tc.outputs['Object'], vo.inputs['Vector']); K(vo.outputs['Distance'], bp.inputs['Height']); bp.inputs['Strength'].default_value = .35; bp.inputs['Distance'].default_value = .0006; K(bp.outputs[0], bs.inputs['Normal']); ob.data.materials.append(m); return ob

def one_mesh(root, name):
    """All the parts of a built thing as one mesh (hundreds of copies cost nothing then)."""
    import bmesh; bm = bmesh.new(); mats = []; bpy.context.view_layer.update(); inv = root.matrix_world.inverted(); L = [o for o in root.children_recursive if o.type == 'MESH']
    for o in L:
        n = len(bm.faces); v0 = len(bm.verts); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table(); M = inv @ o.matrix_world
        for v in bm.verts[v0:]: v.co = M @ v.co
        m = o.data.materials[0] if o.data.materials else None; (m in mats) or mats.append(m); k = mats.index(m)
        for f in bm.faces[n:]: f.material_index = k; f.smooth = True
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); [me.materials.append(m) for m in mats]; [bpy.data.objects.remove(o) for o in L]; return me

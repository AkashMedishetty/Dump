"""204-252 April. A white wall behind a mango tree. The whole wall lies in the shade of the leaves; where the sun comes through it writes the digits."""
from ten.year27.things import *
A = START['y04_mango']; K_ = .13
def leaf_(n=9):
    a = np.linspace(0, 1, n); w = .115*np.sin(math.pi*a**.85)**.8+.004; V = [(x, s*q, -.10*x*x*2+.05*abs(s)) for x, q in zip(a, w) for s in (-1, 0, 1)]; return np.array(V), [(i*3+j, (i+1)*3+j, (i+1)*3+j+1, i*3+j+1) for i in range(n-1) for j in range(2)]
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(50); s_ = daylight(az=229, el=41, power=6.8, hex_='#FFF0D4', sky_hex='#2F6BFF', sky=.80, angle=.42); d = Vector(s_['dir']); g = np.random.default_rng(6)
    pl, k = fresh('y-plaster', '#FAFAF7', rough=.8, spec=.2); b, N, K__, M_, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; K__(bump(M_('ADD', M_('MULTIPLY', noise(P, .22, 6, .62), .8), M_('MULTIPLY', noise(P, 2.2, 5, .7), .25)), .30, .35), b.inputs['Normal']); wall(0, pl, 900)
    # between sun and wall: a dense crown with a hole in it, and leaves along the edge of the hole
    Y0_ = -30.; off = -d*(Y0_/d.y)*-1; blk = principled('gobo', '#000000'); lo, hi = np.array([-1150., -1450.]), np.array([1150., 1150.]); rings = [np.array([(lo[0], lo[1]), (hi[0], lo[1]), hi, (lo[0], hi[1])])]
    rings += level(-8.)
    sp = []; tries = field(62., (-1100, 1100), (-1400, 1100), True, .5, 3)
    for p in tries:
        if dist(p)[0] < -70 and g.uniform() < .42: r = g.uniform(14, 34); a = np.linspace(0, 2*math.pi, 13)[:-1]; e_, th = g.uniform(.45, 1.), g.uniform(0, 3); q = np.stack([np.cos(a)*r, np.sin(a)*r*e_], 1)*(1+.18*np.sin(3*a+th))[:, None]; c, s = math.cos(th), math.sin(th); sp.append(p+q@np.array([[c, s], [-s, c]]))
    def keep(Q):
        ok = D_edge(Q)
        for r in sp: c = r.mean(0); m = np.hypot(*(Q-c).T) < np.hypot(*(r-c).T).mean(); ok &= ~m
        return ok
    D_edge = lambda Q: dist(Q) < -8.
    from mathutils.geometry import delaunay_2d_cdt as cdt
    V, E_, n = [], [], 0
    for r in rings+sp: V += [Vector(p) for p in r]; E_ += [(n+i, n+(i+1) % len(r)) for i in range(len(r))]; n += len(r)
    v, _, f, *_ = cdt(V, E_, [], 0, 1e-4); v = np.array([p[:] for p in v]); f = np.array([t for t in f if len(t) == 3]); f = f[keep(v[f].mean(1))]
    at_ = lambda Q, y=Y0_: np.stack([Q[:, 0]*K_+d.x*y/d.y, np.full(len(Q), y), Q[:, 1]*K_+d.z*y/d.y], 1)          # the point at depth y whose shadow falls on Q
    thin = bpy.data.materials.new('y-thin'); thin.use_nodes = True; nt = thin.node_tree; nt.nodes.clear(); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); ou = nt.nodes.new('ShaderNodeOutputMaterial'); tr.inputs[0].default_value = (.06, .06, .06, 1); nt.links.new(tr.outputs[0], ou.inputs[0]); crown = mesh_obj('crown', at_(v), [tuple(t) for t in f], thin, False); shade_only(crown)
    LV, LF = leaf_(); Vs, Fs, C, TH, SZ, PH = [], [], [], [], [], []
    def add(c, th, L_): C.append(c); TH.append(th); SZ.append(L_); PH.append(g.uniform(0, 6))
    for ch, L_ in outlines():                                                                    # leaves that make the edge: they lie along it, tips a little into the light now and then
        for Q, h in L_:
            q, _ = along(np.vstack([Q, Q[:1]]), 13.); t = np.gradient(q, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; nn = np.stack([t[:, 1], -t[:, 0]], 1)
            for p, a, o in zip(q[:-1], t, nn):
                if dist(p+o*22)[0] > -13: continue                                             # not into the narrow corners
                L__ = g.uniform(46, 84); th = math.atan2(a[1], a[0])+(0 if g.uniform() < .5 else math.pi)+g.normal(0, .22); add(p+o*g.uniform(7, 15)-np.array([math.cos(th), math.sin(th)])*L__/2, th, L__)
    for p in tries:
        for _ in range(2):
            th, L__ = g.uniform(0, 6.3), g.uniform(90, 175); q = p+g.normal(0, 14, 2); e = q+np.outer(np.linspace(0, 1, 6), [math.cos(th), math.sin(th)])*L__
            if (dist(e) < -10).all(): add(q, th, L__)
    for p in field(15., (60, 340), (90, 380), True, .3, 8):                                      # the eye of the 0 is filled with small leaves, so no figure appears in it
        th, L__ = g.uniform(0, 6.3), g.uniform(40, 80); e = p+np.outer(np.linspace(0, 1, 6), [math.cos(th), math.sin(th)])*L__
        if (dist(e) < -8).all(): add(p, th, L__)
    C, TH, SZ, PH = map(np.array, (C, TH, SZ, PH)); nL = len(C); nv = len(LV); Fs = [tuple(int(i)+nv*k for i in q) for k in range(nL) for q in LF]
    def leaves(t):
        gu = .5+1.1*math.exp(-((t-2)/7.)**2)+.7*math.exp(-((t-30)/6.)**2); th = TH+.035*gu*np.sin(t*.55+PH)+.02*np.sin(t*1.3+PH*2); c_, s_1 = np.cos(th), np.sin(th); X = LV[None, :, 0]*SZ[:, None]; Y = LV[None, :, 1]*SZ[:, None]*1.15; Q = np.stack([C[:, 0:1]+X*c_[:, None]-Y*s_1[:, None]+1.5*gu*np.sin(t*.3), C[:, 1:2]+X*s_1[:, None]+Y*c_[:, None]], -1).reshape(-1, 2); return at_(Q, Y0_-3)
    o = mesh_obj('edge', leaves(T_(FR[0])), Fs, blk, False); shade_only(o); shape_anim(o, FR, [leaves(T_(f)) for f in FR])
    # what the lens sees of the tree: two hanging branches with green mangoes at the top right, one below on the left
    lm = through('y-leaf', '#2C6B34', '#7FB53A', .28, .30, .5); lm2 = through('y-leaf2', '#4E8B3A', '#A5CC48', .32, .32, .5); rib = principled('y-rib', '#9CBF6A', rough=.5); bk = principled('l-bark', '#6A5138', rough=.8); mm, k = fresh('y-mango', '#7DA63A', rough=.36, spec=.45, sss=.15)
    if k: b, N, K__, M_, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; sp_ = N('ShaderNodeSeparateXYZ'); K__(P, sp_.inputs[0]); K__(mix_(rng(noise(P, .9, 3, .5), .42, .62, 0, 1, True), mix_(rng(sp_.outputs[2], -4., 2.5, 0, 1, True), '#C9B23A', '#6F9E3A'), '#8DB546'), b.inputs['Base Color']); K__(bump(noise(P, 9., 3, .6), .05, .03), b.inputs['Normal'])
    Lm = [link_out(mesh_obj('lf', LV*21., LF, m_, True)) for m_ in (lm, lm2)]; u, w = np.meshgrid(np.linspace(0, math.pi, 24), np.linspace(0, 2*math.pi, 32, endpoint=False), indexing='ij'); X, Y, Z = 3.4*np.sin(u)*np.cos(w)*(1+.10*np.cos(u)), 3.0*np.sin(u)*np.sin(w), 4.6*np.cos(u); X = X+.9*np.sin((Z+1)*.42); MV = np.stack([X, Y, Z], -1).reshape(-1, 3); MF = [(i*32+j, (i+1)*32+j, (i+1)*32+(j+1) % 32, i*32+(j+1) % 32) for i in range(23) for j in range(32)]; mg = link_out(mesh_obj('mg', MV, MF, mm, True))
    for bi, (x0, z0, sx, n, y0, fr) in enumerate(((86., 88., -1, 24, -42., (0, 1)), (34, 98., -1, 18, -36., (0, 1)), (-84., -62., 1, 18, -44., (0,)))):
        root = empty('tree%d' % bi, (x0, y0, z0)); Pt = bez((0, 0, 0), (sx*20, -2, -7-3*bi), (sx*40, -4, -14-3*bi), (sx*58, -4, -23), n=20) if bi < 2 else bez((0, 0, 0), (18, -2, -4), (36, -4, -15), n=20); tube('twig', Pt, .5, bk, 10, 3, root)
        for i in range(n*3):
            q = Pt[int(g.uniform(.25, 1)*(len(Pt)-1))]; o = link(bpy.data.objects.new('l', Lm[int(g.uniform() < .35)]), root); an = g.uniform(-2.6, -.3) if g.uniform() < .8 else g.uniform(-3.4, .5); M0 = Matrix.Translation(q) @ Matrix.Rotation(-an, 4, 'Y') @ Matrix.Rotation(g.uniform(-.9, .9), 4, 'X') @ Matrix.Rotation(g.uniform(-.5, .5), 4, 'Z') @ Matrix.Scale(g.uniform(.7, 1.15), 4); o.matrix_basis = M0
        for j in fr:
            q = Pt[int((.45+.25*j)*(len(Pt)-1))]; h = 5+4*j; e = empty('hang', tuple(q), root); mesh_obj('stem', *tube_part((0, 0, 0), (0, 0, -h), .22, 8), principled('y-stem', '#7E9A4C', rough=.6), True, e); o = link(bpy.data.objects.new('m', mg), e); o.matrix_basis = Matrix.Translation((0, 0, -h-4.4)) @ Matrix.Rotation(1.+j*2, 4, 'Z') @ Matrix.Scale(1.25, 4); bake(e, FR, [Matrix.Translation(q) @ Matrix.Rotation(math.radians(5*noise1(T_(f)*.22, j+bi*2)), 4, 'Y') for f in FR])
        for q_ in root.children_recursive: q_.visible_shadow = False
        bake(root, FR, [Matrix.Translation((x0, y0, z0)) @ Matrix.Rotation(math.radians(1.6*noise1(T_(f)*.2, bi*2.)), 4, 'Y') for f in FR])
    Lens(K_, 50, fstop=11., size=1.).go(cam, FR); return None, lambda f: dict(bloom=.09, vig=.13, contrast=1.10, sat=1.04)

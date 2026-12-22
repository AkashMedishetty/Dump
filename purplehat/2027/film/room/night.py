"""The same hall as in hallight.py, at night, with everything in it: velvet rows, polished floor, truss, loudspeakers, satin, forty filament lamps, and on the stage the wall of rods with a hand four metres high. Used by r11_open (behind the ribbon) and r12_all."""
from room.hallight import *
from room import r04_light as LG, r09_seat as SE, r07_wake as WK
from mathutils.bvhtree import BVHTree
YW, ZW, SW = 880., 318., 8.2                                                                    # the wall of rods: where it stands, its middle, its scale
def chords(a, b, size=30., r=2.5, d=1.05, pitch=32.):
    """A square lattice truss from a to b as (points, faces) parts."""
    a, b = np.asarray(a, float), np.asarray(b, float); u = (b-a)/np.linalg.norm(b-a); L_ = np.linalg.norm(b-a); v = np.array([0, 1., 0]) if abs(u[1]) < .9 else np.array([1., 0, 0]); w_ = np.cross(u, v); h = size/2; c = [a+v*sv*h+w_*sw*h for sv, sw in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; out = [(*tube_part(p, p+u*L_, r, 18), 0) for p in c]; n = max(1, round(L_/pitch)); s = L_/n
    for i in range(n):
        for k in range(4): p, q = c[k], c[(k+1) % 4]; (p, q) = (p, q) if (i+k) % 2 else (q, p); out.append((*tube_part(p+u*s*i, q+u*s*(i+1), d, 10), 0))
    return out
def pleats(name, x0, x1, y, z0, z1, mat, n=15, amp=9., seed=1):
    """A hanging length of satin in deep pleats, wider towards the hem."""
    g = np.random.default_rng(seed); nu, nv = 260, 60; u, v = np.linspace(0, 1, nu), np.linspace(0, 1, nv); U, V = np.meshgrid(u, v, indexing='ij'); ph = np.cumsum(1+.55*np.sin(np.arange(nu)*.05+g.uniform(0, 6)))/nu; ph = ph/ph[-1]*n*2*math.pi; Y = amp*(.75+.35*V)*np.sin(ph)[:, None]+3*np.sin(ph*.37+1)[:, None]*V+1.5*np.sin(V*5+ph[:, None]*.2); X = x0+(x1-x0)*U+2.5*np.cos(ph)[:, None]; o = mesh_obj(name, np.stack([X, y+Y, z1+(z0-z1)*V], -1).reshape(-1, 3), [tuple(f) for f in grid(nu, nv)], mat); return o
def satin(name='r-satin', hex_='#0F43D6', light='#3F7BFF'):
    m, k = fresh(name, hex_, rough=.30, spec=.7, sheen=.25, sheen_tint='#9DBDFF')
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; lw = N('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .35; K_(mix_(rng(lw.outputs['Facing'], .1, .9, 0, 1, True), hex_, light), b.inputs['Base Color']); b.inputs['Anisotropic'].default_value = .6; P = N('ShaderNodeTexCoord').outputs['Object']; K_(bump(noise(mapping(P, (9., 1.2, 9.)), 1., 3, .6), .05, .05), b.inputs['Normal']); return m
def rods(F, A, hand_t):
    """The wall of r07_wake with only the hand. hand_t(local frame) -> frame of the hand's own move."""
    class Stop(Exception): pass
    q = np.load(os.path.join(os.path.dirname(__file__), 'hand.npz')); return q
def night_hall(F, A, on, level=1., wall=True):
    """on(t, row) -> 0..1, how far a row of lamps is lit. Returns the world and each(f)."""
    FR = list(F); T_ = lambda f: f-A; w = World('blue', (), ring=False, lit=(0, -40), back=1050., el=21., win=(330, 40, 700), pitch=470., bars=(2, 5), fill=.5, power=.6, sky=.22, glass=.20, wall_h=840., half=1000.); w.H.floor.data.materials[0] = polished(); w.H.key.visible_glossy = w.H.fill.visible_glossy = False; [setattr(n.inputs[0], 'default_value', (*lin('#2F66F0'), 1)) for n in bpy.data.materials['out'].node_tree.nodes if n.type == 'EMISSION']; I0 = Matrix.Identity(4); P = Place((0, 0, 0), 90.)
    # rows of velvet, seen from behind
    ve, wood, br, st = velvet(), oak(axis=2), brass(), coat('r-leg', '#0B0A4A', .42, .05, spec=.3); bV, bF = SE.pillow(SE.W_-3, SE.H_, 5.2, 2.0, 6, 60, 40); cV, cF = SE.pillow(SE.W_-4, 46., 6.2, 0., 1, 40, 40, 5); pV, pF = plate(rounded(SE.W_-6, SE.H_-6, 8., 10), 1.6, .4); back_ = merged('back', [(bV, bF, 0), (np.array(pV)@np.array([[1, 0, 0], [0, 0, 1], [0, 1, 0]]).T+[0, 2., -SE.H_/2+3], pF, 1)], [ve, wood]); pan = merged('pan', [(cV, cF, 0)], [ve]); aV, aF = plate(rounded(6.2, 41., 3., 12), 3.2, .5); wing = merged('arm', [(np.array(aV)*[1, -1, 1]+[0, 6., 62.], aF, 0), (*tube_part((0, -4, 0), (0, -4, 62.), 2.6, 24), 1)], [oak('r-oaky', axis=1), st], False); [setattr(o, 'hide_render', True) for o in (back_, pan, wing)]; W = SE.W_+3.4
    for r in range(6):
        y = -70+104.*r
        for sg in (-1, 1):
            for c in range(7):
                q = empty('seat', (sg*(96+W*c), y, 0), P.root); q.rotation_euler = (0, 0, math.pi); o = link(bpy.data.objects.new('b', back_.data), q); o.matrix_basis = Matrix.Translation((0, 4, 46)) @ Matrix.Rotation(math.radians(-9), 4, 'X') @ Matrix.Translation((0, 0, SE.H_/2)); o = link(bpy.data.objects.new('p', pan.data), q); o.matrix_basis = Matrix.Translation((0, 1., 45)) @ Matrix.Rotation(math.radians(-6), 4, 'X') @ Matrix.Translation((0, -24., 0)) @ Matrix.Rotation(-math.pi/2, 4, 'X'); o = link(bpy.data.objects.new('a', wing.data), q); o.location = (W/2, -12., 0)
            o = link(bpy.data.objects.new('a', wing.data), P.root); o.location = (sg*(96-W/2), y+12, 0); o.rotation_euler = (0, 0, math.pi)
    # stage, truss, loudspeakers, satin
    rbox('deck', 960, 330, 56, 1.2, principled('r-deck', '#0F3CC8', rough=.16, coat=.6, coat_rough=.05, spec=.4), loc=(0, 830, 28)); rbox('nose', 964, 3, 5, .8, principled('r-nose', '#F4F6FB', rough=.3), loc=(0, 664, 54.5)); al = alu('r-alu2', '#D3D7DE', .26, 2, .5); t_ = []
    for x in (-205., 205.): t_ += chords((x, 850, 56), (x, 850, 590))
    t_ += chords((-222, 850, 574), (222, 850, 574)); merged('arch', t_, [al])
    cone = turned('cone', [(0, .0), (19.8, .0), (20.8, .10), (21, -.4), (0, -.5)], twill('r-cone', '#1450D8', '#3F80FF', .34), 96, 1); sr = lathe('surround', [(20.7, 0)]+[(22.75-1.75*math.cos(a), 1.25*math.sin(a)) for a in np.linspace(0, math.pi, 14)]+[(25., 0)], rubber(), 96); fr = turned('frame', [(24.3, -.15), (24.3, .5), (28.6, .5), (28.9, 0)], al, 96, 1); [setattr(o, 'hide_render', True) for o in (cone, sr, fr)]; cab = principled('r-cab', '#0B0A4A', rough=.45, spec=.3); cones = []
    for sg in (-1, 1):
        for i in range(4):
            c = Vector((sg*318, 780, 56+35+70.5*i)); rbox('cab', 74, 60, 70, 2.2, cab, loc=tuple(c)); M_ = Matrix.Translation(c+Vector((0, -30.6, 0))) @ Matrix.Rotation(math.pi/2, 4, 'X')
            for s in (sr, fr): o = link(bpy.data.objects.new('s', s.data)); o.matrix_world = M_
            o = link(bpy.data.objects.new('c', cone.data)); cones.append((o, M_))
    for o, M_ in cones: bake(o, FR, [M_ @ Matrix.Translation((0, 0, sum(settle(T_(f), h, 1.9, 2.6, 1.6) for h in range(0, 60, 12) if T_(f) >= h))) for f in FR])
    sa = satin(); [pleats('drape', sg*400, sg*760, 985, 40, 640, sa, 17, 11., 3+sg) for sg in (-1, 1)]
    # the wall of rods with the hand
    if wall:
        q = np.load(os.path.join(os.path.dirname(__file__), 'hand.npz')); HO, HC, HF = q['open'].astype(float), q['curl'].astype(float), [tuple(map(int, f)) for f in q['faces']]; pi_ = .62; rp = .275; nx, nz = 62, 100; X, Z = np.meshgrid((np.arange(nx)-nx/2+.5)*pi_, (np.arange(nz)-nz/2+.5)*pi_*.866); X[1::2] += pi_/2; C_ = np.stack([X.ravel(), Z.ravel()], 1); n = len(C_); rad = np.hypot(C_[:, 0], C_[:, 1]+1)
        def high(t):
            o = .5+.5*math.cos((t-14)*.21); V = HC+(HO-HC)*clamp(.35+.65*o); s = 1.72; ti = math.radians(20+6*math.sin(t*.16)); ro = math.radians(7*math.sin(t*.26)); V = (V-[0., 1., 0.])*s; y, z = V[:, 1].copy(), V[:, 2].copy(); V[:, 2] = z*math.cos(ti)+y*math.sin(ti); x, y = V[:, 0].copy(), V[:, 1].copy(); V[:, 0], V[:, 1] = x*math.cos(ro)-y*math.sin(ro), x*math.sin(ro)+y*math.cos(ro); V[:, 2] += 4.6; tr = BVHTree.FromPolygons(V.tolist(), HF); h = np.zeros(n); lo, hi = V[:, :2].min(0)-1, V[:, :2].max(0)+1
            for i in np.nonzero(((C_ > lo) & (C_ < hi)).all(1))[0]:
                c = tr.ray_cast(Vector((C_[i, 0], C_[i, 1], 60)), Vector((0, 0, -1))); h[i] = max(c[0].z, 0) if c[0] is not None else 0
            for b in range(-24, 60, 12):
                if t > b: h = np.maximum(h, 2.1*np.exp(-((rad-(t-b)*1.35-7)/1.6)**2)*math.exp(-(t-b)/34))
            return h
        a = 2*math.pi*np.arange(10)/10; ring = np.stack([np.cos(a), np.sin(a)], 1); S = np.concatenate([np.c_[ring*rp, np.full(10, -6.)], np.c_[ring*rp, np.zeros(10)]]); j = np.arange(10); k = (j+1) % 10; m = 20; side = np.stack([j, k, 10+k, 10+j], 1); base = np.repeat(np.c_[C_, np.zeros(n)], m, 0)+np.tile(S, (n, 1)); up = np.arange(n).repeat(m); V = lambda t: np.stack([base[:, 0], -(base[:, 2]+high(t)[up]), base[:, 1]], 1)*SW; I = (side[None]+m*np.arange(n)[:, None, None]).reshape(-1, 4); tops = (np.arange(10, 20)[None]+m*np.arange(n)[:, None]); me = bpy.data.meshes.new('rods'); me.from_pydata(V(T_(FR[0])).tolist(), [], I.tolist()+tops.tolist()); me.update(); me.polygons.foreach_set('material_index', np.r_[np.zeros(len(I), int), np.ones(n, int)])
        for name, top in (('n-rod', 0), ('n-tip', 1)):
            mt, kk = fresh(name, '#1450E0', rough=.42, spec=.4); b, N, K_, M, rng, *_ = kk; sp = N('ShaderNodeSeparateXYZ'); K_(N('ShaderNodeTexCoord').outputs['Object'], sp.inputs[0]); hg = M('MULTIPLY', sp.outputs[1], -1./SW); c = N('ShaderNodeValToRGB'); K_(rng(hg, 0., 8., 0., 1.), c.inputs[0]); e = c.color_ramp.elements; e[0].color, e[1].color = (*lin('#0F3CC0' if top else '#0A2C9A'), 1), (*lin('#FFFFFF' if top else '#2E6BFF'), 1); x = c.color_ramp.elements.new(.05); x.color = (*lin('#2563EB'), 1); x = c.color_ramp.elements.new(.27); x.color = (*lin('#8DB4FF' if top else '#2563EB'), 1); K_(c.outputs[0], b.inputs['Base Color']); K_(c.outputs[0], b.inputs['Emission Color']); K_(rng(hg, 0., 3., .30 if top else .10, 1.9 if top else .3, True), b.inputs['Emission Strength']); me.materials.append(mt)
        o = link(bpy.data.objects.new('rods', me)); o.location = (0, YW, ZW); shape_anim(o, FR, [V(T_(f)) for f in FR]); rbox('plate', 62*pi_*SW+8, 6, 100*pi_*.866*SW+8, 1., principled('r-plate', '#07103F', rough=.7), loc=(0, YW+8, ZW))
    # lamps
    gm = LG.glass_mat(); src = LG.globe(w, gm, 40); par = [(*LG.coil(np.array([(sg*1.9*math.sin(q*math.pi)*(.6+.4*q), 4.5-9.5*q) for q in np.linspace(0, 1, 26)]), .42, .42, .11, 6, 9), 0) for sg in (-1, 1)]; rows, g = [], np.random.default_rng(12); [setattr(o, 'hide_render', True) for o in src]
    for r in range(7):
        m = emission('n-row%d' % r, '#FFFFFF', 1.); e = next(n for n in m.node_tree.nodes if n.type == 'EMISSION'); rows.append(e); f0 = merged('coil', par, [m]); f0.hide_render = True; y = 10.+118*r; d = y+398; zt = 230+.244*d
        for c in range(-4, 5):
            x = (c+(.5 if r % 2 else 0))*104.+g.uniform(-9, 9)
            if abs(x) > .46*d: continue
            q = empty('lamp', (x, y+g.uniform(-14, 14), zt-(34+.05*d)+(26 if (c+r) % 2 else -14)-g.uniform(0, 16)), P.root); q.scale = (1.35,)*3
            for o in src+[f0]: k_ = link(bpy.data.objects.new('l', o.data), q); k_.visible_shadow = k_.visible_diffuse = False
    warm = [area('warm', (0, 60+240*i, 420), (0, 60+240*i, 0), 520, 1., '#FFB574', 200) for i in range(3)]; stage = area('stage', (0, 330, 560), (0, 860, 230), 420, 1., '#EAF1FF', 90); front = area('front', (-120, -360, 520), (0, 300, 40), 300, 1., '#CFE0FF', 160)
    for o in warm+[stage, front]: o.visible_glossy = False
    def each(f):
        t = T_(f); K = [clamp(on(t, r)) for r in range(7)]; tot = sum(K)/7
        for e, k in zip(rows, K): LG.glow(e, k, 20.) if False else (e.inputs[0].__setattr__('default_value', (*lin('#FFA94F'), 1)), e.inputs[1].__setattr__('default_value', .02+26.*k**2.2))
        for i, o in enumerate(warm): o.data.energy = level*1.15e6*tot**1.5
        stage.data.energy = level*2.1e6*tot; front.data.energy = level*5.5e5*tot
        for n in ('n-tip', 'n-rod'):
            m = bpy.data.materials.get(n)
            if m: next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Alpha'].default_value = 1.
    return w, each

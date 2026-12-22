"""The same hall as in hallight.py, at night, with everything in it. The seats stand in the arcs that r02_draw drew: eight rows round the stage, two aisles. Above them filament lamps, on the stage the arch of truss, loudspeakers, satin, and the wall of rods with a hand four metres high that conducts it all. Used by r11_open (behind the ribbon) and r12_all."""
from room.hallight import *
from room import r04_light as LG, r09_seat as SE
from mathutils.bvhtree import BVHTree
YW, ZW, SW = 905., 322., 8.2                                                                    # the wall of rods: where it stands, its middle, its scale
CY, R0, DR, NR = 1010., 372., 100., 8                                                           # the rows: centre of the arcs, first radius, step, how many
HERO = dict(loc=(0., -352., 196.), dip=-1.5, lens=27.)
def chords(a, b, size=30., r=2.5, d=1.05, pitch=32.):
    """A square lattice truss from a to b as (points, faces) parts."""
    a, b = np.asarray(a, float), np.asarray(b, float); u = (b-a)/np.linalg.norm(b-a); L_ = np.linalg.norm(b-a); v = np.array([0, 1., 0]) if abs(u[1]) < .9 else np.array([1., 0, 0]); w_ = np.cross(u, v); h = size/2; c = [a+v*sv*h+w_*sw*h for sv, sw in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; out = [(*tube_part(p, p+u*L_, r, 18), 0) for p in c]; n = max(1, round(L_/pitch)); s = L_/n
    for i in range(n):
        for k in range(4): p, q = c[k], c[(k+1) % 4]; (p, q) = (p, q) if (i+k) % 2 else (q, p); out.append((*tube_part(p+u*s*i, q+u*s*(i+1), d, 10), 0))
    return out
def pleats(name, x0, x1, y, z0, z1, mat, n=15, amp=9., seed=1):
    """A hanging length of satin in deep pleats, wider towards the hem."""
    g = np.random.default_rng(seed); nu, nv = 260, 60; u, v = np.linspace(0, 1, nu), np.linspace(0, 1, nv); U, V = np.meshgrid(u, v, indexing='ij'); ph = np.cumsum(1+.55*np.sin(np.arange(nu)*.05+g.uniform(0, 6)))/nu; ph = ph/ph[-1]*n*2*math.pi; Y = amp*(.75+.35*V)*np.sin(ph)[:, None]+3*np.sin(ph*.37+1)[:, None]*V+1.5*np.sin(V*5+ph[:, None]*.2); X = x0+(x1-x0)*U+2.5*np.cos(ph)[:, None]; return mesh_obj(name, np.stack([X, y+Y, z1+(z0-z1)*V], -1).reshape(-1, 3), [tuple(f) for f in grid(nu, nv)], mat)
def satin(name='r-satin', hex_='#0F43D6', light='#3F7BFF', mask=None, ink='#FFFFFF'):
    """Heavy satin: brighter where it turns away, stretched highlights along the thread. mask: a picture printed on it (uv)."""
    m, k = fresh(name, hex_, rough=.30, spec=.7, sheen=.25, sheen_tint='#9DBDFF')
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; lw = N('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .35; c = mix_(rng(lw.outputs['Facing'], .1, .9, 0, 1, True), hex_, light); b.inputs['Anisotropic'].default_value = .6
    if mask is not None: tx = N('ShaderNodeTexImage'); tx.image = picture(name+'-m', mask); tx.interpolation = 'Cubic'; tx.extension = 'CLIP'; c = mix_(tx.outputs['Color'], c, ink); K_(rng(tx.outputs['Color'], 0, 1, .30, .55), b.inputs['Roughness'])
    K_(c, b.inputs['Base Color']); P = N('ShaderNodeTexCoord').outputs['Object']; K_(bump(noise(mapping(P, (9., 1.2, 9.)), 1., 3, .6), .05, .05), b.inputs['Normal']); return m
def shaft(a, b, r0, r1, name, hex_='#CFE0FF'):
    """A beam of light in the air: an open cone that adds light, bright along its middle, fading with distance. Returns its strength node."""
    a, b = Vector(a), Vector(b); m = bpy.data.materials.get(name); 
    if m is None:
        m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K_ = nt.nodes.new, nt.links.new
        def M(op, x, y=None): q = N('ShaderNodeMath'); q.operation = op; [K_(v, q.inputs[i]) if hasattr(v, 'links') else setattr(q.inputs[i], 'default_value', v) for i, v in enumerate((x, y)) if v is not None]; return q.outputs[0]
        lw = N('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5; f = M('POWER', M('SUBTRACT', 1., lw.outputs['Facing']), 2.6); uv = N('ShaderNodeTexCoord'); sp = N('ShaderNodeSeparateXYZ'); K_(uv.outputs['UV'], sp.inputs[0]); v = M('POWER', M('SUBTRACT', 1., sp.outputs[1]), 1.7); st = N('ShaderNodeValue'); st.name = 'k'; e = N('ShaderNodeEmission'); e.inputs[0].default_value = (*lin(hex_), 1); K_(M('MULTIPLY', M('MULTIPLY', f, v), st.outputs[0]), e.inputs[1]); t, ad, o = N('ShaderNodeBsdfTransparent'), N('ShaderNodeAddShader'), N('ShaderNodeOutputMaterial'); K_(t.outputs[0], ad.inputs[0]); K_(e.outputs[0], ad.inputs[1]); K_(ad.outputs[0], o.inputs[0])
    L_ = (b-a).length; n, s = 14, 48; V, U = [], []
    for i in range(n+1):
        for j in range(s+1): q = i/n; an = 2*math.pi*j/s; r = r0+(r1-r0)*q; V.append((r*math.cos(an), r*math.sin(an), L_*q)); U.append((j/s, q))
    F_ = [(i*(s+1)+j, i*(s+1)+j+1, (i+1)*(s+1)+j+1, (i+1)*(s+1)+j) for i in range(n) for j in range(s)]; o = mesh_obj('shaft', V, F_, m, True); uvs(o, np.array(U)); o.location = a; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (b-a).to_track_quat('Z', 'Y'); o.visible_shadow = o.visible_diffuse = False; return m.node_tree.nodes['k'].outputs[0]
def night_hall(F, A, on, conduct, level=1., wall=True, wave=lambda t: (0, 0)):
    """on(t, row) -> 0..1, how far a row of lamps is lit; conduct(t) -> 0 fist .. 1 open hand; wave(t) -> (turn, lean) in degrees. Returns the world and each(f)."""
    FR = list(F); T_ = lambda f: f-A; w = World('blue', (), ring=False, lit=(0, -40), back=1050., el=21., win=(330, 40, 700), pitch=470., bars=(2, 5), fill=.5, power=6., sky=.22, glass=1., wall_h=840., half=1000.); w.H.floor.data.materials[0] = polished(); w.H.key.visible_glossy = w.H.fill.visible_glossy = False; [setattr(n.inputs[0], 'default_value', (*lin('#1C48C8'), 1)) for n in bpy.data.materials['out'].node_tree.nodes if n.type == 'EMISSION']; day = dimmer(w); day(0., .028, .10); g = np.random.default_rng(12)
    # rows of velvet in the arcs of the drawing
    ve, wood, st = velvet('r-velvetn', '#0E3BD0', '#9DBDFF'), oak(axis=2), coat('r-leg', '#0B0A4A', .42, .05, spec=.3); bV, bF = SE.pillow(SE.W_-3, SE.H_, 5.2, 2.0, 6, 50, 34); cV, cF = SE.pillow(SE.W_-4, 46., 6.2, 0., 1, 34, 34, 5); pV, pF = plate(rounded(SE.W_-6, SE.H_-6, 8., 10), 1.6, .4); back_ = merged('back', [(bV, bF, 0), (np.array(pV)@np.array([[1, 0, 0], [0, 0, 1], [0, 1, 0]]).T+[0, 2., -SE.H_/2+3], pF, 1)], [ve, wood]); pan = merged('pan', [(cV, cF, 0)], [ve]); aV, aF = plate(rounded(6.2, 41., 3., 12), 3.2, .5); wing = merged('arm', [(np.array(aV)*[1, -1, 1]+[0, 6., 62.], aF, 0), (*tube_part((0, -4, 0), (0, -4, 62.), 2.6, 24), 1)], [oak('r-oaky', axis=1), st], False); num = merged('num', [(np.array(plate(rounded(6., 2.8, .5, 8), .25, .06)[0])@np.array([[1, 0, 0], [0, 0, 1], [0, 1, 0]]).T, plate(rounded(6., 2.8, .5, 8), .25, .06)[1], 0)], [brass()], False); [setattr(o, 'hide_render', True) for o in (back_, pan, wing, num)]; W = SE.W_+3.6; MB = Matrix.Translation((0, 4, 46)) @ Matrix.Rotation(math.radians(-9), 4, 'X') @ Matrix.Translation((0, 0, SE.H_/2)); MP = Matrix.Translation((0, 1., 45)) @ Matrix.Rotation(math.radians(-6), 4, 'X') @ Matrix.Translation((0, -24., 0)) @ Matrix.Rotation(-math.pi/2, 4, 'X')
    for r in range(NR):
        R = R0+DR*r; wd = W/R; ga = 44./R; a0 = .40                                              # half the angle of the middle block, an aisle on each side, then the wings
        for lo, hi in ((-a0, a0), (a0+2*ga, 1.02), (-1.02, -a0-2*ga)):
            n = int((hi-lo)/wd); mid = (lo+hi)/2 if lo*hi < 0 else (lo+n*wd/2 if lo > 0 else hi-n*wd/2)
            for i in range(n+1):
                an = mid+(i-n/2)*wd
                if i < n: q = Matrix.Translation((R*math.sin(an+wd/2), CY-R*math.cos(an+wd/2), 0)) @ Matrix.Rotation(an+wd/2+math.pi, 4, 'Z')
                if i < n and abs(R*math.sin(an+wd/2)) < 930:
                    for src, L_ in ((back_, MB), (pan, MP)): o = link(bpy.data.objects.new('s', src.data)); o.matrix_world = q @ L_
                    if i in (0, n-1): o = link(bpy.data.objects.new('n', num.data)); o.matrix_world = q @ MB @ Matrix.Translation((0, 4.4, SE.H_/2-10))
                if abs(R*math.sin(an)) < 960: o = link(bpy.data.objects.new('a', wing.data)); o.matrix_world = Matrix.Translation((R*math.sin(an), CY-R*math.cos(an), 0)) @ Matrix.Rotation(an+math.pi, 4, 'Z') @ Matrix.Translation((0, -12, 0))
    # stage, truss, loudspeakers, satin
    dk = principled('r-deck', '#0A2C9E', rough=.10, coat=.8, coat_rough=.03, spec=.5); dV, dF = plate(np.array([(290*math.sin(a), 290-(290*math.cos(a))) for a in np.linspace(-1.35, 1.35, 60)]+[(470, 260), (470, 330), (-470, 330), (-470, 260)]), 27, 1.) if False else (None, None); rbox('deck', 1100, 300, 56, 1.2, dk, loc=(0, 900, 28)); rbox('nose', 1104, 2.4, 4, .8, emission('n-nose', '#BFD4FF', 1.6), loc=(0, 749, 53)); al = alu('r-alu2', '#D3D7DE', .26, 2, .5); t_ = []
    for x in (-222., 222.): t_ += chords((x, 850, 56), (x, 850, 612))
    t_ += chords((-470, 850, 628), (470, 850, 628)); merged('arch', t_, [al])
    cone = turned('cone', [(0, .0), (19.8, .0), (20.8, .10), (21, -.4), (0, -.5)], twill('r-cone', '#1450D8', '#3F80FF', .34), 96, 1); sr = lathe('surround', [(20.7, 0)]+[(22.75-1.75*math.cos(a), 1.25*math.sin(a)) for a in np.linspace(0, math.pi, 14)]+[(25., 0)], rubber(), 96); fr = turned('frame', [(24.3, -.15), (24.3, .5), (28.6, .5), (28.9, 0)], al, 96, 1); [setattr(o, 'hide_render', True) for o in (cone, sr, fr)]; cab = principled('r-cab', '#0B0A4A', rough=.40, spec=.35); cones = []
    for sg in (-1, 1):
        for i in range(5):
            c = Vector((sg*318, 800-i*3, 56+35+70.5*i)); rbox('cab', 74, 60, 70, 2.2, cab, loc=tuple(c)); M_ = Matrix.Translation(c+Vector((0, -30.6, 0))) @ Matrix.Rotation(math.pi/2, 4, 'X')
            for s in (sr, fr): o = link(bpy.data.objects.new('s', s.data)); o.matrix_world = M_
            o = link(bpy.data.objects.new('c', cone.data)); cones.append((o, M_))
    for o, M_ in cones: bake(o, FR, [M_ @ Matrix.Translation((0, 0, sum(settle(T_(f), h, 1.9, 2.6, 1.6) for h in range(0, 48, 12) if T_(f) >= h))) for f in FR])
    sa = satin(); [pleats('drape', sg*372, sg*790, 990, 56, 700, sa, 19, 11., 3+sg) for sg in (-1, 1)]
    # the wall of rods with the hand
    if wall:
        q = np.load(os.path.join(os.path.dirname(__file__), 'hand.npz')); HO, HC, HF = q['open'].astype(float), q['curl'].astype(float), [tuple(map(int, f)) for f in q['faces']]; pi_ = .62; rp = .275; nx, nz = 62, 100; X, Z = np.meshgrid((np.arange(nx)-nx/2+.5)*pi_, (np.arange(nz)-nz/2+.5)*pi_*.866); X[1::2] += pi_/2; C_ = np.stack([X.ravel(), Z.ravel()], 1); n = len(C_); rad = np.hypot(C_[:, 0], C_[:, 1]+1)
        def high(t):
            V = HC+(HO-HC)*clamp(conduct(t)); tz, tl = wave(t); s = 1.80; ti = math.radians(16+tl); ro = math.radians(tz); V = (V-[0., 1., 0.])*s; y, z = V[:, 1].copy(), V[:, 2].copy(); V[:, 2] = z*math.cos(ti)+y*math.sin(ti); x, y = V[:, 0].copy(), V[:, 1].copy(); V[:, 0], V[:, 1] = x*math.cos(ro)-y*math.sin(ro), x*math.sin(ro)+y*math.cos(ro); V[:, 2] += 4.4-9.*(1-clamp(conduct(t)*4)); tr = BVHTree.FromPolygons(V.tolist(), HF); h = np.zeros(n); lo, hi = V[:, :2].min(0)-1, V[:, :2].max(0)+1
            for i in np.nonzero(((C_ > lo) & (C_ < hi)).all(1))[0]:
                c = tr.ray_cast(Vector((C_[i, 0], C_[i, 1], 60)), Vector((0, 0, -1))); h[i] = max(c[0].z, 0) if c[0] is not None else 0
            for b in range(-24, 48, 12):
                if t > b: h = np.maximum(h, 1.9*np.exp(-((rad-(t-b)*1.35-7)/1.6)**2)*math.exp(-(t-b)/30))
            return h
        a = 2*math.pi*np.arange(10)/10; ring = np.stack([np.cos(a), np.sin(a)], 1); S = np.concatenate([np.c_[ring*rp, np.full(10, -6.)], np.c_[ring*rp, np.zeros(10)]]); j = np.arange(10); k = (j+1) % 10; m = 20; side = np.stack([j, k, 10+k, 10+j], 1); base = np.repeat(np.c_[C_, np.zeros(n)], m, 0)+np.tile(S, (n, 1)); up = np.arange(n).repeat(m); V = lambda t: np.stack([base[:, 0], -(base[:, 2]+high(t)[up]), base[:, 1]], 1)*SW; I = (side[None]+m*np.arange(n)[:, None, None]).reshape(-1, 4); tops = (np.arange(10, 20)[None]+m*np.arange(n)[:, None]); me = bpy.data.meshes.new('rods'); me.from_pydata(V(T_(FR[0])).tolist(), [], I.tolist()+tops.tolist()); me.update(); me.polygons.foreach_set('material_index', np.r_[np.zeros(len(I), int), np.ones(n, int)]); DIM = []
        for name, top in (('n-rod', 0), ('n-tip', 1)):
            mt, kk = fresh(name, '#1450E0', rough=.42, spec=.4); b, N, K_, M, rng, *_ = kk; sp = N('ShaderNodeSeparateXYZ'); K_(N('ShaderNodeTexCoord').outputs['Object'], sp.inputs[0]); hg = M('MULTIPLY', sp.outputs[1], -1./SW); c = N('ShaderNodeValToRGB'); K_(rng(hg, 0., 8., 0., 1.), c.inputs[0]); e = c.color_ramp.elements; e[0].color, e[1].color = (*lin('#0A2FA8' if top else '#07207A'), 1), (*lin('#FFFFFF' if top else '#2E6BFF'), 1); x = c.color_ramp.elements.new(.05); x.color = (*lin('#1E5AF0'), 1); x = c.color_ramp.elements.new(.27); x.color = (*lin('#8DB4FF' if top else '#2563EB'), 1); K_(c.outputs[0], b.inputs['Base Color']); K_(c.outputs[0], b.inputs['Emission Color']); dv = N('ShaderNodeValue'); DIM.append(dv.outputs[0]); K_(M('MULTIPLY', rng(hg, 0., 3., .16 if top else .05, 2.6 if top else .3, True), dv.outputs[0]), b.inputs['Emission Strength']); me.materials.append(mt)
        o = link(bpy.data.objects.new('rods', me)); o.location = (0, YW, ZW); shape_anim(o, FR, [V(T_(f)) for f in FR]); rbox('plate', 62*pi_*SW+8, 6, 100*pi_*.866*SW+8, 1., principled('r-plate', '#07103F', rough=.7), loc=(0, YW+8, ZW))
    # lamps over the rows, clear of the hand
    gm = LG.glass_mat(); src = LG.globe(w, gm, 40); par = [(*LG.coil(np.array([(sg*1.9*math.sin(q*math.pi)*(.6+.4*q), 4.5-9.5*q) for q in np.linspace(0, 1, 26)]), .42, .42, .11, 6, 9), 0) for sg in (-1, 1)]; rows = []; [setattr(o, 'hide_render', True) for o in src]; f_ = HERO['lens']/36*1920; hx, hy, hz = HERO['loc']
    for r in range(NR):
        m = emission('n-row%d' % r, '#FFFFFF', 1.); e = next(n for n in m.node_tree.nodes if n.type == 'EMISSION'); rows.append(e); f0 = merged('coil', par, [m]); f0.hide_render = True; R = R0+DR*(r+.1); nn = max(5, int(R*1.7/118))
        for c in range(nn):
            an = ((c+.5)/nn-.5)*1.7+g.uniform(-.03, .03); x, y = R*math.sin(an), CY-R*math.cos(an)+g.uniform(-16, 16); z = 350.+34*math.sin(c*2.1+r*1.3)+.045*(y+350)+g.uniform(-22, 22); d = y-hy
            if d < 150: continue
            sx, sy = .5+x/d*f_/1080, .5-((z-hz)/d+math.tan(math.radians(HERO['dip'])))*f_/1920
            if abs(sx-.5) < .235*560/600 and sy > .20: continue
            q = empty('lamp', (x, y, z)); q.scale = (1.35,)*3
            for o in src+[f0]: k_ = link(bpy.data.objects.new('l', o.data), q); k_.visible_shadow = k_.visible_diffuse = False
    # beams from the truss, and the light all this throws
    hd = principled('r-head', '#0A0A2A', rough=.4, spec=.4); lens_ = emission('n-lens', '#E8F0FF', 1.); le = next(n for n in lens_.node_tree.nodes if n.type == 'EMISSION'); BK = None
    for sg in (-1, 1):
        for i, (x, tx, ty) in enumerate(((250, 560, 250), (345, 250, 60), (440, 900, 420))):
            a = Vector((sg*x, 834, 596)); b = Vector((sg*tx, ty, 0)); d = (b-a).normalized(); o = turned('head', [(0, -13), (9, -12.5), (11.5, -4), (11.5, 9), (9.6, 9.6), (9.4, 8.6)], hd, 40, 1); o.location = a; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y'); l_ = turned('lens', [(9.4, 8.7), (0, 8.9)], lens_, 40, 1); l_.location = a; l_.rotation_mode = 'QUATERNION'; l_.rotation_quaternion = o.rotation_quaternion; BK = shaft(a+d*9.5, b, 9.2, 62, 'n-shaft')
    warm = [area('warm', (0, y, 470), (0, y, 0), 820, 1., '#FFAE68', 150) for y in (-60, 200, 460)]; rim = [area('rim', (sg*520, 420, 520), (0, 120, 60), 160, 1., '#8FB2FF', 160) for sg in (-1, 1)]; hand_l = area('hand', (0, YW-60, ZW), (0, 0, 90), 300, 1., '#B9D0FF', 380); fl = area('foot', (0, 640, 520), (0, 920, 120), 700, 1., '#DCE7FF', 90)
    for o in warm+rim+[hand_l, fl]: o.visible_glossy = False
    def each(f):
        t = T_(f); K = [clamp(on(t, r)) for r in range(NR)]; tot = sum(K)/NR; st_ = clamp(on(t, 0)); day(0., .010+.020*tot, .05+.05*tot)
        for e, k in zip(rows, K): e.inputs[0].default_value = (*lin('#FFA244'), 1); e.inputs[1].default_value = .012+30.*k**2.2
        for i, o in enumerate(warm): kk = K[min(NR-1, 6-2*i-1 if i < 3 else 0)]; o.data.energy = level*2.6e6*kk**1.5
        for o in rim: o.data.energy = level*1.5e6*tot
        hand_l.data.energy = level*1.3e6*st_; fl.data.energy = level*9e5*st_; BK.default_value = .55*st_; le.inputs[1].default_value = .05+14*st_
        if wall:
            for d in DIM: d.default_value = .02+1.*st_
        nz_ = bpy.data.materials['n-nose'].node_tree.nodes; [setattr(n.inputs[1], 'default_value', .02+1.8*st_) for n in nz_ if n.type == 'EMISSION']
    return w, each
def pose(loc, dip, lens, fstop=3.2, focus=900., roll=0., psi=90.): p, d = math.radians(psi), math.radians(dip); l = np.asarray(loc, float); a = l+600*np.array([math.cos(p)*math.cos(d), math.sin(p)*math.cos(d), -math.sin(d)]); return dict(loc=tuple(l), at=tuple(a), lens=lens, fstop=fstop, focus=focus, roll=roll)

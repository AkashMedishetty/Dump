"""One set for the whole film: a wall of discs on steel axles, white in front, electric blue behind, round a corner. What the discs do is worked out in state.py; the visitor is only a shadow, thrown by the same hard sun."""
from ten.kit import *
from ten.waveback import state as W
BOUNCES = (4, 2); RD, TH = W.RD, .34; DEEP = 4.6
def at_wall(u, z=0., out=0.):
    """Point on the wall and its outward direction: the wall runs along x, turns the corner, runs along y."""
    if u < W.UA: p, n = (u, 0.), (0., -1.)
    elif u < W.UC: a = (u-W.UA)/W.RC; n = (math.sin(a), -math.cos(a)); p = (W.UA+W.RC*n[0], W.RC+W.RC*n[1])
    else: p, n = (W.UA+W.RC, W.RC+u-W.UC), (1., 0.)
    return Vector((p[0]+n[0]*out, p[1]+n[1]*out, z)), Vector((n[0], n[1], 0))
def base(u, z):
    p, n = at_wall(u, z); y = -n; x = Vector((0, 0, 1)).cross(y)*-1.; M = Matrix(((x.x, y.x, 0, p.x), (x.y, y.y, 0, p.y), (0, 0, 1, p.z), (0, 0, 0, 1))); return M          # x along the wall, -y towards us
def face(name, hex_, low, rough=.34, fine=True):
    """Satin enamel on aluminium: turned rings, hairline scratches, finger marks."""
    m, k = fresh(name, hex_, rough=rough, spec=.45, coat=.25, coat_rough=.12)
    if not k or not fine: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; oi = N('ShaderNodeObjectInfo'); v = N('ShaderNodeVectorMath'); v.operation = 'ADD'; K_(P, v.inputs[0]); mu = N('ShaderNodeVectorMath'); mu.operation = 'SCALE'; mu.inputs[0].default_value = (37., 11., 53.); K_(oi.outputs['Random'], mu.inputs[3]); K_(mu.outputs[0], v.inputs[1]); Q = v.outputs[0]
    sm_ = noise(Q, .55, 5, .62); s1 = noise(mapping(Q, (.14, 1, 3.2)), 3.2, 3, .7, .6); s2 = noise(mapping(Q, (2.6, 1, .16)), 2.7, 3, .7, .5); scr = M('MAXIMUM', rng(s1, .655, .70, 0, 1, True), rng(s2, .68, .72, 0, 1, True)); K_(mix_(M('MULTIPLY', scr, .30), mix_(rng(sm_, .35, .68, 0, 1, True), low, hex_), '#8E9BC0'), b.inputs['Base Color']); K_(M('ADD', rng(sm_, .34, .66, rough-.12, rough+.14), M('MULTIPLY', scr, .15)), b.inputs['Roughness']); K_(bump(M('SUBTRACT', M('MULTIPLY', noise(Q, 9., 3, .6), .25), M('MULTIPLY', scr, .8)), .16, .02), b.inputs['Normal']); return m
def painted(near, FR):
    """The back of the discs under the mark: the mark itself, painted across them in the wall's own place, indigo strokes and blue dots on white."""
    n_ = 'w-marked%d' % near; w_, bl, ink = ('#FAFAF8', '#1E5AF0', '#1B0850') if near else ('#F8F8F6', '#1C55EA', '#1B0850'); m, k = fresh(n_, w_, rough=.33 if near else .37, spec=.4, coat=.25 if near else 0., coat_rough=.12)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; a, d = W.mark_picture(); q = np.ones((*a.shape, 4), np.float32); q[..., 0], q[..., 1], q[..., 2] = a, d, 0; im = bpy.data.images.new('mark', a.shape[1], a.shape[0], alpha=False, float_buffer=True, is_data=True); im.pixels.foreach_set(q.ravel()); im.update(); im.pack()
    P = N('ShaderNodeNewGeometry').outputs['Position']; sp = N('ShaderNodeSeparateXYZ'); K_(P, sp.inputs[0]); cb = N('ShaderNodeCombineXYZ'); K_(M('MULTIPLY', M('SUBTRACT', sp.outputs[0], W.MX0), 1/W.MNX), cb.inputs[0]); K_(M('MULTIPLY', M('SUBTRACT', sp.outputs[2], W.MZ0), 1/W.MNZ), cb.inputs[1]); tx = N('ShaderNodeTexImage'); tx.image = im; tx.extension = 'CLIP'; K_(cb.outputs[0], tx.inputs[0]); s = N('ShaderNodeSeparateColor'); K_(tx.outputs[0], s.inputs[0]); dz = M('SUBTRACT', sp.outputs[2], 470.); far = M('SQRT', M('ADD', M('MULTIPLY', sp.outputs[0], sp.outputs[0]), M('MULTIPLY', dz, dz))); rr = N('ShaderNodeValue'); rr.name = 'reach'; bake_value(m.node_tree, rr.outputs[0].path_from_id('default_value'), FR, [max(0., (f-W.T_MARK+1)*22.+4) if f >= W.T_MARK else -1. for f in FR]); K_(mix_(M('LESS_THAN', far, rr.outputs[0]), bl, mix_(s.outputs[1], mix_(s.outputs[0], w_, ink), bl)), b.inputs['Base Color']);          # before the mark has reached a disc its back is plain blue
    K_(M('MULTIPLY', M('SUBTRACT', 1., s.outputs[0]), .4), b.inputs['Specular IOR Level']); K_(M('MULTIPLY', M('SUBTRACT', 1., s.outputs[0]), .25 if near else 0.), b.inputs['Coat Weight']); return m
def disc(mats, seg=40, fine=True):
    """Enamelled aluminium, bevelled edge, a pressed rib over the axle on both sides. Faces -y with material 0, +y with material 1; its rim is bare metal."""
    a = np.linspace(0, 2*math.pi, seg, endpoint=False); h, r = TH/2, RD; b = .07; R = [(0, -h), (r-.42, -h), (r-.30, -h-.05), (r-b, -h-.05), (r, -h+b*.6), (r, h-b*.6), (r-b, h+.05), (r-.30, h+.05), (r-.42, h), (0, h)] if fine else [(0, -h), (r-b, -h), (r, 0), (r-b, h), (0, h)]; V, F, MI = [], [], []; k = len(R)
    for q, y in R[1:-1]: V += [(q*math.cos(t), y, q*math.sin(t)) for t in a]
    c0 = len(V); V += [(0, -h, 0), (0, h, 0)]; n = k-2
    for j in range(seg):
        j2 = (j+1) % seg; F.append((c0, j, j2)[::-1]); MI.append(0); F.append((c0+1, (n-1)*seg+j2, (n-1)*seg+j)[::-1]); MI.append(1)
        for i in range(n-1): F.append((i*seg+j, i*seg+j2, (i+1)*seg+j2, (i+1)*seg+j)[::-1]); e = R[i+1][1]+R[i+2][1]; MI.append((2 if abs(e) < .05 else 0 if e < 0 else 1) if fine else (0 if i < 1 else 1))
    m = 10 if fine else 5; l = r-.62; w = .40
    for s, mi in ((-1, 0), (1, 1)):                                                          # the rib
        t = np.linspace(0, math.pi, m); b0 = len(V); X = [-l, -l+.30, l-.30, l]; H = [.04, 1., 1., .04]
        for x, hh in zip(X, H): V += [(x, s*(h-.02+.24*math.sin(q)*hh), -w*math.cos(q)) for q in t]
        for i in range(3):
            for j in range(m-1): f = (b0+i*m+j, b0+(i+1)*m+j, b0+(i+1)*m+j+1, b0+i*m+j+1); F.append(f if s < 0 else f[::-1]); MI.append(mi)
    o = mesh_obj('disc', V, F, mats, True); bm_ok(o); o.data.polygons.foreach_set('material_index', MI); o.data.set_sharp_from_angle(angle=math.radians(35)); return link_out(o)
def bm_ok(o):
    import bmesh
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
def strip(name, u0, u1, z0, z1, out, mat, step=16.):
    U = np.arange(u0, u1+step, step); P = [at_wall(u, 0, out)[0] for u in U]; n = len(U); V = [(p.x, p.y, z) for z in (z0, z1) for p in P]; return mesh_obj(name, V, [(i, i+1, n+i+1, n+i) for i in range(n-1)], mat, True)
# ------------------------------------------------------------------ the lens
def mixv(a, b, u): return tuple(np.asarray(a, float)*(1-u)+np.asarray(b, float)*u)
def lens(f, c0):
    """Pose at frame f. c0: the first disc. Two poses far apart in size are joined by a zoom whose speed always looks the same."""
    C = np.array([c0[0], 0., c0[1]]); near = lambda q: dict(loc=tuple(C+np.array([-25.+3*q, -50.-2*q, -13.+1.5*q])*1.05), at=tuple(C+[0, 0, -1.6]), roll=-5+1.5*q, lens=72., fstop=13.)
    def dive(e, wide, q=0.):
        a = near(q); T0, T1 = np.array(a['at']), np.array(wide['at']); o0, o1 = np.array(a['loc'])-T0, np.array(wide['loc'])-T1; f0, f1 = a['lens'], wide['lens']; s0, s1 = np.linalg.norm(o0)/f0, np.linalg.norm(o1)/f1; s = s0*(s1/s0)**e; w = (s-s0)/(s1-s0); l = f0+(f1-f0)*smooth(e); d = o0/np.linalg.norm(o0)*(1-smooth(e))+o1/np.linalg.norm(o1)*smooth(e); d /= np.linalg.norm(d); T = T0+(T1-T0)*w; return dict(loc=tuple(T+d*s*l), at=tuple(T), roll=a['roll']*(1-smooth(e))+wide.get('roll', 0)*smooth(e), lens=l, fstop=13.)
    A_ = dict(loc=(-120., -905., 330.), at=(-2., 0., 344.), roll=0., lens=40.)
    if f < 60: return dive(smooth(ramp(f, 20, 60)), A_, smooth(ramp(f, 0, 24)))
    if f < 239:
        return path_cam([(57, A_['loc'], A_['at'], 0., 40, 13.), (60, A_['loc'], A_['at'], 0., 40, 13.), (110, (40., -865., 300.), (0., 0., 348.), -1., 40, 13.), (165, (96., -870., 320.), (0., 0., 340.), 1., 40, 13.), (196, (60., -800., 380.), (50., 0., 362.), 1.5, 40, 13.), (214, (-110., -730., 330.), (-24., 0., 326.), -1.5, 40, 11.), (232, (-150., -705., 330.), (-20., 0., 326.), -2.5, 40, 11.), (240, (-190., -560., 340.), (40., 0., 344.), -4., 36, 11.)])(f)
    if f < 264:                                                                               # beside the wave
        u = W.crest(f); q = smooth(ramp(f, 238, 250)); l1, n1 = at_wall(u-300, 250., 330.); a1, _ = at_wall(u+10, 372., 20.); P = path_cam([(230, (-170., -600., 330.), (-20., 0., 344.), -2.5, 40, 11.), (240, (-190., -560., 340.), (40., 0., 344.), -4., 36, 11.), (250, (-160., -500., 340.), (160., 0., 344.), -5., 32, 11.)])(f); return dict(loc=mixv(P['loc'], l1, q), at=mixv(P['at'], a1, q), roll=P['roll']*(1-q)-8*q, lens=P['lens']*(1-q)+24*q, fstop=9.)
    if f < 340:
        return path_cam([(261, (150., -560., 250.), (14., 0., 344.), 5., 36, 13.), (264, (140., -590., 255.), (12., 0., 344.), 4.5, 36, 13.), (282, (70., -800., 290.), (0., 0., 334.), 1., 39, 13.), (298, (40., -790., 290.), (0., 0., 332.), 0., 39, 13.), (304, (44., -835., 295.), (0., 0., 336.), .5, 39, 13.), (340, (110., -900., 330.), (0., 0., 350.), 1., 40, 13.)])(f)
    B_ = path_cam([(337, (106., -896., 328.), (0., 0., 350.), 1., 40, 13.), (340, (110., -900., 330.), (0., 0., 350.), 1., 40, 13.), (370, (90., -1040., 345.), (0., 0., 366.), .5, 40, 13.), (468, (-60., -985., 350.), (0., 0., 372.), -.8, 40, 13.), (504, (-120., -970., 350.), (0., 0., 372.), -1., 40, 13.)])(f)
    return B_ if f < 462 else dive(1-smooth(ramp(f, 462, 504)), B_, 0.)
# ------------------------------------------------------------------
SUN_AZ, SUN_EL = -52., 37.
def sleeve():
    """Cuff and sleeve below the hand, in the flat drawing of state.py's hand."""
    n = 40; y = np.linspace(-6.4, -52, n); w = 3.55+.055*(-6.4-y)+.16*np.sin(y*.55)*np.clip((-7-y)/6, 0, 1)+.10*np.sin(y*1.3+1); w[:3] = 3.75; c = .45+.35*np.sin((y+6)*.06); V = [(-a+q, b, 0) for a, b, q in zip(w, y, c)]+[(a+q+.12*math.sin(b*.8), b, 0) for a, b, q in zip(w, y, c)]; return np.array(V, float), [(i, i+1, n+i+1, n+i) for i in range(n-1)]
def build(F):
    FR = list(F); S = W.simulate(); P, C0 = S['P'], int(S['C0']); c0 = P[C0]; cam = begin(40); d = daylight(az=SUN_AZ, el=SUN_EL, power=7.4, hex_='#FFF1DC', sky_hex='#2E68FF', sky=.85, angle=.5); D = Vector(d['dir']); pos = {f: lens(f, c0) for f in FR}; G_ = [o for o in gobo(d, (0, 0, 420), 1500, (2, 3), (470., 520.), 15, 90, 11, 620, (150, 120), 0) if o]; [bake(o, FR, [o.matrix_world @ Matrix.Translation((-150*smooth(ramp(f, 330, 473)), 0, 0)) for f in FR]) for o in G_]
    fl, k = fresh('w-floor', '#C9D6F2', rough=.20, spec=.5)
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; Q = N('ShaderNodeTexCoord').outputs['Object']; K_(mix_(rng(noise(Q, .006, 6, .62), .38, .64, 0, 1, True), '#AFC1EA', '#DCE5F7'), b.inputs['Base Color']); K_(rng(noise(Q, .03, 5, .65), .35, .7, .12, .34), b.inputs['Roughness'])
    mesh_obj('floor', [(-3000, -4000, 0), (4000, -4000, 0), (4000, 3000, 0), (-3000, 3000, 0)], [(0, 1, 2, 3)], fl, False)
    bd = principled('w-board', '#1B3FA6', rough=.6, spec=.3); fr = coat('w-frame', '#F4F6FA', .4, .04); u0, u1 = W.U0-6, W.UC+W.UB+6; strip('board', u0, u1, 4, W.ZT-4, -DEEP, bd); strip('plinth', u0-900, u1, 0, 6, 1.2, fr); strip('head', u0-900, u1, W.ZT-5, 1500, .6, fr); strip('left', u0-900, u0, 0, W.ZT, .6, fr, 60.)
    pl = coat('w-column', '#F3F5FA', .5, .04)                                                 # a colonnade beyond the corner
    for y in (-150., 520.):
        for i in range(6): rbox('column', 74, 74, 1100, 2., pl, loc=(1230.+i*360, y, 550))
        rbox('beam', 2300, 90, 120, 2., pl, loc=(2100, y, 1040))
    # which discs the lens sees in these frames
    sc = bpy.context.scene; XY = np.array([at_wall(u, z)[0][:] for u, z in P]); NR = np.array([at_wall(u, z)[1][:] for u, z in P]); see = np.zeros(len(P), bool); dist = np.full(len(P), 1e9)
    for f in FR[::2]+[FR[-1]]:
        kk = pos[f]; m = np.array(cam_matrix(kk).inverted()); q = np.c_[XY, np.ones(len(P))] @ m.T; z = -q[:, 2]; h = np.maximum(z, 1)*18/kk['lens']; see |= (z > 3) & (np.abs(q[:, 1]) < h*1.10+9) & (np.abs(q[:, 0]) < h*.5625*1.14+9) & (((np.array(kk['loc'])-XY)*NR).sum(1) > -10); dist = np.minimum(dist, np.where(z > 0, z, 1e9))
    near = bool(dist[see].min() < 260); mats = [face('w-white', '#FAFAF8', '#EFF1F5', .34), face('w-blue', '#1E5AF0', '#1A50DE', .32), principled('w-rim', '#D5DBE8', rough=.28, metal=.9)] if near else [principled('w-white2', '#F8F8F6', rough=.38, spec=.4), principled('w-blue2', '#1C55EA', rough=.36, spec=.4), principled('w-rim', '#D5DBE8', rough=.28, metal=.9)]
    A_, B_ = disc(mats, 96, True) if near else None, disc(mats, 26, False); late = FR[-1] >= W.T_MARK; mk = mats[:1]+[painted(near, FR)]+mats[2:]; AM, BM = (disc(mk, 96, True) if near else None, disc(mk, 26, False)) if late else (None, None); MK = S['M'].copy() if late else np.zeros(len(P), bool); MK[C0] = False; ev = S['ev']; o_ = np.argsort(ev[:, 0], kind='stable'); ev = ev[o_]; first = np.searchsorted(ev[:, 0], np.arange(len(P)+1)); g = np.random.default_rng(1); tl = g.normal(0, 1, (len(P), 3)); nf = 0; from remember.rig import curve, _bag
    for i in np.nonzero(see)[0]:
        E = ev[first[i]:first[i+1], 1:]; a = [W.angle(E, i == C0, f)+(W.gust(P[i], f) if 430 < f < 490 else 0) for f in FR]; o = link(bpy.data.objects.new('d', (AM if MK[i] else A_) if near and dist[i] < 420 else BM if MK[i] else B_)); M0 = base(*P[i]) @ Matrix.Rotation(math.radians(1.1*tl[i, 0]), 4, 'Z') @ Matrix.Rotation(math.radians(.5*tl[i, 1]), 4, 'Y'); lean = math.radians(1.8*tl[i, 2])
        l, q, s = M0.decompose(); o.location = l
        if max(a)-min(a) < 1e-3: o.matrix_world = M0 @ Matrix.Rotation(math.radians(a[0])+lean, 4, 'X'); continue
        nf += 1; o.rotation_mode = 'XYZ'; o.delta_rotation_euler = (0, 0, 0); e = empty('e', (0, 0, 0)); e.matrix_world = M0; o.parent = e; o.location = (0, 0, 0); curve(_bag(o), o, 'rotation_euler', 0, FR, [math.radians(x)+lean for x in a])
    # axles: a steel wire through every row; near the lens also the clips that hold them, with a screw
    st = principled('w-steel', '#C8CEDA', rough=.24, metal=1.); rows = sorted({round(z, 3) for z in P[see][:, 1]}); lo, hi = P[see][:, 0].min()-6, P[see][:, 0].max()+6; U = np.arange(lo, hi+20, 20.)
    for z in rows: o = tube('axle', [at_wall(u, z)[0][:] for u in U], .13, st, 8 if near else 5, 1); o.visible_shadow = near
    if near:
        V, Fc = [], []
        def add(v, f): b = len(V); V.extend(v); Fc.extend(tuple(b+i for i in q) for q in f)
        def bx(x0, x1, y0, y1, z0, z1): add([(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
        bx(-.16, .16, -.34, DEEP, -.26, .26); bx(-.16, .16, DEEP-.3, DEEP, -1.1, 1.1); clip_ = link_out(mesh_obj('clip', V, Fc, principled('w-steel', '#C8CEDA', rough=.24, metal=1.), False))
        scr = link_out(lathe('screw', [(0, .10), (.17, .10), (.24, .02), (.24, 0)], st, 16))
        for i in np.nonzero(see & (dist < 420))[0]: M0 = base(P[i][0]+W.PITCH/2, P[i][1]); o = link(bpy.data.objects.new('c', clip_)); o.matrix_world = M0
    # the visitor: a hand and a sleeve in the sun, never seen, only their shadow
    if any(W.shadow(f) for f in FR):
        SV, SF = sleeve(); H = []; far = 260.
        def flat(f):
            s = W.shadow(f)
            if not s: return None
            V = np.vstack([W.pose(s[4]), SV]); Q = W.place(V, *s[:4]); p = np.c_[Q[:, 0], np.zeros(len(Q)), Q[:, 1]]; return p-np.array(D[:])*far
        H = [flat(f) for f in FR]; ok = [h is not None for h in H]; ref = next(h for h in H if h is not None); last = ref; full = []
        for h in H: last = h if h is not None else last; full.append(last)
        o = mesh_obj('visitor', full[0], [tuple(q) for q in W.HF]+[tuple(int(i)+len(W.HV) for i in q) for q in SF], principled('w-dark', '#000000'), False); shade_only(o); shape_anim(o, FR, full); bake_vis(o, FR, ok)
    global WHERE; WHERE = dict(c0=(o, (0, 0, 0)))
    def fn(f): k = pos[f]; k = dict(k); k['focus'] = k['at']; return k
    Cam(cam, fn, FR); print('discs', int(see.sum()), 'turning', nf); return None, lambda f: dict(bloom=.06, vig=.13, contrast=1.10, clean=.6)

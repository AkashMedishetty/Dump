"""The whole film stands in one hall: rows of chairs, a black-blue stage, two glass tubes five metres high on brass feet, a wall of light behind them, 401 white balls (balls.py). The lens goes through it in three takes."""
from ten.kit import *
from ten.ask import balls as BA
from ten.ask.balls import BR, RI, RO, X0, ZB, ZT, ROWS, COLS, FLOOR, MARKY, seat, bow, bend, lens_z
from room.night import shaft, chords
BOUNCES = (11, 2); WY, WW, WZ0, WZ1 = 330., 1240., 30., 1330.; PXW, PXH = 868, 910
BLUE_, WHITE_ = np.array([.030, .125, 1.02], np.float32), np.array([1.25, 1.27, 1.32], np.float32)
D = None
def data():
    global D
    if D is None: D = BA.load()
    return D
# ------------------------------------------------------------------ what the wall of light says
_F = {}
def font_(face, px): return _F.setdefault((face, px), ImageFont.truetype(TTF % face, px))
def wall_pic(f):
    d_ = data(); tin, side = d_['tin'][:400], d_['side'][:400]; im = Image.new('L', (PXW, PXH), 0); d = ImageDraw.Draw(im); X = lambda x: (x+WW/2)/WW*PXW; Z = lambda z: (WZ1-z)/(WZ1-WZ0)*PXH; put = lambda s, x, z, face, cm, c=255, a='ms': d.text((X(x), Z(z)), s, c, font=font_(face, int(cm/WW*PXW)), anchor=a)
    if f < 312 or f > 478:
        put('Tea or', 0, 985, 'ExpandedExtraBold', 158); put('coffee?', 0, 838, 'ExpandedExtraBold', 158); n = [int(((side == s) & (tin <= f)).sum()) if f < 478 else 0 for s in (-1, 1)]
        for s, w, c in ((-1, 'Tea', n[0]), (1, 'Coffee', n[1])): put(w, s*372, 500, 'ExpandedSemiBold', 56); put(str(c), s*372, 372, 'ExpandedExtraBold', 118)
    elif 326 <= f < 400:
        u = out5(ramp(f, 326, 334)); lay_ = Image.new('L', im.size, 0); ImageDraw.Draw(lay_).text((X(0), Z(760-60*(1-u))), 'Both.', 255, font=font_('ExpandedExtraBold', int(160/WW*PXW)), anchor='ms'); return np.asarray(lay_, np.float32)/255*u
    return np.asarray(im, np.float32)/255
# ------------------------------------------------------------------ materials
def tube_glass(name='q-glass', FR=(), on=None):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K = nt.nodes.new, nt.links.new; g, t, lp, A, mx, o = N('ShaderNodeBsdfGlass'), N('ShaderNodeBsdfTransparent'), N('ShaderNodeLightPath'), N('ShaderNodeMath'), N('ShaderNodeMixShader'), N('ShaderNodeOutputMaterial')
    g.inputs['Color'].default_value = (.90, .955, 1., 1); g.inputs['Roughness'].default_value = 0.; g.inputs['IOR'].default_value = 1.47; t.inputs[0].default_value = (.95, .98, 1., 1); A.operation = 'MAXIMUM'; K(lp.outputs['Is Shadow Ray'], A.inputs[0]); K(lp.outputs['Is Diffuse Ray'], A.inputs[1]); K(A.outputs[0], mx.inputs[0]); K(g.outputs[0], mx.inputs[1]); K(t.outputs[0], mx.inputs[2]); ge, vt, sp, ad, em = N('ShaderNodeNewGeometry'), N('ShaderNodeVectorTransform'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeAddShader'), N('ShaderNodeEmission')
    vt.vector_type = 'NORMAL'; vt.convert_from = 'WORLD'; vt.convert_to = 'CAMERA'; K(ge.outputs['Normal'], vt.inputs[0]); K(vt.outputs[0], sp.inputs[0])          # long soft lights left and right, as a studio would set them for glass: two clean lines down each tube
    def M(op, a, b=None): q = N('ShaderNodeMath'); q.operation = op; [K(v, q.inputs[i]) if hasattr(v, 'links') else setattr(q.inputs[i], 'default_value', v) for i, v in enumerate((a, b)) if v is not None]; return q.outputs[0]
    def band_(c, w): q = N('ShaderNodeMapRange'); q.interpolation_type = 'SMOOTHSTEP'; K(M('ABSOLUTE', M('SUBTRACT', sp.outputs[0], c)), q.inputs[0]); q.inputs[1].default_value = w; q.inputs[2].default_value = w*.45; return q.outputs[0]
    k = M('MULTIPLY', M('ADD', M('MULTIPLY', band_(-.70, .075), .62), M('MULTIPLY', band_(.86, .035), .40)), M('MULTIPLY', lp.outputs['Is Camera Ray'], M('SUBTRACT', 1., ge.outputs['Backfacing']))); em.inputs[0].default_value = (.88, .94, 1., 1); kk = N('ShaderNodeMath'); kk.operation = 'MULTIPLY'; kk.inputs[1].default_value = 1.; K(k, kk.inputs[0]); K(kk.outputs[0], em.inputs[1]); on and bake_value(nt, kk.inputs[1].path_from_id('default_value'), FR, [on(f) for f in FR]); K(mx.outputs[0], ad.inputs[0]); K(em.outputs[0], ad.inputs[1]); K(ad.outputs[0], o.inputs[0]); return m
def lathe_pts(prof, seg):
    a = np.linspace(0, 2*math.pi, seg, endpoint=False); m = len(prof); V = np.array([(r*math.cos(b), r*math.sin(b), z) for b in a for r, z in prof]); F = [(k*m+i, ((k+1) % seg)*m+i, ((k+1) % seg)*m+i+1, k*m+i+1) for k in range(seg) for i in range(m-1)]; return V, F
# ------------------------------------------------------------------ building
def chairs(FR):
    vel = principled('q-velvet', '#1A47D8', rough=.8, spec=.15, sheen=.7, sheen_tint='#8FB2FF'); wn = principled('q-frame', '#3A2214', rough=.35, coat=.4, coat_rough=.1); br = brass('q-brass', '#E6B457', .14)
    body = []
    def part(o, mi): o.data.transform(o.matrix_basis); body.append((np.array([v.co[:] for v in o.data.vertices]), [tuple(p.vertices) for p in o.data.polygons], mi)); bpy.data.objects.remove(o)
    part(rbox('s', 50, 50, 11, 4.5, vel, loc=(0, 0, 41.5)), 0)
    for sx in (-1, 1): part(rbox('a', 5, 46, 34, 1.8, wn, loc=(sx*28.5, 0, 38)), 1); part(rbox('l', 4, 8, 24, 1., wn, loc=(sx*28.5, 0, 12)), 1)
    cup = lathe('c', [(0, 47.2), (6.2, 47.2), (8.2, 49.), (9.4, 52.6), (9.9, 52.8), (9.6, 51.4), (8.8, 47.), (0, 46.6)], br, 40); part(cup, 2)
    b1 = merged('chair', body, [vel, wn, br]); me = link_out(b1); q = rbox('back', 50, 9, 58, 4.4, vel, seg=5, loc=(0, 0, 29)); q.data.transform(Matrix.Translation((0, 0, 29)) @ Matrix.Identity(4)); back = link_out(q)
    lean = lambda f, r, c: 36.*back_(ramp(f, 283+r*.45+hash1(r, c)*2., 292+r*.45+hash1(r, c)*3.))*(1-smooth(ramp(f, 360, 372)))
    moves = any(284 <= f <= 374 for f in FR); act = {}
    for r in range(ROWS):
        for c in range(COLS):
            x, y, z = seat(r, c); z0 = z-47.; o = link(bpy.data.objects.new('chair', me)); b = link(bpy.data.objects.new('back', back)); T = Matrix.Translation((x, y, z0)); o.matrix_world = T; Tl = lambda a: T @ Matrix.Translation((0, 22+a*.95, 0)) @ Matrix.Rotation(math.radians(-.42*a), 4, 'X') @ Matrix.Translation((0, -22, 0)); Mb = lambda a: Tl(a) @ Matrix.Translation((0, -24.5, 41)) @ Matrix.Rotation(math.radians(9.-.45*a), 4, 'X')
            if moves:
                A = [lean(f, r, c) for f in FR]; bake(b, FR, [Mb(a) for a in A]); bake(o, FR, [Tl(a) for a in A])
            else: b.matrix_world = Mb(0.)
back_ = lambda u: back(u, 1.4)
def build(F):
    c_ = bpy.context.scene.cycles; c_.transmission_bounces, c_.transparent_max_bounces = 11, 24
    FR = list(F); d_ = data(); B = d_['B']; at_f = lambda f: min(max(f-BA.F0, 0), len(B)-1); cam = begin(30); world('#0E2FA8', '#071250', .34); g = np.random.default_rng(7)
    # floors
    dk = principled('q-deck', '#0B1C86', rough=.13, coat=.9, coat_rough=.035, spec=.5); rbox('deck', 1900, 1160, 60, 1.2, dk, loc=(0, -140, -30.)); hf = principled('q-hall', '#0C1B78', rough=.4, spec=.4); plane = lambda n, x0, x1, y0, y1, z, m: mesh_obj(n, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(0, 1, 2, 3)], m, False); plane('hall', -2600, 2600, -4000, 1200, FLOOR-.2, hf)
    V, Fc = [], []
    for r in range(1, ROWS+4): y = BA.Y1-r*BA.RP+46; z = FLOOR+max(r-1, 0)*BA.RISE; b = len(V); V += [(-1500, y, FLOOR-1), (1500, y, FLOOR-1), (1500, y, z), (-1500, y, z), (1500, y-BA.RP, z), (-1500, y-BA.RP, z)]; Fc += [(b, b+1, b+2, b+3), (b+3, b+2, b+4, b+5)]
    mesh_obj('tiers', V, Fc, hf, False)
    chairs(FR)
    # aisle lights: small, warm, on every step
    lm = emission('q-step', '#FFC98A', 5.); vs = []
    for r in range(1, ROWS): y = BA.Y1-r*BA.RP+46.4; z = FLOOR+max(r-1, 0)*BA.RISE; vs += [(x, y+.5, z-6) for x in (-22, 22)]
    V, Fc = [], []
    for x, y, z in vs: b = len(V); V += [(x-7, y, z-1), (x+7, y, z-1), (x+7, y, z+1), (x-7, y, z+1)]; Fc.append((b, b+1, b+2, b+3))
    mesh_obj('steps', V, Fc, lm, False).visible_diffuse = False
    # the wall of light
    m = bpy.data.materials.new('q-led'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K_ = nt.nodes.new, nt.links.new; im = bpy.data.images.new('led', PXW, PXH, alpha=False, float_buffer=True, is_data=True); tx = N('ShaderNodeTexImage'); tx.image = im; e = N('ShaderNodeEmission'); K_(tx.outputs[0], e.inputs[0]); o_ = N('ShaderNodeOutputMaterial'); K_(e.outputs[0], o_.inputs[0]); led = mesh_obj('led', [(-WW/2, WY, WZ0), (WW/2, WY, WZ0), (WW/2, WY, WZ1), (-WW/2, WY, WZ1)], [(0, 1, 2, 3)], m, False); uvs(led, np.array([(0, 0), (1, 0), (1, 1), (0, 1)], float)); led.visible_diffuse = False
    fr = principled('q-ledf', '#0A1040', rough=.4, coat=.5); [rbox('f', *s, 2, fr, loc=l) for s, l in (((WW+44, 16, 20), (0, WY+2, WZ1+10)), ((WW+44, 16, 26), (0, WY+2, WZ0-13)), ((20, 16, WZ1-WZ0+40), (-WW/2-10, WY+2, (WZ0+WZ1)/2)), ((20, 16, WZ1-WZ0+40), (WW/2+10, WY+2, (WZ0+WZ1)/2)))]
    cu = principled('q-curtain', '#12309E', rough=.8, sheen=.5, sheen_tint='#7FA6FF'); X = np.linspace(-1900, 1900, 700); Yc = 420+16*np.sin(X*.11)+6*np.sin(X*.27+1); mesh_obj('curtain', np.vstack([np.c_[X, Yc, np.full(700, -60)], np.c_[X, Yc, np.full(700, 1800)]]), [(i, i+1, 701+i, 700+i) for i in range(699)], cu, True)
    # tubes: glass, foot, ring at the mouth, light in the foot, two rods for the last ball
    gl, br = {1: tube_glass(), -1: tube_glass('q-glassl', FR, lambda f: 1-smooth(ramp(f, 99, 104))*(1-smooth(ramp(f, 205, 210))))}, brass('q-brass', '#E6B457', .14); TH = [bow(f) for f in FR]; mv = max(TH)-min(TH) > 1e-6; nz = 46; zs = np.linspace(ZB-1, ZT, nz); prof = [(RO, z) for z in zs]+[(RO-.5, ZT+.9), (RO-1.75, ZT+1.3), (RI+.5, ZT+.9)]+[(RI, z) for z in zs[::-1]]+[(RO, zs[0])]; Vg, Fg = lathe_pts(prof, 96)
    hot = glow('q-foot', '#DCE8FF', FR, lambda f: 5.); foot = [(0, 0), (62, 0), (62, 5), (60.5, 7), (56, 8.), (52, 12), (45, 17), (41.5, 24), (40, 33), (40, 40), (41.4, 41.5), (41.4, 47), (40.4, 48.4), (RO+.3, 48.4), (RO+.3, 40)]
    for sd in (-1, 1):
        S0 = Vg+[sd*X0, 0, 0]; o = mesh_obj('tube', bend(S0, sd, TH[0]), Fg, gl[sd], True); mv and shape_anim(o, FR, [bend(S0, sd, a) for a in TH]); turned_('foot', foot, br, 120, None, (sd*X0, 0, 0)); turned_('lamp', [(0, ZB-2.), (RI, ZB-2.)], hot, 48, None, (sd*X0, 0, 0)).visible_diffuse = False
        Vr, Fr = lathe_pts([(RO+.15, ZT-9), (RO+2.2, ZT-9), (RO+3.2, ZT-8), (RO+3.2, ZT+1.), (RO+2.2, ZT+2.4), (RO+.6, ZT+2.4), (RO+.15, ZT+1.2), (RO+.15, ZT-9)], 96); Vr = Vr+[sd*X0, 0, 0]; o = mesh_obj('ring', bend(Vr, sd, TH[0]), Fr, br, True); mv and shape_anim(o, FR, [bend(Vr, sd, a) for a in TH])
        for yy in (-6.6, 6.6):                                                            # half a rail; it slides into its sleeve when the tubes bow
            L0 = X0-RO; k = lambda a: max(1-a/BA.TH1*1.0, .02); Vt, Ft = tube_mesh([(sd*(X0-RO+2-q*(L0+2)), yy, ZT+6.2) for q in np.linspace(0, 1, 8)], 1.5, 20, 5); Vt = np.array(Vt); xr = sd*(X0-RO+2)
            def rod(a, Vt=Vt, xr=xr, sd=sd): q = Vt.copy(); q[:, 0] = xr+(q[:, 0]-xr)*k(a); return bend(q, sd, a)
            o = mesh_obj('rod', rod(TH[0]), Ft, br, True); mv and shape_anim(o, FR, [rod(a) for a in TH])
        l = area('up', (sd*X0, 0, ZB+1), (sd*X0, 0, 600), 26, 2.6e4, '#CFE0FF'); l.visible_glossy = False; l.visible_transmission = False
    # the mark, let into the floor: it lights up when its beads arrive
    gm = principled('q-mark', '#0B1C86', rough=.13, coat=.9, coat_rough=.035, spec=.5, emit=.01, emit_hex='#FFFFFF'); bake_value(gm.node_tree, nodes(gm).inputs['Emission Strength'].path_from_id('default_value'), FR, [1.15*smooth(ramp(f, 392, 402))*(1-smooth(ramp(f, 484, 494))) for f in FR])
    if max(FR) > 388 and min(FR) < 500:
        for V, Fc, kind in flat_mark(float(d_['mw']), 0, MARKY): mesh_obj('mark', [(x, y, .3) for x, y in V], [tuple(q) for q in Fc], gm, False)
    # balls
    wb = principled('q-ball', '#FBFBF9', rough=.30, coat=.5, coat_rough=.08, spec=.45, emit=.05); me = link_out(ball('ball', BR, wb, seg=40)); P = np.array([B[at_f(f)] for f in FR])
    for i in range(401):
        Q = P[:, i]
        if Q[:, 2].max() < -300 or np.abs(Q[:, 1]).min() > 4200: continue
        vis = None
        if i and i < 400 and d_['side'][i] < 0 and 101 < d_['tin'][i] and hash1(i, 9) > .045:         # in our own tube only a few fall past the lens: close, white and fast, they would do nothing but flash. The others come up with the pile
            v = np.abs(np.diff(B[at_f(100):at_f(236), i], axis=0)).max(1); w = np.where(v > 3.)[0]; s_ = min(100+int(w[-1])+2, 206) if len(w) else 101; e = int(d_['tin'][i])-4
            if s_ > e:
                Pq = B[at_f(s_), i]; vis = [not (e <= f < s_-4) for f in FR]; Q = np.array([Pq-[0, 0, 24.*(1-smooth(ramp(f, s_-5, s_)))] if s_-6 <= f < s_ else q for f, q in zip(FR, Q)]); vis = None if all(vis) else vis
        o = link(bpy.data.objects.new('ball', me)); bake(o, FR, [Matrix.Translation(tuple(map(float, q))) for q in Q], vis)
    # rig: trusses, lamps, beams
    al = alu('q-truss', '#C9CFDC', .28, 2, .5); merged('truss', chords((-1500, -220, 1420), (1500, -220, 1420), 34, 2.6, 1.2, 36)+chords((-1500, -1050, 1420), (1500, -1050, 1420), 34, 2.6, 1.2, 36), [al]); ks = []
    for i, (x, y, tx_, ty) in enumerate(((-700, -220, -150, -40), (700, -220, 150, -40), (-420, -1050, -240, -420), (420, -1050, 240, -420), (-980, -220, -700, -900), (980, -220, 700, -900))):
        k = shaft((x, y, 1390), (tx_, ty, 0), 10, 84, 'q-shaft%d' % i, '#BFD4FF' if i % 3 else '#FFD9A0'); k.default_value = .55; q = lathe('lens', [(0, 0), (12, 0)], emission('q-lens%d' % i, '#FFFFFF', 12.), 32); q.location = (x, y-3, 1387); v = Vector((tx_-x, ty-y, -1390)); q.rotation_mode = 'QUATERNION'; q.rotation_quaternion = v.to_track_quat('-Z', 'Y')
    V, Fc = [], []
    for x in np.arange(-1360, 1361, 170.):
        for y in np.arange(-3300, 200, 210.): b = len(V); V += [(x-6, y-6, 1500), (x-6, y+6, 1500), (x+6, y+6, 1500), (x+6, y-6, 1500)]; Fc.append((b, b+1, b+2, b+3))
    mesh_obj('stars', V, Fc, emission('q-star', '#FFD9A8', 9.), False).visible_diffuse = False; plane('ceil', -2600, 2600, -4000, 1200, 1510, hf); [setattr(area('upl', (x, -3300, -40), (x, -3420, 900), 160, 2.2e6, '#5E8CFF' if i % 2 else '#FFC98A', spread=110), 'visible_glossy', False) for i, x in enumerate(np.linspace(-1500, 1500, 7))]; mesh_obj('rear', [(-2600, -3400, -60), (2600, -3400, -60), (2600, -3400, 1510), (-2600, -3400, 1510)], [(0, 1, 2, 3)], cu, False)
    # long lights that only glass and brass can see
    ml = emission('q-strip', '#EAF2FF', 5.)
    for x, y, w_, m_ in ((-560, -330, 26, ml), (560, -330, 26, ml), (-330, 210, 12, ml), (330, 210, 12, ml)): o = mesh_obj('strip', [(x-w_, y, 640), (x+w_, y, 640), (x+w_, y, 1350), (x-w_, y, 1350)], [(0, 1, 2, 3)], m_, False); o.visible_camera = o.visible_transmission = o.visible_diffuse = o.visible_shadow = False; bake_vis(o, FR, [f < 374 or f > 505 for f in FR])
    s0 = seat(5, 10); area('seatkey', (s0[0]-90, s0[1]+60, s0[2]+130), tuple(s0), 30, 9.0e4, '#FFE2BC').visible_glossy = True
    # light: warm from the front left, blue from the wall, cool from above
    area('key', (-760, -980, 1080), (0, -60, 260), 130, 1.55e7, '#FFDCB0', spread=70).visible_glossy = True; a = area('wall', (0, WY-12, 480), (0, -900, 60), 1000, 7.0e6, '#3F74FF', 800); a.visible_glossy = False; area('top', (0, -300, 1150), (0, -500, 0), 900, 5.2e6, '#9DBBFF', 700).visible_glossy = False; area('seats', (0, -1500, 1200), (0, -1500, 0), 1300, 1.2e7, '#7FA2FF', 1300).visible_glossy = False
    area('side', (1500, -1500, 900), (0, -1500, 60), 260, 2.6e7, '#FFCB94', spread=80).visible_glossy = False; area('rim', (260, 260, 760), (0, 0, 560), 60, 9.0e5, '#FFD9A8').visible_glossy = False
    for o in bpy.data.objects:
        if o.type == 'LIGHT': o.visible_camera = o.visible_transmission = False
    def each(f):
        a = wall_pic(f)[::-1, :, None]; q = np.ones((PXH, PXW, 4), np.float32); q[..., :3] = BLUE_*(1-a)+WHITE_*a; im.pixels.foreach_set(q.ravel()); im.update()
    mid = FR[len(FR)//2]; Cam(cam, lambda f: pose(f, mid), FR); global WHERE; WHERE = dict(l=(led, (-X0, 0, ZT)), r=(led, (X0, 0, ZT))); return each, lambda f: dict(bloom=.13, thr=1.05, halo=.02, vig=.16, contrast=1.07, sat=1.02)
# ------------------------------------------------------------------ the lens
def poster(t): return dict(loc=(3.*math.sin(t*.03), -700.+t*.25, 140.), at=(0, 0, 330.+t*.05), lens=22., fstop=8., focus=(0, 0, 300.))
def hero(f): B = data()['B']; q = f-BA.F0; i = int(math.floor(q)); u = q-i; return np.array(B[max(i, 0), 0]*(1-u)+B[min(i+1, len(B)-1), 0]*u, float)
def turn_(az, el): a, e = math.radians(az), math.radians(el); return np.array([math.cos(a)*math.cos(e), math.sin(a)*math.cos(e), math.sin(e)])
def pose(f, mid=None):
    mid = f if mid is None else mid                                                       # two hard cuts, at 52 and 312: nothing of one take is smeared into the other
    if mid < 52: return poster(f)
    if f >= 484+30: return poster(f-520)
    if 52 <= mid < 312: f = max(f, 52)
    if mid >= 312: f = max(f, 312)
    if mid < 312 and f < 208:
        s0 = np.array(seat(5, 10)); b = hero(f-.8 if f > 66 else f); t0 = float(data()['t0'][0])
        off = np.array([spline(f, [(52, -20.), (66, -14.), (76, -12.), (96, -6.), (108, 0.)]), spline(f, [(52, -50.), (66, -66.), (78, -88.), (94, -70.), (108, 12.)]), spline(f, [(52, 74.), (66, 40.), (78, 10.), (90, 34.), (101, 82.), (108, 84.)])], float).ravel()
        rise = s0+[0, 0, 6] if f < t0 else b
        A = rise+off; la = rise+(np.array([-X0*.55, 0, 430.])-rise)*float(spline(f, [(52, .02), (66, .06), (80, .55), (94, .50), (103, 0.)]))
        Bz = np.array([*BA.lens_xy(f), lens_z(f)]); az = BA.lens_az(f); el = float(spline(f, [(106, -86), (113, -80), (123, -22), (150, -12), (180, -9), (194, -18), (206, -20)])); lb = Bz+turn_(az, el)*140.
        if f < 74:                                                                         # first from the front, at the height of the seat; then round, after the ball
            u = smooth(ramp(f, 66, 73.5)); q = s0+[20.-4*ramp(f, 52, 66), 60.-7*ramp(f, 52, 66), 58.-3*ramp(f, 52, 66)]; dA = (la-A)/np.linalg.norm(la-A); aA, eA = math.degrees(math.atan2(dA[1], dA[0])), math.degrees(math.asin(dA[2])); d0 = s0+[-4., -34., 14.]-q; a0, e0 = math.degrees(math.atan2(d0[1], d0[0])), math.degrees(math.asin(d0[2]/np.linalg.norm(d0))); loc = q*(1-u)+A*u; dd = turn_(a0+((aA-a0) % 360-360*0)*u, e0*(1-u)+eA*u+36*math.sin(math.pi*u)); return dict(loc=tuple(loc), at=tuple(loc+dd*60), up=(0, 0, 1.), roll=0., lens=mix(26., 24., u), fstop=mix(7., 11., u), focus=tuple(loc+dd*mix(80., 90., u)))
        w = smooth(ramp(f, 101, 109)); loc = A*(1-w)+Bz*w; d1 = (la-A)/np.linalg.norm(la-A); d2 = turn_(az, el); dd = d1*(1-w)+d2*w; dd /= np.linalg.norm(dd); w3 = smooth(ramp(f, 197, 210)); loc = loc*(1-w3)+np.array([26., 118., 612.])*w3
        dist = float(spline(f, [(52, 70.), (66, 70.), (90, 90.), (106, 80.), (118, 60.), (128, 190.), (190, 240.), (206, 260.)])); r = 4*math.sin(f*.09)*(f > 66); up = np.array([0, 0, 1.])*(1-w)+np.array([0, 1., 1.])*w*(1-smooth(ramp(f, 112, 122)))+np.array([0, 0, 1.])*w*smooth(ramp(f, 112, 122)); return dict(loc=tuple(loc), at=tuple(loc+dd*dist), up=tuple(up), roll=r, lens=float(spline(f, [(52, 38.), (66, 30.), (84, 23.), (106, 20.), (120, 18.), (196, 19.), (208, 32.)])), fstop=float(spline(f, [(52, 5.6), (80, 11.), (198, 11.), (207, 1.6)])), focus=tuple(loc+dd*dist))
    if mid < 312:
        f = min(f, 311); k = path_cam([(207, (26., 118., 612.), (4, 0, 560.), 0., 32, 1.6), (222, (26., 150., 616.), (-3, 0, 558.), 2., 33, 1.6), (246, (-16., 146., 612.), (-2, 0, 558.), -2., 34, 1.6), (272, (0., 128., 606.), (0, 0, 558.), 0., 36, 1.6), (312, (4., 116., 604.), (0, 0, 558.), 0., 38, 1.6)])(f); u = smooth(ramp(f, 281, 288))*(1-smooth(ramp(f, 303, 310))); b = data()['B'][f-BA.F0 if f == int(f) else int(f)-BA.F0, 400]; w = smooth(ramp(f, 224, 232)); k['focus'] = float(np.linalg.norm(np.array(k['loc'])-[b[0]*w, 0, 560.])*(1-u)+1250.*u); k['up'] = (0, 0, 1); return k
    k = path_cam([(311, (0., -640., 420.), (0, 0, 392.), 0., 30, 8.), (338, (-6., -560., 440.), (0, 0, 430.), 0., 30, 8.), (358, (0., -470., 486.), (0, 0, 478.), 0., 30, 8.), (366, (0., -470., 500.), (0, 0, 492.), 0., 30, 8.), (376, (0., -500., 640.), (0, -120, 420.), 0., 29, 8.), (394, (0., -500., 830.), (0, -480, 0.), 0., 34, 8.), (404, (0., -494., 850.), (0, -490, 0.), 0., 35, 8.), (484, (0., -492., 812.), (0, -488, 0.), 0., 35, 8.), (492, (0., -530., 780.), (0, -440, 0.), 0., 34, 8.), (506, (0., -720., 300.), (0, -40, 280.), 0., 26, 8.), (514, *[poster(-6)[q] for q in ('loc', 'at')], 0., 23, 8.)])(f)
    s = float(spline(f, [(364, 0.), (394, 1.), (486, 1.), (508, 0.)])); k['up'] = (0, s, 1-s+1e-3); k['focus'] = k['at']; return k

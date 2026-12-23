"""154-294: slow motion, past everything that has lost hope: three hundred chairs lean forward, a microphone hangs its head, the remote control flies and loses its batteries, a glass of water rings with a heartbeat; behind it the lamp with five cold wicks.
410-434: the same chairs in golden light, clapping with their seats."""
from ten.lamp.things import *
A, C = START['c_field'], START['e_clap']; BOUNCES = (6, 2); MIC = np.array([16., -545., 0.]); GLASS = np.array([2., -196., 74.]); BEATS = (98, 102, 112, 116, 126, 130)
def hall_(k=1., gold=0.):
    """Side walls of blue cloth, slim columns of light between them, light from high up at the back."""
    m = principled('p-wallblue', '#0D3FBE', rough=.6, sheen=.4, sheen_tint='#86AEFF', spec=.3); e = emission('p-col', '#8DB8FF', 5.*k)
    for x in (640., -640.):
        s = silk(2200., 1100., 0., seed=int(9+x/640), pitch=30., fold=8., n=(900, 8)); s.matrix_world = Matrix.Translation((x, -800., 0)) @ Matrix.Rotation(-math.pi/2 if x > 0 else math.pi/2, 4, 'Z')
        for i in range(9): rbox('col', 5, 5, 1000, 1.5, e, loc=(x*.955, -1800+i*230, 500)).visible_diffuse = False
    b = silk(1400., 1100., 0., seed=5, pitch=30., fold=8., n=(600, 8)); b.matrix_world = Matrix.Translation((0, -1950., 0)) @ Matrix.Rotation(math.pi, 4, 'Z')
def mic(FR, T_):
    """A microphone on a stand; its neck gives way."""
    st, bk = chrome('p-stand', '#BFC6D6', .16), principled('p-micbody', '#101A3C', rough=.35, coat=.4); r = empty('mic', tuple(MIC)); turned_('base', [(0, 0), (12.6, 0), (13., .5), (12.8, 1.3), (11.4, 1.9), (2.2, 2.7), (1.5, 3.4), (0, 3.4)], bk, 96, r); tube('pole', [(0, 0, 3), (0, 0, 78)], 1.05, st, 28, 4, r); turned_('clutch', [(0, 0), (1.5, 0), (1.75, .5), (1.75, 5.5), (1.4, 6.3), (0, 6.3)], bk, 40, r, (0, 0, 76)); tube('pole2', [(0, 0, 78), (0, 0, 110)], .68, st, 24, 4, r); L_ = 31.; n = 46
    def neck(t): u = smooth(ramp(t, 22, 56)); u = u+.05*math.sin((t-58)*.22)*math.exp(-(t-58)/22.)*(t > 58); total = math.radians(8+160*u); s = np.linspace(0, 1, n); a = total*(s**1.25); return np.stack([-np.cumsum(np.sin(a))*L_/n, np.zeros(n), 110+np.cumsum(np.cos(a))*L_/n], 1), a[-1]
    N = [neck(T_(f)) for f in FR]; S_ = [np.array(tube_mesh(p, .52, 14, 4)[0]) for p, _ in N]
    ok = [q for q in S_ if len(q) == len(S_[0])]; o = tube('neck', N[0][0], .52, bk, 14, 4, r); (len(ok) == len(S_)) and len(FR) > 1 and shape_anim(o, FR, S_); h = empty('head', (0, 0, 0), r); bake(h, FR, [Matrix.Translation(p[-1]) @ Matrix.Rotation(-a, 4, 'Y') for p, a in N]); turned_('body', [(0, -.5), (1.0, -.4), (1.15, 1.), (1.45, 9.), (1.9, 11.5), (2.35, 12.6), (2.35, 13.2), (0, 13.2)], bk, 56, h); turned_('ringm', [(2.3, 13.), (2.62, 13.1), (2.66, 13.9), (2.3, 14.)], st, 56, h)
    g, k = fresh('p-grille', '#C9D0DE', metal=1., rough=.3)
    if k: b, N_, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; v = N_('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 4.6; K_(N_('ShaderNodeTexCoord').outputs['Object'], v.inputs['Vector']); d = rng(v.outputs['Distance'], .16, .42, 0, 1, True); K_(mix_(d, '#0A1024', '#D5DAE6'), b.inputs['Base Color']); K_(bump(d, .8, .06), b.inputs['Normal'])
    q = ball('grille', 2.75, g, (0, 0, 16.0), 72, h); q.scale = (1, 1, 1.06); return r
def remote(FR, T_, path):
    """The remote control of the air conditioner, end over end; its lid and two batteries leave."""
    r = empty('remote'); w = coat('p-remote', '#F3F6FB', .32, .02, spec=.5); sc = principled('p-lcd', '#9DB8C9', rough=.12, spec=.6); ink = principled('p-inkr', '#152A63', rough=.5); bl = coat('p-rb', '#1C55EE', .4, .02); rbox('body', 5.0, 14.2, 2.0, .55, w, 7, parent=r); rbox('lcd', 3.7, 4.2, .1, .04, sc, loc=(0, 4.1, 1.0), parent=r); text('18\u00b0', 2.3, ink, (0, 4.0, 1.062), parent=r, face='AnekLatin-ExpandedSemiBold')
    for i in range(3):
        for j in range(3): rbox('key', 1.05, .72, .3, .12, bl if (i, j) == (1, 0) else principled('p-key', '#C9D4E8', rough=.5), loc=(-1.4+1.4*i, .6-1.4*j, 1.02), parent=r)
    dk = principled('p-bay', '#0A1230', rough=.7); rbox('bay', 3.6, 6.0, .1, .04, dk, loc=(0, -2.8, -.985), parent=r); M = []; T0 = 58
    def pose(t): p = path(t); d = t-T0; return Matrix.Translation(p) @ Matrix.Rotation(math.radians(24), 4, 'Z') @ Matrix.Rotation(math.radians(-150+8.4*d), 4, 'X') @ Matrix.Rotation(math.radians(16+1.5*d), 4, 'Y')
    bake(r, FR, [pose(T_(f)) for f in FR]); lid = rbox('blid', 4.0, 6.2, .22, .1, w); bk = [battery() for _ in range(2)]; TL = 72
    for o, off, v, w_, tl in ((lid, (0, -2.8, -1.05), (-.10, -.12, .30), (5., 3., 9.), TL), (bk[0], (-.85, -2.8, -.8), (-.26, .10, .05), (7., 1.5, 3.), TL+3), (bk[1], (.85, -2.8, -.8), (.22, .05, .24), (-6., 2.5, 5.), TL+5)):
        M = []
        for f in FR:
            t = T_(f); Q = Matrix.Translation(off) @ (Matrix.Rotation(math.pi/2, 4, 'X') if o is not lid else Matrix.Identity(4))
            if t <= tl: M.append(pose(t) @ Q)
            else: d = t-tl; B = pose(tl) @ Q; vel = path(tl+1)-path(tl); p = B.translation+vel*d*.95+Vector(v)*d+Vector((0, 0, -.0022*d*d)); M.append(Matrix.Translation(p) @ Matrix.Rotation(math.radians(w_[0]*d), 4, 'X') @ Matrix.Rotation(math.radians(w_[1]*d), 4, 'Y') @ Matrix.Rotation(math.radians(w_[2]*d), 4, 'Z') @ B.to_3x3().to_4x4())
        bake(o, FR, M)
    return r
def battery():
    r = empty('aa'); b = coat('p-aa', '#1546D6', .25, .02); br = old_brass('p-aab', '#DCA64A', .2); st = chrome(); lathe('b', [(0, -2.42), (.66, -2.42), (.70, -2.36), (.70, 1.0)], b, 40, r); lathe('c', [(.70, 1.0), (.70, 2.28), (.64, 2.36), (.3, 2.36), (.28, 2.55), (0, 2.55)], br, 40, r); return r
def water(FR, T_):
    """A glass on a small round table. The water knows how the room feels."""
    g = principled('p-glass', '#FFFFFF', rough=.0, trans=1., ior=1.42, spec=.5); r = empty('glass', tuple(GLASS)); R_ = 3.17; nr, na = 60, 96; rr = np.linspace(0, 1, nr+1)[1:]; a = np.linspace(0, 2*math.pi, na, endpoint=False)
    lathe('rim', [(3.36, 8.75), (3.52, 11.6), (3.47, 11.76), (3.37, 11.7), (3.2, 8.75)], g, 128, r)
    SIDE = ((3.3, 8.72), (3.36, 8.6), (3.22, 4.5), (3.06, .7), (2.95, .2), (2.7, .05))
    def h(t, q): return sum((.115 if i % 2 == 0 else .15)*math.exp(-(t-b)/9.)*np.cos(q*4.6-(t-b)*1.05)*np.clip((t-b)*.75-q+.6, 0, 1)*(.45+.55*np.exp(-q*.6)) for i, b in enumerate(BEATS) if t > b)+0*q
    def pts(t): z = h(t, rr*R_); return np.vstack([[(0, 0, 8.6+float(h(t, np.zeros(1))[0]))], np.stack([np.outer(rr*R_, np.cos(a)), np.outer(rr*R_, np.sin(a)), 8.6+np.repeat(z[:, None], na, 1)], -1).reshape(-1, 3), *[np.stack([q*np.cos(a), q*np.sin(a), np.full(na, z)], 1) for q, z in SIDE], [(0, 0, .05)]])
    F_ = [(0, 1+k, 1+(k+1) % na) for k in range(na)]+[(1+i*na+k, 1+(i+1)*na+k, 1+(i+1)*na+(k+1) % na, 1+i*na+(k+1) % na) for i in range(nr-1) for k in range(na)]; L6 = len(SIDE); F_ += [(1+(nr-1+i)*na+k, 1+(nr+i)*na+k, 1+(nr+i)*na+(k+1) % na, 1+(nr-1+i)*na+(k+1) % na) for i in range(L6) for k in range(na)]; c0 = 1+(nr+L6-1)*na; F_ += [(c0+k, c0+na, c0+(k+1) % na) for k in range(na)]
    S_ = [pts(T_(f)) for f in FR]; o = mesh_obj('water', S_[0], F_, g, True, r); len(FR) > 1 and shape_anim(o, FR, S_); t = coat('p-table', '#1C55EE', rough=.22); turned_('table', [(0, -73), (17, -73), (17.4, -72.3), (16, -71.6), (3, -70.6), (1.9, -69), (1.9, -4), (3, -2.4), (26, -1.9), (27.4, -1.6), (27.8, -1.), (27.4, -.35), (26.6, 0), (0, 0)], t, 128, r); return r
RP = lambda t: Vector((-42.+1.25*(t-60), -455.+6.4*(t-60), 101.+.95*(t-60)-.012*(t-60)**2))          # it flies along with the lens
def build(F):
    FR = list(F); clap = FR[len(FR)//2] >= C; T_ = lambda f: f-(C if clap else A); cam = begin(35)
    sc = bpy.context.scene.cycles; sc.transmission_bounces = 8
    if clap: return applause(FR, T_, cam)
    lp = stage(k=.25, wide=1300., high=1100.); strings(xs=((-31., 34.), (33., 30.)), top=330., n=62); hall_()
    chairs(FR, -640., lean=lambda f, i, j: 31.*smooth(ramp(T_(f)-3*hash1(i*20+j, 5), 5, 33))+.35*math.sin(T_(f)*.12+i+j), x0=533.)
    mc, rm, gs = mic(FR, T_), remote(FR, T_, RP), water(FR, T_)
    area('back', (560, -1000, 330), (0, -1000, 30), 1000, 5.2e6, '#8DB6FF', 200); area('gold', (-330, -560, 240), (120, -960, 40), 90, 4.6e6, '#FFCB74'); area('roof', (100, -1000, 560), (100, -1000, 0), 700, 8e5, '#5C93FF', 700); area('goldlow', (-420, -1250, 210), (100, -1200, 50), 120, 3.4e6, '#FFCB74'); area('mickey', (-80, -640, 170), tuple(MIC+np.array([0, 0, 110])), 40, 230000., '#FFE2BD'); area('micrim', (110, -470, 160), tuple(MIC+np.array([0, 0, 110])), 14, 260000., '#B4D0FF', 90); area('glassl', (-60, -190, 130), tuple(GLASS), 14, 26000., '#FFE6C4', 60); area('glassr', (50, -150, 110), tuple(GLASS+np.array([0, 0, 6])), 10, 20000., '#BFD8FF', 60); area('remkey', (-110, -470, 190), (-25, -360, 110), 60, 190000., '#FFF4E2'); area('remrim', (60, -330, 170), (-20, -350, 110), 30, 120000., '#FFCB74')
    for o in bpy.context.scene.objects:
        if o.type == 'LIGHT': o.visible_glossy = False
    for nm, p, w, e, c, h in (('lk', (-90., -120., 170.), 40, 150000., '#FFD48A', 60), ('lr', (80., 60., 160.), 16, 210000., '#FFC868', 90), ('ls', (-60., -30., 110.), 6, 26000., '#E6EEFF', 120)): only(area(nm, p, (0, 0, 88), w, e, c, h), [lp])
    B_ = bpy.data.objects; [only(B_[n], [mc]) for n in ('mickey', 'micrim')]; [only(B_[n], [gs]) for n in ('glassl', 'glassr')]; parts_ = [rm]+[o for o in B_ if o.name.startswith(('blid', 'aa'))]; [bake_vis(m, FR, [T_(f) < 104 for f in FR]) for o in parts_ for m in [o]+list(o.children_recursive) if m.type in ('MESH', 'FONT')]; [only(B_[n], parts_) for n in ('remkey', 'remrim')]; [only(o, [lp, gs]) for o in B_ if o.name.startswith('card')]
    G8 = GLASS+np.array([0, -1., 8.4]); MH = MIC+np.array([-14., 0, 104.])
    pc = path_cam([(-3, (-136., -1220., 84.), (90., -1050., 60.), 5., 30, 10., (45, -1100., 60)), (20, (-126., -1010., 82.), (100., -850., 58.), 2.5, 30, 10., (45, -900., 60)), (34, (-100., -800., 92.), (40., -560., 86.), -1., 32, 8., (20, -640, 80)), (46, (-42., -630., 100.), (4., -545., 103.), -3., 38, 5., tuple(MH)), (54.5, (-27., -596., 101.), (-2., -545., 104.), -2., 41, 5., tuple(MH)), (59, (-32., -548., 102.), (-39., -456., 103.), 1., 45, 5.6, tuple(RP(59))), (64, (-33., -492., 102.5), (-34., -425., 105.), 1., 47, 5.6, tuple(RP(64))), (75, (-29., -402., 104.), (-22., -356., 110.), 2., 50, 6.3, tuple(RP(75))), (87, (-19., -318., 104.), (-8., -274., 109.), 1., 47, 6.3, tuple(RP(87))), (98, (-12., -262., 97.), (-3., -196., 91.), 0., 41, 8., tuple(G8)), (109, (-7., -233., 92.5), (-.6, -190., 85.6), -1., 37, 10., tuple(G8)), (143, (-4.8, -225., 91.), (-.1, -190., 84.8), .6, 38, 10., tuple(G8))])
    fn = lambda f: pc(T_(f)); Cam(cam, fn, FR); return None, lambda f: dict(bloom=.06, vig=.20, contrast=1.10, sat=1.03)
def applause(FR, T_, cam):
    """Golden light; every seat claps in its own time."""
    stage(k=.30, wide=700., flowers=False, high=1100.); hall_(1.1)
    pc = path_cam([(-3, (-37., 50., 119.), (6., -260., 66.), -3., 27, 5.6, (0, -200, 50)), (10, (-30., 52., 118.), (6., -260., 68.), -1., 27, 5.6, (0, -210, 50)), (27, (-22., 58., 121.), (4., -260., 70.), 1., 27, 5.6, (0, -240, 50))]); fn = lambda f: pc(T_(f)); FL = Flames(FR, lambda f: fn(f)['loc'])
    def seat(f, i, j):
        t = T_(f)-i*.55-hash1(i*20+j, 6)*3.; p = 6.6+1.8*hash1(i*20+j, 7)
        if t < 0: return 0.
        u = (t/p) % 1.; return 62.*(math.sin(math.pi*min(1, u/.8))**1.1 if u < .8 else 0.)
    chairs(FR, -190., seat=seat, lean=lambda f, i, j: -3.*abs(math.sin(T_(f)*.45+j)), deep=80.)
    for i in range(5): FL.add('w%d' % i, 6.6, tuple(np.array(wick_at(i))+np.array([0, 0, -.35])), lambda f, i=i: dict(h=1+.06*FI.wob(0, f/24., i, w=(2., 5., 8.)), fat=.13, low=.3, sway=.05), 320, 1., 5200., seed=i*1.7)
    for x in (-1, 1): area('goldk%d' % x, (x*170, 40, 210), (x*60, -420, 40), 130, 1.05e6, '#FFCB66')
    area('back', (0, -1500, 480), (0, -500, 0), 500, 3.2e6, '#7FADFF', 120); area('roof', (0, -900, 560), (0, -900, 0), 700, 1.6e6, '#5C93FF', 700)
    Cam(cam, fn, FR); return FL.each, lambda f: dict(bloom=.08, vig=.18, contrast=1.10, sat=1.04)

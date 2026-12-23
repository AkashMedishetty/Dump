"""132-198: highway. Out of the cloud, down on to a road in the air between white towers. The path is its middle line. Signs as wide as the road go by overhead on the beat; one tight bend; a tunnel."""
from ten.way.things import *
A = START['w03_high']; BOUNCES = (3, 2); STEP = 100.; S_ = lambda t: float(spline(t, [(-3, -900.), (0, 0.), (12, 4700.), (22, 8700.), (33, 13100.), (44, 17500.), (58, 23100.), (69, 27600.)])); SIGNS = ((22, 'Hotel', '2 km', 0), (33, 'Hall 3', '800 m', 45));  MOUTH = 22300.
def course(L=52000.):
    """The road's middle: straight, a bend to the right, straight, the tunnel. Returns s -> (point, heading, bank)."""
    s = np.arange(-9000., L, STEP); k = np.interp(s, (12400, 13900, 16300, 17800), (0, 1, 1, 0))*math.radians(62)/3900.*-1; psi = math.pi/2+np.cumsum(k)*STEP; x = np.cumsum(np.cos(psi))*STEP; y = np.cumsum(np.sin(psi))*STEP; i0 = int(9000/STEP); x -= x[i0]; y -= y[i0]; bank = k/np.abs(k).max()*math.radians(7.); at_ = lambda q: (np.array([np.interp(q, s, x), np.interp(q, s, y), 0.]), float(np.interp(q, s, psi)), float(np.interp(q, s, bank))); at_.arrays = (s, x, y, psi, bank); return at_
R_ = course()
def on(q, x=0., z=0.):
    """A point x to the right of the middle and z above the road, q along it."""
    p, a, b = R_(q); r = np.array([math.sin(a), -math.cos(a), 0]); return p+r*(x*math.cos(b)-z*math.sin(b)*0)+np.array([0, 0, z+x*math.sin(b)*1.])
def swept(name, prof, mat, s0=-9000., s1=50000., smooth_=False):
    """A cross-section [(x, z), ...] pulled along the road."""
    Q = np.arange(s0, s1, STEP*2); m = len(prof); V = np.array([on(q, x, z) for q in Q for x, z in prof]); F = [(i*m+j, i*m+j+1, (i+1)*m+j+1, (i+1)*m+j) for i in range(len(Q)-1) for j in range(m-1)]; return mesh_obj(name, V, F, mat, smooth_)
def frame_at(q): p, a, b = R_(q); return Matrix.Translation(Vector(p)) @ Matrix.Rotation(a-math.pi/2, 4, 'Z') @ Matrix.Rotation(-b*-1, 4, 'Y').inverted()
def concrete(name='y-conc', hex_='#EDEFF4', low='#C7CEDC'):
    m, k = fresh(name, hex_, rough=.7, spec=.3)
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeNewGeometry').outputs['Position']; n = noise(mapping(P, (1, 1, .35)), .012, 6, .62); K_(mix_(rng(n, .40, .68, 0, 1, True), hex_, low), b.inputs['Base Color']); K_(bump(noise(P, .10, 5, .6), .15, 1.), b.inputs['Normal'])
    return m
def gantry(q, a, b, turn, mats, posts=True, up=0., back=0.):
    """A sign across the whole road: two lines and an arrow."""
    st, bl, wh, bk = mats; g = empty('gantry'); g.matrix_world = frame_at(q) @ Matrix.Translation((0, back, up))
    for sx in (-1, 1): posts and rbox('post', 44, 44, 1010, 8, st, loc=(sx*800, 40, 505), parent=g)
    for z in (560, 985): rbox('beam', 1650, 30, 34, 6, st, loc=(0, 44, z), parent=g)
    boxes([(x-7, x+7, 38, 50, 560, 985) for x in np.arange(-700, 701, 175)], st, 'rungs', g); W_, H_ = 1500., 500.; f = empty('f', (0, 6, 775), g); f.rotation_euler = (math.pi/2, 0, 0); slab(rounded(W_, H_, 46), -9, 0, 3, wh, 'plate', f).location = (0, -H_/2*1., 0) if False else (0, 0, 0)
    P = [(x, y-H_/2) for x, y in rounded(W_-34, H_-34, 34)]; o = [o for o in f.children][0]; me = np.array([v.co[:] for v in o.data.vertices]); o.location.y = -(me[:, 1].min()+me[:, 1].max())/2; mesh_obj('blue', [(x, y+17, .6) for x, y in P], [tuple(range(len(P)))], bl, False, f)
    for s, y in ((a, 38), (b, -168)): t = text(s, 190/TYPE_K, wh, (-650, y, 1.2), (0, 0, 0), 'AnekLatin-ExpandedSemiBold', 0., 'LEFT', f); t.data.align_y = 'TOP_BASELINE'
    e = empty('arrow', (500, 0, 1.2), f); e.rotation_euler = (0, 0, math.radians(-turn)); mesh_obj('ar', [(-26, -165, 0), (26, -165, 0), (26, 60, 0), (108, -22, 0), (145, 15, 0), (0, 160, 0), (-145, 15, 0), (-108, -22, 0), (-26, 60, 0)], [(0, 1, 2, 8), (2, 3, 4, 5), (2, 5, 8), (8, 5, 6, 7)], wh, False, e); rbox('back', W_-30, 12, H_-30, 4, bk, loc=(0, 22, 775), parent=g); return g
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(24); cam.data.clip_end = 4e6; s_ = daylight(az=205, el=33, power=4.6, hex_='#FFE6C4', angle=.5); d = Vector(s_['dir']); sky(((-.5, '#A9C8FF'), (-.02, '#DCE9FF'), (.05, '#C4DBFF'), (.22, '#5E97FA'), (.6, '#1F5BEA')), d, .95, .55, '#FFF1D8', (4., 40.), (.3, 4.))
    ap = asphalt('y-road', '#39404F', '#666F82', 0., .55); cn = concrete(); wh = principled('y-lack', '#F6F8FC', rough=.35, spec=.5, coat=.3); bl = coat('y-signb', '#1C55EE', .34, .05, spec=.4); bk = principled('y-signback', '#AEB8CC', rough=.5)
    end = MOUTH+16000; swept('road', [(-700, 0), (700, 0)], ap, s1=end); swept('path', [(-52, .6), (52, .6)], road_paint('y-path3', PATH, '#22367A', .22, rough=.6, spec=.15, lit=.16), s1=end); wp = road_paint('y-white3', '#F4F6FA', '#6A7182', .3, rough=.5); [swept('edge', [(x-9, .6), (x+9, .6)], wp, s1=end) for x in (-610, 610, -76, 76)]
    V, Fc = [], []
    for q in np.arange(-8000, end, 1200):
        for x in (-340, 340): b = len(V); V += [on(q, x-8, .6), on(q, x+8, .6), on(q+500, x+8, .6), on(q+500, x-8, .6)]; Fc.append((b, b+1, b+2, b+3))
    mesh_obj('dash', V, Fc, wp, False)
    for sx in (-1, 1): swept('parapet', [(sx*690, 0), (sx*696, 62), (sx*706, 98), (sx*738, 98), (sx*752, -40), (sx*780, -190), (sx*420, -330), (0, -330)], cn, s1=MOUTH+200); swept('rail', [(sx*712, 124), (sx*722, 134), (sx*732, 124), (sx*722, 114), (sx*712, 124)], wh, s1=MOUTH+200, smooth_=True)
    boxes([], wh) if False else None; lampm = emission('y-l3', '#FFF3DC', 3.); R0 = None
    for i, q in enumerate(np.arange(-7600, MOUTH-300, 1100.)):                                                    # posts with a light on both sides
        for sx in (-1, 1):
            if R0 is None:
                P = bez((0, 0, 90), (0, 0, 560), (-10, 0, 850), (-120, 0, 1000), (-270, 0, 1010), n=8); a = tube('post', P, 8.5, wh, 12, 4); b = rbox('head', 120, 34, 9, 4, wh, loc=(0, 0, 0)); c = rbox('light', 100, 24, 3, 1, lampm, loc=(0, 0, 0)); R0 = (a.data, b.data, c.data); [setattr(o, 'location', (0, 0, -9e5)) for o in (a, b, c)]
            g = empty('lp'); g.matrix_world = frame_at(q) @ Matrix.Translation((sx*722, 0, 0)) @ (Matrix.Identity(4) if sx > 0 else Matrix.Rotation(math.pi, 4, 'Z'))
            for me, loc in zip(R0, ((0, 0, 0), (-300, 0, 1010), (-300, 0, 1004))): o = link(bpy.data.objects.new('lp', me), g); o.location = loc
        if i % 3 == 0 and q > -3000: p = on(q); rbox('pier', 300, 300, 2700, 60, cn, loc=(p[0], p[1], -1650))
    for t, a, b, turn in SIGNS: gantry(S_(t), a, b, turn, (wh, bl, wh, bk))
    # the city: towers on both sides of the road, their feet far below
    g = np.random.default_rng(12); s, X, Y, psi, _ = R_.arrays; gl = coat('y-glass3', '#2A66F0', .10, .03, spec=.6); S3 = []; xy = np.stack([X, Y], 1)[::6]
    while len(S3) < 150:
        x, y = g.uniform(-26000, 34000), g.uniform(-2000, 60000); w, dd = g.uniform(1300, 2600), g.uniform(1300, 2600); r = np.hypot(xy[:, 0]-x, xy[:, 1]-y).min(); near = r < 5200
        if r < 1900+max(w, dd)*.62 or any(abs(x-q[0]) < (w+q[2])/2+250 and abs(y-q[1]) < (dd+q[3])/2+250 for q in S3) or (r > 9000 and g.random() < .6): continue
        S3.append((x, y, w, dd, g.uniform(2600, 5200) if near else g.uniform(3400, 9500)))
    a, b = towers(S3, (concrete('y-tow', '#F2F4F9', '#D9E0EE'), gl), 5); a.location.z = b.location.z = -3000; quad(-3e5, 3e5, -1e5, 6e5, -3000, asphalt('y-town', '#9FB3D8', '#C6D4EE', 0, 0, .05))
    # the tunnel: a white mouth with a blue ring, light along its roof
    q0 = frame_at(MOUTH); g = empty('mouth'); g.matrix_world = q0; arch = lambda r, zc=250.: [(r*math.cos(a), zc+r*math.sin(a)) for a in np.linspace(-.32, math.pi+.32, 48)]; tm = concrete('y-tun', '#E6EBF6', '#B9C6E0'); nodes(tm).inputs['Emission Color'].default_value = (*lin('#6F9FFF'), 1); nodes(tm).inputs['Emission Strength'].default_value = .16; boxes([(x-22, x+22, -190, -90, max(-40, 250+math.sqrt(max(0, 1190**2-x*x)) if abs(x) < 1190 else -40), 1880+620*(1-(abs(x)/9000)**1.6)) for x in range(-8800, 8801, 220)], cn, 'fins', g)
    def ringed(r0, r1, y, m, th=1.):
        A_, B_ = arch(r0), arch(r1); V = [(x, y, z) for x, z in A_]+[(x, y, z) for x, z in B_]; n = len(A_); mesh_obj('ring', V, [(i, i+1, n+i+1, n+i) for i in range(n-1)], m, False, g)
    ringed(735, 860, -160, bl); ringed(860, 1100, -120, cn); V = [(x, y, z) for y in (-160, -118) for x, z in arch(860)]; n = 48; mesh_obj('lip', V, [(i, i+1, n+i+1, n+i) for i in range(n-1)], bl, True, g)
    F_ = [(-9000, -3000), (-1090, -3000)]; mesh_obj('hill', [(-14000, -100, -3000), (14000, -100, -3000), (14000, -100, 2600), (-14000, -100, 2600)], [(0, 1, 2, 3)], cn, False, g) if False else None
    out = [(x*1.0, z) for x, z in arch(1095)]; big = [(-9000, -3000), (-9000, 1900), (-5200, 2300), (0, 2500), (5200, 2300), (9000, 1900), (9000, -3000)]; cut_sheet('face', np.array([(-9000, -3000), (9000, -3000), (9000, 1900), (5200, 2300), (0, 2500), (-5200, 2300), (-9000, 1900)]), [np.array(out)[::-1]], 60, [cn, cn], 1, g).location = (0, -100, 0)
    L_ = 16000; sec = arch(735); V = [on(MOUTH+y-160, x, z) for y in np.arange(0, L_, 200.) for x, z in sec]; k = len(range(0, L_, 200)); mesh_obj('tube', V, [(i*n+j, i*n+j+1, (i+1)*n+j+1, (i+1)*n+j) for i in range(k-1) for j in range(n-1)], tm, True)
    lm = emission('y-tl', '#FFF4E0', 17.); lb = emission('y-tb', '#3F7DFF', 7.); V, Fc = [], []
    for y in np.arange(150, L_-300, 620):
        for x, z in ((-250, 925), (250, 925)): b = len(V); V += [on(MOUTH+y+dy, x+dx, z-abs(dx)*0) for dx, dy in ((-34, 0), (34, 0), (34, 330), (-34, 330))]; Fc.append((b, b+1, b+2, b+3))
    mesh_obj('lights', V, Fc, lm, False); [swept('line', [(sx*716, 150), (sx*714, 172)], lb, MOUTH, MOUTH+L_) for sx in (-1, 1)]
    gantry(MOUTH, 'Lunch', '1 pm', 180, (wh, bl, wh, bk), False, 700., -190.)
    haze(5000, 70000, '#D3E3FF', .97, .82)
    if T_(min(FR)) < 16:
        for i, (t, x, z, w, c) in enumerate(((-1.5, 0, 0, 5200, 1.2), (-.3, 0, 0, 4600, .95), (.8, -500, 300, 4200, .72), (1.8, 700, -300, 4000, .60), (2.8, -1000, 300, 3600, .54), (4, 1300, 100, 3400, .50), (5.5, -1500, -200, 3200, .48))): k = drive(t); p = Vector(k['loc'])+(Vector(k['at'])-Vector(k['loc'])).normalized()*700; q = (Vector(k['at'])-Vector(k['loc'])).to_track_quat('-Z', 'Y'); o = fog_card((0, 0, 0), w, w, fog_mat('fog%d' % i, i+11, ('#FFFFFF', '#EDF4FF')[i % 2], 1.02, c)); o.matrix_world = Matrix.Translation(p) @ q.to_matrix().to_4x4() @ Matrix.Translation((x, z, 0))
    Cam(cam, lambda f: drive(T_(f)), FR); return None, lambda f: dict(bloom=.09, vig=.14*ramp(T_(f), 2, 12), contrast=1.10, sat=1.05, ev=.5*(1-ramp(T_(f), -1, 6)))
def drive(t):
    q = S_(t); h = float(spline(t, [(-3, 5200.), (0, 4300.), (6, 2000.), (12, 560.), (18, 190.), (30, 165.), (50, 175.), (69, 250.)])); x = float(spline(t, [(-3, -900.), (6, -420.), (14, 0.), (30, 60.), (40, 130.), (52, 40.), (62, 0.)])); u = float(spline(t, [(-3, 6800.), (8, 5200.), (16, 3400.), (69, 3000.)])); uz = float(spline(t, [(-3, 900.), (8, 500.), (15, 640.), (24, 560.), (44, 600.), (52, 420.), (69, 300.)])); r = float(spline(t, [(-3, -20.), (6, -9.), (14, 0.), (24, 1.), (31, -9.), (38, -17.), (46, -8.), (54, 0.), (69, 0.)])); return dict(loc=tuple(on(q, x, h)), at=tuple(on(q+u, x*.3, uz)), roll=r, lens=float(spline(t, [(-3, 21.), (14, 23.), (44, 23.), (60, 21.), (69, 20.)])), fstop=11., focus=2500.)

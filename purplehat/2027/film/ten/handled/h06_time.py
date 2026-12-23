"""340-420: time handled. The handle winds a clock as large as a room: brass and steel wheels in a ring of white hours on a sunlit blue wall. It is turned backwards, tooth by tooth; wheels, hands and the light itself run back by ten minutes."""
from ten.handled.things import *
A = START['h06_time']; BOUNCES = (4, 2); L0 = 30.; KC = Vector((L0/2, 0, 0)); T0, T1 = 14, 40; RING = 98.; WALL = 46.          # the key; between these frames it is turned; radius of the hours; the wall
def turn(t):
    """How far the key has gone back, 0..1, in six clicks."""
    u = ramp(t, T0, T1)*6; k = math.floor(min(u, 5.999)); return min(1., (k+back(clamp((u-k)*1.6), 1.6))/6) if u > 0 else 0.
def gear(name, n, r, th, mat, spokes=5, rim=.80, hub=.24, tooth=None, bevel=.35):
    """A clock wheel standing in the x-z plane, middle at the origin, front at y = 0."""
    h = tooth or 2.2*r*math.pi/n*.62; P = []; p = 2*math.pi/n
    for i in range(n): c = i*p; P += [((r-h*.55)*math.cos(c-.31*p), (r-h*.55)*math.sin(c-.31*p)), ((r+h*.12)*math.cos(c-.20*p), (r+h*.12)*math.sin(c-.20*p)), ((r+h*.45)*math.cos(c-.09*p), (r+h*.45)*math.sin(c-.09*p)), ((r+h*.45)*math.cos(c+.09*p), (r+h*.45)*math.sin(c+.09*p)), ((r+h*.12)*math.cos(c+.20*p), (r+h*.12)*math.sin(c+.20*p)), ((r-h*.55)*math.cos(c+.31*p), (r-h*.55)*math.sin(c+.31*p))]
    H = []; w = .052*r
    for s in range(spokes if spokes else 0):
        a0, a1 = 2*math.pi*s/spokes, 2*math.pi*(s+1)/spokes; ro, ri = r*rim, r*hub; e = lambda q: w*(1.0 if q > ri*1.5 else 1.35)/q; A_ = np.linspace(a0+w/ro, a1-w/ro, 26); B_ = np.linspace(a1-w*1.25/ri, a0+w*1.25/ri, 9); H.append(np.array([(ro*math.cos(q), ro*math.sin(q)) for q in A_]+[(ri*math.cos(q), ri*math.sin(q)) for q in B_])[::-1])
    root = empty(name); o = cut_sheet(name, P, H, th, [mat, mat], 1, root); m = o.modifiers.new('b', 'BEVEL'); m.width = bevel; m.segments = 2; m.limit_method = 'ANGLE'; m.angle_limit = math.radians(50); return root
def build(F):
    FR = list(F); w = hold(T1); T_ = lambda f: f-A; S = [w(T_(f)) for f in FR]; cam = begin(40); s_ = daylight(az=222, el=38, power=6.2, hex_='#FFE9CA', sky_hex='#7FA8FF', sky=.50, angle=.5)
    M = []                                                                                 # the sun itself goes back while the key is turned
    for t in S: a, e = math.radians(200+36*smooth(ramp(t, T0-2, T1+4))), math.radians(30+10*smooth(ramp(t, T0-2, T1+4))); M.append(Vector((-math.cos(a)*math.cos(e), -math.sin(a)*math.cos(e), -math.sin(e))).to_track_quat('-Z', 'Y').to_matrix().to_4x4())
    bake(s_, FR, M); wall_y(WALL, paper('l-bluecard', '#1F5BEA', '#1A50D6', scale=.35), 700.); br = gold(); st = alu('k-steel', '#D5DAE4', .22); wh = principled('k-white', '#FBFCFE', rough=.36, coat=.4, spec=.45, emit=.08); bl = gloss_blue('k-blue', '#1546D8', .28)
    # the hours
    for i in range(60): a = 2*math.pi*i/60; big = i % 5 == 0; b = rbox('hour', 5.2 if big else 1.7, 5., 20. if big else 7., .5, wh, 4); b.matrix_basis = Matrix.Translation((KC.x, WALL-2.4, 0)) @ Matrix.Rotation(a, 4, 'Y') @ Matrix.Translation((0, 0, RING+(0 if big else 6.5)))
    # the wheels: (teeth, x, z, y of the front, thickness, material, spokes, speed)
    MOD = 1.05; r = lambda n: n*MOD/2*1.; W_ = []; k0 = 72
    def put_(n, x, z, y, th, m, sp, par=None, ph=0.): g = gear('w%d' % len(W_), n, r(n), th, m, sp); W_.append((g, x, z, y, n)); return g
    big = put_(108, KC.x, 0, 17., 3.4, br, 6); chain = [(big, KC.x, 0., 1., 108, 0.)]
    def mesh_(src, n, ang, y, th, m, sp):
        g0, x, z, v, n0, ph = src; d = r(n0)+r(n)+.35; a = math.radians(ang); X, Z = x+d*math.cos(a), z+d*math.sin(a); g = put_(n, X, Z, y, th, m, sp); v1 = -v*n0/n; ph1 = a+math.pi-(math.pi/n)-(a-ph)*(-n0/n)*1.; e = (g, X, Z, v1, n, ph1); chain.append(e); return e
    a1 = mesh_(chain[0], 30, 62, 17., 3.4, st, 0); b1 = mesh_(chain[0], 44, 158, 17., 3.4, st, 5); c1 = mesh_(chain[0], 24, -28, 17., 3.4, st, 0); d1 = mesh_(chain[0], 36, 232, 17., 3.4, st, 5)
    n2 = [(a1, 76, 100, 24., bl, 5), (b1, 64, 60, 25., br, 5), (c1, 70, 20, 24., br, 6), (d1, 60, 200, 25., bl, 5)]
    for s, n, ang, y, m, sp in n2:                                                          # a second wheel on the same axle, and what it drives
        g = gear('o%d' % n, n, r(n), 2.6, m, sp); chain.append((g, s[1], s[2], s[3], n, .1)); W_.append((g, s[1], s[2], y, n)); q = mesh_(chain[-1], 20, ang, y, 2.6, st if m is bl else br, 0); q2 = gear('p%d' % n, 52, r(52), 2.2, br if m is bl else st, 5); chain.append((q2, q[1], q[2], q[3], 52, .2)); W_.append((q2, q[1], q[2], y+7., 52))
    TURN = math.pi/3                                                                         # the big wheel goes back by a sixth: ten minutes
    for (g, x, z, v, n, ph), (_, _, _, y, _) in zip(chain, W_): bake(g, FR, [Matrix.Translation((x, y, z)) @ Matrix.Rotation(-ph+v*TURN*turn(t)*(-1)*-1*(-1), 4, 'Y') for t in S])
    for (_, x, z, _, n, _), (_, _, _, y, _) in zip(chain, W_): turned_('axle', [(0, -2.6), (1.5, -2.6), (1.9, -2.2), (1.9, -.9), (3.4, -.7), (3.8, -.3), (3.8, .5), (0, .5)], br if n % 4 else st, 48, None, (x, y, z), 'y'); o = turned_('rod', [(1.7, 0), (1.7, WALL-y)], st, 24, None, (x, y, z)); o.rotation_euler = (-math.pi/2, 0, 0)
    # the hands, white, ten minutes too far
    def hand(L_, wd, y, a_of, tip):
        P = [(-wd*.7, -L_*.20), (wd*.7, -L_*.20), (wd*.9, 0), (wd*.62, L_*.72), (tip, L_*.72), (0, L_), (-tip, L_*.72), (-wd*.62, L_*.72), (-wd*.9, 0)]; h = empty('hand'); o = cut_sheet('hand', P, [], 2.2, [wh, wh], 1, h); m = o.modifiers.new('b', 'BEVEL'); m.width = .4; m.segments = 2; m.limit_method = 'ANGLE'; bake(h, FR, [Matrix.Translation((KC.x, y, 0)) @ Matrix.Rotation(math.radians(a_of(t)), 4, 'Y') for t in S])
    hand(92., 4.0, 8.5, lambda t: 62-60*turn(t), 8.); hand(60., 5.0, 12.5, lambda t: -52-5*turn(t), 9.)
    # the key: a turned bar on a square post
    K_ = empty('key'); g = bar(L0, 2.55, br, K_, .3, 'grip', 80, .85); g.location = (-L0/2, 0, 0); turned_('neck', [(0, .5), (3.3, .5), (3.9, 1.4), (3.9, 3.), (2.6, 4.2), (2.3, 6.), (2.3, 17), (0, 17)], br, 64, K_).rotation_euler = (-math.pi/2, 0, 0); [turned_('band', [(0, z-.6), (2.95, z-.6), (3.1, z-.4), (3.1, z+.4), (2.95, z+.6), (0, z+.6)], st, 64, K_, (0, 0, 0), 'x') for z in (-9., 9.)]; bake(K_, FR, [Matrix.Translation(KC) @ Matrix.Rotation(math.radians(-180*turn(t)), 4, 'Y') for t in S])
    area('front', (-90, -190, 60), (KC.x, 0, 0), 130, 3.0e5, '#E6EEFF'); shine((-120, -200, 160), (KC.x, 0, 0), 260, 120, 2.6, '#FFF1DA'); shine((140, -180, -60), (KC.x, 0, 0), 80, 260, 2.2, '#FFFFFF')
    global WHERE; e = [empty('e', (x, 0, 0)) for x in (0, L0)]; WHERE = dict(e1=(e[0], (0, 0, 0)), e2=(e[1], (0, 0, 0)))
    E_ = (Vector((0, 0, 0)), Vector((L0, 0, 0))); pinned(cam, FR, T_, [(-4, dict(el=14, lens=30, fstop=10., focus=12.)), (6, dict(el=12, lens=28)), (17, dict(el=2, lens=27, n=230, cy=720, yaw=-16, roll=-6, focus=14.)), (30, dict(el=-8, lens=27, n=172, cy=640, yaw=10, roll=4)), (42, dict(el=0, lens=30, n=160, cy=630, yaw=3)), (58, dict(el=2, lens=32, n=172, cy=635, yaw=-2)), (73, dict(el=5, lens=26)), (83, dict(el=7, lens=24))], lambda t: E_)
    return None, lambda f: dict(bloom=.08, vig=.14, contrast=1.09, sat=1.02)

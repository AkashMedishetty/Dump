"""96-144: salt. Coarse crystals rain on to a pane of glass. The lens lies under it and looks up into the sun."""
from ten.ugadi.things import *
A = START['u03_salt']; BOUNCES = (12, 1); R0 = .5
def fly(i, t, g):
    """Where crystal i is at t: it falls in slow motion, rebounds twice, turns, and comes to rest on one of its faces."""
    x, y, s, land, h, ax, w = g; sl = lambda q: q
    if t < land: d = land-t; z = .55*d+.115*d*d; return x, y, z, w*d*.55
    d = t-land; T1 = 13.*h
    if d < T1: u = d/T1; return x, y, 3.6*h*4*u*(1-u), -w*(1-u)*T1*.16*(1 if d else 1)
    d -= T1; T2 = 5.
    if d < T2: u = d/T2; return x, y, .45*h*4*u*(1-u), 0.
    return x, y, 0., 0.
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(35); s_ = daylight(az=70, el=58, power=7.0, hex_='#FFF0D2', sky_hex='#1F5BEA', sky=1.15, angle=.8, low='#2F6BF2'); golden(1.6, '#FFE3B0', '#FFFFFF', False); g = np.random.default_rng(21); d = Vector(s_['dir'])
    gl = wet('u-pane', '#F8FCFF', 1.10, 0.); rbox('pane', 90, 90, .8, .1, gl, 4, loc=(0, 0, -.41)); me = [salt_mesh(i) for i in range(9)]
    # resting places without overlap, looser to the edges; the first ones land on the beat
    P = []; k = 0
    while len(P) < 62 and k < 60000:
        k += 1; x, y = g.normal(0, 5.2), g.normal(1.6, 7.2); s = 1.45*g.uniform(.62, 1.4)
        if abs(x) < 10 and abs(y) < 15 and not (abs(x) < 4.4+s and -4.5-s*.4 < y < -1.25+s*.4) and all((x-p[0])**2+(y-p[1])**2 > (.60*(s+p[2]))**2 for p in P): P.append((x, y, s))
    for i, (x, y, s) in enumerate(P):
        near = math.hypot(x, y-2)/12; land = 2.+30*g.uniform(0, 1)**1.1*(.45+.55*near)+(0 if i % 5 else -9); ax, w = spin(g, .32); q = g.uniform(0, 6.3); face = Matrix.Rotation(q, 4, 'Z') @ [Matrix.Identity(4), Matrix.Rotation(math.pi/2, 4, 'X'), Matrix.Rotation(math.pi/2, 4, 'Y'), Matrix.Rotation(math.pi, 4, 'X')][i % 4]; G = (x, y, s, land, g.uniform(.5, 1.1), ax, w); o = inst_of('salt', me[i % 9]); M_ = []
        for f in FR: X, Y, Z, an = fly(i, T_(f), G); M_.append(Matrix.Translation((X, Y, Z+s*.47)) @ rot(ax, an) @ face @ Matrix.Scale(s, 4))
        bake(o, FR, M_)
    for i in range(90):                                                                     # fine grains that spring up with every strike
        a_, v = g.uniform(0, 6.28), g.uniform(.05, .34); j = int(g.integers(len(P))); t0 = 8+g.uniform(0, 28); x, y, _ = P[j]; o = inst_of('grain', me[i % 9]); k_ = g.uniform(.06, .17); ax, w = spin(g, .5); vz = g.uniform(.25, .75); M_ = []
        for f in FR: e = max(0, T_(f)-t0); z = max(0, vz*e-.022*e*e); e2 = min(e, vz/.022); M_.append(Matrix.Translation((x+math.cos(a_)*v*e2, y+math.sin(a_)*v*e2, z+k_*.5)) @ rot(ax, w*e2) @ Matrix.Scale(k_, 4))
        bake(o, FR, M_, [T_(f) >= t0 for f in FR])
    # above: leaves of the garland against the sky, far out of focus, and white cards that give the crystals edges
    lm = [leaf_mat(), leaf_mat('u-leaf2', '#4A9334', '#B4DB4A', '#2F7A2E')]; lv = [link_mesh(*mango_leaf(seed=i), lm[i % 2]) for i in range(4)]
    for i in range(34): x = g.uniform(-30, 30); side = 1 if i % 2 else -1; o = inst_of('leaf', lv[i % 4]); o.matrix_basis = Matrix.Translation((x, side*g.uniform(19, 34)+4, g.uniform(34, 52))) @ Matrix.Rotation(g.uniform(0, 6.3), 4, 'Z') @ Matrix.Rotation(1.2+g.normal(0, .3), 4, 'X') @ Matrix.Scale(1.5, 4); o.visible_shadow = False
    wm = emission('u-card', '#FFF6E4', 2.6)
    for x, y, z, w_, h_ in ((-38, 8, 18, 14, 44), (38, -12, 16, 10, 44)): c = mesh_obj('card', [(-w_/2, -h_/2, 0), (w_/2, -h_/2, 0), (w_/2, h_/2, 0), (-w_/2, h_/2, 0)], [(0, 1, 2, 3)], wm, False); c.location = (x, y, z); aim(c, (0, 0, 0)); c.visible_camera = False; c.visible_shadow = False
    # a glow round the sun so there is light to shine through
    sp = -d*160; hl = emission('u-halo', '#FFF3D6', 9.); b = ball('sun', 13., hl, tuple(sp), 40); b.visible_transmission = False if False else True; b.visible_shadow = False; b.visible_diffuse = False
    pc = path_cam([(-3, (1.5, -9., -17.), (.4, 1.2, 2.5), -9., 38, 9., (0, 1, .6)), (12, (.8, -7.5, -15.5), (.2, 1., 1.), -4., 38, 11., (0, 1, .5)), (30, (-.6, -5., -14.6), (0, .4, 0.), 3., 38, 11., (0, .5, .4)), (50, (-1.8, -2.2, -13.6), (0, -.2, 0.), 10., 38, 11., (0, 0, .4))]); Cam(cam, lambda f: dict(pc(T_(f)), up=(0, 1, 0)), FR); return None, lambda f: dict(bloom=.10, vig=.13, contrast=1.10, sat=1.03)

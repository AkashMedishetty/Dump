"""50-130: straight up. The lens races along the thread: over parapets and water tanks, through the washing, past an old mango tree, and up; the roofs fall away into golden haze, paper kites cross with the sun in them."""
from ten.lookup.things import *
A = START['u2_straight']; BOUNCES = (3, 2); AZ, EL = 62., 27.; Z0 = 1395.
def way(y): return np.array([26*math.sin(y/2600.)*min(1, y/1500), y, Z0+.17*y+y*y/(2*19000.)])
YK = 13900.                                                       # here our kite hangs on the thread
YS = np.r_[-200., np.arange(0, 400, 20), np.arange(400, YK, 60)]
SPEED = [(-4, -70), (0, 20), (6, 150), (13, 520), (22, 1250), (34, 2750), (48, 5100), (64, 8900), (80, 13480), (84, 13700)]
def lens(t):
    y = float(spline(t, SPEED)); P = way(y); Q = way(min(y+900+.35*y, YK+60)); d = Q-P; d /= np.linalg.norm(d); r = np.cross(d, [0, 0, 1]); r /= np.linalg.norm(r); u = np.cross(r, d); s = lambda *K: float(spline(t, K))
    a, b = s((0, -5.), (12, -8.), (26, -15), (45, -24), (80, -30)), s((0, 5.5), (12, 7.), (30, 15.), (50, 26), (80, 36)); L = P+r*a+u*b; ro = s((-4, -10.), (8, 6.), (20, -9.), (32, 15.), (46, -20.), (62, -6.), (80, 14.)); dn = s((0, -.06), (14, -.05), (30, -.13), (46, -.30), (62, -.10), (80, .06)); sd = s((0, .02), (24, .05), (46, -.10), (64, .02), (80, .05))
    global AX; AX = (L, d, r, u); return dict(loc=tuple(L), at=tuple(L+(d+u*dn+r*sd)*1000), roll=ro, lens=s((0, 24), (40, 20), (80, 24)), fstop=s((0, 11), (14, 8), (80, 8)), focus=s((0, 30.), (8, 160.), (20, 700.), (80, 1500.)))
TOP = 1386.                                                                                # the parapet on which the spool stands
def world_(FR, eye, near=False):
    """The roof, the city round it, the thread, the washing, the trees. Shared with the first set."""
    s_ = heaven(AZ, EL, 5.6)
    H = city(AZ, EL, half=24, keep=lambda x, y: y > -4000 and not (abs(x) < 900 and -900 < y < 950) and not (abs(x-500) < 900 and 1700 < y < 3300)); mt = house_mats(AZ, EL); g = np.random.default_rng(21)
    B, w, d, H0 = house(np.random.default_rng(4), Box()); HP = max(v[2] for v in B.V[8:24])-H0+7; o = B.mesh('home', mt); o.location = (0, -d/2+15, TOP-H0-HP-4); o.rotation_euler = (0, 0, math.pi)                                                             # the roof the thread starts from
    B2, w2, d2, H2 = house(np.random.default_rng(12), Box()); o2 = B2.mesh('next', mt); o2.location = (330, 1050+d2/2-250, Z0-H2-200)
    String('thread', [way(y) for y in YS if y >= (100 if near else -200)], .16+np.clip(YS[YS >= (100 if near else -200)], 0, 9000)/9000*1.4, air(cotton(pitch=.3), AZ, EL, 90000.), FR, eye, .0013)
    # washing across the way
    W = Box(); y0 = 930.; zl = way(y0)[2]+175; W.box(-420, 420, y0-.4, y0+.4, zl, zl+.9, 6, True)
    for a, b, h, k in ((-330, -190, 120, 5), (-175, -48, 150, 5), (-40, 118, 186, 5), (128, 250, 130, 7), (262, 380, 150, 5)): W.cloth(a, b, y0, zl, h, k, g)
    W.box(-424, -418, y0-3, y0+3, 200, zl+8, 6); W.box(418, 424, y0-3, y0+3, 200, zl+8, 6); W.mesh('wash', mt)
    lf = air(leaf_mat(), AZ, EL); bk = air(principled('c-bark', '#5A4431', rough=.9), AZ, EL)
    for (x, y, r, sd) in ((520, 2320, 560, 1), (760, 2950, 620, 2), (-640, 2660, 500, 3)): V, Q = crown(np.random.default_rng(sd), 42000, r, 27., 80); mesh_obj('mango', V+np.array([x, y, way(y)[2]-250-(0 if x > 0 else 170)]), Q, lf, False); tube('trunk', [(x, y, 0), (x+30, y, 900), (x-40, y+40, way(y)[2]-100)], 34, bk, 14, 2)
    return s_
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(24); g = np.random.default_rng(22); s_ = world_(FR, lambda f: lens(T_(f))['loc'])
    P = papers(); P['line'] = principled('k-white', '#FFFFFF', rough=.8)
    def cross(k, t0, t1, p0, p1, seed):                                                      # a kite that crosses close by: p = to the right, up, ahead, seen from the thread
        r, _ = kite('x%d' % k, *P['white'], FR, seed=seed); M = []
        for f in FR: t = T_(f); lens(t); L, d, rt, u_ = AX; u = (t-t0)/(t1-t0); q = np.array(p0)*(1-u)+np.array(p1)*u; q = L+rt*q[0]+u_*(q[1]+14*math.sin(u*5+seed))+d*q[2]; M.append(pose(q, u_*1.+rt*(.55*math.sin(t*.22+seed)+.25*(1 if p1[0] > p0[0] else -1)), d+rt*.35*math.sin(t*.25+seed)+u_*.25))
        bake(r, FR, M, [t0-1 <= T_(f) <= t1+1 for f in FR]); String('xs%d' % k, np.linspace((0, 0, -20), (-160+90*k, -500, -1300), 30), .16, P['line'], parent=r)
    cross(0, 40, 58, (-190, 10, 330), (130, 120, 150), 3); cross(1, 50, 66, (230, 60, 420), (-120, 20, 130), 6); cross(2, 62, 76, (-240, 70, 420), (150, 110, 170), 11)
    e_ = way(YK); r, _ = ours('our', FR, P, seed=2); bake(r, FR, [pose(e_+np.array(bob(f, 1, 5))+[0, 2, 18], (.25*math.sin(f*.12), .1, 1), (.15*math.sin(f*.17), 1, .35)) for f in FR])
    it = []
    for i in range(34): y = g.uniform(9000, 26000); a = g.normal(0, .42); it.append((y*a, y, way(min(y, 15000))[2]+g.uniform(-2500, 5200), g.uniform(1., 1.25), i % 3 == 0))
    for i in range(30): y = g.uniform(5200, 17000); a = g.choice([-1, 1])*g.uniform(260, 2400); it.append((a, y, way(min(y, 14000))[2]+g.uniform(-500, 1500), g.uniform(1., 1.2), i % 4 == 0))
    flock(FR, it, P); Cam(cam, lambda f: lens(T_(f)), FR)
    return None, lambda f: dict(sun=sun_uv(cam, s_['dir']), haze=.05, bloom=.09, vig=.14, contrast=1.10, sat=1.06)

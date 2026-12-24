"""0-70: golden evening. One single drop hangs from a bulb, falls on the rim of a glass: ting. Everything on the table stops. 656-672: the drop before it falls: the film begins again."""
from ten.planb.things import *
A = START['p01_drop']; BOUNCES = (4, 2); T_ = lambda f: f-A if f < 600 else f-672; OFF, HIT = 9, 20; Y0 = 520.                    # it lets go, it hits
G0 = np.array([0., 0., 0.]); DROP0 = np.array([3.30, -.9, 39.])                                                                # the glass of the shot; where the drop hangs over its rim
def dz(t):
    if t < OFF: return 0.
    return (DROP0[2]-19.2)*min(1., ((t-OFF)/(HIT-OFF))**2)
def build(F):
    FR = list(F); cam = begin(85); deep_rays(10, 10); light(1., 15., 40.); still = lambda f: smooth(ramp(T_(f), HIT, HIT+3)); lawn(y0=-100, y1=440, x0=-400, x1=400); terrace(); house(FR, lambda f: 1., inside=.6); backdrop(); bl = principled('b-far', '#1F5BEA', rough=.8)
    # the table stands so that the glass of the shot is one of its corner glasses
    T = Table(); T.flames(FR, still); i0 = 0; M, _, _ = T.cut[i0]; g0 = np.array((M @ Vector((11.5, 18.5, 0)))[:]); B = np.array([0, 0, ZT])+g0; T.glass[i0].parent = None; ring_ = lambda t: 0 if t < HIT else .010*math.exp(-(t-HIT)/7.)*math.sin((t-HIT)*2.9); bake(T.glass[i0], FR, [Matrix.Translation(tuple(B)) @ Matrix.Rotation(ring_(T_(f)), 4, 'Y') for f in FR])
    for sd, y in SEATS+[(0, 176)]: c = chair_(); c.matrix_basis = Matrix.Translation((sd*88, y, 0) if sd else (0, y, 0)) @ Matrix.Rotation(math.radians(90*sd if sd else 180), 4, 'Z')
    # the string of bulbs above it, one of them holds the drop
    top = B+DROP0; sw = lambda f: (1-still(f))*.035*math.sin(T_(f)*.17); W = empty('string', (top[0], top[1], top[2]+30)); L = [(top[0]+u*150, top[1]+u*290, top[2]+8.0+16*u*u*4*.8) for u in np.linspace(-1, 1, 41)]; L = [(a-top[0], b-top[1], c-top[2]-30) for a, b, c in L]; o = bulbs(L, 11, W, 8.); bake(W, FR, [Matrix.Translation((top[0], top[1], top[2]+30)) @ Matrix.Rotation(sw(f)*(1 if T_(f) > 0 else 1), 4, 'Y') for f in FR])
    for a, b in ((-230, 260), (230, 300)): bulbs([(a+(b*.1)*u, -120+560*u, 235-44*4*u*(1-u)) for u in np.linspace(0, 1, 40)], 12, None, 8.)
    wm = principled('b-dropm', '#FFFFFF', rough=0., trans=1., ior=1.33, spec=.5); dr = lathe('drop', [(0, -.52), (.20, -.48), (.38, -.32), (.45, -.08), (.40, .16), (.26, .40), (.12, .62), (.03, .80), (0, .84)], wm, 40); dr.visible_shadow = False; D = []
    for f in FR: t = T_(f); s = .55+.45*smooth(ramp(t, -16, 7)); fall = ramp(t, OFF, OFF+3); D.append(Matrix.Translation((top[0]+30*sw(f)*0, top[1], top[2]-dz(t)-(900 if t >= HIT else 0))) @ Matrix.Diagonal((1.45*s*(1+.08*fall), 1.45*s*(1+.08*fall), 1.45*s*(1.15-.25*fall), 1)))
    global WHERE; WHERE = dict(drop=(dr, (0, 0, 0)), rim=(T.glass[i0], (3.3, -.9, 19.)))
    bake(dr, FR, D); dr.cycles.use_motion_blur = True
    # it bursts on the rim: a handful of beads, a ring in the wine
    g = np.random.default_rng(4); n = 17; a = g.uniform(0, 6.28, n); v = g.uniform(.25, 1.0, n); u_ = g.uniform(.8, 2.1, n); r = g.uniform(.07, .19, n); hp = B+np.array([DROP0[0], DROP0[1], 19.3])
    for i in range(n): b = ball('bead', r[i], wm, (0, 0, -900), 20); b.visible_shadow = False; bake(b, FR, [Matrix.Translation((hp[0]+math.cos(a[i])*v[i]*q*.8, hp[1]+math.sin(a[i])*v[i]*q*.8, hp[2]+u_[i]*q-.17*q*q) if 0 < q < 22 else (0, 0, -900)) for q in [T_(f)-HIT for f in FR]])
    k = area('spark', (B[0]+40, B[1]+60, B[2]+40), tuple(B+[0, 0, 12]), 12, 9000., '#FFE0B0'); fl = area('fill', (B[0]-50, B[1]-60, B[2]+30), tuple(B+[0, 0, 12]), 40, 6000., '#BFD6FF'); fl.visible_glossy = False
    c0 = B; at = lambda *p: tuple(c0+np.array(p)); pc = path_cam([(-20, at(-17, -58, 32), at(3.4, 0, 31.5), 2., 50, 11., at(3.3, -.9, 38)), (0, at(-16.5, -57, 31), at(3.2, 0, 30), 1.5, 50, 11., at(3.3, -.9, 36)), (HIT-8, at(-16, -55, 29.5), at(3.0, 0, 26), 1., 50, 11., at(3.3, -.9, 28)), (HIT+4, at(-16, -51, 25.5), at(2.6, 0, 15.5), -1., 50, 11., at(2.6, -.9, 18)), (HIT+16, at(-19, -56, 27), at(4., 6, 13.), -1., 46, 11., at(2.6, -.9, 17)), (72, at(-30, -84, 42), at(12, 40, 6.), 0., 38, 10., at(4, 6, 12))]); Cam(cam, lambda f: pc(T_(f)), FR); return None, lambda f: dict(bloom=.14, vig=.14, contrast=1.08, ev=.1)

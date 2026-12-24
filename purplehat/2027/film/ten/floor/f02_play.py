"""60-192: the pair has understood. It walks, then runs. Black office shoes stop at the edge, the floor thinks, they dare. Sandals stroll. A child's boots jump, and a ring runs out over the whole floor; high heels go through it in triplets."""
from ten.floor.scene import *
BOUNCES = (4, 2); Z0 = START['f02_run'], START['f02_edge'], START['f02_stroll'], START['f02_jump']
GR = lambda f: dict(bloom=.07, vig=.13, contrast=1.10, sat=1.02)
# ---- 60 the run
def run_tracks():
    R, L_ = Track(6, -4.8), Track(-34, 5.2); L_.step(63, 52, 5.2, air=11, rise=3, lift=8, strike=-22); R.step(73, 116, -4.8, air=9, rise=5, lift=8, strike=-24); L_.step(82, 196, 5.2, air=9, rise=5, lift=11, off=58, strike=-20); R.step(88, 288, -4.8, air=9.5, rise=4, lift=15, off=62, strike=-14, land=2); L_.step(94, 386, 5.2, air=9.5, rise=4, lift=16, off=62, strike=-12, land=2); R.step(100, 486, -4.8, air=9.5, rise=4, lift=16, off=62, strike=-12, land=2); return R, L_
def run_pose(f):
    x = float(spline(f, [(57, -9.), (60, -3.), (64, 14), (73, 78), (82, 176), (88, 262), (94, 360), (100, 460)])); q = smooth(ramp(f, 59, 69)); return dict(loc=(x+mix(6, 32, q), mix(-116, -122, q), mix(23, 16, q)), at=(x+mix(6, 14, q), 0, mix(4.2, 5.5, q)), lens=44, fstop=13., roll=mix(0, -2.2, q))
def run(FR):
    R, L_ = run_tracks(); col, lit = from_steps([R, L_], [(0, 0, 54, 66)], 34.); calm_ = lambda i, j, f: tuple(np.minimum(col(i, j, f), TRAIL*1.05+WAKE*.16)) if i > 0 else col(i, j, f); cam = set_up(FR, calm_, lit, range(-7, 16), range(-5, 12), free=(100, 2000), shut=.34); Shoe('trainer', R, FR, 58, q=1.); Shoe('trainer', L_, FR, 58, left=True, q=1.); k = run_pose(78); lines_(k, [('1', 1404, 63), ('It', 1404, 65), ('feels', 1404, 67), ('you.', 1404, 69)], FR, 96, 92, 90, lambda f: np.array(run_pose(f)['loc'])*[1, 0, 0]-np.array(k['loc'])*[1, 0, 0]); Cam(cam, lambda f: dict(run_pose(f), focus=(run_pose(f)['at'][0], -5, 5)), FR)
# ---- 96 at the edge
def edge_tracks():
    lo = lambda a, b: (lambda f: dict(z=-9*(1-smooth(ramp(f, a, b)))))
    R = Track(-45, -5.2); R.step(108, -14, -5.2, 0, air=7, rise=4, lift=5, off=30, strike=6, land=2, ease=.6).add(lo(101, 106)); R.add(lambda f: dict(pitch=22*(ramp(f, 104, 107))*(1-smooth(ramp(f, 109, 113))), flex=.2) if 100 < f < 114 else {}); R.S[-1] = (*R.S[-1][:9], .6)
    R.step(120, 8, -5.2, 0, air=6, rise=3, lift=6, off=26, strike=-20, land=3); L_ = Track(-48, 5.4); L_.add(lo(121, 127)).heel(98, 104, 12).heel(110, 117, 16); L_.step(130, 30, 5.4, 0, air=9, rise=4, lift=7, strike=-16); return R, L_
def edge_pose(f): return path_cam([(94, (32, -86, 15), (-38, 0, -1.), 0., 46, 13.), (106, (42, -85, 16), (-28, 0, 0.), 0., 46, 13.), (118, (50, -84, 16.5), (-20, 0, .5), 0., 46, 13.), (134, (70, -84, 17), (0, 0, 1.), 0., 46, 13.)])(f)
def edge(FR):
    R, L_ = edge_tracks(); base, lit = from_steps([Track(0, 0)], [(0, 0, 120, 1e4), (1, 0, 130, 1e4)], 30.)
    def col(i, j, f):
        c = np.array(base(i, j, f))
        if (i, j) == (0, 0) and 107 <= f < 121: c = np.maximum(c, (SLEEP*3+TRAIL*.9)*math.exp(-max(f-108, 0)/5.)*ramp(f, 107, 108.5))
        if j == 0 and i in (1, 2, 3) and 108 < f < 122: t = f-108-(i-1)*3.4; c = np.maximum(c, TRAIL*1.0*max(0, math.sin(math.pi*clamp(t/5.6))))                       # it thinks: three plates, like three dots
        if f >= 120: d = math.hypot(i, j); q = f-120-d*1.6; c = np.maximum(c, SLEEP+TRAIL*.75*math.exp(-max(q, 0)/7.)*ramp(q, -1, .5)*(d > .1)*math.exp(-d/5.))
        return tuple(c)
    L = [(i, j) for i in range(0, 4) for j in range(-1, 2)]; cam = set_up(FR, col, L, range(0, 12), range(-4, 8), sh=60.); Shoe('oxford', R, FR, 96, q=.9); Shoe('oxford', L_, FR, 96, left=True, q=.8); k = edge_pose(110); lines_(k, [('2', 1404, 98), ('It', 1404, 101), ('thinks.', 1404, 104)], FR, px=92, move=lambda f: np.array(edge_pose(f)['loc'])*[1, 1, 0]-np.array(k['loc'])*[1, 1, 0]); area('rim', (-120, 60, 90), (-10, 0, 6), 70, 9e4, '#DDE9FF').visible_glossy = False; area('soft', (60, -150, 80), (-5, 0, 5), 60, 6e4, '#FFF1DE'); Cam(cam, lambda f: dict(edge_pose(f), focus=(-6, -5, 5) if f > 104 else (-24, -5, 0)), FR)
# ---- 132 the stroll, towards the lens
def stroll_tracks():
    R, L_ = Track(-32, -5.8, -4), Track(-62, 6.2, 5); L_.step(133, -2, 6.2, 6, air=9, rise=4, lift=6, strike=-20); R.step(144, 34, -5.8, -5, air=9, rise=5, lift=6, off=48, strike=-22); L_.step(156, 78, 6.2, 5, air=9, rise=5, lift=6, off=48, strike=-20); return R, L_
def stroll_pose(f): x = float(spline(f, [(129, 0.), (138, 14.), (152, 46.)])); return dict(loc=(64+x*.75, -50+.9*(f-132), 12.), at=(-16+x*.95, 1, 5.), lens=44, fstop=11., roll=2.)
def stroll(FR):
    R, L_ = stroll_tracks(); col, lit = from_steps([R, L_], [(tile(-32, 0)[0], 0, 120, 138)], 30.); cam = set_up(FR, col, lit, range(-10, 9), range(-6, 8), sh=60.); Shoe('sandal', R, FR, 130, q=1.); Shoe('sandal', L_, FR, 130, left=True, q=1.); area('soft', (150, -90, 70), (0, 0, 5), 60, 6e4, '#FFF1DE'); Cam(cam, lambda f: dict(stroll_pose(f), focus=(stroll_pose(f)['at'][0]+4, 0, 4)), FR)
# ---- 150 the jump
JUMP = 168
def jump_tracks():
    out = [Track(-6, -5.2-3, -8), Track(-6, 5.2+1, 6)]
    for i, t in enumerate(out): t.add(lambda f: dict(sq=3.2*smooth(ramp(f, 149, 153))*(1-ramp(f, 154, 156)), pitch=16*smooth(ramp(f, 153, 156)) if f < 156 else 0)); t.hop(156, JUMP+i*.35, 31, 26); t.add(lambda f: dict(z=2.2*math.sin(math.pi*ramp(f, 172, 177)), sq=.8*math.exp(-abs(f-177.5)/1.5)) if f > 171 else {}); t.add(lambda f: dict(sq=2.6*math.exp(-(f-JUMP)/2.2)) if f >= JUMP else {})
    P = [Track(-82, -46, 0), Track(-104, -38, 0)]; X = [-56, -30, -4, 22, 48, 74, 100]                         # the high heels pass in front, three steps to a beat
    for n, x in enumerate(X): P[n % 2].step(172+4*n, x+(-22 if False else 0), -46 if n % 2 == 0 else -38, 0, air=4.6, rise=2.2, lift=4.5, off=34, strike=-9, land=1.4)
    return out, P
def jump_pose(f): return path_cam([(147, (50, -80, 17), (-3, 0, 9.), 0., 46, 13.), (156, (47, -80, 15), (-3, 0, 13.), 0., 46, 13.), (163, (47, -90, 17), (-2, 0, 27.), 0., 42, 13.), (172, (48, -106, 32), (-2, 0, 5.), 0., 40, 13.), (194, (40, -128, 44), (-2, -4, 0.), 0., 36, 13.)])(f)
def ring(f): d = max(f-JUMP, 0); return (-6, 0, 10+13.5*d-.05*d*d, 11+.7*d, (3.2*math.exp(-d/15.)) if f >= JUMP-.5 else 0.)
def ring2(f): d = max(f-JUMP-4, 0); return (-6, 0, 8+12.5*d, 7+.5*d, (1.5*math.exp(-d/12.)) if f >= JUMP+4 else 0.)
def jump(FR):
    B, P = jump_tracks(); base, lit = from_steps(P, [(0, 0, JUMP, 1e4)], 26.)
    def col(i, j, f):
        c = np.array(base(i, j, f))
        if j == -1: c = np.minimum(c, TRAIL*1.25)
        if (i, j) == (0, 0) and f < JUMP: c = np.maximum(c, SLEEP+(TRAIL*.6+WAKE*.10)*(1-.75*smooth(ramp(f, 157, 162))))
        return tuple(c)
    cam = set_up(FR, col, list(lit)+[(0, 0)], range(-9, 11), range(-4, 8), sh=60., rings=[ring, ring2]); [Shoe('boot', t, FR, 150, left=i > 0, q=1.) for i, t in enumerate(B)]
    if max(FR) >= 168: [Shoe('pump', t, FR, 168, left=i == 0, q=1.) for i, t in enumerate(P)]
    k = jump_pose(182); lines_(k, [('3', 1404, 169), ('It', 1404, 171), ('answers.', 1404, 173)], FR, px=92, move=lambda f: np.array(jump_pose(f)['loc'])*[1, 1, 0]-np.array(k['loc'])*[1, 1, 0]); area('soft', (110, -150, 90), (0, 0, 9), 60, 6e4, '#FFF1DE'); Cam(cam, lambda f: dict(jump_pose(f), focus=(0, -5, 8)), FR)
def build(F):
    FR = list(F); m = FR[len(FR)//2]; (run if m < Z0[1] else edge if m < Z0[2] else stroll if m < Z0[3] else jump)(FR); return None, GR

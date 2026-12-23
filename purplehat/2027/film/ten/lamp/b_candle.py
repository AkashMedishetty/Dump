"""84-154: a white candle in a brass holder comes up to the wick. Above it the slats of an air conditioner open. The marigolds stir, the flame leans flat, and is gone."""
from ten.lamp.things import *
A = START['b_candle']; BOUNCES = (4, 2); W0 = np.array(wick_at(0)); ACAT = np.array([4., 74., 176.])
OPEN, PUFF, GONE = 28, 39, 52
def aircon(FR, T_):
    """A split unit: white shell, dark slot, two slats that turn."""
    root = empty('ac', tuple(ACAT)); w = coat('p-ac', '#F2F5FA', .30, .02, spec=.5); dk = principled('p-acdark', '#0A1430', rough=.7); P = [(0, 26), (0, 9), (-2, 4), (-6, 0), (-9, -1.5), (-20, 1.2), (-22.6, 4.5), (-23.4, 9), (-23.2, 21), (-21.5, 25), (-18, 27.2), (-3, 27.2)]; P = bez(*P, P[0], n=8)[:, :2]; n = len(P); V, F = [], []; X = [-46, -45.4, -44, 44, 45.4, 46]; S = [.93, .985, 1, 1, .985, .93]; c = P.mean(0)
    for x, s in zip(X, S): V += [(x, *(c+(p-c)*s)) for p in P]
    F = [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(len(X)-1) for j in range(n)]+[tuple(range(n)), tuple(range(len(V)-n, len(V)))[::-1]]; mesh_obj('shell', V, F, w, True, root)
    slot = rbox('slot', 80, 11.5, 1.2, .4, dk, loc=(0, -14.4, -.55), parent=root); slot.rotation_euler = (-.24, 0, 0); g = emission('p-aclight', '#5FA0FF', 5.); gl = glow('p-acg', '#6FAEFF', FR, lambda f: 7.*smooth(ramp(T_(f), OPEN, OPEN+9))); q = rbox('inner', 78, 7.5, .3, .1, gl, loc=(0, -14.4, -1.05), parent=root); q.rotation_euler = (-.24, 0, 0)
    for i, y in enumerate((-17.4, -11.4)):
        h = empty('slat', (0, y-2.8, -1.7+.24*(-(y+14.4))*1.0-.7), root); s = rbox('slat', 78.5, 5.7, .42, .2, w, loc=(0, 2.85, 0), parent=h); bake(h, FR, [Matrix.Translation(h.location) @ Matrix.Rotation(-.24-1.15*back(ramp(T_(f), OPEN+i*2, OPEN+12+i*2), 1.0)-.05*math.sin(T_(f)*.35)*ramp(T_(f), OPEN+12, OPEN+20), 4, 'X') for f in FR])
    led = emission('p-led', '#7FD0FF', 14.); d = rbox('led', 1.6, .2, .35, .08, led, loc=(34, -23.5, 15), parent=root); bake_vis(d, FR, [T_(f) > OPEN-4 for f in FR]); return root
def cpos(t):
    """The candle's wick at the frame t."""
    e = smooth(ramp(t, -8, 27)); p = np.array([7.5, -7.5, -17.])*(1-e)+np.array([.75, -3.7, .55])*e; return W0+p+np.array([.10*math.sin(t*.21), .06*math.sin(t*.17), .12*math.sin(t*.26)])
def lean(t):
    if t < PUFF: return .05*math.sin(t*.3)-.28*ramp(t, PUFF-4, PUFF)*0
    u = ramp(t, PUFF, PUFF+4); return (1.02*back(u, 1.2)+.10*math.sin(t*2.1))
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(30); stage(k=.34, wide=520.); aircon(FR, T_)
    push = lambda f, u: (u**1.6)*(11.*back(ramp(T_(f), OPEN+7, OPEN+20), 1.3)+2.4*math.sin(T_(f)*.55-3*u)*ramp(T_(f), OPEN+8, OPEN+16)); strings(FR, push)
    c = candle(); bake(c, FR, [Matrix.Translation(cpos(T_(f))) @ Matrix.Rotation(math.radians(-5*(1-smooth(ramp(T_(f), 0, 26)))), 4, 'Y') for f in FR])
    pc = path_cam([(-3, (-9.5, -47., 82.), (-1.5, 0, 97.5), 5., 32, 5., tuple(W0)), (16, (-8., -50., 82.), (-2.4, 0, 104.), 1.5, 32, 5., tuple(W0)), (28, (-6., -52., 81.), (-1.8, 0, 107.), 0., 32, 4.5, tuple(W0)), (35, (-5., -52., 81.), (-1.4, 0, 108.), 0., 32, 4.5, tuple(ACAT+np.array([0, -18, 0]))), (43, (-5., -50., 82.), (-.8, 0, 105.), -1., 33, 5., tuple(W0)), (54, (-6.2, -47., 83.5), (-.6, 0, 104.), -1.5, 34, 5., tuple(W0)), (73, (-7., -44., 85.), (-.6, 0, 104.), -2., 35, 5., tuple(W0))])
    fn = lambda f: pc(T_(f)); FL = Flames(FR, lambda f: fn(f)['loc'])
    def how(f):
        t = T_(f)
        if t > GONE: return None
        d = ramp(t, PUFF+5, GONE); return dict(h=(1+.05*FI.wob(0, t/24., 1, w=(2., 5., 8.)))*(1-.12*ramp(t, PUFF, PUFF+4))*(1-.80*in3(d)), fat=.13+.03*ramp(t, PUFF, PUFF+3), low=.25, lean=lean(t), sway=.04+.10*ramp(t, PUFF, PUFF+3), rough=.10*ramp(t, PUFF, PUFF+4), soot=1-.95*in3(d), power=1-.4*d)
    FL.add('cflame', 5.2, lambda f: cpos(T_(f))+np.array([.13, -.05, -.32]), how, 640, 1., 5200., seed=2.2, r=.4)
    I = FI.smoke(620, [i/24. for i in range(1, 30)], lambda t: 1.5*smooth(ramp(t, 0, .1))*math.exp(-t/1.2), W=15., H=18., seed=7, rise=8., wide=.16, calm=.8, curl=1.4, dens=3., life=1.4, wind=lambda t: 13.+3*math.sin(t*9), src=lambda t: (-4.5, .2), soft=.7); o, sh = film_pane('csmoke', I, 15., 18., 0., 1., SMOKE); bake(o, FR, [upright(cpos(T_(f))+np.array([4.5, -.1, -.1]), fn(f)['loc']) for f in FR])
    Cam(cam, fn, FR); area('low', (-34, -46, 70), (0, -10, 92), 16, 9000., '#CFE0FF'); area('candlekey', (30, -40, 96), (0, -12, 88), 10, 9000., '#FFD8A8')
    area('acf', (-30, -30, 210), tuple(ACAT+np.array([0, -20, 12])), 40, 52000., '#F2F6FF')
    al = area('acl', tuple(ACAT+np.array([0, -16, -6])), tuple(W0), 60, 1., '#8FC0FF', 8); bake_value(al.data, 'energy', FR, [60000.*smooth(ramp(T_(f), OPEN, OPEN+10)) for f in FR])
    def each(f): FL.each(f); sh(T_(f)-GONE+2)
    return each, lambda f: dict(bloom=.07, vig=.18, contrast=1.10, sat=1.04)

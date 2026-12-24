"""382-410: the first wick catches, sputters, stands. The fire runs round the five; gold floods brass and silk."""
from ten.lamp.things import *
A = START['e_wicks']; BOUNCES = (4, 2); ON = {0: 10, 1: 14, 4: 18, 2: 21, 3: 24}
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(40); stage(k=.28, wide=520.); strings(); r, hg, wh = lighter(); hg.rotation_euler = (0, math.radians(126), 0); W0 = np.array(wick_at(0)); e = lambda t: smooth(ramp(t, -5, 7))*(1-in2(ramp(t, 13, 22)))
    def lpos(t): q = e(t); return W0+np.array([-9.*(1-q)-1.2, -4.*(1-q)-.6, -7.*(1-q)-5.5])
    tilt = lambda t: math.radians(38*e(t)); bake(r, FR, [Matrix.Translation(lpos(T_(f))) @ Matrix.Rotation(tilt(T_(f)), 4, 'Y') for f in FR]); tip = lambda f: tuple((Matrix.Translation(lpos(T_(f))) @ Matrix.Rotation(tilt(T_(f)), 4, 'Y') @ Vector((.12, -.05, 5.35)))[:])
    pc = path_cam([(-3, (-9., -52., 101.), (-1., -10., 95.5), -4., 44, 6.3, (0, -16, 94)), (9, (-3., -50., 103.), (0., -9., 96.), -1., 44, 6.3, (0, -16, 94)), (18, (16., -62., 112.), (0., -2., 96.), 2., 42, 7., (0, -14, 94)), (31, (40., -78., 121.), (0., 0., 95.), 4., 40, 7., (0, -10, 95))]); fn = lambda f: pc(T_(f)); FL = Flames(FR, lambda f: fn(f)['loc'])
    FL.add('lf', 4.3, tip, lambda f: dict(h=1-.35*smooth(ramp(T_(f), 14, 18)), fat=.125, low=.35, sway=.05, lean=.25*(1-e(T_(f)))*(T_(f) > 10)) if T_(f) < 22 else None, 512, 1., 1800., seed=.6)
    for i, t0 in ON.items():
        def how(f, t0=t0, i=i):
            d = T_(f)-t0
            if d < 0: return None
            sp = .45*math.exp(-((d-4)/1.3)**2) if i == 0 else 0; return dict(h=max(.12, (.2+.8*back(ramp(d, 0, 6), 1.6))*(1-sp)*(1+.05*FI.wob(0, f/24., i, w=(2., 5., 8.)))), fat=.13, low=.3, sway=.04+.09*math.exp(-d/3.), rough=.3*math.exp(-d/2.), power=1+.8*math.exp(-d/2.))
        FL.add('w%d' % i, 6.2, tuple(np.array(wick_at(i))+np.array([0, -.02, -.35])), how, 512, 1., 9000., seed=i*1.7)
    n = lambda f: sum(smooth(ramp(T_(f), t0, t0+5)) for t0 in ON.values())/5
    for nm, p, k in (('g1', (-90, 20, 190), 300000.), ('g2', (100, -40, 170), 240000.)): o = area(nm, p, (0, 90, 90), 70, 1., '#FFC256'); bake_value(o.data, 'energy', FR, [k*n(f) for f in FR])
    Cam(cam, fn, FR); area('low', (-34, -46, 80), (0, -10, 92), 16, 7000., '#CFE0FF'); return FL.each, lambda f: dict(bloom=.07, vig=.18, contrast=1.10, sat=1.05)

"""Not in the film: shows every moving part of the kit once, frames 0 to 48."""
from remember.world import *
def build(F):
    w = World('blue', ('badges', 'carpet', 'cable', 'sign', 'queue', 'tray', 'reel'), chair=True, lit=(0, -100)); t = lambda f, a=0, b=48: ramp(f, a, b)
    w.badges.bake(F, lambda f: w.badges.fall(-40+720*t(f))); w.carpet.bake(F, lambda f: 6+(w.carpet.L-6)*smooth(t(f))); r = np.array([hash1(i) for i in range(12)]); w.cable.bake(F, lambda f: w.cable.len*np.clip(t(f)*(1.15+.25*r)-.10*r, 0, 1)); w.queue.bake(F, lambda f: np.clip(t(f, 0, 36)*9-np.arange(8), 0, 1) if f < 38 else np.full(8, 1-out3(t(f, 38, 46))), lambda f: np.zeros(8)); w.sign.bake(F, lambda f: Matrix.Translation((0, 0, 60*math.sin(math.pi*t(f)))) @ w.sign.rest @ Matrix.Rotation(2*math.pi*smooth(t(f)), 4, 'Z')); w.reel.bake(F, lambda f: -1+2*smooth(t(f, 20, 24)), lambda f: 6*t(f))
    P = [on_dot(DOT['E'], math.radians(-90)) @ m[0] for m in [pose(q=1-smooth(t(f)))for f in F]]
    for j, o in enumerate(w.chair.ob): bake(o, F, [on_dot(DOT['E'], math.radians(-90)) @ pose(q=1-smooth(t(f)))[j] for f in F])
    w.camera(lambda f: dict(loc=(-60+120*t(f), -930, 520), at=(0, 20, 0), lens=36, fstop=2., focus=(0, 0, 0)), F); return None, grade(w)

"""912-972. Nothing left. Then one small light: the butterfly from the watch. One flap. And behind it, one after the other, thousands."""
from ten.small.swarm import *
A = START['s12_black']; T_ = lambda f: f-A; BOUNCES = (3, 1, 2, 1, 14); SPP = 1.4; NB = 5200
def where(g):
    """Where everyone waits in the dark: near ones few, far ones many; and when each is seen for the first time."""
    d = 1.2+15*g.random(NB)**.62; x, y = g.uniform(-1, 1, NB), g.uniform(-1, 1, NB); P = np.stack([x*d*.36, d, y*d*.62], 1); near_ = np.hypot(P[:, 0]/np.maximum(d, .1), P[:, 2]/np.maximum(d, .1)) < .10; P[near_ & (d < 4), 0] += .8; t = 25+31*(np.argsort(np.argsort(d+g.normal(0, 2.2, NB)))/NB)**.42; return P, t
def flight(g): return g.uniform(.10, .17, NB), g.random(NB), g.normal(size=(NB, 3)), g.uniform(.75, 1.25, NB)
def build(F):
    FR = list(F); g = np.random.default_rng(31); cam = begin(40); cam.data.clip_start = .01; cam.data.clip_end = 80; world('#000000', None, 0.); H = Vector((0, .42, 0)); S_ = .052
    def openh(t): return float(spline(t, [(-3, 82), (6, 82), (8.6, 80), (10, 6), (11.5, 40), (14.6, 78), (16, 2), (18, 42), (23, 74), (27, 10), (31, 60), (36, 8), (41, 58), (46, 6), (51, 60), (56, 8), (62, 50)]))
    root, each_b = fly(FR, lambda f: dict(at=tuple(H+Vector((.004*math.sin(T_(f)*.13), .0, .006*math.sin(T_(f)*.21)-.004))), turn=(58, 0, 24), size=S_, open=lambda q: openh(T_(q))))
    P, t0 = where(np.random.default_rng(5)); fr, ph, dr, sz = flight(np.random.default_rng(6)); sw = Swarm(NB); k = area('key', (-.55, -.20, .80), tuple(H), .035, 0., '#EAF2FF'); r = area('rim', (.70, 1.00, .30), tuple(H), .05, 0., '#9CC4FF'); back = sun('far', Vector((.42, .80, -.42)), 0., '#EAF2FF', .4)
    for f in FR: t = T_(f); a = smooth(ramp(t, 6, 11)); k.data.energy = 5.2*a; r.data.energy = 5.5*a; back.data.energy = 5.5*smooth(ramp(t, 24, 30)); [l.data.keyframe_insert('energy', frame=f) for l in (k, r, back)]
    def each(f):
        t = T_(f); each_b(f); on = ss(np.full(NB, t), t0, t0+1.6); bob = np.stack([np.sin(t*.10+ph*6.3), .5*np.sin(t*.07+ph*9), np.sin(t*.16+ph*12)], 1)*.05; an = 34+44*np.sin(2*np.pi*(t*fr+ph)); Fw = np.stack([.5*dr[:, 0], -1+.3*dr[:, 1], .35+.4*dr[:, 2]], 1); sw.lay(P+bob, Fw, np.stack([.4*dr[:, 1], -.75+0*ph, .9+.3*dr[:, 0]], 1), .052*sz*on, an)
    def fn(f): t = T_(f); u = smooth(ramp(t, 20, 60)); return dict(loc=(.010-.02*u, -.02-.16*u, .012), at=(0, .42+.4*u, .0), lens=46-15*u, fstop=mix(5.6, 11., u), focus=(0, .42, 0), roll=-4+8*ramp(t, 0, 60))
    Cam(cam, fn, FR); return each, lambda f: dict(HARD, ev=.1)

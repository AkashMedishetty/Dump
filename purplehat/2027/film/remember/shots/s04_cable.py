"""126-162. Out of the tube: twelve cables, blue plugs nose to nose, chase the lens round a bend and into the light. They overtake; the camera whips right."""
from remember.world import *
from remember.shots.s03_carpet import TUBE as T3
TUBE = lambda f: float(keys(f, [(126, 0), (130.5, -40, lambda t: .45*t+.55*t*t)]))
def build(F):
    w = World('blue', ('cable', 'carpet', 'reel'), ring=False, lit=(20, -30), fill=1.4); k = w.cable; g = rng_(4); ph, am = g.uniform(0, 6.28, 12), g.uniform(3, 9, 12); late = np.array([36., 23, 8, -4, -13, -2, -9, 5, -6, 11, 25, 39]); over = {5: (135, 147, 46), 8: (141, 152, 46), 3: (147, 157, 44)}   # the outer ones are past the lens already, three go right under it
    X = lambda f: float(keys(f, [(124, 10), (130, 52, lambda t: t), (154, 268, lambda t: .9*t+.1*t*t), (158, 312, lambda t: t)]))
    def run(f): lim = k.len+2.; x = X(f)+late*ramp(f, 124, 134)+.6*am*np.sin(ph+f*.22)+np.array([over[i][2]*smooth(ramp(f, *over[i][:2])) if i in over else 0 for i in range(12)]); return np.minimum(x, lim)
    k.bake(F, run); w.reel.bake(F, lambda f: -1., lambda f: -X(f)/RD*.55); motes(260, (-200, 220, -240, 240, 2, 120), (.05, .15), 10, 2.2, (.3, -.2, .1), F)
    def head(x):                                                                              # the middle of the pack: point, heading; runs straight on past the end
        p, a = k.pt(6, x); q, b = k.pt(5, x); return (p+q)/2, a
    K = [(126, (28, 3, 10.5, 24)), (131, (25, 1, 6.6, 20)), (140, (22, -3, 6., 19)), (147, (25, 1, 7.4, 19)), (153, (37, 8, 10.5, 22)), (158, (40, 20, 11, 24))]
    def pose_(f):
        D, sd, z, le = spline(f, K); x = X(f); p, a = head(x+D); h, b = head(x-3); n = np.array([-math.sin(a), math.cos(a)]); return np.array([p[0]+n[0]*sd, p[1]+n[1]*sd, z]), np.array([h[0], h[1], 2.6]), le
    def cam(f):
        l, t, le = pose_(min(f, 154.)); D = np.linalg.norm(t-l); wh = in3(ramp(f, 153, 162)); v = t-l; a = -math.radians(150)*wh; v = np.array([v[0]*math.cos(a)-v[1]*math.sin(a), v[0]*math.sin(a)+v[1]*math.cos(a), v[2]*(1-wh)]); l = l+np.array([6*(f-154), -10*(f-154), 0])*(f > 154)*(1-.5*wh); v = v+np.array([0, 0, D*.21*smooth(ramp(f, 128, 133))*(1-smooth(ramp(f, 148, 156)))]); return dict(loc=l, at=l+v, lens=le, roll=float(keys(f, [(126, 0), (134, -14), (146, -12), (155, 6), (162, 0)], smooth)), fstop=.42, focus=D)
    tube_ = w.carpet.core(); M = []
    for f in F: c = cam(f); l, t = Vector(c['loc']), Vector(c['at']); ax = (t-l).normalized(); M.append(Matrix.LocRotScale(l+ax*TUBE(f), ax.to_track_quat('X', 'Z'), Vector((1, 1, 1))))
    bake(tube_, F, M, [f < 131 for f in F]); w.camera(cam, F); return None, grade(w)

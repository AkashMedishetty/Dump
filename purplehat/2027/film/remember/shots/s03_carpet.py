"""90-126. Out of the badge's white: a roll of carpet right against the lens. It chases us across the hall and leaves a white road to the windows.
It runs out, slaps flat on 114, and the cardboard tube it came on jumps up and swallows the lens."""
from remember.world import *
TUBE = lambda f: float(keys(f, [(119, 36), (126, 0, in2)]))                                   # how far ahead of the lens the middle of the tube is; s04 carries on from 0
def build(F):
    w = World('blue', ('carpet',), ring=False, lit=(-62, -40), fill=1.5); c = w.carpet; L_ = c.L
    X = lambda f: float(keys(f, [(89, 7), (93, 26, in2), (112.6, L_-1, lambda t: .82*t+.18*t*t), (114, L_, out3)]))
    c.bake(F, lambda f: (X(f), 0.)); x0 = c.q0[0]
    K = [(90, (-4, 13.2, 9.2, 0, -4, 9.0, 24)), (93, (6, 27, 11.5, 0, -6, 8.8, 22)), (99, (25, 42, 17, 1, -14, 5, 20)), (107, (-24, 55, 29, -1, -26, 2, 20)), (114, (-3, 68, 25, 0, -20, 4, 22)), (120, (0, 118, 23, 0, 0, 21.5, 22)), (126, (0, 118, 22, 0, 0, 21.8, 24))]
    def lens_(f):
        """Camera from the roll: dx, how far in front of it, height; the target likewise."""
        dx, d, z, tx, td, tz, le = spline(f, K); y = c.head(min(X(f), L_)).y if f < 114 else c.head(L_).y; return np.array([x0+dx, y-d, z]), np.array([x0+tx, y-td, tz]), le
    C120, _, _ = lens_(120); y_end = c.head(L_-1).y; R = 4.2
    def core(f):
        x = X(f); roll = -(x-7)/R
        if f <= 112.6: h = c.head(x); return Matrix.Translation(h) @ Matrix.Rotation(-roll, 4, 'X')
        cc, tt, _ = lens_(f); ax = Vector(tt-cc).normalized(); t = ramp(f, 112.6, 119); e = smooth(t); p0 = Vector((x0, y_end-11*(f-112.6), R+.62*(1-ramp(f, 112.6, 114)))); p1 = Vector(cc)+ax*TUBE(f); hop = 9*math.sin(math.pi*t)
        p = p0.lerp(p1, e**1.2) if f < 119 else p1; p.z += hop*(f < 119); q0 = Matrix.Rotation(-(L_-7)/R-(f-112.6)*2.4*(1-e), 4, 'X').to_quaternion(); q1 = ax.to_track_quat('X', 'Z'); return Matrix.LocRotScale(p, q0.slerp(q1, e), Vector((1, 1, 1)))
    k = c.core(); bake(k, F, [core(f) for f in F]); motes(260, (x0-160, x0+160, -300, 240, 3, 140), (.05, .16), 9, 2.2, (.3, -.2, .1), F)
    def cam(f):
        l, t, le = lens_(f); D = np.linalg.norm(t-l); j = np.array([drift(f, 1, .5), 0, drift(f, 2, .5)])*ramp(f, 93, 98)*(1-ramp(f, 113, 119)); sh = settle(f, 114, 2.2, 2.2, .9); up = np.array([0, 0, D*.20*smooth(ramp(f, 93, 99))*(1-smooth(ramp(f, 109, 115)))]); return dict(loc=l+j+np.array([0, 0, sh]), at=t+j*.3+up, lens=le, roll=float(keys(f, [(90, 8), (99, -11), (107, 10), (118, 0)], smooth)), fstop=float(keys(f, [(90, .9), (98, .7), (112, .8), (118, .45), (126, .6)], smooth)), focus=float(keys(f, [(90, 5), (94, 28), (112, 78), (119, 20), (126, 26)], smooth)))
    w.camera(cam, F); g = grade(w)
    def fin(f): q = g(f); q['haze'] = .10*(1-ramp(f, 116, 119)); return q
    return None, fin

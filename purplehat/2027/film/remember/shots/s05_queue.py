"""162-198. Out of the whip: a belt queue, seen from its open end like a corridor. The belt shoots away from us from post to post, round the far end and back
past the lens, one click every three frames. Shut in. One held breath. Then every belt lets go at once."""
from remember.world import *
G0 = 163                                                                                      # first belt leaves its post; clicks fall on 165, 168, ... 186
def build(F):
    w = World('blue', ('queue',), ring=False, lit=(300, -70), fill=1.4); q = w.queue; go = [G0+3*i for i in range(8)]; free = 191.6; rr = [.4, .1, .6, 0, .3, .8, .2, .5]
    def k_(f): return np.array([(in2(ramp(f, a-.2, a+2.))**.85)*(1+.02*settle(f, a+2, 2.4, 1.6)*(f >= a+2)) if f < free+r else 1-out3(ramp(f, free+r, free+r+3.2)) for a, r in zip(go, rr)])
    def wob(f): return np.array([1.3*settle(f, a+2, 2.3, 2.6)*(f >= a+2) if f < free+r else 6.5*math.sin(math.pi*ramp(f, free+r, free+r+3.2)) for a, r in zip(go, rr)])
    q.bake(F, k_, wob); P = q.p
    for i, (e, a) in enumerate(zip(q.root, q.a)):                                              # a post takes the tug of its belt, and shudders when they all let go
        hit = go[i-1]+2 if i else -99; bake(e, F, [Matrix.Translation((*P[i], .37)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.radians((-1.9*settle(f, hit, 1.5, 3.) if f >= hit else 0)+(2.6*settle(f, free+3, 1.7, 2.6) if f > free+3 else 0)), 4, 'Y') for f in F])
    motes(260, (60, 560, -260, 260, 20, 190), (.06, .18), 12, 2.2, (.3, -.2, .1), F)
    K = [(162, (566, -236, 122, 250, -36, 74, 24)), (166, (552, -228, 120, 250, -36, 74, 24)), (178, (486, -186, 108, 246, -40, 72, 22)), (187, (424, -160, 101, 246, -34, 74, 20)), (192, (418, -158, 102, 246, -34, 74, 20)), (198, (438, -168, 112, 246, -34, 72, 21))]
    def cam(f):
        v = spline(f, K); l, t = np.array(v[:3]), np.array(v[3:6]); wh = 1-out3(ramp(f, 161.5, 166)); a = math.radians(-75)*wh; d = t-l; d = np.array([d[0]*math.cos(a)-d[1]*math.sin(a), d[0]*math.sin(a)+d[1]*math.cos(a), d[2]]); tick = sum(settle(f, g+2, 2.4, 1.3, .55)*(f >= g+2) for g in go)*(f < free); rec = settle(f, free+3, 2.0, 2.4, 2.2)*(f > free+3)
        return dict(loc=l+np.array([drift(f, 1, 1.), drift(f, 3, 1.), tick+rec]), at=l+d+np.array([0, 0, .4*tick]), lens=v[6], roll=float(keys(f, [(162, 7), (170, -4), (188, 4), (198, 0)], smooth)), fstop=1.3, focus=float(keys(f, [(162, 330), (187, 190), (198, 200)], smooth)))
    w.camera(cam, F); return None, grade(w)

"""162-198. Straight down the middle of an empty queue. A belt shoots from post to post, away from us on the right, round the far bend and back on the left, one click
every three frames, while we push in. Shut in. One held breath. Then every belt lets go at once and we are out between the far posts."""
from remember.world import *
G0, FREE = 162.8, 191.6                                                                       # first belt leaves its post; clicks fall on 165, 168 ... 186
def build(F):
    w = World('blue', ('queue',), ring=False, lit=(300, -70), fill=1.5); q = w.queue; go = [G0+3*i for i in range(8)]; rr = [.4, .1, .6, 0, .3, .8, .2, .5]; N = 8
    def k_(f): return np.array([in2(ramp(f, a-.2, a+2.2))**.8 if f < FREE+r else 1-out3(ramp(f, FREE+r, FREE+r+3.4)) for a, r in zip(go, rr)])
    def wob(f): return np.array([1.6*settle(f, a+2.2, 2.3, 2.6)*(f >= a+2.2) if f < FREE+r else 7.*math.sin(math.pi*ramp(f, FREE+r, FREE+r+3.4)) for a, r in zip(go, rr)])
    q.bake(F, k_, wob); P = np.array(q.p)
    for i, (e, a) in enumerate(zip(q.root, q.a)):                                              # a post takes the tug of its belt, and shudders when they all let go
        hit = go[i-1]+2.2 if i else -99; bake(e, F, [Matrix.Translation((*P[i], .37)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.radians((-2.4*settle(f, hit, 1.5, 3.) if f >= hit else 0)+(3.*settle(f, FREE+3, 1.7, 2.6) if f > FREE+3 else 0)), 4, 'Y') for f in F])
    motes(300, (100, 520, -260, 200, 40, 170), (.05, .15), 12, 2.2, (.3, -.2, .1), F); L_, st = q.L, q.L/N
    def front(f): return st*(np.clip(k_(f), 0, 1).sum() if f < FREE else N)
    def soft(f): return float(np.mean([front(f+d) for d in np.linspace(-3.4, 1.6, 11)]))        # where the lens thinks the clip is: late, and smoother
    def cam(f):
        # straight down the middle of the queue, pushing in while it closes; one creep during the held breath; then out between the two far posts
        x, y, z = (float(keys(f, K)) for K in ([(162, 655), (186, 486, lambda t: t), (191.6, 420, lambda t: t), (198.5, 176, in2)], [(162, -30), (180, -58, smooth), (191.6, -52, smooth), (197, -48, smooth)], [(162, 118), (186, 99, smooth), (191.6, 94, smooth), (197, 82, smooth)]))
        click = sum(settle(f, g+2.2, 2.3, 1.4, .8)*(f >= g+2.2) for g in go)*(f < FREE); wh = 1-out3(ramp(f, 161.4, 165.6)); l = np.array([x+1.6*click, y, z+.8*click+2.2*settle(f, FREE+3, 2., 2.2)*(f > FREE+3)])
        q, _ = at('E-bowl', soft(f), 0.); t = np.array([120., mix(-54., q[1], .22), float(keys(f, [(162, 76), (186, 72, smooth), (198, 84, smooth)]))]); d = t-l; r = math.radians(-78)*wh; d = np.array([d[0]*math.cos(r)-d[1]*math.sin(r), d[0]*math.sin(r)+d[1]*math.cos(r), d[2]])
        return dict(loc=l, at=l+d, lens=float(keys(f, [(162, 24), (186, 23, smooth), (191.6, 22, smooth), (198, 17, smooth)])), roll=float(keys(f, [(162, -9), (174, 5, smooth), (186, -4, smooth), (191.6, -2, smooth), (198, 9, in2)]))+.9*click, fstop=.7, focus=float(max(60., np.linalg.norm(np.array([*q, 90.])-l))) if f < FREE else mix(260., 120., ramp(f, FREE, 198)))
    w.camera(cam, F); return None, grade(w)

"""162-198. We ride behind the end of a queue belt. It shoots from post to post round the bowl, one click every three frames, the camera leaning into the bend
after it. Shut in. One held breath. Then every belt lets go at once and whips back past the lens."""
from remember.world import *
G0, FREE = 163.4, 191.6                                                                       # first belt leaves its post; clicks fall about 165.6, 168.6 ...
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
        s = soft(f); rec = out3(ramp(f, FREE+.6, 198.5)); s0 = s-float(keys(f, [(162, 104), (170, 84), (186, 78), (192, 92)], smooth)); (p, a), (t, b) = at('E-bowl', s0, 0.), at('E-bowl', s+float(keys(f, [(162, 60), (186, 44), (192, 16)], smooth)), 0.)
        side = float(keys(f, [(162, -20), (174, -30), (184, -34), (192, -46)], smooth)); l = p+side*np.array([-math.sin(a), math.cos(a)]); back_ = np.array([math.cos(b), math.sin(b)]); l = l-back_*62*rec; z = float(keys(f, [(162, 118), (172, 111), (184, 108), (191, 113)], smooth))+34*rec
        click = sum(settle(f, g+2.2, 2.3, 1.4, .8)*(f >= g+2.2) for g in go)*(f < FREE); wh = 1-out3(ramp(f, 161.4, 166)); d = np.array([t[0]-l[0], t[1]-l[1]]); r = math.radians(-78)*wh; d = np.array([d[0]*math.cos(r)-d[1]*math.sin(r), d[0]*math.sin(r)+d[1]*math.cos(r)]); lean = math.degrees((b-a))*.24
        return dict(loc=(l[0], l[1], z+click*.6+2.4*settle(f, FREE+3, 2., 2.2)*(f > FREE+3)), at=(l[0]+d[0], l[1]+d[1], float(keys(f, [(162, 78), (186, 82), (192, 84)], smooth))+click), lens=float(keys(f, [(162, 22), (186, 24), (198, 20)], smooth)), roll=lean*(1-rec)-6*wh, fstop=.8, focus=float(np.linalg.norm(d)))
    w.camera(cam, F); return None, grade(w)

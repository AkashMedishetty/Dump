"""234-264. The camera drops where the arrow pointed: straight down on to seven cups of chai on a blue tray, then to the rim, eye to eye with them.
They chatter and walk, more and more. On 258 a note too low to hear draws one ring across each cup."""
from remember.world import *
import remember.things as TH
CARAMEL = ('#A67031', '#C28E49', '#E0BE84')                                               # under blue light the tea of the white hall turns pink; this one stays tea
RING = 258
def build(F):
    old, TH.CHAI = TH.CHAI, CARAMEL; w = World('blue', ('tray', 'badges'), ring=False, lit=(-404, -96), fill=1.3); TH.CHAI = old; t = w.tray; g = rng_(6); w.badges.set(np.full(w.badges.n, w.badges.REST))
    way = [np.array(h)/max(np.hypot(*h), 1e-3)*(3.1 if i else 0) for i, h in enumerate(t.home)]; way[5] = np.array([2.4, .6]); way[0] = np.array([-2.0, 1.6]); st = g.integers(0, 3, 7)
    def shake(f): return float(keys(f, [(234, .25), (242, .5, smooth), (256, 1., smooth), (258.5, 1.15), (264, 1.3)]))
    for i, (e, tea, V) in enumerate(t.cups):
        h = np.array(t.home[i]); M = []
        for f in F:
            a = shake(f); k = (f+st[i]) % 3; hop = a*.52*(1-((k-1.)/1.)**2 if k < 2 else 0)*(.6+.4*hash1(int(f+st[i])//3, i)); n = int(f+st[i])//3; gait = smooth(ramp(f, 236, 263))*1.; q = h+way[i]*gait+a*.26*np.array([hash1(n, i+20)-.5, hash1(n, i+40)-.5]); tilt = a*.075*(hash1(n, i+60)-.5)*(1 if k < 2 else .3); M.append(Matrix.Translation((q[0], q[1], t.z+max(hop, 0))) @ Matrix.Rotation(i*1.3*0+a*.10*(hash1(n, i+80)-.5)+.30*gait*(-1)**i, 4, 'Z') @ Matrix.Rotation(tilt, 4, 'X') @ Matrix.Rotation(tilt*.8, 4, 'Y'))
        bake(e, F, M)
        def tea_(f):
            r = np.hypot(V[:, 0], V[:, 1]); b = V.copy(); b[:, 2] += .022*shake(f)*np.sin(r*5.2-f*2.4+i)+.019*shake(f)*np.sin(V[:, 0]*3.1+f*2.1+i); return t.ripple(b, .15*math.exp(-(f-RING)/7), (f-RING)*.52, .9, .42) if f >= RING else b
        shape_anim(tea, F, [tea_(f) for f in F])
    motes(260, (-520, -270, -220, 120, 1, 60), (.03, .09), 14, 2.2, (.2, -.12, .08), F); x, y = DOT['P']
    K = [(234, (0, -4, 230, 0, 0, 0, 30)), (239.5, (0, -7, 66, 0, .4, 3, 34)), (246, (6, -47, 21, 0, -5, 4.6, 38)), (258, (4, -41, 17.6, .6, -11, 5.2, 42)), (264, (3, -37.5, 16.8, .8, -13, 5.2, 44))]
    def cam(f):
        v = spline(f, K); l = np.array([x+v[0], y+v[1], v[2]]); a = np.array([x+v[3], y+v[4], v[5]]); b = shake(f)*ramp(f, 246, 256)*.05; j = np.array([math.sin(f*2.3), 0, math.sin(f*2.9)])*b; return dict(loc=l+j, at=a+j*.6, lens=v[6], roll=float(keys(f, [(234, -30), (246, -6, out3), (264, 4, smooth)])), fstop=float(keys(f, [(234, 1.2), (246, .20, smooth), (264, .16)])), focus=float(np.linalg.norm(l-np.array([x, y-15.2-3.6, 6.2]))) if f > 243 else float(np.linalg.norm(l-a))-3)
    w.camera(cam, F); return None, grade(w)

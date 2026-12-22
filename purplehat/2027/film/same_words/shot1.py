"""Shot 1. Will it rain / It will rain.   python shot1.py <f0> <f1> <pct> <spp> <outdir>"""
import sys, math, os, time; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from phe3d import finish as FN
from phe3d.core import *
from same_words.props import *
from same_words import turn as T
f0, f1, pct, spp, out = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]; os.makedirs(out, exist_ok=True)

def build():
    M = T.materials(); t = T.Turn(['Will', 'it', 'rain'], ['It', 'will', 'rain'], n=48, whip=(20, 31)); t.stage(M)
    root, zt = umbrella(M); zb = zt-.0335; t.W.z = zb-.0205; drop, shape = water_ball(M, loc=(0, 0, zb)); line(M, 6, .062+.0112)
    cq = T.card(zb, (0, 1, 0), 1.5); ca = T.card(zb, (-1, 0, 0), 1.6)
    # rain: arrives at speed inside the whip as streaks, then time slows and every drop hangs in the light
    r = np.random.default_rng(11); Q = []; S = []; C = np.array([t.d, 0, t.zc]); half = 540/t.fpx*1.12; sx = -210/t.fpx
    while len(S) < 1500:
        dep = (.34**2.2+(2.7**2.2-.34**2.2)*r.random())**(1/2.2); p = np.array([C[0]-dep, (r.uniform(-1, 1)*half+sx)*dep, t.zc+r.uniform(-.62, .62)*max(dep, 1.)*.62]); px, py = p[1]/dep*t.fpx+210, (p[2]-t.zc)/dep*t.fpx
        front = dep < t.d+.10                                                                 # nothing in front of the punctuation or the words, now or a second from now
        if math.hypot(p[0], p[1]) < .05 or (front and (abs(px-210) < 100 or (-340 < px < 210 and -640 < py < -130))): continue
        Q.append(p); S.append(r.uniform(.0009, .0021)*(1+1.0*r.random()**5))
    rn = rain(M['rain'], Q, S); rn.visible_shadow = rn.visible_diffuse = False
    v = lambda f: 0. if f < 23 else 3.4+(.085-3.4)*T.quint((f-28)/6.)                        # metres a second
    fall = {}; z = 0.
    for f in range(-4, t.n+5): fall[f] = z; z -= v(f)/24
    zend = fall[36]
    def fr(f, an):
        rn.location.z = fall[f]-zend; rn.keyframe_insert('location', frame=f); rn.hide_render = f < 23; rn.keyframe_insert('hide_render', frame=f)
        root.rotation_euler.z = math.radians(.9*math.sin(f*.11+.4)*(1-T.ramp(f, 22, 30))); root.keyframe_insert('rotation_euler', frame=f)
        for c, on in ((cq, f <= 25), (ca, f > 25)): c.hide_render = not on; c.keyframe_insert('hide_render', frame=f)
        k = 1+.10*math.exp(-max(0, f-31)/4)*math.sin(max(0, f-31)*1.3); drop.scale = (k, k, 2-k); drop.keyframe_insert('scale', frame=f)
    t.on_frame.append(fr); t.bake(handles=2)
    return t, shape

if __name__ == '__main__':
    sc = reset(); setup(1080, 1920, spp, pct, blur=True, fps=24, view='Raw', bounces=8); sc.cycles.transmission_bounces = 8; t, shape = build(); t0 = time.time()
    for f in range(f0, f1):
        sc.frame_set(f); shape(.9+f*.23); p = f'{out}/{f:04d}'; shoot(p+'.exr'); FN.save(p+'.png', FN.finish2(FN.load(p+'.exr'), f, bloom=.045, thr=1.5, halo=.012, grain_amt=.012, vig=.22, ca=.45)); os.remove(p+'.exr')
    print('per frame %.1f s' % ((time.time()-t0)/(f1-f0)))

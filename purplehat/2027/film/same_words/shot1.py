"""Shot 1. Will it rain / It will rain.   python shot1.py <f0> <f1> <pct> <spp> <outdir>"""
import sys, math, os, time; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from phe3d import finish as FN
from phe3d.core import *
from same_words.props import *
from same_words import turn as T
f0, f1, pct, spp, out = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]; os.makedirs(out, exist_ok=True)

def build():
    M = T.materials(); t = T.Turn(['Will', 'it', 'rain'], ['It', 'will', 'rain'], n=48, whip=(20, 31)); t.stage()
    root, zt = umbrella(M); zb = zt-.0335; t.W.z = zb-.0205; drop, shape = water_ball(M, loc=(0, 0, zb)); line(M, 6, .062+.0112)
    cq = T.card(zb, (0, 1, 0), 1.5); ca = T.card(zb, (-1, 0, 0), 1.6)
    # rain: arrives at speed inside the whip, then time slows and every drop hangs there, a line that ends in a dot
    V = []; F = []; r = np.random.default_rng(11); A = 8; ring_ = [(math.cos(2*math.pi*k/A), math.sin(2*math.pi*k/A)) for k in range(A)]; n = 0
    C = np.array([t.d, 0, t.zc]); half = 540/t.fpx*1.12; sx = -210/t.fpx
    while n < 1150:
        dep = (.40**2.4+(2.75**2.4-.40**2.4)*r.random())**(1/2.4); u = r.uniform(-1, 1)*half+sx; z = r.uniform(-.62, .62)*max(dep, 1.)*.62; p = np.array([C[0]-dep, u*dep, t.zc+z*1.0])
        px, py = (p[1]/dep*t.fpx+210), (p[2]-t.zc)/dep*t.fpx                                  # keep the punctuation and the words clean
        if math.hypot(p[0], p[1]) < .055 or (abs(px-210) < 95 and dep < t.d+.3) or (-330 < px < 200 and -620 < py < -430 and dep < t.d+.6): continue
        s = r.uniform(.0008, .0018)*(1+1.1*r.random()**6); L_ = s*r.uniform(10, 24); b = len(V); n += 1
        prof = [(0, -s), (s*.72, -s*.70), (s, 0), (s*.74, s*.72), (s*.30, s*1.75), (s*.17, s*3.2), (s*.10, L_*.7), (0, L_)]
        for pr, pz in prof:
            for cx, cy in ring_: V.append((p[0]+pr*cx, p[1]+pr*cy, p[2]+pz))
        for i in range(len(prof)-1):
            for k in range(A): k2 = (k+1) % A; F.append((b+i*A+k, b+i*A+k2, b+(i+1)*A+k2, b+(i+1)*A+k))
    rn = mesh_obj('rain', V, F, mat_rain()); rn.visible_shadow = rn.visible_diffuse = rn.visible_glossy = False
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

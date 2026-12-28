"""Renders frames of the new shots of "Sorry we're late.": python ten/late/run.py <shot> <f0> <f1> <percent> <samples> <folder> [frames, with commas]      frames that exist are kept"""
import sys, os, time, importlib; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(os.path.dirname(H))]; os.environ['FILM'] = 'late'
from remember.film import start
from phe3d import grade as G
from phe3d.core import shoot
from ten.small import world as W
import numpy as np
def run(name, F, pct, spp, out):
    F = [f for f in F if not os.path.exists('%s/%04d.jpg' % (out, f))]
    if not F: return
    S = importlib.import_module('ten.late.'+name); sc = start(pct, max(1, int(spp*getattr(S, 'SPP', 1.)+.5))); c = sc.cycles; c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.transparent_max_bounces = getattr(S, 'BOUNCES', (5, 3, 3, 4, 8)); c.use_light_tree = True; sc.render.motion_blur_shutter = getattr(S, 'SHUTTER', .30); t0 = time.time(); each, gr = S.build(range(min(F)-2, max(F)+3)); W.bake_all(); print(name, 'built in %.1f s' % (time.time()-t0), flush=True); t0 = time.time()
    for f in F:
        sc.frame_set(f); each and each(f); p = '%s/.%04d_%d' % (out, f, os.getpid()); shoot(p+'.exr'); g = dict(gr(f)); post = g.pop('post', None); A = np.float32(G.load(p+'.exr')); A = W.crisp(A) if g.pop('crisp', True) else A; I = G.finish3(A, f, **g); I = post(I, f) if post else I; G.save(p+'.jpg', I); os.replace(p+'.jpg', '%s/%04d.jpg' % (out, f)); os.remove(p+'.exr')
    print(name, 'a frame %.1f s' % ((time.time()-t0)/len(F)), flush=True)
if __name__ == '__main__': name, a, b, pct, spp, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]; os.makedirs(out, exist_ok=True); run(name, [int(x) for x in sys.argv[7].split(',')] if len(sys.argv) > 7 else list(range(a, b)), pct, spp, out)

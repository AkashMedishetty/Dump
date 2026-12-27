"""Renders frames of "It starts small.": python ten/small/run.py <shot|all> <f0> <f1> <percent> <samples> <folder> [step] [k/n]      frames that exist are kept; several of these can run side by side
Every set gives build(F) -> each(f), grade(f). In the grade, 'pre' is a function (picture as linear RGBA, frame) -> linear RGB: what is laid under, over and into the light before the film look."""
import sys, os, time, importlib; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(os.path.dirname(H))]; os.environ['FILM'] = 'small'
import numpy as np, bpy, OpenEXR
from remember.film import start
from phe3d import grade as G
from phe3d.core import shoot
from ten.small.edit import CUTS
def load(p): c = OpenEXR.File(p).channels(); return np.float32(c['RGBA'].pixels if 'RGBA' in c else np.dstack([c['RGB'].pixels, np.ones(c['RGB'].pixels.shape[:2], np.float32)]) if 'RGB' in c else np.stack([c[k].pixels for k in 'RGBA'], -1))
def run(name, F, pct, spp, out):
    F = [f for f in F if not os.path.exists('%s/%04d.jpg' % (out, f))]
    if not F: return
    S = importlib.import_module('ten.small.'+name); sc = start(pct, max(1, int(spp*getattr(S, 'SPP', 1.)+.5))); c = sc.cycles; c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.transparent_max_bounces = getattr(S, 'BOUNCES', (5, 2, 3, 6, 12)); sc.render.image_settings.color_mode = 'RGBA'; sc.render.film_transparent = getattr(S, 'CLEAR', False); t0 = time.time(); each, gr = S.build(range(min(F)-2, max(F)+3)); print(name, 'built in %.1f s' % (time.time()-t0), flush=True); t0 = time.time()
    for f in F:
        lock = '%s/.%04d' % (out, f)
        try: os.mkdir(lock)
        except FileExistsError: continue
        sc.frame_set(f); each and each(f); p = '%s/.%04d.exr' % (out, f); g = dict(gr(f)); pre = g.pop('pre', None); post = g.pop('post', None); A = np.zeros((sc.render.resolution_y*pct//100, sc.render.resolution_x*pct//100, 4), np.float32) if g.pop('blank', False) else (shoot(p), load(p))[1]; os.path.exists(p) and os.remove(p); A = pre(A, f) if pre else A[..., :3]; I = G.finish3(np.float32(A), f, **g); I = post(I, f) if post else I; G.save(p[:-4]+'.jpg', I); os.rename(p[:-4]+'.jpg', '%s/%04d.jpg' % (out, f)); os.rmdir(lock)
    print(name, 'a frame %.1f s' % ((time.time()-t0)/len(F)), flush=True)
if __name__ == '__main__':
    name, a, b, pct, spp, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]; step = int(sys.argv[7]) if len(sys.argv) > 7 else 1; k, n = map(int, sys.argv[8].split('/')) if len(sys.argv) > 8 else (0, 1); os.makedirs(out, exist_ok=True); B = int(os.environ.get('BLOCK', 12)); J = []
    for s, x, y in CUTS: q = [f for f in range(a, b, step) if x <= f < y]; J += [(s, q[i:i+B]) for i in range(0, len(q), B)] if name in ('all', s) else []
    for j, (s, q) in enumerate(J): j % n == k and run(s, q, pct, spp, out)

"""python film.py <shot|all> <f0> <f1> <pct> <spp> <outdir> [step] [k/n]
Renders global frames [f0, f1). With 'all' the cut list in edit.py says which shot owns a frame. k/n renders every n-th block for parallel workers.
Frames that already exist are skipped, so a stopped render carries on where it was."""
import sys, os, time, importlib, bpy; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from phe3d import grade as G
from phe3d import core
from phe3d.core import *
from remember import hall
def start(pct, spp):
    core._M.clear(); core.FONT.clear(); sc = reset(); setup(1080, 1920, spp, pct, blur=True, fps=24, view='Raw', bounces=5); sc.render.motion_blur_shutter = .5
    if hasattr(sc.render, 'motion_blur_position'): sc.render.motion_blur_position = 'CENTER'
    sc.render.use_persistent_data = False                                                     # cached scenes light an object wrongly on the frame after it stops moving
    sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ.get('THREADS', '2')); os.environ.get('GPU') and core.gpu(sc); return sc
def run(name, frames, pct, spp, out):
    todo = [f for f in frames if not os.path.exists(f'{out}/{f:04d}.jpg')]
    if not todo: return
    sc = start(pct, spp); c = sc.cycles; c.max_bounces, c.diffuse_bounces, c.use_light_tree = 4, 2, name == 's09_arm'      # a fifth faster, no difference to the eye
    S = importlib.import_module('remember.shots.'+name); t0 = time.time(); each, gr = S.build(range(min(todo)-2, max(todo)+3)); hall.thrift(); print(name, 'built %.1f s' % (time.time()-t0), flush=True); t0 = time.time()
    for f in todo:
        if os.path.exists(f'{out}/{f:04d}.jpg'): continue
        sc.frame_set(f)
        if each: each(f)
        p = f'{out}/.{f:04d}_{os.getpid()}'; shoot(p+'.exr'); G.save(p+'.jpg', G.finish3(G.load(p+'.exr'), f, **gr(f))); os.rename(p+'.jpg', f'{out}/{f:04d}.jpg'); os.remove(p+'.exr')
    print(name, 'per frame %.1f s' % ((time.time()-t0)/len(todo)), flush=True)
if __name__ == '__main__':
    name, f0, f1, pct, spp, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]; step = int(sys.argv[7]) if len(sys.argv) > 7 else 1; k, n = map(int, sys.argv[8].split('/')) if len(sys.argv) > 8 else (0, 1); os.makedirs(out, exist_ok=True); F = list(range(f0, f1, step))
    if name == 'all':
        from remember.edit import CUTS
        jobs = [(s, [f for f in F if a <= f < b]) for s, a, b in CUTS]
    else: jobs = [(name, F)]
    B = 6 if name != "all" else 12; blocks = [(s, fs[i:i+B]) for s, fs in jobs for i in range(0, len(fs), B)]
    for j, (s, fs) in enumerate(blocks):
        if j % n == k: run(s, fs, pct, spp, out)

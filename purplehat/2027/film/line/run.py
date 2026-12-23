"""python run.py <shot|all> <f0> <f1> <pct> <spp> <outdir> [step] [k/n]     drafts; global frame numbers; frames that exist are skipped; k/n: every n-th block, for parallel workers"""
import sys, os, time, importlib; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(H)]
from remember.film import start
from remember import hall
from phe3d import grade as G
from phe3d.core import shoot
from line.edit import CUTS
def run(name, frames, pct, spp, out):
    todo = [f for f in frames if not os.path.exists(f'{out}/{f:04d}.jpg')]
    if not todo: return
    sc = start(pct, spp); c = sc.cycles; S = importlib.import_module('line.'+name); c.max_bounces, c.diffuse_bounces, c.use_light_tree = getattr(S, 'BOUNCES', (4, 2))+(getattr(S, 'TREE', False),); t0 = time.time(); each, gr = S.build(range(min(todo)-2, max(todo)+3)); hall.thrift(); t1 = time.time()
    for f in todo:
        if os.path.exists(f'{out}/{f:04d}.jpg'): continue
        sc.frame_set(f); each and each(f); p = f'{out}/.{f:04d}_{os.getpid()}'; shoot(p+'.exr'); G.save(p+'.jpg', G.finish3(G.load(p+'.exr'), f, **gr(f))); os.rename(p+'.jpg', f'{out}/{f:04d}.jpg'); os.remove(p+'.exr')
    print(name, 'built %.1f s, a frame %.1f s' % (t1-t0, (time.time()-t1)/len(todo)), flush=True)
if __name__ == '__main__':
    name, f0, f1, pct, spp, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]; step = int(sys.argv[7]) if len(sys.argv) > 7 else 1; k, n = map(int, sys.argv[8].split('/')) if len(sys.argv) > 8 else (0, 1); os.makedirs(out, exist_ok=True); B = int(os.environ.get('BLOCK', 10)); blocks = []
    for s, a, b in CUTS:
        fs = [f for f in range(f0, f1, step) if a <= f < b]
        if name in ('all', s): blocks += [(s, fs[i:i+B]) for i in range(0, len(fs), B)]
    for j, (s, fs) in enumerate(blocks):
        if j % n == k: run(s, fs, pct, spp, out)

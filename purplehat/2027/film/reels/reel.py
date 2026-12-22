"""python reel.py <reel> <pct> <spp> <outdir> [frames: a-b, a-b/step, or a,b,c]       renders a reel; several can work on the same folder, finished frames are skipped.
A reel is one file here with N (its length) and CUTS = [(build function, first frame, frame after the last), ...]. build(frames) returns (each, grade) as in the film.
At 100 % the ungraded picture is kept next to the finished one, so that a new grade needs no new render."""
import sys, os, time, json, importlib, bpy; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(H), H]
from remember import film as FM, hall
from remember.film import G, shoot
def main(name, pct, spp, out, sel=None):
    R = importlib.import_module('reels.'+name); os.makedirs(out+'/jpg', exist_ok=True); os.makedirs(out+'/lock', exist_ok=True); keep = pct == 100; T = time.time(); lim = float(os.environ.get('HOURS', '1.9'))*3600
    if keep: os.makedirs(out+'/exr', exist_ok=True)
    if sel and '-' in sel: ab, _, st = sel.partition('/'); a, b = map(int, ab.split('-')); W = list(range(a, b, int(st or 1)))
    else: W = [int(v) for v in sel.split(',')] if sel else list(range(R.N))
    B = int(os.environ.get('BLOCK', '10')); jobs = [(fn, F[i:i+B]) for fn, a, b in R.CUTS for F in [[f for f in W if a <= f < b]] for i in range(0, len(F), B)]
    for fn, F in jobs:
        if time.time()-T > lim: break
        B0 = F; F = [f for f in F if not os.path.exists(f'{out}/jpg/{f:04d}.jpg')]; lk = f'{out}/lock/{B0[0]:04d}'                  # a block belongs to one worker, however far it has got
        if not F or any(os.path.exists(f'{out}/lock/{f:04d}') for f in B0): continue
        try: os.close(os.open(lk, os.O_CREAT | os.O_EXCL))
        except FileExistsError: continue
        sc = FM.start(pct, spp); c = sc.cycles; c.max_bounces, c.diffuse_bounces, c.use_light_tree = 4, 2, False; t0 = time.time(); each, gr = fn(range(F[0]-2, F[-1]+3)); hall.thrift(); print(name, F[0], 'built %.1f s' % (time.time()-t0), flush=True)
        for f in F:
            t0 = time.time(); sc.frame_set(f); each and each(f); p = f'{out}/.{f:04d}'; shoot(p+'.exr'); q = gr(f); G.save(p+'.jpg', G.finish3(G.load(p+'.exr'), f, **q))
            if keep: json.dump({k: (list(map(float, v)) if isinstance(v, (tuple, list)) else v) for k, v in q.items()}, open(f'{out}/exr/{f:04d}.json', 'w')); os.rename(p+'.exr', f'{out}/exr/{f:04d}.exr')
            else: os.remove(p+'.exr')
            os.rename(p+'.jpg', f'{out}/jpg/{f:04d}.jpg'); print(name, f, '%.0f s' % (time.time()-t0), flush=True)
        os.remove(lk)
if __name__ == '__main__': main(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5] if len(sys.argv) > 5 else None)

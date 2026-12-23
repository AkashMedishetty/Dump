"""Finals in a quarter of the time. In a hold the picture barely moves, so only a few frames are rendered, well, and the ones between are computed from their two neighbours along the motion.
The preview of a reel holds every frame, so it says where that is safe: a gap is only allowed if the computed preview frame matches the rendered one everywhere.
python quick.py plan <reel> <preview folder> <out folder>         which frames to render          -> <out>/plan.json
python quick.py half <reel> <draft folder> <out folder>           the same for a draft that holds every second frame
python quick.py render <reel> <out folder>                        one worker; start as many as there are processors
python quick.py join <reel> <out folder> [first-last]             computes the frames between, enlarges, finishes (grain at full size)
python quick.py check <reel> <preview folder> <out folder>        every computed frame against the preview; above 1.4 look at it (a fine even pattern can fool the motion estimate), give it samples in plan.json, render and join it again
KEEP=<folder> names a render whose frames (jpg and exr, any size) are used as they are."""
import sys, os, json, time, math, shutil; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(H), H]
import numpy as np, cv2
PCT = int(os.environ.get('PCT', 75)); OUT = int(os.environ.get('OUT', 2160 if PCT > 150 else 1080)); SPP = {k: round(v*float(os.environ.get('SPPX', 1))) for k, v in {1: 6, 2: 8, 3: 9, 4: 11, 5: 12, 6: 14}.items()}; HOLD = 14; KEEP = os.environ.get('KEEP', '')                       # samples, by the longest gap next to a frame
kept = lambda f, kind='jpg': '%s/%s/%04d.%s' % (KEEP, kind, f, kind) if KEEP and all(os.path.exists('%s/%s/%04d.%s' % (KEEP, k, f, k)) for k in ('jpg', 'exr')) else None
def flow(a, b):
    """Motion from picture a to picture b, both 8 bit grey."""
    d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); d.setUseSpatialPropagation(True); return d.calc(a, b, None)
def between(A, B, t, fab, fba, inter=cv2.INTER_LANCZOS4):
    """The picture at t between A and B: each is pushed along the motion, then they are mixed."""
    h, w = A.shape[:2]; X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); u = (fba-fab)/2                                # the motion from B to A, the mean of both estimates
    def pull(I, k): x, y = X+u[..., 0]*k, Y+u[..., 1]*k; v = np.clip(np.minimum(np.minimum(x+1, w-x), np.minimum(y+1, h-y)), 0, 1); return cv2.remap(I, x, y, inter, borderMode=cv2.BORDER_REPLICATE), v[..., None]
    (a, va), (b, vb) = pull(A, t), pull(B, t-1); va = np.maximum(va, 1e-3)*(1-t); vb = np.maximum(vb, 1e-3)*t; return ((a*va+b*vb)/(va+vb)).astype(np.float32)       # what has left the picture in one of them comes from the other
grey = lambda x: cv2.cvtColor(np.clip(x*255, 0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY)
def plan(reel, prev, out):
    import importlib; R = importlib.import_module('reels.'+reel); ST = R.STILL; EDGE = {a for _, a, b in R.CUTS}
    n = len([p for p in os.listdir(prev+'/jpg') if p[0] != '.']); P = [cv2.imread('%s/jpg/%04d.jpg' % (prev, f)).astype(np.float32)/255 for f in range(n)]; g = [cv2.GaussianBlur(grey(p), (0, 0), .8) for p in P]; s = [cv2.GaussianBlur(p, (0, 0), 2.2) for p in P]
    base = np.median([np.percentile(np.abs(s[f]-s[f-1]).max(2), 50) for f in range(1, n)]); K = [0]
    def ok(a, b):
        fab, fba = flow(g[a], g[b]), flow(g[b], g[a]); m = 0
        if np.percentile(np.hypot(fab[..., 0], fab[..., 1]), 99) > 9: return 9.
        for f in range(a+1, b): e = np.abs(cv2.GaussianBlur(between(P[a], P[b], (f-a)/(b-a), fab, fba, cv2.INTER_CUBIC), (0, 0), 2.2)-s[f]).max(2); m = max(m, float(np.percentile(e, 99.9)))
        return m
    while K[-1] < n-1:
        a = K[-1]; b = a+1
        for c in range(a+2, min(n-1, a+6)+1):
            if any(a < e <= c for e in EDGE): break                                                 # never across a cut
            m = ok(a, c); still = any(p <= a and c <= q for p, q in ST)                      # the small preview is noisy, so in a hold up to three frames may go a little further apart; in motion nothing may
            if m > (.075 if still and c-a <= 3 else .034) or not still and c-a > 2: break
            b = c
        K.append(b)
    hold = [i for i, k in enumerate(K) if (i and K[i]-K[i-1] > 1) or (i < len(K)-1 and K[i+1]-K[i] > 1)]; S = {str(k): SPP[max([K[j+1]-K[j] for j in (i-1, i) if 0 <= j < len(K)-1])] for i, k in enumerate(K)}; S.update({str(f): 0 for f in range(n) if kept(f)}); S = {k: S[k] for k in sorted(S, key=int)}; os.makedirs(out, exist_ok=True); json.dump(dict(n=n, spp=S), open(out+'/plan.json', 'w'))
    print(reel, n, 'frames,', len(K), 'to render:', len(hold), 'in holds,', len(K)-len(hold), 'in motion; cost against every frame at 12 samples and full size: %.0f %%' % (100*sum(S.values())*(PCT/100)**2/(12*n)), 'base %.4f' % base)
    print(' '.join('%d%s' % (k, '' if i in set(hold) else '.') for i, k in enumerate(K)))
def half(reel, prev, out, *_):
    """plan for a draft that holds every second frame (<prev>/0000.jpg, 0002.jpg ...). An odd frame may be computed if its even neighbours could be computed too, over twice the distance."""
    import importlib; R = importlib.import_module('reels.'+reel); n = R.N; EDGE = [a for _, a, b in R.CUTS]+[n]; P = {f: cv2.imread('%s/%04d.jpg' % (prev, f)).astype(np.float32)/255 for f in range(0, n, 2)}; g = {f: cv2.GaussianBlur(grey(p), (0, 0), .8) for f, p in P.items()}; s = {f: cv2.GaussianBlur(p, (0, 0), 2.2) for f, p in P.items()}
    def off(a, b):                                                                          # how far the frames between a and b, computed, are from the drawn ones
        if any(a < e <= b for e in EDGE) or b not in P or a not in P: return 9.
        fab, fba = flow(g[a], g[b]), flow(g[b], g[a])
        if np.percentile(np.hypot(fab[..., 0], fab[..., 1]), 99) > 20: return 9.
        E = [np.abs(cv2.GaussianBlur(between(P[a], P[b], (f-a)/(b-a), fab, fba, cv2.INTER_CUBIC), (0, 0), 2.2)-s[f]).max(2) for f in range(a+2, b, 2)]; return max(max(float(np.percentile(e, 99.9)), 2*float(np.percentile(e, 98))) for e in E)
    e4 = {f: off(f-2, f+2) for f in range(2, n-2, 2)}; K = [0]
    def odd(a):                                                                             # may a+1 be computed from a and a+2?
        if a+2 >= n or any(a < e <= a+2 for e in EDGE): return False
        v = [e4[k] for k in (a, a+2) if k in e4 and e4[k] < 9]; return bool(v) and max(v) < .13
    while K[-1] < n-1:
        a = K[-1]; b = a+1
        if a % 2 == 0 and odd(a):
            b = a+2
            for c in (a+4, a+6):
                if any(p <= a and c <= q for p, q in R.STILL) and off(a, c) < .07: b = c
                else: break
        K.append(b)
    S = {str(k): SPP[max([K[j+1]-K[j] for j in (i-1, i) if 0 <= j < len(K)-1])] for i, k in enumerate(K)}; os.makedirs(out, exist_ok=True); json.dump(dict(n=n, spp=S), open(out+'/plan.json', 'w')); print(reel, n, 'frames,', len(K), 'to render; samples in all', sum(S.values())); print(' '.join(map(str, K)))
def master(reel, src, out):
    """The plan of a 4K master from the plan of the final: the same frames, four times the pixels, fewer samples for each of them (M4, on a graphics card more)."""
    p = json.load(open(src)); m = float(os.environ.get('M4', .34)); p['spp'] = {k: max(2, round(v*m)) if v else 12 for k, v in p['spp'].items()}; os.makedirs(out, exist_ok=True); json.dump(p, open(out+'/plan.json', 'w')); print(reel, p['n'], 'frames,', len(p['spp']), 'to render')
def render(reel, out):
    import importlib; from remember import film as FM, hall; from remember.film import shoot; R = importlib.import_module('reels.'+reel); p = json.load(open(out+'/plan.json'))['spp']; [os.makedirs(out+'/'+d, exist_ok=True) for d in ('exr', 'lock')]; T = time.time(); lim = float(os.environ.get('HOURS', '1.9'))*3600; done = lambda f: not p[str(f)] or os.path.exists('%s/exr/%04d.json' % (out, f)); B = int(os.environ.get('BLOCK', 8)); jobs = []
    for fn, a, b in R.CUTS: F = [f for f in sorted(map(int, p)) if a <= f < b and p[str(f)]]; jobs += [F[i:i+B] for i in range(0, len(F), B)]
    for J in jobs:
        key = '%s/lock/%04d' % (out, J[0]); J = [f for f in J if not done(f)]                      # a block belongs to one worker, however far it has got
        if not J or time.time()-T > lim: continue
        try: os.mkdir(key)
        except FileExistsError: continue
        fn = next(fn for fn, a, b in R.CUTS if a <= J[0] < b); sc = FM.start(PCT, 8); c = sc.cycles; c.max_bounces, c.diffuse_bounces, c.use_light_tree = 4, 2, getattr(fn, 'tree', False); each, gr = fn(range(J[0]-2, J[-1]+3)); hall.thrift()
        for f in J:
            t = time.time(); c.samples = p[str(f)]; sc.frame_set(f); each and each(f); e = '%s/exr/%04d' % (out, f); shoot('%s/.%04d.exr' % (out, f)); os.rename('%s/.%04d.exr' % (out, f), e+'.exr'); json.dump({k: (list(map(float, v)) if isinstance(v, (tuple, list, np.ndarray)) else v) for k, v in gr(f).items()}, open(e+'.json', 'w')); print(reel, f, p[str(f)], '%.0f s' % (time.time()-t), flush=True)
        os.rmdir(key)
def up(a):
    """To 1080 x 1920 (or 2160 x 3840, OUT=2160), in a domain where a highlight does not ring, then a touch of sharpness back."""
    q = np.log2(np.maximum(a, 0)*24+1); k = .25 if a.shape[1] >= 2160 else .45; q = cv2.resize(q, (OUT, OUT*16//9), interpolation=cv2.INTER_LANCZOS4) if q.shape[1] != OUT else q; l = q.mean(2); q = q+(k*(l-cv2.GaussianBlur(l, (0, 0), 1.15)))[..., None]; return ((2**np.maximum(q, 0)-1)/24).astype(np.float32)
def calm(f, K, load, show, cuts=(), reach=3, sig=.022):
    """A rendered frame in a slow passage: its rendered neighbours, pushed onto it along the motion, take the flicker out of the last noise. Where a neighbour does not agree it has no say."""
    A = load(f)[0]; ga = show(A); N = [k for k in range(f-reach, f+reach+1) if k != f and k in K and not any(min(f, k) < e <= max(f, k) for e in cuts)]; h, w = A.shape[:2]; X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); acc, W = A.copy(), np.ones((h, w, 1), np.float32); d = lambda a: cv2.GaussianBlur(np.clip(a, 0, None)**.45/1.2, (0, 0), 1.6); da = d(A)
    for k in N:
        B = load(k)[0]; u = flow(ga, show(B))
        if np.percentile(np.hypot(u[..., 0], u[..., 1]), 97) > 5*abs(k-f): continue
        b = cv2.remap(B, X+u[..., 0], Y+u[..., 1], cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE); v = np.exp(-(np.abs(d(b)-da).max(2)/sig)**2)[..., None]; v[(X+u[..., 0] < 1) | (X+u[..., 0] > w-2) | (Y+u[..., 1] < 1) | (Y+u[..., 1] > h-2)] = 0; acc += np.maximum(b, 0)*v; W += v
    return acc/W
def join(reel, out, sel=None):
    import importlib; from phe3d import grade as G; R = importlib.import_module('reels.'+reel); cuts = [a for _, a, b in R.CUTS]; look = getattr(R, 'LOOK', {}); p = json.load(open(out+'/plan.json')); K = sorted(map(int, p['spp'])); KS = set(K); a0, b0 = map(int, sel.split('-')) if sel else (0, p['n']); os.makedirs(out+'/jpg', exist_ok=True); C = {}
    def load(f):
        if f not in C:
            for k in [k for k in C if k < f-(12 if 1080*PCT//100 <= 1200 else 2)]: del C[k]
            e = kept(f, 'exr') or '%s/exr/%04d.exr' % (out, f); a = G.load(e); w = 1080*PCT//100; C[f] = (a if a.shape[1] == w else cv2.resize(a, (w, a.shape[0]*w//a.shape[1]), interpolation=cv2.INTER_AREA), json.load(open(e[:-3]+'json')))
        return C[f]
    show = lambda a: grey(np.clip(a, 0, None)**.45/1.2); FL = {}; big = 1080*PCT//100 > 1200; LOW = {}        # above 1200 pixels the motion is measured on a picture of 1080, and only the low part of the noise is calmed: the detail of a frame stays its own
    small = lambda a: cv2.resize(a, (1080, 1920), interpolation=cv2.INTER_AREA); grow = lambda x, a: cv2.resize(x, a.shape[1::-1], interpolation=cv2.INTER_LINEAR)
    def low(f):
        if f not in LOW:
            for k in [k for k in LOW if k < f-12]: del LOW[k]
            LOW[f] = (small(load(f)[0]), None)
        return LOW[f]
    def still(f):
        if not big: return calm(f, KS, load, show, cuts)
        A = load(f)[0]; return A+grow(calm(f, KS, low, show, cuts)-low(f)[0], A)
    for f in range(a0, b0):
        o = '%s/jpg/%04d.jpg' % (out, f)
        if os.path.exists(o): continue
        if kept(f): shutil.copy(kept(f), o); continue
        a = max(k for k in K if k <= f); b = min((k for k in K if k >= f), default=a)
        if a == f: q = load(f)[1]; x = still(f) if p['spp'][str(f)] < HOLD else load(f)[0]
        else:
            (A, qa), (B, qb) = load(a), load(b); t = (f-a)/(b-a)
            if (a, b) not in FL:
                ga, gb = (show(low(a)[0]), show(low(b)[0])) if big else (show(A), show(B)); FL.clear(); FL[a, b] = flow(ga, gb), flow(gb, ga)
                if big: FL[a, b] = tuple(grow(u, A)*A.shape[1]/1080 for u in FL[a, b])
            x = np.maximum(between(A, B, t, *FL[a, b]), 0); mix = lambda u, v: u if u is None or isinstance(u, (str, bool)) else [mix(i, j) for i, j in zip(u, v)] if isinstance(u, list) else u*(1-t)+v*t; q = {k: mix(qa[k], qb[k]) for k in qa}
        G.save('%s/jpg/.%04d.jpg' % (out, f), G.finish3(up(x), f, **{**look, **q})); os.rename('%s/jpg/.%04d.jpg' % (out, f), o)
def check(reel, prev, out):
    p = json.load(open(out+'/plan.json')); n = p['n']; K = {int(k) for k in p['spp']}
    def e(f):
        a, b = (cv2.GaussianBlur(cv2.resize(cv2.imread('%s/jpg/%04d.jpg' % (d, f)), (270, 480), interpolation=cv2.INTER_AREA).astype(np.float32), (0, 0), 1) for d in (out, prev)); return float(np.abs(a-b).max(2).reshape(48, 10, 27, 10).mean((1, 3)).max())
    E = [e(f) for f in range(n)]; L = sorted(((E[f]/(1+max([E[k] for k in range(max(0, f-4), min(n, f+5)) if k in K] or [0])), f) for f in range(n) if f not in K), reverse=True); print(reel, len(L), 'computed frames; furthest from the preview, against the rendered ones around them:', ' '.join('%d %.2f' % (f, r) for r, f in L[:8]))
if __name__ == '__main__': dict(plan=plan, half=half, master=master, render=render, join=join, check=check)[sys.argv[1]](*sys.argv[2:])

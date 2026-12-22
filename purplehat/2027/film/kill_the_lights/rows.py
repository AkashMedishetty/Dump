"""The echo rows: the PhE mark's own line, repeated outward at one equal spacing until it fills a 9:16 plate.
Every mark on every row is one person. Light all of them and the letters vanish into their echoes; light only the first
two rows and the mark is the only thing left. Units here are logo units (the mark is 438.99 wide). No Blender needed."""
import json, math, os, sys
import numpy as np
LOGO = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'brand', 'logo.json'))); LW, LH = LOGO['width'], LOGO['height']

def skeleton(step=.5):
    out = []
    for s in LOGO['strokes']:
        p = np.array(s['pts'], float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; u = np.linspace(0, d[-1], int(d[-1]/step)+1); out.append(np.stack([np.interp(u, d, p[:, 0]), np.interp(u, d, p[:, 1])], 1))
    return out

def rows(pitch=7.6, along=6.4, w=LW*1080/760, h=LW*1920/760, res=.5, seed=3, jitter=.10):
    """Returns a dict of arrays: x, y (centred on the mark), a (direction of the row), k (row number), d (distance to the line), t (place along its row)."""
    from scipy.spatial import cKDTree
    from skimage import measure
    r = np.random.default_rng(seed); sk = skeleton(); dots = [np.array([[d['x'], d['y']]]) for d in LOGO['dots']]; P = np.concatenate(sk+dots); cx, cy = LW/2, LH/2; X = np.arange(cx-w/2-20, cx+w/2+20, res); Y = np.arange(cy-h/2-20, cy+h/2+20, res)
    G = np.stack(np.meshgrid(X, Y), -1).reshape(-1, 2).astype(np.float32); D, _ = cKDTree(P).query(G, workers=-1); D = D.reshape(len(Y), len(X)); lines = [(0, s) for s in sk]
    for k in range(1, int(D.max()/pitch)+1):
        for c in measure.find_contours(D, k*pitch): q = np.stack([X[0]+c[:, 1]*res, Y[0]+c[:, 0]*res], 1); lines.append((k, q))
    O = dict(x=[], y=[], a=[], k=[], t=[], row=[])
    for i, (k, q) in enumerate(lines):
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; closed = k > 0 and np.linalg.norm(q[0]-q[-1]) < 1; n = int(round(d[-1]/along)); 
        if n < 2: continue
        u = (np.arange(n)+(.5 if closed else 0))*(d[-1]/(n if closed else n-1)); u = u+r.uniform(-1, 1, n)*jitter*along*(k > 0); u = np.clip(u, 0, d[-1]); x = np.interp(u, d, q[:, 0]); y = np.interp(u, d, q[:, 1]); e = 1.5; a = np.arctan2(np.interp(np.clip(u+e, 0, d[-1]), d, q[:, 1])-np.interp(np.clip(u-e, 0, d[-1]), d, q[:, 1]), np.interp(np.clip(u+e, 0, d[-1]), d, q[:, 0])-np.interp(np.clip(u-e, 0, d[-1]), d, q[:, 0]))
        keep = (abs(x-cx) < w/2+8) & (abs(y-cy) < h/2+8)
        for nme, v in (('x', x-cx), ('y', y-cy), ('a', a), ('k', np.full(n, k)), ('t', u/d[-1]), ('row', np.full(n, i))): O[nme].append(v[keep])
    O = {k: np.concatenate(v) for k, v in O.items()}; O['d'] = O['k']*pitch
    # people keep a little space from each other where two families of rows meet
    t = cKDTree(np.stack([O['x'], O['y']], 1)); bad = {max(p, key=lambda i: (O['k'][i], i)) for p in t.query_pairs(min(pitch, along)*.60)}; m = np.ones(len(O['x']), bool); m[list(bad)] = False; return {k: v[m] for k, v in O.items()}

if __name__ == '__main__':
    from PIL import Image, ImageDraw
    O = rows(); print('people', len(O['x']), 'rows', O['k'].max()+1); out = sys.argv[1]; SS = 2; W, H = 540*SS, 960*SS; s = W/(LW*1080/760); ims = []
    def draw(mode, turn=0):
        im = Image.new('RGB', (W, H), (13, 8, 34)); dr = ImageDraw.Draw(im)
        for x, y, a, k in zip(O['x'], O['y'], O['a'], O['k']):
            on = k <= 1; c = (246, 246, 251) if mode == 'all' or on else (38, 34, 66)
            if turn: x, y, a = -y, x, a+math.pi/2
            px, py = W/2+x*s, H/2+y*s; L_ = 1.9*s if mode == 'all' else (3.4*s if on else 1.2*s); dx, dy = math.cos(a)*L_, math.sin(a)*L_; w = 1.5*s*(1.0 if not (mode != 'all' and on) else 2.2)
            dr.line((px-dx, py-dy, px+dx, py+dy), fill=c, width=max(1, int(w)))
        return im.resize((540, 960), Image.LANCZOS)
    a, b, c = draw('all', 1), draw('all'), draw('mark'); S = Image.new('RGB', (1620+20, 960), (40, 40, 40)); [S.paste(i, (n*550, 0)) for n, i in enumerate((a, b, c))]; S.save(out)

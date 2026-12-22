"""Nine cables that start side by side, make a proper mess, and come out side by side again. They lie on and under each other for real: a small solver lifts every cable that has to cross another.
The run repeats after LEN centimetres (two windows of the hall), and the cable to remember comes out in the lane it went in."""
import numpy as np, math
from scipy.interpolate import PchipInterpolator, CubicSpline
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree
NC, R, PITCH, LEN, MINE = 9, 1.12, 2.86, 680., 3
lane = lambda k: (k-(NC-1)/2)*PITCH
GATES = [(131., 7, 36.), (214., 1, 40.), (297., 5, 37.), (341., 3, 42.), (383., 8, 36.), (424., 0, 39.)]      # where a cable jumps over the road in an arch: x, cable, height
LOOPS = [(96., 2, 6.0, 1), (166., 6, 7.5, -1), (188., 4, 5.5, 1), (247., 0, 6.5, 1), (262., 8, 6.0, -1), (318., 6, 7.0, -1), (362., 2, 6.5, 1), (402., 5, 5.5, -1)]          # lying loops: x, cable, radius, side
def make(seed=5):
    r = np.random.default_rng(seed); X = np.arange(62., 470., 27.); n = len(X); perm = [np.arange(NC)]                          # which lane every cable is in, station by station
    for k in range(1, n-1):
        p = perm[-1].astype(float)+r.normal(0, 2.2+3.*math.sin(math.pi*k/(n-1)), NC); perm.append(np.argsort(np.argsort(p)))
    last = perm[-1].copy(); j = int(np.where(last == MINE)[0][0]); last[j], last[MINE] = last[MINE], MINE; perm.append(last); PX = np.array(perm); wide = 1+.55*np.sin(np.pi*np.arange(n)/(n-1)); C = []
    for i in range(NC):
        y = np.array([lane(PX[k, i])*wide[k]+(r.normal(0, 1.1) if 0 < k < n-1 else 0) for k in range(n)]); xs, ys = list(X), list(y); g = [(a, h) for a, c, h in GATES if c == i]
        for a, h in g:                                                                     # an arch: up on one side of the road, down on the other
            s = 1 if np.interp(a, xs, ys) < 0 else -1; keep = [q for q in range(len(xs)) if abs(xs[q]-a) > 24]; xs = [xs[q] for q in keep]; ys = [ys[q] for q in keep]; xs += [a-13, a+13]; ys += [-s*19., s*19.]; o = np.argsort(xs); xs = [xs[q] for q in o]; ys = [ys[q] for q in o]
        f = PchipInterpolator([-60, 40]+xs+[492., LEN+20], [lane(i)]*2+ys+[ys[-1]]*2); u = np.arange(-60, LEN, .5); P = np.stack([u, f(u)], 1); P[:, 1] = gaussian_filter1d(P[:, 1], 7, mode='nearest'); z = np.zeros(len(u))
        for a, h in g: t = np.clip((u-(a-13.5))/27., 0, 1); z = np.maximum(z, h*np.sin(np.pi*t)**.85)
        for a, c, rad, side in LOOPS:
            if c != i: continue
            k = int(np.searchsorted(u, a)); d = P[k+1]-P[k-1]; d /= np.linalg.norm(d); nn = side*np.array([-d[1], d[0]]); th = np.linspace(0, 2*math.pi, int(2*math.pi*rad/.5)); q = P[k]+rad*(nn*(1-np.cos(th))[:, None]+d*np.sin(th)[:, None]); P = np.vstack([P[:k], q, P[k+1:]]); z = np.r_[z[:k], np.zeros(len(q)), z[k+1:]]; u = np.r_[u[:k], np.full(len(q), a), u[k+1:]]
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.c_[P, z], axis=0), axis=1))]; t = np.arange(0, s[-1], .55); C.append((np.stack([np.interp(t, s, P[:, 0]), np.interp(t, s, P[:, 1])], 1), np.interp(t, s, z), int(last[i])))
    own = np.concatenate([np.full(len(p), i) for i, (p, z, l) in enumerate(C)]); idx = np.concatenate([np.arange(len(p)) for p, z, l in C]); XY = np.vstack([p for p, z, l in C]); base = np.concatenate([z for p, z, l in C]); cut = np.r_[0, np.cumsum([len(p) for p, _, _ in C])]; air = base > 1.5
    seg = [slice(cut[i], cut[i+1]) for i in range(NC)]
    def touching(far):
        a, b = cKDTree(XY).query_pairs(far, output_type='ndarray').T; ok = ((own[a] != own[b]) | (np.abs(idx[a]-idx[b]) > 14)) & ~air[a] & ~air[b]; return a[ok], b[ok]
    for it in range(40):                                                                   # cables that run the same way lie next to each other, not on top
        T = np.vstack([np.gradient(gaussian_filter1d(XY[q], 3, axis=0), axis=0) for q in seg]); T /= np.linalg.norm(T, axis=1)[:, None]; a, b = touching(2*R*1.06); along = np.abs((T[a]*T[b]).sum(1)) > .90; a, b = a[along], b[along]
        if not len(a): break
        d = XY[a]-XY[b]; g = np.linalg.norm(d, axis=1); d = d/np.maximum(g, 1e-6)[:, None]; m = .5*(2*R*1.06-g)[:, None]*d; mv, n_ = np.zeros_like(XY), np.zeros(len(XY)); np.add.at(mv, a, m); np.add.at(mv, b, -m); np.add.at(n_, a, 1); np.add.at(n_, b, 1); mv /= np.maximum(n_, 1)[:, None]
        for q in seg: mv[q] = gaussian_filter1d(mv[q], 5., axis=0)
        XY += mv*(np.clip((XY[:, :1]-50)/14, 0, 1)*np.clip((496-XY[:, :1])/14, 0, 1))
    a, b = touching(2*R*.999); sw = own[a] > own[b]; a, b = np.where(sw, b, a), np.where(sw, a, b); key = own[a]*NC+own[b]; o = np.lexsort((idx[b], idx[a], key)); a, b, key = a[o], b[o], key[o]; new = np.r_[True, (np.diff(key) != 0) | (np.diff(idx[a]) > 8)]; cl = np.cumsum(new)-1; h = r.random((cl.max()+1, 2)); rank = np.zeros(len(XY))
    for i in range(NC): rank[seg[i]] = np.interp(XY[seg[i], 0], np.linspace(-60, LEN, 40), r.uniform(0, 1, 40))
    ra = np.bincount(cl, rank[a])/np.bincount(cl); rb = np.bincount(cl, rank[b])/np.bincount(cl); up = np.where(own[a] == own[b], idx[a] > idx[b], (ra > rb)[cl]); hi, lo = np.where(up, a, b), np.where(up, b, a); need = np.sqrt(np.maximum((2*R)**2-((XY[hi]-XY[lo])**2).sum(1), 0)); z = np.zeros(len(XY))
    for it in range(120):
        t = z.copy(); np.maximum.at(t, hi, np.minimum(z[lo]+need, 4.2*R))
        for q in seg: t[q] = np.maximum(gaussian_filter1d(t[q], 3.), t[q]*(.6 if it < 110 else 1)); t[q] = gaussian_filter1d(t[q], 1.6) if it < 116 else t[q]
        z = np.maximum(t*(.995 if it < 100 else 1), 0)
    Q = np.c_[XY, np.maximum(z, base)]; X0 = Q.copy(); free = (np.clip((X0[:, 0]-48)/10, 0, 1)*np.clip((494-X0[:, 0])/10, 0, 1)*np.where(air & (base > 6), 0, 1))[:, None]
    def near(far):
        a, b = cKDTree(Q).query_pairs(far, output_type='ndarray').T; ok = (own[a] != own[b]) | (np.abs(idx[a]-idx[b]) > 14); return a[ok], b[ok]
    for it in range(170):                                                                  # rope on rope: whatever is closer than one thickness is pushed apart in space, and everything sinks towards the floor
        a, b = near(2*R); d = Q[a]-Q[b]; g = np.linalg.norm(d, axis=1); flat = g < 1e-3; d[flat] = (0, 0, 1e-3); d[:, 2] += np.where(np.abs(d[:, 2]) < .25*R, np.where(rank[a] > rank[b], .25*R, -.25*R), 0); u = d/np.linalg.norm(d, axis=1)[:, None]; m = .52*(2*R-g)[:, None]*u; mv, n_ = np.zeros_like(Q), np.zeros(len(Q)); np.add.at(mv, a, m); np.add.at(mv, b, -m); np.add.at(n_, a, 1); np.add.at(n_, b, 1); mv /= np.maximum(n_, 1)[:, None]**.6
        for q in seg: mv[q] = gaussian_filter1d(mv[q], 2.2 if it < 130 else 1.2, axis=0)*1.35
        if it < 140: mv[:, 2] -= .035*(Q[:, 2] > 0)
        Q += mv*free; Q[:, 2] = np.maximum(Q[:, 2], 0)
        if it < 150 and it % 3 == 0:
            for q in seg: Q[q] += (gaussian_filter1d(Q[q], 2.5, axis=0, mode='nearest')-Q[q])*free[q]*.8
    a, b = near(2*R); g = 2*R-np.linalg.norm(Q[a]-Q[b], axis=1) if len(a) else np.zeros(1); out = []
    for i, (p, _, l) in enumerate(C): t = gaussian_filter1d(Q[seg[i]], 1.2, axis=0, mode='nearest'); t[:, 2] += R+.02; out.append((t, l))
    return out, dict(points=len(XY), contacts=len(a), worst=round(float(g.max()/R), 2), deep=int((g > .5*R).sum()), highest_lying=round(float(Q[~air, 2].max()), 2))
if __name__ == '__main__':
    import time; t = time.time(); C, info = make(); print(info, '%.1f s' % (time.time()-t)); print('lanes out:', [l for p, l in C], 'mine', MINE, '->', C[MINE][1])
    from PIL import Image, ImageDraw
    S = 3.2; W, H = int(660*S), int(90*S); im = Image.new('RGB', (W, H), '#f2f3f6'); d = ImageDraw.Draw(im); seg = [(p[k, 2], i, k) for i, (p, l) in enumerate(C) for k in range(len(p)-1)]; seg.sort(); T = lambda q: ((q[0]+60)*S, H/2-q[1]*S)
    for z, i, k in seg: p = C[i][0]; d.line([T(p[k]), T(p[min(k+2, len(p)-1)])], fill='#c9cede', width=int(2*R*S)+3); d.line([T(p[k]), T(p[min(k+2, len(p)-1)])], fill='#2563EB' if i == MINE else '#17103f', width=int(2*R*S*.82))
    im.crop((0, 0, W//2, H)).save('/opt/phe/work/rl/tangle_a.png'); im2 = Image.new('RGB', (W//2, 2*H+6)); im2.paste(im.crop((0, 0, W//2, H)), (0, 0)); im2.paste(im.crop((W//2, 0, W, H)), (0, H+6)); im2.save('/opt/phe/work/rl/tangle.png')

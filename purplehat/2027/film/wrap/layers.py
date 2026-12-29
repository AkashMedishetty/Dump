"""A frozen picture as a few layers one can fly past: every layer has its own soft edge, its colour goes on behind what stands in front of it, and its relief is calm. No torn edges any more.
python wrap/layers.py <clip or folder of pictures> <number of the frozen picture> <out folder> <cuts in metres, e.g. 1.6,4>        /opt/phe/cut/venv
Writes L0 (nearest) … Ln (the whole background) as colour + edge (png with alpha), the same as a hard black and white print, and room.npz with the distances."""
import sys, os; sys.path[:0] = ['/opt/phe/cut', os.path.dirname(os.path.abspath(__file__))]
from see import *
from prep import fuse, fill, grey
from scipy import ndimage as nd
box = lambda a, r: cv2.boxFilter(a, -1, (2*r+1, 2*r+1), borderType=cv2.BORDER_REFLECT)
def mirror(X, good, reach):
    """Behind an edge the picture goes on as in a mirror that stands on the edge; farther in it melts into a calm colour."""
    D, (iy, ix) = nd.distance_transform_edt(~good, return_indices=True); h, w = good.shape; y, x = np.mgrid[0:h, 0:w]; my, mx = np.clip(2*iy-y, 0, h-1), np.clip(2*ix-x, 0, w-1); calm = fill(X, good); ok = good[my, mx]; k = np.float32(np.where(ok, np.clip(1-D/reach, 0, 1), 0)); k = cv2.GaussianBlur(k, (0, 0), 2.); k = np.minimum(k, np.where(ok, 1, 0))
    M = cv2.GaussianBlur(np.float32(X[my, mx]), (0, 0), 1.); return np.where(good[..., None], X, M*k[..., None]+calm*(1-k[..., None])) if X.ndim == 3 else np.where(good, X, M*k+calm*(1-k))
def guided(I, p, r=12, eps=6e-4):
    """p, smoothed so that its edges follow the edges of the picture I (0..1, BGR)."""
    I, p = np.float64(I), np.float64(p); m = [box(I[..., i], r) for i in range(3)]; mp = box(p, r); c = [box(I[..., i]*p, r)-m[i]*mp for i in range(3)]; V = {(i, j): box(I[..., i]*I[..., j], r)-m[i]*m[j]+(eps if i == j else 0) for i in range(3) for j in range(i, 3)}
    a, b, c_, d, e, f = V[0, 0], V[0, 1], V[0, 2], V[1, 1], V[1, 2], V[2, 2]; A, B, C, D, E, F = d*f-e*e, c_*e-b*f, b*e-c_*d, a*f-c_*c_, b*c_-a*e, a*d-b*b; det = a*A+b*B+c_*C; x = [(A*c[0]+B*c[1]+C*c[2])/det, (B*c[0]+D*c[1]+E*c[2])/det, (C*c[0]+E*c[1]+F*c[2])/det]
    k = mp-sum(x[i]*m[i] for i in range(3)); return np.float32(sum(box(x[i], r)*I[..., i] for i in range(3))+box(k, r))
def tidy(m, small=500):
    """Without specks and pinholes."""
    for v in (True, False):
        n, L, S, _ = cv2.connectedComponentsWithStats(np.uint8(m == v), connectivity=4); bad = np.flatnonzero(S[:, 4] < small); bad = bad[bad > 0]; m = np.where(np.isin(L, bad), ~m, m) if len(bad) else m
    return m
def edge(I, m, who=None, r=None):
    """The soft edge of the shape m: from the picture itself, and round people from the matting model."""
    w = m.shape[1]; r = r or max(4, w//110); q = guided(np.float32(I)/255, np.float32(m), r); q = np.clip((q-.12)/.76, 0, 1); far = cv2.distanceTransform(np.uint8(m), cv2.DIST_L2, 3)-cv2.distanceTransform(np.uint8(~m), cv2.DIST_L2, 3); q = np.where(far > 1.6*r, 1., np.where(far < -1.6*r, 0., q))
    if who is not None:
        n, L, S, _ = cv2.connectedComponentsWithStats(np.uint8(who > .5), connectivity=4); keep = [i for i in range(1, n) if S[i][4] > 2000 and m[L == i].mean() > .6]                    # the people who belong to this layer
        if keep: k = np.isin(L, keep); near = cv2.distanceTransform(np.uint8(~k), cv2.DIST_L2, 3) < 2.5*r; other = tidy(m & ~nd.binary_dilation(k, iterations=int(2*r)), 1500); far = cv2.distanceTransform(np.uint8(~other), cv2.DIST_L2, 3); q = np.where(near, np.maximum(who, np.where(far < r, q, 0)), q)
    return np.float32(q)
def split(I, z, cuts, who=None, boxes=()):
    """[(colour, edge, distance)] from the nearest to the farthest; one laid over the other they are the picture again, exactly."""
    h, w = z.shape; X = np.float32(I); s = w/1080.; out = []; gone = np.zeros((h, w), bool); st = lambda q, a, b: (lambda t: t*t*(3-2*t))(np.clip((q-a)/(b-a), 0, 1))
    for k, c in enumerate(list(cuts)+[None]):
        ze = z if not gone.any() else z[tuple(nd.distance_transform_edt(gone, return_distances=False, return_indices=True))]
        if c is None: m, a = np.ones((h, w), bool), np.ones((h, w), np.float32)
        else:
            m = ze < c
            if who is not None:                                                              # a person belongs to one layer as a whole, with arms and hands
                n, L, S, _ = cv2.connectedComponentsWithStats(np.uint8(who > .6), connectivity=4)
                for i in range(1, n):
                    if S[i][4] > 1200*s*s: q = (L == i) & ~gone; e = np.quantile(ze[q], (.12, .5, .88)) if q.any() else (0, 9e9, 9e9); m = m | q if e[1] < c*1.02 and e[2] < 1.55*e[0] else m      # several people one behind the other are told apart by distance only
            for u0, v0, u1, v1, l in boxes:                                                  # said by hand: the people in this box belong to layer l
                b = np.zeros((h, w), bool); b[int(v0*h):int(v1*h), int(u0*w):int(u1*w)] = True; b &= who > .5; m = m | b if k >= l else m & ~b
            m = tidy(m, int(900*s*s)); a = edge(X, m, who if k == 0 and who is not None else None); soft = cv2.GaussianBlur(np.float32(m), (0, 0), 3*s); a = np.where(gone, soft, a)
        full = (a > .985) & ~gone; full = full if full.any() else (a > .5); col = np.where((a > .985)[..., None] & ~gone[..., None], X, fill(X, nd.binary_erosion(full, iterations=2) if k < len(cuts) else full)); zz = np.where(full, np.log(z), fill(np.log(z), full)); zz = np.exp(cv2.GaussianBlur(np.float32(nd.median_filter(np.float32(zz), 5)), (0, 0), 3.2*s)); out.append((np.clip(col, 0, 255), np.float32(a), np.float32(zz)))
        if c is None: break
        A = a[..., None]; rest = np.clip((X-A*col)/np.maximum(1-A, .06), 0, 255); clean = (a < .02) & ~gone; back = mirror(X, nd.binary_erosion(clean, iterations=2), 110*s); u = st(A, .55, .95); B = np.where(gone[..., None], back, rest*(1-u)+back*u); v = st(A, .25, .60)*~gone[..., None]; out[-1] = (np.clip((X-(1-A)*B)/np.maximum(A, .06), 0, 255)*v+out[-1][0]*(1-v), *out[-1][1:]); X = B; gone = gone | nd.binary_dilation(a > .30, iterations=max(2, int(3*s)))
    return out
def wider(L):
    """A margin round every layer, wide round the last one: the picture goes on, mirrored; the distances go on straight. So the lens may leave its place a little, and look up when it dives."""
    out = []
    for i, (c, a, z) in enumerate(L):
        q = 1/z; h, w = z.shape; m = int(round(w*(.46 if i == len(L)-1 else 1/12))); pad = lambda x: cv2.copyMakeBorder(x, m, m, m, m, cv2.BORDER_REFLECT_101); Q = pad(q); E = cv2.copyMakeBorder(q, m, m, m, m, cv2.BORDER_REPLICATE); out.append((pad(np.float32(c)), pad(a), np.float32(1/np.clip(np.clip(2*E-Q, E*.70, E*1.25), 1/60., 9.)), m))
    return out
def over(L):
    o = np.float32(L[-1][0])
    for c, a, _ in L[-2::-1]: o = c*a[..., None]+o*(1-a[..., None])
    return o
def white(I):
    """Calm white balance and exposure for one clip: what is meant to be white becomes white. Returns a function for all its pictures."""
    x = (np.float32(I).reshape(-1, 3)/255)**2.2; L = x@np.float32([.07, .72, .21]); q = x[(L > np.quantile(L, .80)) & (L < np.quantile(L, .985))]; g = np.median(q, 0); g = g.mean()/g; g = np.clip(g, .80, 1.25); g = 1+(g-1)*.75; e = np.clip(.80/np.quantile(L, .97), .85, 1.7)**.8
    def f(J): y = (np.float32(J)/255)**2.2*g*e; y = np.where(y > .7, .7+.3*np.tanh((y-.7)/.3), y); y = y**(1/2.2); y = y+.06*np.sin(2*np.pi*(y-.5))*-1*-.5 if False else y; m = y.mean(-1, keepdims=True); return np.uint8(np.clip((m+(y-m)*1.06)*255+.5, 0, 255))
    return f
def store(out, f, z, L, cuts):
    """Everything fly.py needs: Ln.png (colour and edge), Ln-bw.png (the hard print), room.npz (distances), still.png."""
    os.makedirs(out, exist_ok=True); ref = grey(f, both=True); W = wider(L); cv2.imwrite(out+'/still.png', f)
    for i, (c, a, _, _) in enumerate(W): cv2.imwrite('%s/L%d.png' % (out, i), np.dstack([np.uint8(c+.5), np.uint8(255*a+.5)])); cv2.imwrite('%s/L%d-bw.png' % (out, i), np.uint8(255*grey(c, ref=ref)+.5))
    np.savez_compressed(out+'/room.npz', z=z, n=len(W), cuts=np.float32(cuts), pads=np.int32([q[3] for q in W]), size=np.int32([z.shape[1], z.shape[0]]), **{'z%d' % i: q[2] for i, q in enumerate(W)}, **{'a%d' % i: np.float32(q[1]) for i, q in enumerate(W)})
def sheet(p, f, z, L, who):
    v = lambda q: cv2.cvtColor(np.uint8(np.clip(q, 0, 255)), cv2.COLOR_GRAY2BGR) if q.ndim == 2 else np.uint8(np.clip(q, 0, 255)); h, w = z.shape; T = [f, cv2.applyColorMap(np.uint8(255*np.clip(1/z/np.percentile(1/z, 99.5), 0, 1)), cv2.COLORMAP_INFERNO), who*255]+[c*a[..., None]+np.float32([200, 60, 200])*(1-a[..., None]) for c, a, _ in L]+[np.abs(over(L)-np.float32(f)).mean(-1)*8]; cv2.imwrite(p, np.hstack([cv2.resize(v(q), (300, 300*h//w), interpolation=cv2.INTER_AREA) for q in T]), [1, 90])
def main(src, n, out, cuts, back=6, who=()):
    """The heavy part once (distance, people), kept in base.pkl; then the layers. Called again with other cuts it takes a few seconds."""
    import pickle; boxes = who; os.makedirs(out, exist_ok=True); t = time.time(); b = out+'/base.pkl'
    if not os.path.exists(b):
        F = [cv2.imread(os.path.join(src, '%04d.jpg' % q)) for q in range(n-back, n+1) if os.path.exists(os.path.join(src, '%04d.jpg' % q))]; f = F[-1]; z, info = fuse(f); who = people(F, 'rvm_mobilenetv3_fp32.onnx')[-1]; pickle.dump((f, z, who), open(b, 'wb')); print('fit', [round(float(q), 3) for q in info])
    f, z, who = pickle.load(open(b, 'rb')); L = split(f, z, cuts, who, boxes); store(out, f, z, L, cuts); sheet(out+'/see.jpg', f, z, L, who); print(out, '%d x %d' % z.shape[::-1], 'distance %.1f to %.1f m' % (np.quantile(z, .01), np.quantile(z, .99)), 'layers cover', [round(float((q[1] > .5).mean()), 2) for q in L], 'error %.2f' % np.abs(over(L)-np.float32(f)).mean(), '%.0f s' % (time.time()-t))
if __name__ == '__main__': main(sys.argv[1], int(sys.argv[2]), sys.argv[3], [float(x) for x in sys.argv[4].split(',')] if len(sys.argv) > 4 and sys.argv[4] else [])

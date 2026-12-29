"""A frozen moment of a clip as a room: picture, distance of every point, the same without what stands in front, and the look (black and white, one blue)."""
from see import *
from scipy import ndimage as nd
def fuse(f, by=None):
    """Fine edges from the relative model, metres from the other one. by: (near, far) in metres, said by hand, where the model for metres is wrong (out of doors)."""
    d = depth(f, 728).astype(np.float64)
    if by: lo, hi = np.quantile(d, (.004, .996)); a = (1/by[0]-1/by[1])/(hi-lo); b = 1/by[1]-a*lo; return np.float32(1/np.maximum(a*d+b, 1/(by[1]*1.6))), (a, b, 0.)
    z = metres(f).astype(np.float64); k = 1/np.clip(z, .3, 60); m = np.ones_like(d, bool); x, y = d.ravel(), k.ravel()
    for _ in range(4): A = np.stack([x[m.ravel()], np.ones(m.sum())], 1); (a, b), *_ = np.linalg.lstsq(A, y[m.ravel()], rcond=None); r = np.abs(a*d+b-k); m = r < 2.0*np.median(r)+1e-6
    q = np.maximum(a*d+b, 1/45.); return np.float32(1/q), (a, b, float(np.median(r)))
def sharp(z, w=9, thr=.05):
    """A soft step in the distance becomes a hard one: every point goes to the nearer of the two sides."""
    lo, hi = nd.minimum_filter(z, w), nd.maximum_filter(z, w); s = (hi-lo)/lo > thr; mid = np.sqrt(lo*hi); o = np.where(s, np.where(z < mid, lo, hi), z); return np.float32(nd.median_filter(o, 3))
def fill(A, M):
    """Fills the points outside M from their surroundings, coarse to fine."""
    A = np.float32(A); A = A[..., None] if A.ndim == 2 else A; m = np.float32(M)[..., None]; P = [(A*m, m)]
    while min(P[-1][0].shape[:2]) > 4: a, b = P[-1]; h, w = a.shape[:2]; s = ((w+1)//2, (h+1)//2); a2, b2 = [np.atleast_3d(cv2.resize(cv2.GaussianBlur(q, (0, 0), 1.), s, interpolation=cv2.INTER_AREA)) for q in (a, b)]; P.append((a2, b2))
    a, b = P[-1]; o = a/np.maximum(b, 1e-6)
    for a, b in P[-2::-1]: u = np.atleast_3d(cv2.resize(o, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_LINEAR)); k = np.clip(b, 0, 1); o = np.where(k > .02, a/np.maximum(b, 1e-6)*k+u*(1-k), u)
    return np.where(m > .5, A, o).squeeze()
def behind(f, z, R=130, thr=.055):
    """What a moved camera can see behind the edges: only beside true steps in the distance, taken from the far side of the step. Returns colour, distance and where."""
    h, w = z.shape; far = np.zeros((h, w), bool); step = np.zeros((h, w), bool)
    for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)): q = np.roll(z, (dy, dx), (0, 1)); e = z > q*(1+thr); e[[0, -1]] = False; e[:, [0, -1]] = False; far |= e
    D, (iy, ix) = nd.distance_transform_edt(~far, return_indices=True); zf = z[iy, ix]; near = (D < R) & (z < zf*(1-thr)); zq = cv2.GaussianBlur(np.float32(np.where(near, 1/zf, 1/z)), (0, 0), 3)
    A = np.float32(f); lvl = []                                                               # the colour: a mean of the points nearby that are as far away as the far side
    out = np.zeros_like(A); W = np.zeros((h, w), np.float32); bins = np.quantile(zf[near], np.linspace(0, 1, 9)) if near.any() else []
    for a, b in zip(bins[:-1], bins[1:]):
        sel = near & (zf >= a) & (zf <= b); m = np.float32((z > a*.90) & (z < b*1.12) & ~near); acc = np.zeros_like(A); ww = np.zeros((h, w), np.float32)
        for s_, k in ((3, 1.), (9, .1), (28, .01), (70, .001), (160, .0001)): acc += k*cv2.GaussianBlur(A*m[..., None], (0, 0), s_); ww += k*cv2.GaussianBlur(m, (0, 0), s_)
        c = acc/np.maximum(ww, 1e-9)[..., None]; out[sel] = c[sel]; W[sel] = 1
    return np.where(near[..., None], out, A), np.float32(1/np.maximum(zq, 1/60.)), near
def grey(f, lo=1., hi=98.5, g=.86, both=False, ref=None):
    """A hard print: the black stays black."""
    x = (np.float32(f)/255)**2.2; L = x @ np.float32([.10, .52, .38]); L = L**(1/2.2); a, b = np.percentile(L, [lo, hi]) if ref is None else ref
    if both: return a, b
    L = np.clip((L-a)/(b-a), 0, 1)**g; return np.clip(L*L*(3-2*L)*.42+L*.58, 0, 1)
if __name__ == '__main__':
    clip, a, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]; F = frames(clip, a, 1); f = F[0]; z, info = fuse(f); z = sharp(z); b, zb, near = behind(f, z); print(f.shape, 'fit', info, 'z %.1f..%.1f' % (z.min(), z.max()), 'behind %.0f %%' % (100*near.mean())); np.savez_compressed(out+'.npz', z=z, zb=np.float32(zb), near=near); cv2.imwrite(out+'-a.png', f); cv2.imwrite(out+'-b.png', np.uint8(b)); g = grey(f); lo_hi = grey(f, both=True); cv2.imwrite(out+'-a-bw.png', np.uint8(255*g+.5)); cv2.imwrite(out+'-b-bw.png', np.uint8(255*grey(b, ref=lo_hi)+.5)); vis = lambda q: cv2.applyColorMap(np.uint8(255*np.clip(1/q/np.percentile(1/z, 99.5), 0, 1)), cv2.COLORMAP_INFERNO); cv2.imwrite(out+'-see.jpg', cv2.resize(np.hstack([f, np.repeat(np.uint8(g*255)[..., None], 3, 2), vis(z), np.uint8(b), vis(zb)]), None, fx=.45, fy=.45, interpolation=cv2.INTER_AREA))

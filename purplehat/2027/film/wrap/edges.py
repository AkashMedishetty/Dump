"""Depth edges that lie exactly on the edges in the picture: python wrap/edges.py <room> ...        /opt/phe/b3d
In every place where the distance jumps, a point takes the distance that most points of its own colour nearby have (weighted mode); along the outline of a layer the distance comes from inside the layer. Reads v3/<room>/z<i>r.png (the first version, kept), writes z<i>.png."""
import sys, os, shutil, math, time; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(H)]; os.environ.setdefault('NUMBA_CACHE_DIR', '/opt/phe/cache/numba')
import numpy as np, cv2; from numba import njit
V3 = os.environ.get('WRAP', '/opt/phe/work/wrap')+'/v3/'
@njit(fastmath=True, cache=True)
def mode(lz, C, A, zone, r, st, s2, out):
    """lz: log distance, C: colour 0..255 (Lab), A: opacity of the layer (0..1), zone: where to work."""
    h, w = lz.shape; T = 10; B = np.zeros(T); S = np.zeros(T)
    for y in range(h):
        for x in range(w):
            out[y, x] = lz[y, x]
            if not zone[y, x]: continue
            lo, hi = 1e9, -1e9
            for j in range(-r, r+1, st):
                b = y+j
                if b < 0 or b >= h: continue
                for i in range(-r, r+1, st):
                    a = x+i
                    if a < 0 or a >= w or A[b, a] < .5: continue
                    v = lz[b, a]
                    if v < lo: lo = v
                    if v > hi: hi = v
            if hi-lo < .11: continue
            B[:] = 0; S[:] = 0; k = (T-1e-3)/(hi-lo); c0, c1, c2 = C[y, x, 0], C[y, x, 1], C[y, x, 2]
            for j in range(-r, r+1, st):
                b = y+j
                if b < 0 or b >= h: continue
                for i in range(-r, r+1, st):
                    a = x+i
                    if a < 0 or a >= w or A[b, a] < .5: continue
                    d = (C[b, a, 0]-c0)**2+(C[b, a, 1]-c1)**2+(C[b, a, 2]-c2)**2; g = math.exp(-d*s2-(i*i+j*j)/(1.1*r*r)); v = lz[b, a]; q = int((v-lo)*k); B[q] += g; S[q] += g*v
            m, n = 0., 0
            for q in range(T):
                e = B[q]+(.6*B[q-1] if q else 0.)+(.6*B[q+1] if q < T-1 else 0.)
                if e > m: m = e; n = q
            a_, b_ = 0., 0.
            for q in range(max(0, n-1), min(T, n+2)): a_ += S[q]; b_ += B[q]
            if b_ > 0: out[y, x] = a_/b_
def room(n):
    t = time.time(); O = V3+n+'/'; L = len([f for f in os.listdir(O) if f[0] == 'c' and f[1:-5].isdigit()])
    for i in range(L):
        p, raw = O+'z%d.png' % i, O+'z%dr.png' % i
        if not os.path.exists(raw): shutil.copy(p, raw)
        lz = np.float32(cv2.imread(raw, -1))/65535.*7.2; a = np.float32(cv2.imread(O+'a%d.png' % i, 0))/255.; c = np.uint8(np.minimum(cv2.imread(O+'c%d.avif' % i, -1), 1023)//4); C = np.float32(cv2.cvtColor(cv2.bilateralFilter(c, 5, 18, 3), cv2.COLOR_BGR2LAB)); C[..., 0] *= .8
        if i < L-1:                                                                        # crumbs: small pieces that hang in the air
            k_, lab_, st_, _ = cv2.connectedComponentsWithStats(np.uint8(a > .25), connectivity=8); small = [j for j in range(1, k_) if st_[j, 4] < 3200]
            if small: a[np.isin(lab_, small)] = 0; cv2.imwrite(O+'a%d.png' % i, np.uint8(a*255+.5))
        if i < L-1:                                                                        # near the outline of the layer the distance of the inside
            ins = np.uint8(cv2.erode(np.uint8(a > .6), np.ones((25, 25), np.uint8))); big = cv2.dilate(ins, np.ones((41, 41), np.uint8)); d, lab = cv2.distanceTransformWithLabels(1-ins, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
            if ins.any(): ys, xs = np.nonzero(ins); T = np.zeros(lab.max()+1, np.float32); T[lab[ys, xs]] = lz[ys, xs]; z2 = cv2.GaussianBlur(T[lab], (0, 0), 1.5); far = np.uint8((lz > z2+.06) & (ins == 0) & (big > 0) & (a > .02)); lz = np.where(far > 0, z2, lz)
        if i == 0 and os.path.exists(O+'who.png'):                                          # people: up to their outline the distance of their inside, and right beside them that of what is beside them
            w = np.float32(cv2.imread(O+'who.png', 0))/255.; q = (a.shape[1]-w.shape[1])//2; w = cv2.copyMakeBorder(w, q, q, q, q, cv2.BORDER_REPLICATE); near = lambda ins: (lambda d_l: (lambda T_: (T_.__setitem__(d_l[1][ins > 0], lz[ins > 0]), cv2.GaussianBlur(T_[d_l[1]], (0, 0), 1.5))[1])(np.zeros(d_l[1].max()+1, np.float32)))(cv2.distanceTransformWithLabels(1-ins, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL))
            k_ = np.ones((29, 29), np.uint8); ins = cv2.erode(np.uint8(w > .6), k_); big = cv2.dilate(ins, np.ones((47, 47), np.uint8)) > 0
            if ins.any(): z2 = near(ins); lz = np.where((w > .5) & (ins == 0) & big & (lz > z2+.05), z2, lz).astype(np.float32)
            out = cv2.erode(np.uint8((w < .25) & (a > .5)), np.ones((23, 23), np.uint8)); big = cv2.dilate(out, np.ones((39, 39), np.uint8)) > 0
            if out.any(): z2 = near(out); lz = np.where((w < .35) & (a > .4) & (out == 0) & big & (lz < z2-.05), z2, lz).astype(np.float32)
        A = np.float32(np.ones_like(a) if i == L-1 else a)
        for r, s2 in ((18, 1/(2*13.**2)), (9, 1/(2*11.**2))):
            q = 9 if r > 9 else 7; e = np.ones((q, q), np.uint8); zone = np.uint8((cv2.dilate(lz, e)-cv2.erode(lz, e)) > .115); zone = cv2.dilate(zone, np.ones((11, 11) if r > 9 else (5, 5), np.uint8)); zone &= np.uint8(A > .02); o = np.empty_like(lz); mode(lz, C, A, zone, r, 3 if r > 9 else 2, np.float32(s2), o); lz = o
        lz = np.where(zone > 0, cv2.medianBlur(lz.astype(np.float32), 5), lz); cv2.imwrite(p, np.uint16(np.clip(lz/7.2*65535, 0, 65535)))
    print(n, L, 'layers %.1f s' % (time.time()-t), flush=True)
if __name__ == '__main__': [room(n) for n in sys.argv[1:]]

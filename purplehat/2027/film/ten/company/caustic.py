"""Light through the cut glass, traced once: sunbeams run through the real facets (refraction, reflection, blue glass, water) and land on the table. The result is a picture: how much sun arrives at every spot next to the glass (1 = as if no glass were there)."""
import os, math, time, numpy as np, numba as nb
@nb.njit(fastmath=True)
def hit(o, d, A, E1, E2, cell, G, gn, lo, inv, stamp, k):
    """Nearest triangle along the ray, over a uniform grid."""
    best, bi = 1e9, -1; t0, t1 = 0., 1e9
    for a in range(3):
        hi = lo[a]+gn[a]/inv[a]
        if abs(d[a]) < 1e-12:
            if o[a] < lo[a] or o[a] > hi: return best, bi
        else:
            u, v = (lo[a]-o[a])/d[a], (hi-o[a])/d[a]
            if u > v: u, v = v, u
            t0, t1 = max(t0, u), min(t1, v)
    if t0 > t1: return best, bi
    c = np.empty(3, np.int64); s = np.empty(3, np.int64); tm = np.empty(3); td = np.empty(3)
    for a in range(3):
        p = o[a]+d[a]*(t0+1e-9); c[a] = min(gn[a]-1, max(0, int((p-lo[a])*inv[a]))); s[a] = 1 if d[a] > 0 else -1; td[a] = abs(1/(d[a]*inv[a])) if abs(d[a]) > 1e-12 else 1e9; b = lo[a]+(c[a]+(d[a] > 0))/inv[a]; tm[a] = (b-o[a])/d[a] if abs(d[a]) > 1e-12 else 1e9
    while True:
        q = (c[0]*gn[1]+c[1])*gn[2]+c[2]
        for j in range(cell[q], cell[q+1]):
            i = G[j]
            if stamp[i] == k: continue
            stamp[i] = k; px, py, pz = d[1]*E2[i, 2]-d[2]*E2[i, 1], d[2]*E2[i, 0]-d[0]*E2[i, 2], d[0]*E2[i, 1]-d[1]*E2[i, 0]; de = E1[i, 0]*px+E1[i, 1]*py+E1[i, 2]*pz
            if abs(de) < 1e-14: continue
            tx, ty, tz = o[0]-A[i, 0], o[1]-A[i, 1], o[2]-A[i, 2]; u = (tx*px+ty*py+tz*pz)/de
            if u < 0 or u > 1: continue
            qx, qy, qz = ty*E1[i, 2]-tz*E1[i, 1], tz*E1[i, 0]-tx*E1[i, 2], tx*E1[i, 1]-ty*E1[i, 0]; v = (d[0]*qx+d[1]*qy+d[2]*qz)/de
            if v < 0 or u+v > 1: continue
            t = (E2[i, 0]*qx+E2[i, 1]*qy+E2[i, 2]*qz)/de
            if 1e-5 < t < best: best, bi = t, i
        a = 0 if tm[0] < tm[1] and tm[0] < tm[2] else (1 if tm[1] < tm[2] else 2)
        if best < tm[a]: return best, bi
        c[a] += s[a]
        if c[a] < 0 or c[a] >= gn[a]: return best, bi
        tm[a] += td[a]
@nb.njit(parallel=True, fastmath=True)
def run(n, sd, A, E1, E2, N, ior, tint, cell, G, gn, lo, inv, x0, y0, res, H, W, zt, disp):
    T = 8; out = np.zeros((T, H, W, 3), np.float32)
    for th in nb.prange(T):
        np.random.seed(77+th); stamp = np.zeros(len(A), np.int64); o = np.empty(3); d = np.empty(3); k = 0
        for r in range(n//T):
            ch = r % 3; gx, gy = x0+np.random.random()*W*res, y0+np.random.random()*H*res
            for a in range(3): d[a] = sd[a]
            s = zt/-sd[2]; o[0], o[1], o[2] = gx-sd[0]*s, gy-sd[1]*s, zt; w = 1.; first = True
            for b in range(16):
                k += 1; t, i = hit(o, d, A, E1, E2, cell, G, gn, lo, inv, stamp, k)
                if i < 0:
                    if first or d[2] >= 0: break
                    s = o[2]/-d[2]; x, y = int((o[0]+d[0]*s-x0)/res), int((o[1]+d[1]*s-y0)/res)
                    if 0 <= x < W and 0 <= y < H: out[th, y, x, ch] += w
                    break
                first = False; c = d[0]*N[i, 0]+d[1]*N[i, 1]+d[2]*N[i, 2]; e = ior[i]+(disp*(ch-1) if ior[i] > 1.4 else 0.); sg = 1. if c < 0 else -1.; eta = 1/e if c < 0 else e; ci = abs(c); k2 = 1-eta*eta*(1-ci*ci)
                if k2 > 0: ct = math.sqrt(k2); rs = (eta*ci-ct)/(eta*ci+ct); rp = (ci-eta*ct)/(ci+eta*ct); F = .5*(rs*rs+rp*rp)
                else: ct, F = 0., 1.
                for a in range(3): o[a] += d[a]*t
                if np.random.random() < F:
                    for a in range(3): d[a] += 2*sg*ci*N[i, a]
                else:
                    w *= tint[i, ch]
                    for a in range(3): d[a] = eta*d[a]+(eta*ci-ct)*sg*N[i, a]
    return out
@nb.njit(parallel=True, fastmath=True)
def free(sd, A, E1, E2, cell, G, gn, lo, inv, x0, y0, res, H, W):
    m = np.ones((H, W), np.float32); u = np.array([-sd[0], -sd[1], -sd[2]])
    for y in nb.prange(H):
        st = np.zeros(len(A), np.int64); o = np.empty(3)
        for x in range(W):
            o[0], o[1], o[2] = x0+(x+.5)*res, y0+(y+.5)*res, 0.; m[y, x] = 0. if hit(o, u, A, E1, E2, cell, G, gn, lo, inv, st, x+1)[1] >= 0 else 1.
    return m
def light_map(V, T, ior, tint, el, res=.035, box=(-6., -8.5, 30., 8.5), n=36_000_000, key='x', lift=0.):
    """V, T: the glass, triangles facing out. The sun travels along +x, el degrees high. Returns (picture (h, w, 3), box)."""
    p = '/opt/phe/work/ten/company/caustic-%s-%g-%g.npz' % (key, el, lift)
    os.makedirs(os.path.dirname(p), exist_ok=True); t0 = time.time()                         # one worker traces, the others wait for the file
    while not os.path.exists(p):
        try: os.mkdir(p+'.lock'); break
        except FileExistsError:
            time.sleep(.5)
            if time.time()-t0 > 200: break
    if os.path.exists(p): return np.load(p)['a'].astype(np.float32), box
    V = np.asarray(V, float)+[0, 0, lift]; T = np.asarray(T); A, B, C = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; E1, E2 = B-A, C-A; N = np.cross(E1, E2); N /= np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]; lo = V.min(0)-.01; hi = V.max(0)+.01; gn = np.array([28, 28, 30]); inv = gn/(hi-lo); L = [[] for _ in range(int(gn.prod()))]
    a = np.clip(((np.minimum(np.minimum(A, B), C)-lo)*inv-1e-6).astype(int), 0, gn-1); b = np.clip(((np.maximum(np.maximum(A, B), C)-lo)*inv+1e-6).astype(int), 0, gn-1)
    for i in range(len(T)):
        for x in range(a[i, 0], b[i, 0]+1):
            for y in range(a[i, 1], b[i, 1]+1):
                for z in range(a[i, 2], b[i, 2]+1): L[(x*gn[1]+y)*gn[2]+z].append(i)
    cell = np.r_[0, np.cumsum([len(q) for q in L])]; G = np.array([i for q in L for i in q]); e = math.radians(el); sd = np.array([math.cos(e), 0, -math.sin(e)]); x0, y0, x1, y1 = box; W, H = int((x1-x0)/res), int((y1-y0)/res)
    q = run(n, sd, A, E1, E2, N, np.asarray(ior, float), np.asarray(tint, float), cell, G, gn, lo, inv, x0, y0, res, H, W, hi[2]+.5, .012).sum(0)/(n/3/(W*H)); m = free(sd, A, E1, E2, cell, G, gn, lo, inv, x0, y0, res, H, W)
    import cv2
    q = .55*cv2.GaussianBlur(q, (0, 0), .9)+.45*cv2.GaussianBlur(q, (0, 0), 1.8); r = q+cv2.GaussianBlur(m, (0, 0), 1.2)[..., None]; np.savez(p[:-4]+'.tmp.npz', a=r.astype(np.float16)); os.rename(p[:-4]+'.tmp.npz', p); os.path.isdir(p+'.lock') and os.rmdir(p+'.lock'); return r, box

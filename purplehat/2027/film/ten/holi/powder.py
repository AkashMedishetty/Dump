"""Gulal. A small gas solver (FFT projection) carries some million grains that push it in return: the cloud rolls up by itself, hits solids, sticks to them. Then the grains are drawn one by one,
sorted along the sun (self-shadow, sharp) and along the lens (opacity), so there is no volume noise and no step count: 1 to 3 seconds a frame. 1 unit = 1 cm, seconds.
sim(name, spec) -> Cloud (cached in /opt/phe/cache/holi); Cloud.at(time) -> positions; draw(...) -> layers in front of and behind a depth, and the shadow for the set."""
import os, math, json, hashlib, numpy as np, numba as nb, scipy.fft as sf
CACHE = os.environ.get('PHE', '/opt/phe')+'/cache/holi'; J = nb.njit(fastmath=True, cache=True); JP = nb.njit(fastmath=True, cache=True, parallel=True)

# ------------------------------------------------------------------ gas
@JP
def advect(U, k):
    """Semi-Lagrangian, periodic. U: (3, nx, ny, nz) in cells a second; k: seconds."""
    _, nx, ny, nz = U.shape; O = np.empty_like(U)
    for i in nb.prange(nx):
        for j in range(ny):
            for l in range(nz):
                x, y, z = i-k*U[0, i, j, l], j-k*U[1, i, j, l], l-k*U[2, i, j, l]; a, b, c = math.floor(x), math.floor(y), math.floor(z); u, v, w = x-a, y-b, z-c; a = int(a) % nx; b = int(b) % ny; c = int(c) % nz; a1, b1, c1 = (a+1) % nx, (b+1) % ny, (c+1) % nz
                for q in range(3): O[q, i, j, l] = (1-u)*((1-v)*((1-w)*U[q, a, b, c]+w*U[q, a, b, c1])+v*((1-w)*U[q, a, b1, c]+w*U[q, a, b1, c1]))+u*((1-v)*((1-w)*U[q, a1, b, c]+w*U[q, a1, b, c1])+v*((1-w)*U[q, a1, b1, c]+w*U[q, a1, b1, c1]))
    return O
def project(U, K):
    kx, ky, kz, k2, damp = K; H = [sf.rfftn(U[q], workers=-1) for q in range(3)]; D = (kx*H[0]+ky*H[1]+kz*H[2])/k2
    for q, k in enumerate((kx, ky, kz)): U[q] = sf.irfftn((H[q]-k*D)*damp, U[q].shape, workers=-1)
    return U
@JP
def curl_push(U, e):
    """Vorticity confinement: keeps the small rolls alive."""
    _, nx, ny, nz = U.shape; W = np.zeros((4, nx, ny, nz), np.float32)
    for i in nb.prange(1, nx-1):
        for j in range(1, ny-1):
            for l in range(1, nz-1):
                a = .5*(U[2, i, j+1, l]-U[2, i, j-1, l]-U[1, i, j, l+1]+U[1, i, j, l-1]); b = .5*(U[0, i, j, l+1]-U[0, i, j, l-1]-U[2, i+1, j, l]+U[2, i-1, j, l]); c = .5*(U[1, i+1, j, l]-U[1, i-1, j, l]-U[0, i, j+1, l]+U[0, i, j-1, l]); W[0, i, j, l] = a; W[1, i, j, l] = b; W[2, i, j, l] = c; W[3, i, j, l] = math.sqrt(a*a+b*b+c*c)
    for i in nb.prange(2, nx-2):
        for j in range(2, ny-2):
            for l in range(2, nz-2):
                x, y, z = W[3, i+1, j, l]-W[3, i-1, j, l], W[3, i, j+1, l]-W[3, i, j-1, l], W[3, i, j, l+1]-W[3, i, j, l-1]; n = math.sqrt(x*x+y*y+z*z)+1e-3; x /= n; y /= n; z /= n; a, b, c = W[0, i, j, l], W[1, i, j, l], W[2, i, j, l]
                U[0, i, j, l] += e*(y*c-z*b); U[1, i, j, l] += e*(z*a-x*c); U[2, i, j, l] += e*(x*b-y*a)
@JP
def grains(P, V, S, U, SD, lo, h, dt, TA, g, load, stick, bounce, M, seed, now):
    """One step of all grains in the gas; returns the momentum they leave behind through M (one grid a thread)."""
    n = len(P); nt = M.shape[0]; _, nx, ny, nz = U.shape; M[:] = 0
    for t in nb.prange(nt):
        np.random.seed(seed+t)
        for i in range(n*t//nt, n*(t+1)//nt):
            if S[i] >= 0: continue
            e = math.exp(-dt/TA[i])
            x, y, z = (P[i, 0]-lo[0])/h, (P[i, 1]-lo[1])/h, (P[i, 2]-lo[2])/h
            if not (1 < x < nx-3 and 1 < y < ny-3 and 1 < z < nz-3): S[i] = 1e6; continue
            a, b, c = int(x), int(y), int(z); u, v, w = x-a, y-b, z-c; W = ((1-u)*(1-v)*(1-w), (1-u)*(1-v)*w, (1-u)*v*(1-w), (1-u)*v*w, u*(1-v)*(1-w), u*(1-v)*w, u*v*(1-w), u*v*w)
            for q in range(3):
                G = U[q]; s = W[0]*G[a, b, c]+W[1]*G[a, b, c+1]+W[2]*G[a, b+1, c]+W[3]*G[a, b+1, c+1]+W[4]*G[a+1, b, c]+W[5]*G[a+1, b, c+1]+W[6]*G[a+1, b+1, c]+W[7]*G[a+1, b+1, c+1]; s *= h; o = V[i, q]; d = s+(o-s)*e; m = (o-d)*load/h; V[i, q] = d+g[q]*dt; R = M[t, q]
                R[a, b, c] += W[0]*m; R[a, b, c+1] += W[1]*m; R[a, b+1, c] += W[2]*m; R[a, b+1, c+1] += W[3]*m; R[a+1, b, c] += W[4]*m; R[a+1, b, c+1] += W[5]*m; R[a+1, b+1, c] += W[6]*m; R[a+1, b+1, c+1] += W[7]*m
            for q in range(3): P[i, q] += V[i, q]*dt
            x, y, z = (P[i, 0]-lo[0])/h, (P[i, 1]-lo[1])/h, (P[i, 2]-lo[2])/h
            if not (1 < x < nx-3 and 1 < y < ny-3 and 1 < z < nz-3): S[i] = 1e6; continue
            a, b, c = int(x), int(y), int(z); u, v, w = x-a, y-b, z-c; k = lambda a, b, c: (1-w)*SD[a, b, c]+w*SD[a, b, c+1]
            q0, q1, q2, q3 = k(a, b, c), k(a, b+1, c), k(a+1, b, c), k(a+1, b+1, c); d = (1-u)*((1-v)*q0+v*q1)+u*((1-v)*q2+v*q3)
            if d < 0:
                gx, gy, gz = (1-v)*(q2-q0)+v*(q3-q1), (1-u)*(q1-q0)+u*(q3-q2), (1-u)*(1-v)*(SD[a, b, c+1]-SD[a, b, c])+u*v*(SD[a+1, b+1, c+1]-SD[a+1, b+1, c])+u*(1-v)*(SD[a+1, b, c+1]-SD[a+1, b, c])+(1-u)*v*(SD[a, b+1, c+1]-SD[a, b+1, c]); r = math.sqrt(gx*gx+gy*gy+gz*gz)+1e-6; gx /= r; gy /= r; gz /= r
                P[i, 0] -= gx*d*1.02; P[i, 1] -= gy*d*1.02; P[i, 2] -= gz*d*1.02; vn = V[i, 0]*gx+V[i, 1]*gy+V[i, 2]*gz
                if vn < 0:
                    if np.random.random() < stick: S[i] = now; V[i] = 0; continue
                    j = bounce*(.4+1.2*np.random.random()); V[i, 0] = (V[i, 0]-vn*gx)*.9-j*vn*gx; V[i, 1] = (V[i, 1]-vn*gy)*.9-j*vn*gy; V[i, 2] = (V[i, 2]-vn*gz)*.9-j*vn*gz

# ------------------------------------------------------------------ a throw
def sdf(solids, X, Y, Z):
    """solids: plane (point, normal) · sphere (c, r) · capsule (a, b, r) · box (c, half, round)"""
    d = np.full(X.shape, 1e3, np.float32); P = np.stack([X, Y, Z], -1)
    for k, *a in solids:
        if k == 'plane': e = ((P-np.array(a[0]))*np.array(a[1])).sum(-1)
        elif k == 'sphere': e = np.linalg.norm(P-np.array(a[0]), axis=-1)-a[1]
        elif k == 'capsule': A, B = map(np.array, a[:2]); t = np.clip(((P-A)*(B-A)).sum(-1)/((B-A)**2).sum(), 0, 1); e = np.linalg.norm(P-A-t[..., None]*(B-A), axis=-1)-a[2]
        elif k == 'box': q = np.abs(P-np.array(a[0]))-np.array(a[1])+a[2]; e = np.linalg.norm(np.maximum(q, 0), axis=-1)+np.minimum(q.max(-1), 0)-a[2]
        d = np.minimum(d, e)
    return d.astype(np.float32)
def throw(n, at, r, v, col, rng, spread=.10, stretch=(1, 1, 1), clumps=26, spin=0., t=0.):
    """A handful: clumps of powder of radius r round `at`, flying with v. Its front is dense, its tail loose and slower."""
    at, v = np.array(at, float), np.array(v, float); d = v/max(np.linalg.norm(v), 1e-6); c = rng.normal(0, .52, (clumps, 3)); c /= np.maximum(np.linalg.norm(c, axis=1)/.85, 1)[:, None]; w = rng.uniform(.3, 1., clumps)**1.5; k = rng.choice(clumps, n, p=w/w.sum()); s_ = rng.normal(0, 1, (n, 3)); s_ /= np.linalg.norm(s_, axis=1)[:, None]; q = c[k]+s_*(.16+.30*w[k])[:, None]*rng.random((n, 1))**.36; tail = rng.random(clumps)[k]**2.*1.1+rng.random(n)**6*1.6; a = q@d; q = q-d*tail[:, None]*.9*(1+.3*np.abs(a))[:, None]
    P = at+q*r*np.array(stretch); vk = rng.normal(0, 1, (clumps, 3))*np.linalg.norm(v)*spread; V = v*(1-.24*tail)[:, None]+vk[k]+rng.normal(0, 1, (n, 3))*np.linalg.norm(v)*spread*.22+np.cross(np.broadcast_to(d, q.shape), q)*spin; return P.astype(np.float32), V.astype(np.float32), np.full(n, col, np.uint8), np.full(n, t, np.float32)
class Cloud:
    def __init__(s, d):
        m = json.load(open(d+'/m.json')); s.d, s.dt, s.n, s.lo, s.k = d, m['dt'], m['n'], np.float32(m['lo']), np.float32(m['k']); s.col, s.S = np.load(d+'/col.npy'), np.load(d+'/S.npy'); s.c = {}
    def _s(s, i):
        i = min(max(i, 0), s.n-1)
        if i not in s.c:
            if len(s.c) > 3: s.c.pop(next(iter(s.c)))
            s.c[i] = np.load(s.d+'/%04d.npy' % i).astype(np.float32)*s.k+s.lo
        return s.c[i]
    def at(s, t):
        """Where every grain is at time t (seconds of the throw); those that stick or have gone lie outside: use live(t)."""
        i = t/s.dt; a = int(math.floor(i)); u = np.float32(i-a); return s._s(a) if u < 1e-4 else s._s(a)*(1-u)+s._s(a+1)*u
    def live(s, t): return s.S < 0 if t is None else (s.S < 0) | (s.S > t)
def sim(name, make, lo, hi, T, solids=(), n=128, dt=.002, every=2, tau=.0075, wide=.7, rough=85., g=(0, 0, -981), load=2.2, stick=.35, bounce=.18, swirl=12., drift=(0, 0, 0), seed=1, ver=1):
    """make(rng) -> list of throws. lo, hi: the box in cm; n: cells along its longest side; T: seconds; every: steps from one stored picture to the next."""
    d = '%s/%s-%d' % (CACHE, name, ver)
    if os.path.exists(d+'/m.json'): return Cloud(d)
    import time; t0 = time.time(); os.makedirs(d, exist_ok=True); rng = np.random.default_rng(seed); lo, hi = np.array(lo, float), np.array(hi, float); h = (hi-lo).max()/n; N = tuple(sf.next_fast_len(int(round(x/h)), True) for x in hi-lo); hi = lo+np.array(N)*h
    B = make(rng); P, V, C, T0 = (np.concatenate(x) for x in zip(*B)); o = rng.permutation(len(P)); P, V, C, T0 = P[o], V[o], C[o], T0[o]; TA = (tau*np.exp(rng.normal(0, 1, len(P))*wide)).astype(np.float32); S = np.full(len(P), -1., np.float32); wait = T0 > 0; S[wait] = 1e5
    U = np.zeros((3,)+N, np.float32); X = np.meshgrid(*[lo[i]+np.arange(N[i])*h for i in range(3)], indexing='ij'); SD = sdf(solids, *X) if solids else np.full(N, 1e3, np.float32); solid = SD < 0
    for q in range(3): U[q] = drift[q]/h
    if rough:
        from scipy.ndimage import gaussian_filter as gf
        for sg, am in ((1.6, .5), (3.5, .8), (8, 1.)): W = gf(rng.normal(0, 1, (3,)+N).astype(np.float32), (0, sg, sg, sg), mode='wrap'); U += W/W.std()*rough*am/h
    kx, ky, kz = (2*np.pi*sf.fftfreq(N[0])[:, None, None], 2*np.pi*sf.fftfreq(N[1])[None, :, None], 2*np.pi*sf.rfftfreq(N[2])[None, None, :]); k2 = kx*kx+ky*ky+kz*kz; k2[0, 0, 0] = 1; K = [np.float32(x) for x in (kx, ky, kz, k2, np.exp(-k2*.006))]; nt = nb.get_num_threads(); M = np.zeros((nt, 3)+N, np.float32); steps = int(round(T/dt)); k = (hi-lo)/65535.; mass = load*2.2e6/len(P)*.004
    for i in range(steps+1):
        if i % every == 0: np.save(d+'/%04d.npy' % (i//every), np.clip((P-lo)/k, 0, 65535).astype(np.uint16))
        now = i*dt
        if wait.any(): go = wait & (T0 <= now); S[go] = -1.; wait &= ~go
        U = advect(U, dt); grains(P, V, S, U, SD, lo, h, dt, TA, np.array(g, float), mass, stick, bounce, M, seed*1000+i*16, now); W = M.sum(0)
        U += W/(1+0*W); curl_push(U, swirl*dt*10); U[:, solid] = 0; U = project(U, K); U[:, solid] = 0; np.clip(U, -1500/h, 1500/h, U)
    S[S == 1e5] = 1e6; np.save(d+'/col.npy', C); np.save(d+'/S.npy', S); json.dump(dict(dt=dt*every, n=steps//every+1, lo=lo.tolist(), k=k.tolist(), h=h), open(d+'/m.json', 'w')); print(name, N, len(P), 'grains, %.0f s' % (time.time()-t0), flush=True); return Cloud(d)

# ------------------------------------------------------------------ drawing
@J
def order(z, bins=65536):
    """Counting sort, near first."""
    a, b = z.min(), z.max(); k = (bins-1)/max(b-a, 1e-6); c = np.zeros(bins+1, np.int64); q = np.empty(len(z), np.int32)
    for i in range(len(z)): q[i] = int((z[i]-a)*k); c[q[i]+1] += 1
    for i in range(bins): c[i+1] += c[i]
    o = np.empty(len(z), np.int32)
    for i in range(len(z)): o[c[q[i]]] = i; c[q[i]] += 1
    return o
@J
def sunlight(x, y, o, r, tau, I, L):
    """Walks away from the sun: every grain reads how much light is left and takes its part. I: optical depth, L: what each one read."""
    h, w = I.shape
    for i in o:
        a, b = int(x[i]), int(y[i]); R = int(r[i])
        if a < 1 or b < 1 or a >= w-2 or b >= h-2: L[i] = 0; continue
        u, v = x[i]-a, y[i]-b; L[i] = (1-v)*((1-u)*I[b, a]+u*I[b, a+1])+v*((1-u)*I[b+1, a]+u*I[b+1, a+1]); s = r[i]
        for j in range(max(b-R, 0), min(b+R+2, h)):
            for k in range(max(a-R, 0), min(a+R+2, w)):
                d = 1-((k-x[i])**2+(j-y[i])**2)/((s+1)*(s+1))
                if d > 0: I[j, k] += tau[i]*d*d
@J
def lens(x, y, z, o, r, al, C, A, T, B, TB, split):
    """Near to far. A, T: light and what is still open in front of `split`; B, TB: behind it."""
    h, w = T.shape
    for i in o:
        R = r[i]; a0, a1, b0, b1 = max(int(math.ceil(x[i]-R)), 0), min(int(x[i]+R)+1, w), max(int(math.ceil(y[i]-R)), 0), min(int(y[i]+R)+1, h)
        if a0 >= a1 or b0 >= b1: continue
        f = z[i] < split; Q, S = (A, T) if f else (B, TB); c0, c1, c2 = C[i, 0], C[i, 1], C[i, 2]; k = 1/(R*R)
        for j in range(b0, b1):
            for l in range(a0, a1):
                d = 1-((l-x[i])**2+(j-y[i])**2)*k
                if d <= 0: continue
                t = S[j, l]
                if t < .002: continue
                e = al[i]*d; e = e if e < 1 else 1.; e *= t; Q[j, l, 0] += e*c0; Q[j, l, 1] += e*c1; Q[j, l, 2] += e*c2; S[j, l] = t-e
@J
def density(P, m, lo, k, G):
    n0, n1, n2 = G.shape
    for i in range(len(P)):
        a, b, c = int((P[i, 0]-lo[0])*k), int((P[i, 1]-lo[1])*k), int((P[i, 2]-lo[2])*k)
        if 0 <= a < n0 and 0 <= b < n1 and 0 <= c < n2: G[a, b, c] += m[i]
def draw(P0, P1, col, PAL, view0, view1, focal, w, h, sun, split=1e9, body=1., soft=.24, fine=.03, sun_=(1., .93, .82), sky=(.20, .29, .60), power=1.95, amb=.80, near=6., light=900, seed=5, mass=None, ref=2.6e6, clump=.55, cap=.10):
    """P0, P1: the grains when the shutter opens and closes; view: 4 x 4 world to lens (x right, y up, z towards the viewer); focal in pixels of a picture w x h.
    body: how thick the powder is; soft: radius in cm of the dust round a grain; fine: of the bare grain. Returns (front rgb, front open, back rgb, back open), (shadow, its frame)."""
    rng = np.random.default_rng(seed); n = len(P0); u = rng.random((n, 1), np.float32); P = P0*(1-u)+P1*u; g = rng.random(n, np.float32); bare = g < .30; rad = np.where(bare, fine*(1+2*g/.30), soft*(.45+1.1*rng.random(n, np.float32)**2)).astype(np.float32); m = np.where(bare, .5, 1.).astype(np.float32)
    if mass is not None: m = m*mass
    from scipy.ndimage import gaussian_filter as gf                                      # where a cloud thins out its grains become haze; white (1) is never bare: single white grains are snow
    q3 = P[::50]; a3 = np.percentile(q3, 1, axis=0); k3 = 110/max((np.percentile(q3, 99, axis=0)-a3).max(), 1.); G3 = np.zeros(tuple(int(v)+3 for v in (np.percentile(q3, 99, axis=0)-a3)*k3), np.float32); density(P, m, a3-1/k3, k3, G3); i4 = np.clip(((P-a3)*k3+1).astype(np.int32), 0, np.array(G3.shape)-1); thin_ = np.clip(1-gf(G3, 1.1)[i4[:, 0], i4[:, 1], i4[:, 2]]*body*5.2e5/ref*.010*k3*k3/.45, 0, 1); w1 = col == 1; bare = bare & ~w1 & (thin_ < .5); rad = np.where(bare, rad, np.maximum(rad, soft*.55)*(1+np.where(w1, 1.9, .9)*thin_)*np.where(w1, 1.15, 1.)).astype(np.float32); m = np.where(bare, .5, np.maximum(m, .75)).astype(np.float32) if mass is None else m
    m = m*np.where(w1, 1-.98*np.clip((thin_-.45)/.45, 0, 1)**.7, 1.).astype(np.float32)
    veil = (g > .80) & ~bare; nv = int(veil.sum()); rad[veil] *= 4.; m[veil] *= .55; P[veil] += rng.normal(0, soft*2.4, (nv, 3)).astype(np.float32)
    # sun
    d = np.array(sun, float); d /= np.linalg.norm(d); a = np.cross(d, (0, 0, 1.) if abs(d[2]) < .9 else (1., 0, 0)); a /= np.linalg.norm(a); b = np.cross(d, a); F = np.float32([a, b, d]); q = P@F.T; lo, hi = np.percentile(q[::50], (.2, 99.8), axis=0); mid = (lo+hi)/2; size = max((hi-lo)[:2].max()*1.12, 1.); s = light/size; x, y = (q[:, 0]-mid[0])*s+light/2, (q[:, 1]-mid[1])*s+light/2; I = np.zeros((light, light), np.float32); L = np.empty(n, np.float32); rl = np.clip(rad*s, .7, 9.); area = 1.05*(rl+1)**2/s**2; k0 = body*5.2e5/ref*.010
    sunlight(x, y, order(q[:, 2]), rl, (k0*m/area).astype(np.float32), I, L)
    # sky: how much powder lies round a grain
    lo3, hi3 = np.percentile(P[::50], (.1, 99.9), axis=0); k = 72/max((hi3-lo3).max(), 1.); G = np.zeros(tuple(int(v)+3 for v in (hi3-lo3)*k), np.float32); density(P, m, lo3-1/k, k, G)
    from scipy.ndimage import gaussian_filter as gf
    D = (gf(G, 1.)*.9+gf(G, 2.6)*.9)*k0*k*k*1.5; i3 = np.clip(((P-lo3)*k+1).astype(np.int32), 0, np.array(G.shape)-1); occ = np.exp(-.55*D[i3[:, 0], i3[:, 1], i3[:, 2]]); N_ = np.gradient(gf(G, 1.5)); lam = sum(N_[q][i3[:, 0], i3[:, 1], i3[:, 2]]*float(d[q]) for q in range(3))/np.maximum(np.sqrt(sum(N_[q][i3[:, 0], i3[:, 1], i3[:, 2]]**2 for q in range(3))), 1e-6); lam = (.42+.68*np.clip(lam*.75+.25, 0, 1)).astype(np.float32)[:, None]
    c = PAL[col]; t1, t2 = np.exp(-L)[:, None], np.exp(-.22*L)[:, None]; S_, K_ = np.float32(sun_)*power, np.float32(sky)*amb; deep = c**1.45
    C = c*S_*t1*lam*1.12+deep*S_*t2*.08+(c*.6+deep*.4)*K_*(.10+.90*occ)[:, None]; C *= (1+clump*(rng.random((n, 1), np.float32)-.5)*np.where(bare, 1.6, .5)[:, None])
    # lens: the grain is drawn where it is on the glass at its own moment
    def pj(M, Q): M = np.float32(M); R = Q@M[:3, :3].T+M[:3, 3]; return R
    V = pj(view0, P)*(1-u)+pj(view1, P)*u; z = -V[:, 2]; ok = z > near; V, z, C, rad, m = V[ok], z[ok], C[ok], rad[ok], m[ok]; f = focal/z; X, Y = V[:, 0]*f+w/2-.5, h/2-V[:, 1]*f-.5; rp = rad*f; r = np.where(bare[ok], np.clip(rp, .75*w/1080+.25, 1.7*w/1080+.35), np.clip(rp, .75*w/1080+.25, .055*w)); fade = np.clip((z-near)/(near*3), 0, 1)**1.5; al = (k0*m/(1.57*np.maximum(rp, .3)**2/f**2)*(np.maximum(rp, .3)/r)**2*fade); al = np.where(bare[ok], np.minimum(al, .42), np.minimum(al, cap*np.where(col[ok] == 1, .6, 1))).astype(np.float32)
    A, B = np.zeros((h, w, 3), np.float32), np.zeros((h, w, 3), np.float32); T, TB = np.ones((h, w), np.float32), np.ones((h, w), np.float32); len(z) and lens(X.astype(np.float32), Y.astype(np.float32), z, order(z) if len(z) else None, r.astype(np.float32), 1-np.exp(-al), C.astype(np.float32), A, T, B, TB, split)
    return (A, T, B, TB), (I, F, mid, size)

"""Gaussian splats on the processor: millions of small soft ellipsoids, each with place, shape, colour and opacity, sorted by distance and laid over each other. Movement blur and depth of field are worked out exactly in every splat
(the blur of a Gaussian is a Gaussian), so one look per picture is enough, however fast it moves.
World as in film.py: metres, the phone at 0, 0, 0, looking along +y, z up. All colours are light (hdr.py)."""
import math, numpy as np, cv2
from numba import njit
@njit(fastmath=True, cache=True)
def order(z, n, bins=1 << 16):
    """Numbers of the splats from far to near (sorted into bins of 1 / distance)."""
    lo, hi = 1e30, 0.
    for i in range(n):
        if z[i] > 0:
            w = 1./z[i]
            if w < lo: lo = w
            if w > hi: hi = w
    C = np.zeros(bins+1, np.int64); k = (bins-1)/max(1e-12, hi-lo); m = 0
    for i in range(n):
        if z[i] > 0: C[int((1./z[i]-lo)*k)+1] += 1; m += 1
    for b in range(bins): C[b+1] += C[b]
    O = np.empty(m, np.int32)
    for i in range(n):
        if z[i] > 0: b = int((1./z[i]-lo)*k); O[C[b]] = i; C[b] += 1
    return O
@njit(fastmath=True, cache=True)
def project(P0, P1, U, V, fx, cx, cy, W, H, focus, lens, aa, Q, Z):
    """Every splat in the picture. P0, P1: place when the shutter opens and closes, as the lens sees it (right, ahead, up); U, V: its two edges, seen the same way (one sigma each); focus: distance that is sharp, lens: size of the blur; aa: sigma of the pixel itself.
    Q: x, y, inverse covariance a, b, c, loss of opacity by blur, sigma x, sigma y; Z: distance (0: not seen)."""
    for i in range(P0.shape[0]):
        Z[i] = 0.; d = .5*(P0[i, 1]+P1[i, 1])
        if d < .05: continue
        a, b = .5*(P0[i, 0]+P1[i, 0]), .5*(P0[i, 2]+P1[i, 2]); w = fx/d; X = cx+a*w; Y = cy-b*w
        if X < -300 or Y < -300 or X > W+300 or Y > H+300: continue
        sx, sy = a/d, b/d; ux, uy = (U[i, 0]-sx*U[i, 1])*w, -(U[i, 2]-sy*U[i, 1])*w; vx, vy = (V[i, 0]-sx*V[i, 1])*w, -(V[i, 2]-sy*V[i, 1])*w
        A = ux*ux+vx*vx; B = ux*uy+vx*vy; C = uy*uy+vy*vy; q = A+C
        if q < 1e-12: continue
        e0 = max(0., A*C-B*B); r = lens*abs(1./focus-1./d)*fx; a2 = aa*aa; e0 += a2*(A+C)+a2*a2; c2 = r*r+a2; A += c2; C += c2; mx = (P1[i, 0]-P0[i, 0]-sx*(P1[i, 1]-P0[i, 1]))*w; my = -(P1[i, 2]-P0[i, 2]-sy*(P1[i, 1]-P0[i, 1]))*w; q = math.sqrt(mx*mx+my*my)
        if q > 420: mx *= 420/q; my *= 420/q
        A += mx*mx/9.; B += mx*my/9.; C += my*my/9.; e = A*C-B*B
        if e < 1e-12: continue
        Q[i, 0] = X; Q[i, 1] = Y; Q[i, 2] = C/e; Q[i, 3] = -B/e; Q[i, 4] = A/e; Q[i, 5] = math.sqrt(min(1., e0/e)); Q[i, 6] = math.sqrt(A); Q[i, 7] = math.sqrt(C); Z[i] = d
@njit(fastmath=True, cache=True)
def front(sel, Q, Z, D):
    """How far the nearest surface is in every point (D, starts at 1e9). Every splat fills the points its core covers."""
    H, W = D.shape
    for j in range(sel.shape[0]):
        i = sel[j]; d = Z[i]
        if d <= 0: continue
        X, Y = Q[i, 0], Q[i, 1]; r = .75; x0, x1, y0, y1 = max(0, int(math.ceil(X-r))), min(W-1, int(math.floor(X+r))), max(0, int(math.ceil(Y-r))), min(H-1, int(math.floor(Y+r)))
        for y in range(y0, y1+1):
            for x in range(x0, x1+1):
                if d < D[y, x]: D[y, x] = d
@njit(fastmath=True, cache=True)
def surface(sel, Q, Z, C, a, D, Dp, eps, B, cut):
    """A closed surface of splats: every point is the weighted mean of what lies on it. B: light x 3, opacity, weight. Nothing shines through, no pattern, no sorting. The weight is a soft hump that ends at cut (sigmas squared).
    Where the picture is far out of focus the splats are large and lie on each other many times over: there a part of them is enough."""
    H, W = D.shape; ic = np.float32(1./cut); m = np.float32(math.sqrt(cut)); one = np.float32(1.); L = np.empty_like(D)
    for y in range(H):
        for x in range(W): L[y, x] = min(D[y, x], Dp[y, x])
    for j in range(sel.shape[0]):
        i = sel[j]; d = Z[i]
        if d <= 0: continue
        w0 = Q[i, 5]; q = Q[i, 6]*Q[i, 7]
        if q > 22.:
            k = 22./q; h = (i*0.6180339887498949) % 1.
            if h > k: continue
            w0 = w0/k
        X, Y, qa, qb, qc = Q[i, 0], Q[i, 1], Q[i, 2]*ic, Q[i, 3]*ic, Q[i, 4]*ic; ry = m*Q[i, 7]; rx = m*Q[i, 6]; y0, y1 = max(0, int(math.ceil(Y-ry))), min(H-1, int(Y+ry)); X0, X1 = max(0, int(math.ceil(X-rx))), min(W-1, int(X+rx)); al = a[i]*w0; c0, c1, c2 = np.float32(C[i, 0]*al), np.float32(C[i, 1]*al), np.float32(C[i, 2]*al); al = np.float32(al); w0 = np.float32(w0); lim = np.float32(d*(1-eps)); iq = one/qa
        for y in range(y0, y1+1):
            dy = np.float32(y-Y); b = qb*dy*iq; r2 = b*b-(qc*dy*dy-one)*iq
            if r2 <= 0: continue
            r = math.sqrt(r2); xm = X-b; x0, x1 = max(X0, int(math.ceil(xm-r))), min(X1, int(math.floor(xm+r)))
            for x in range(x0, x1+1):
                if lim > L[y, x]: continue
                dx = np.float32(x-xm); g = (r2-dx*dx)*qa; g = g*g
                B[y, x, 0] += c0*g; B[y, x, 1] += c1*g; B[y, x, 2] += c2*g; B[y, x, 3] += al*g; B[y, x, 4] += w0*g
@njit(fastmath=True, cache=True)
def lay(B, F, A, full):
    """The surface B over F (light) and A (what is still seen of the ground). full: weight of a closed surface."""
    H, W = F.shape[:2]
    for y in range(H):
        for x in range(W):
            w = B[y, x, 4]
            if w < 1e-4: continue
            q = 1./w; k = min(1., w/(.55*full)); al = B[y, x, 3]*q*k; q *= k; F[y, x, 0] = F[y, x, 0]*(1-al)+B[y, x, 0]*q; F[y, x, 1] = F[y, x, 1]*(1-al)+B[y, x, 1]*q; F[y, x, 2] = F[y, x, 2]*(1-al)+B[y, x, 2]*q; A[y, x] *= 1-al
@njit(fastmath=True, cache=True)
def blend(O, Q, Z, C, a, F, A, D, hard):
    """Free splats, far to near, over F (light) and A; hidden by the surface D. hard: 0 soft Gaussians, 1 discs with a firm edge."""
    H, W = F.shape[:2]
    for j in range(O.shape[0]):
        i = O[j]; X, Y, qa, qb, qc = Q[i, 0], Q[i, 1], Q[i, 2], Q[i, 3], Q[i, 4]; op = a[i]*Q[i, 5]; d = Z[i]
        if op < .002: continue
        rx, ry = 3.*Q[i, 6], 3.*Q[i, 7]; x0, x1, y0, y1 = max(0, int(math.ceil(X-rx))), min(W-1, int(X+rx)), max(0, int(math.ceil(Y-ry))), min(H-1, int(Y+ry)); c0, c1, c2 = C[i, 0], C[i, 1], C[i, 2]
        for y in range(y0, y1+1):
            dy = y-Y; b = qb*dy; c = qc*dy*dy
            for x in range(x0, x1+1):
                if d > D[y, x]: continue
                dx = x-X; e = (qa*dx+2*b)*dx+c
                if e < 9.: g = math.exp(-.5*e) if hard <= 0 else math.exp(-.5*(e*(1-hard)+hard*e*e*.42)); g *= op; k = 1-g; F[y, x, 0] = F[y, x, 0]*k+c0*g; F[y, x, 1] = F[y, x, 1]*k+c1*g; F[y, x, 2] = F[y, x, 2]*k+c2*g; A[y, x] *= k
@njit(fastmath=True, cache=True)
def place(P, L, u, v, F0, F1, k, S0, S1, f, M, o, out):
    """Every splat where it was at a moment between two pictures of the clip, as the lens (M: right, ahead, up as columns; o: place) sees it. F0, F1: tracks of the nearest layer on a grid of half the size, S0, S1: even motion of all that stands still."""
    h, w = F0.shape[:2]; j = 1-k
    for i in range(P.shape[0]):
        x, y = u[i], v[i]; Z = P[i, 1]
        if L[i] < 2:
            a = min(max(x*.5, 0.), w-1.001); b = min(max(y*.5, 0.), h-1.001); iu, iv = int(a), int(b); a -= iu; b -= iv; q0, q1, q2, q3 = (1-a)*(1-b), a*(1-b), (1-a)*b, a*b
            mx = (F0[iv, iu, 0]*q0+F0[iv, iu+1, 0]*q1+F0[iv+1, iu, 0]*q2+F0[iv+1, iu+1, 0]*q3)*j+(F1[iv, iu, 0]*q0+F1[iv, iu+1, 0]*q1+F1[iv+1, iu, 0]*q2+F1[iv+1, iu+1, 0]*q3)*k; my = (F0[iv, iu, 1]*q0+F0[iv, iu+1, 1]*q1+F0[iv+1, iu, 1]*q2+F0[iv+1, iu+1, 1]*q3)*j+(F1[iv, iu, 1]*q0+F1[iv, iu+1, 1]*q1+F1[iv+1, iu, 1]*q2+F1[iv+1, iu+1, 1]*q3)*k
        else: mx = (x*S0[0, 0]+y*S0[1, 0]+S0[2, 0])*j+(x*S1[0, 0]+y*S1[1, 0]+S1[2, 0])*k; my = (x*S0[0, 1]+y*S0[1, 1]+S0[2, 1])*j+(x*S1[0, 1]+y*S1[1, 1]+S1[2, 1])*k
        X, Y, W = P[i, 0]+mx/f*Z-o[0], Z-o[1], P[i, 2]-my/f*Z-o[2]
        for c in range(3): out[i, c] = X*M[0, c]+Y*M[1, c]+W*M[2, c]
FULL = 2*math.pi*.62**2*.60
class Picture:
    """One picture being drawn: H x W, light. First the surfaces, from far to near, each with solid(); then the free splats with free()."""
    def __init__(s, H, ground, asp=9/16., wide=1.389, focus=3., lens=0., aa=.36):
        s.H, s.W = H, int(round(H*asp)); s.fx = s.W*wide; s.F = np.zeros((s.H, s.W, 3), np.float32)+np.float32(ground); s.A = np.ones((s.H, s.W), np.float32); s.D = np.full((s.H, s.W), 1e9, np.float32); s.focus, s.lens, s.aa = focus, lens, aa
    def eye(s, P0, P1, U, V, aa=None): Q = np.empty((len(P0), 8), np.float32); Z = np.empty(len(P0), np.float32); project(P0, P1, U, V, s.fx, s.W/2-.5, s.H/2-.5, s.W, s.H, s.focus, s.lens, aa or s.aa, Q, Z); return Q, Z
    def solid(s, Q, Z, C, a, sel, eps=.035, cut=6.0, keep=True, fill=True):
        if not len(sel): return
        D = np.full((s.H, s.W), 1e9, np.float32); front(sel, Q, Z, D); r = 1+2*max(1, int(round(s.H/960.))); k = np.ones((r, r), np.uint8); D = cv2.dilate(cv2.erode(D, k), k)              # small gaps in the surface do not let through what lies behind it
        B = np.zeros((s.H, s.W, 5), np.float32); surface(sel, Q, Z, C, a, D, s.D, eps, B, cut)
        if fill: s.close(B, D)
        lay(B, s.F, s.A, FULL)
        if keep: m = B[..., 3] > .5*FULL; s.D[m] = np.minimum(s.D[m], D[m]*1.0)
    def close(s, B, D):
        """Small holes in a surface are filled from their surroundings."""
        m = np.uint8(B[..., 4] > .56*FULL); r = max(3, int(round(s.H*.0068))); e = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*r+1, 2*r+1))
        if s.H > 1300: r2 = r//2; e2 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*r2+1, 2*r2+1)); m2 = cv2.resize(m, (s.W//2, s.H//2), interpolation=cv2.INTER_NEAREST); h = cv2.resize(cv2.morphologyEx(cv2.copyMakeBorder(m2, r2, r2, r2, r2, cv2.BORDER_REPLICATE), cv2.MORPH_CLOSE, e2)[r2:-r2, r2:-r2], (s.W, s.H), interpolation=cv2.INTER_NEAREST) > m; h &= cv2.resize(cv2.blur(np.float32(m2), (6*r2+1, 6*r2+1)), (s.W, s.H), interpolation=cv2.INTER_NEAREST) > .58
        else: h = cv2.morphologyEx(cv2.copyMakeBorder(m, r, r, r, r, cv2.BORDER_REPLICATE), cv2.MORPH_CLOSE, e)[r:-r, r:-r] > m; h &= cv2.blur(np.float32(m), (6*r+1, 6*r+1)) > .58                 # only true holes: most of the surroundings are there
        if not h.any(): return
        # the colours come from the surroundings, so a small version is enough; the distance is the nearest one around
        k = 4 if s.H > 2200 else 2 if s.H > 1300 else 1; ys, xs = np.nonzero(h); sz = ((s.W+k-1)//k, (s.H+k-1)//k); b = cv2.resize(B, sz, interpolation=cv2.INTER_AREA) if k > 1 else B; r2 = max(1, r//k); g = cv2.blur(cv2.blur(b, (2*r2+1, 2*r2+1)), (r2|1, r2|1)); D2 = D[::k, ::k] if k > 1 else D; dd = cv2.erode(D2, np.ones((2*r2+1, 2*r2+1), np.uint8)); yk, xk = np.minimum(ys//k, g.shape[0]-1), np.minimum(xs//k, g.shape[1]-1)
        if k > 1: fy, fx = np.clip((ys+.5)/k-.5, 0, g.shape[0]-1.001), np.clip((xs+.5)/k-.5, 0, g.shape[1]-1.001); iy, ix = fy.astype(int), fx.astype(int); fy, fx = np.float32(fy-iy)[:, None], np.float32(fx-ix)[:, None]; f = (g[iy, ix]*(1-fx)+g[iy, ix+1]*fx)*(1-fy)+(g[iy+1, ix]*(1-fx)+g[iy+1, ix+1]*fx)*fy
        else: f = g[ys, xs]
        f = f/np.maximum(f[:, 4:5], 1e-6)*FULL; q = B[ys, xs]; m_ = np.minimum(q[:, 4:5]/FULL, 1.); B[ys, xs] = q*m_+f*(1-m_*m_); D[ys, xs] = np.minimum(D[ys, xs], dd[np.minimum(yk, dd.shape[0]-1), np.minimum(xk, dd.shape[1]-1)])
    def free(s, Q, Z, C, a, sel, hard=0.):
        if len(sel): O = order(Z[sel], len(sel)); blend(np.int32(sel)[O], Q, Z, C, a, s.F, s.A, s.D, hard)

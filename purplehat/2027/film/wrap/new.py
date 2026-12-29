"""Six more ways to the next event, all of them one smooth movement:
"tiles" (the picture is a wall of light panels; a wave runs through it and turns every panel to its other side), "prism" (a billboard of three-sided columns turns), "twist" (a square tower with a picture on every side, cut into rings that turn one after the other),
"drum" (pictures of the year on a big wheel run past and it stops at the next event), "liquid" (clear liquid runs together over the picture, the next event is already in it), "kaleido" (the picture folds into a pattern and unfolds as the next one).
Every function: t pictures after the way out began, L its length, H height in points, K looks per picture, A the frozen picture, B_ the next clip (both linear, H high)."""
import math, numpy as np, cv2
from numba import njit
from wrap import pic
from wrap.more import WIDE, ASP, TALL, EYE, J, clamp, smooth, inout, lens
from wrap import more
SQ = math.sqrt
@njit(fastmath=True, cache=True)
def face(Q, U, F, I, k, add, edge, ex, ey, blue):
    """A flat piece on four corners Q, each with its own place U in the picture I (0..1). k: light, add: gloss; edge: width of the lit rim as a share of the piece (0: none), ex, ey: which rims."""
    H, W = F.shape[:2]; th, tw = I.shape[:2]; su = (0., 1., 1., 0.); sv = (0., 0., 1., 1.)
    for h in range(2):
        a, b, c = (0, 1, 2) if h == 0 else (0, 2, 3); wa, wb, wc = Q[a, 2], Q[b, 2], Q[c, 2]
        if wa <= 0 or wb <= 0 or wc <= 0: continue
        xa, ya, xb, yb, xc, yc = Q[a, 0], Q[a, 1], Q[b, 0], Q[b, 1], Q[c, 0], Q[c, 1]; D = (xb-xa)*(yc-ya)-(xc-xa)*(yb-ya)
        if abs(D) < 1e-6: continue
        i = 1./D; X0, X1, Y0, Y1 = max(0, int(math.ceil(min(xa, xb, xc)))), min(W-1, int(max(xa, xb, xc))), max(0, int(math.ceil(min(ya, yb, yc)))), min(H-1, int(max(ya, yb, yc)))
        for y in range(Y0, Y1+1):
            for x in range(X0, X1+1):
                s = ((x-xa)*(yc-ya)-(xc-xa)*(y-ya))*i; t = ((xb-xa)*(y-ya)-(x-xa)*(yb-ya))*i; r = 1.-s-t
                if (s >= 0. and t >= 0. and r > 0.) if h == 0 else (s > 0. and t >= 0. and r >= 0.):
                    w = 1./(r*wa+s*wb+t*wc); u = (r*wa*U[a, 0]+s*wb*U[b, 0]+t*wc*U[c, 0])*w*tw-.5; v = (r*wa*U[a, 1]+s*wb*U[b, 1]+t*wc*U[c, 1])*w*th-.5; u = min(max(u, 0.), tw-1.001); v = min(max(v, 0.), th-1.001); iu, iv = int(u), int(v); p, q = u-iu, v-iv; g = add
                    if edge > 0:
                        a_ = (r*wa*su[a]+s*wb*su[b]+t*wc*su[c])*w; b_ = (r*wa*sv[a]+s*wb*sv[b]+t*wc*sv[c])*w; m = 9.
                        if ex: m = min(m, min(a_, 1-a_)/edge)
                        if ey: m = min(m, min(b_, 1-b_)/edge)
                        e = math.exp(-m*m)
                    else: e = 0.
                    for j in range(3): F[y, x, j] = ((I[iv, iu, j]*(1-p)+I[iv, iu+1, j]*p)*(1-q)+(I[iv+1, iu, j]*(1-p)+I[iv+1, iu+1, j]*p)*q)*k+g+e*blue[j]
def back(H, W, blue, k=1.):
    """What one sees between the pieces: deep blue, lighter in the middle."""
    y, x = np.mgrid[0:H, 0:W].astype(np.float32); r = np.hypot((x/W-.5)*.9, y/H-.5); return np.float32(blue)*(.42-.36*np.clip(r/.7, 0, 1))[..., None]*k
def flat_K(K): return 3*K
def tiles(t, L, H, K, A, B_, blue, hit=(.5, .45), n=9, shut=.46):
    """Light panels: 9 x 16 squares; the wave starts at hit, every panel turns about its upright or its level middle line, whichever lies more across the wave, comes a little forward, and catches the light."""
    W = int(round(H*ASP)); m = n*16//9; F = np.zeros((H, W, 3), np.float32); cx, cy = W/2-.5, H/2-.5; fx = W*WIDE; K1 = flat_K(K); w, h = TALL*ASP, TALL; s = w/n; bg = back(H, W, blue, 1.6); i, j = np.meshgrid(np.arange(n), np.arange(m)); i, j = i.ravel(), j.ravel(); C = np.stack([(i+.5)*s-w/2, h/2-(j+.5)*s], 1); c = np.array([(hit[0]-.5)*w, (.5-hit[1])*h]); d = C-c; r = np.hypot(*d.T)+1e-6; far = max(math.hypot(x-c[0], y-c[1]) for x in (-w/2, w/2) for y in (-h/2, h/2)); side = np.abs(d[:, 0]) >= np.abs(d[:, 1])*.62; a = np.where(side[:, None], np.stack([np.sign(d[:, 0]+1e-9), 0*r], 1), np.stack([0*r, np.sign(d[:, 1]+1e-9)], 1)); ax = np.stack([-a[:, 1], a[:, 0]], 1); T1 = L-.6; du = T1*.46; t0 = (T1-du)*(r/far)**.9
    loc = np.float32([[-1, 1], [1, 1], [1, -1], [-1, -1]])*s/2
    for q in range(K1):
        x = t+((q+.5)/K1-.5)*shut; G = bg.copy(); jx, jy = J(q+1, 2)-.5, J(q+1, 3)-.5; u = np.array([inout((x-b)/du) for b in t0]); th = math.pi*u; pop = np.sin(th); z = -1+.10*pop; o = np.float32([0, 0, .16*math.sin(math.pi*clamp(x/T1))]); order = np.argsort(z, kind='stable')
        for k in order:
            e = ax[k]; co, si = math.cos(th[k]), math.sin(th[k]); al = loc@e; pe = loc-al[:, None]*e; P = np.zeros((4, 3), np.float32); P[:, :2] = C[k]+al[:, None]*e+pe*co; P[:, 2] = z[k]+(pe@a[k])*si*-1; other = co < 0; mir = 2*al[:, None]*e-loc; uv = C[k]+(mir if other else loc); U = np.float32(np.stack([uv[:, 0]/w+.5, .5-uv[:, 1]/h], 1)); Q = np.zeros((4, 3), np.float32); pic.project(P, EYE, o, fx, cx+jx, cy+jy, Q); gl = .5*math.exp(-((abs(th[k]-1.12))/.20)**2)+.35*math.exp(-((abs(th[k]-2.2))/.2)**2); live = pop[k] > .02
            face(Q, U, G, B_ if other else A, 1-.45*pop[k], gl, .045 if live else 0., True, True, np.float32(blue)*(1.5*pop[k]))
        F += G/K1
    return F
def prism(t, L, H, K, A, B_, blue, n=9, tall=True, way=1, shut=.46):
    """Three-sided columns (or beams): a third of a turn, one after the other."""
    W = int(round(H*ASP)); F = np.zeros((H, W, 3), np.float32); cx, cy = W/2-.5, H/2-.5; fx = W*WIDE; K1 = flat_K(K); w, h = TALL*ASP, TALL; n = n if tall else n*16//9; s = (w if tall else h)/n; ri = s/(2*SQ(3)); ra = s/SQ(3); bg = back(H, W, blue, 1.4); T1 = L-.6; du = T1*.56; idx = np.arange(n); t0 = (T1-du)*(idx if way > 0 else n-1-idx)/(n-1.); ONE = np.ones((4, 4, 3), np.float32)
    for q in range(K1):
        x = t+((q+.5)/K1-.5)*shut; G = bg.copy(); jx, jy = J(q+1, 2)-.5, J(q+1, 3)-.5; o = np.float32([0, 0, .13*math.sin(math.pi*clamp(x/T1))]); D = []
        for k in range(n):
            u = inout((x-t0[k])/du); th = way*2*math.pi/3*u; m = (k+.5)*s-(w if tall else h)/2; m = m if tall else -m
            for f in range(3):
                an = th-way*2*math.pi/3*f; c, si = math.cos(an), math.sin(an)                    # face f looks this way: 0 = to the lens
                if c < -.2: continue
                e = np.array([c, -si]); nn = np.array([si, c]); p0 = nn*ri-e*s/2; p1 = nn*ri+e*s/2; z = -1-ri; h2 = (h if tall else w)/2
                if tall: P = np.float32([[m+p0[0], h2, z+p0[1]], [m+p1[0], h2, z+p1[1]], [m+p1[0], -h2, z+p1[1]], [m+p0[0], -h2, z+p0[1]]]); a, b = (m-s/2)/w+.5, (m+s/2)/w+.5; U = np.float32([[a, 0], [b, 0], [b, 1], [a, 1]])
                else: P = np.float32([[-h2, m+p1[0], z+p1[1]], [h2, m+p1[0], z+p1[1]], [h2, m+p0[0], z+p0[1]], [-h2, m+p0[0], z+p0[1]]]); a, b = .5-(m+s/2)/h, .5-(m-s/2)/h; U = np.float32([[0, a], [1, a], [1, b], [0, b]])
                D.append((float(z+nn[1]*ri), P, U, f, c, u))
        for z, P, U, f, c, u in sorted(D, key=lambda d: d[0]):
            Q = np.zeros((4, 3), np.float32); pic.project(P, EYE, o, fx, cx+jx, cy+jy, Q); mv = 0 < u < 1; I = A if f == 0 else (B_ if f == 1 else ONE*np.float32(blue)); face(Q, U, G, I, max(.0, .35+.65*c) if mv or f == 2 else 1., .42*math.exp(-((c-.80)/.07)**2) if mv else 0., .035 if mv else 0., tall, not tall, np.float32(blue)*1.3*math.sin(math.pi*u))
        F += G/K1
    return F
def twist(t, L, H, K, A, B_, blue, n=14, way=1, down=True, shut=.46):
    """A tower with a picture on every side, cut into rings; they turn by a quarter, from the top to the bottom, each a moment later."""
    W = int(round(H*ASP)); F = np.zeros((H, W, 3), np.float32); cx, cy = W/2-.5, H/2-.5; fx = W*WIDE; K1 = flat_K(K); w, h = TALL*ASP, TALL; s = h/n; bg = back(H, W, blue, 1.2); T1 = L-.6; du = T1*.60; idx = np.arange(n); t0 = (T1-du)*(idx if down else n-1-idx)/(n-1.); ONE = np.ones((4, 4, 3), np.float32)
    for q in range(K1):
        x = t+((q+.5)/K1-.5)*shut; G = bg.copy(); jx, jy = J(q+1, 2)-.5, J(q+1, 3)-.5; v = math.sin(math.pi*clamp(x/T1)); o = np.float32([0, 0, .62*v**1.2]); D = []; half = w/2
        for k in range(n):
            u = inout((x-t0[k])/du); th = way*math.pi/2*u; y1, y0 = h/2-k*s, h/2-(k+1)*s
            for f in (0, 1):
                an = th-way*math.pi/2*f; c, si = math.cos(an), math.sin(an)
                if c <= 1e-3: continue
                e = np.array([c, -si]); nn = np.array([si, c]); p0, p1 = nn*half-e*half, nn*half+e*half; z = -1-half; P = np.float32([[p0[0], y1, z+p0[1]], [p1[0], y1, z+p1[1]], [p1[0], y0, z+p1[1]], [p0[0], y0, z+p0[1]]]); D.append((float(z+nn[1]*half), P, np.float32([[0, k/n], [1, k/n], [1, (k+1)/n], [0, (k+1)/n]]), f, c, u, k))
                if 0 < u < 1:                                                                  # what one sees of the lid of a ring that is turned farther than its neighbour
                    pass
        for z, P, U, f, c, u, k in sorted(D, key=lambda d: d[0]):
            Q = np.zeros((4, 3), np.float32); pic.project(P, EYE, o, fx, cx+jx, cy+jy, Q); mv = 0 < u < 1; face(Q, U, G, A if f == 0 else B_, .40+.60*c if mv else 1., .30*math.exp(-((c-.86)/.06)**2) if mv else 0., .05 if mv else 0., False, True, np.float32(blue)*1.2*math.sin(math.pi*u))
        F += G/K1
    return F
def drum(t, L, H, K, A, B_, T, blue, n=3, seed=4, shut=.46):
    """A wheel with pictures of the year on it, one below the other; it starts softly, runs, and stops at the next event. T: small pictures (linear), the largest size."""
    W = int(round(H*ASP)); F = np.zeros((H, W, 3), np.float32); cx, cy = W/2-.5, H/2-.5; fx = W*WIDE; K1 = 5*K; w, h = TALL*ASP, TALL; g = np.random.default_rng(seed); lum = T.mean((1, 2, 3)); ok = np.argsort(np.abs(np.log(lum/np.median(lum))))[:max(n, len(T)//2)]; pi = g.permutation(ok)[:n]; me = float(np.median(lum))*.62; T = {k: np.float32((T[k]*float(np.clip(me/lum[k], .3, 1.5))-me)*.42+me*np.float32([.80, .90, 1.25])) for k in pi}; step = 1.02*h;                       # pictures of about the same brightness, and paler than they are: they rush past without flashing
    R = 2.6*h; T1 = L-.6; bg = back(H, W, blue, .5); m = 10
    for q in range(K1):
        x = t+((q+.5)/K1-.5)*shut; u = clamp(x/T1); e = inout(u)*.72+smooth(u)*.28; pos = e*(n+1); G = bg.copy(); jx, jy = J(q+1, 2)-.5, J(q+1, 3)-.5; v = math.sin(math.pi*u); o = np.float32([.03*v, 0, .30*v]); D = []
        for k in range(n+2):
            a = (k-pos)*step/R
            if abs(a) > 1.1: continue
            D.append((abs(a), a, A if k == 0 else (B_ if k == n+1 else T[pi[k-1]])))
        for _, a, I in sorted(D, key=lambda d: -d[0]):
            for r in range(m):
                a0, a1 = a+(r/m-.5)*h/R, a+((r+1)/m-.5)*h/R; P = np.float32([[-w/2, -R*math.sin(a0), -1-R*(1-math.cos(a0))], [w/2, -R*math.sin(a0), -1-R*(1-math.cos(a0))], [w/2, -R*math.sin(a1), -1-R*(1-math.cos(a1))], [-w/2, -R*math.sin(a1), -1-R*(1-math.cos(a1))]]); Q = np.zeros((4, 3), np.float32); pic.project(P, EYE, o, fx, cx+jx, cy+jy, Q); face(Q, np.float32([[0, r/m], [1, r/m], [1, (r+1)/m], [0, (r+1)/m]]), G, I, max(.15, 1-.9*abs((a0+a1)/2)), 0., 0., False, False, np.float32(blue))
        F += G/K1
    return F
@njit(fastmath=True, cache=True)
def drops(F, A, B, C, rim, k, jx, jy, blue, asp):
    """Clear liquid over A, B inside it. C: middle x, y (heights from the upper left), radius of every drop; rim: width of the round border; k: how much they pull together."""
    H, W = F.shape[:2]; n = C.shape[0]
    for y in range(H):
        for x in range(W):
            px, py = (x+jx+.5)/H, (y+jy+.5)/H; s = 0.; gx = 0.; gy = 0.
            for i in range(n):                                                                         # soft smallest of the distances, and its slope
                if C[i, 2] <= 0: continue
                dx, dy = px-C[i, 0], py-C[i, 1]; r = math.sqrt(dx*dx+dy*dy)+1e-6; e = math.exp(-(r-C[i, 2])/k); s += e; gx += e*dx/r; gy += e*dy/r
            if s < 1e-9: d = 9.
            else: d = -k*math.log(s); g = math.sqrt(gx*gx+gy*gy)+1e-9; gx /= g; gy /= g
            if d > .02:
                for j in range(3): F[y, x, j] += A[y, x, j]
                continue
            if d > 0:                                                                                  # just outside: the picture is pressed aside, a soft shadow
                q = d/.02; o = -.012*(1-q)**2; u = min(max((px+gx*o)*H-.5, 0.), W-1.001); v = min(max((py+gy*o)*H-.5, 0.), H-1.001); iu, iv = int(u), int(v); a, b = u-iu, v-iv; sh = 1-.30*(1-q)**2
                for j in range(3): F[y, x, j] += ((A[iv, iu, j]*(1-a)+A[iv, iu+1, j]*a)*(1-b)+(A[iv+1, iu, j]*(1-a)+A[iv+1, iu+1, j]*a)*b)*sh
                continue
            t = min(1., -d/rim); m = 1-t; sl = m*m*m; nz = math.sqrt(max(0., 1-min(1., m*m*1.02)**2)); nx, ny = gx*m*m, gy*m*m; spec = max(0., (-.55*nx-.62*ny+.56*nz))**38*1.5+max(0., (.62*nx+.58*ny+.53*nz))**30*.7; fr = m**7
            for j in range(3):
                o = -(.115+.012*j)*sl; u = min(max((px+gx*o)*H-.5, 0.), W-1.001); v = min(max((py+gy*o)*H-.5, 0.), H-1.001); iu, iv = int(u), int(v); a, b = u-iu, v-iv; c = (B[iv, iu, j]*(1-a)+B[iv, iu+1, j]*a)*(1-b)+(B[iv+1, iu, j]*(1-a)+B[iv+1, iu+1, j]*a)*b; F[y, x, j] += c*(1-.35*fr)+spec*m+fr*(blue[j]*.8+.22)
def liquid(t, L, H, K, A, B_, blue, hit=(.5, .45), n=9, seed=2, shut=.46):
    """Drops appear round one place, run together and fill the picture."""
    W = int(round(H*ASP)); F = np.zeros((H, W, 3), np.float32); K1 = 2*K; g = np.random.default_rng(seed); A, B_ = [np.float32(cv2.resize(q, (W, H), interpolation=cv2.INTER_AREA)) if q.shape[:2] != (H, W) else np.float32(q) for q in (A, B_)]; T1 = L-.6; c = np.array([hit[0]*ASP, hit[1]]); an = np.sort(g.uniform(0, 2*math.pi, n)); an = np.arange(n)/n*2*math.pi+g.uniform(-.3, .3, n); ra = np.concatenate([[0], g.uniform(.13, .42, n)]); P = c+np.concatenate([[[0, 0]], np.stack([np.cos(an)*.62, np.sin(an)], 1)])*ra[:, None]; late = np.concatenate([[0], .10+.25*ra[1:]/.42]); far = 1.25
    for q in range(K1):
        x = clamp((t+((q+.5)/K1-.5)*shut)/T1); C = np.zeros((n+1, 3), np.float32)
        for i in range(n+1):
            u = clamp((x-late[i]*.55)/(1-late[i]*.55)); r = (.105*smooth(u/.42) if i else .15*smooth(u/.34))+far*max(0., (u-.26)/.74)**3.1; wob = .012*math.sin(9*u+2*i)*(1-u); C[i] = (P[i, 0]+wob, P[i, 1]+.020*math.sin(7*u+i)*(1-u), r if u > 0 else 0)
        drops(F, A, B_, C, .075, .030, J(q+1, 2)-.5, J(q+1, 3)-.5, np.float32(blue), ASP)
    return F/K1
@njit(fastmath=True, cache=True)
def fold(F, A, B, m, mix, rot, zoom, n, jx, jy, ca, cb):
    """Mirrors in a ring: the picture is seen as in a kaleidoscope; m: how much (0: as it is), mix: from A to B, from the middle outwards."""
    H, W = F.shape[:2]; seg = math.pi/n
    for y in range(H):
        for x in range(W):
            px, py = (x+jx+.5)/H-W/H/2, (y+jy+.5)/H-.5; r = math.sqrt(px*px+py*py); an = math.atan2(py, px); q = (an+rot) % (2*seg); q = seg-abs(q-seg); e = min(1., max(0., (mix*1.5-r)/.28)); e = e*e*(3-2*e)
            for w in range(2):
                g = 1-e if w == 0 else e
                if g <= 0: continue
                I = A if w == 0 else B; c = ca if w == 0 else cb; h, k = I.shape[:2]; z = 1+zoom*(1 if w == 0 else -.55); a_ = q+c[2]-rot*.35; fx, fy = c[0]+r*z*math.cos(a_), c[1]+r*z*math.sin(a_); ox, oy = px+W/H/2, py+.5; u, v = ox+(fx-ox)*m, oy+(fy-oy)*m; u = u % (2*W/H); u = 2*W/H-u if u > W/H else u; v = v % 2.; v = 2.-v if v > 1 else v; u = min(max(u*h-.5, 0.), k-1.001); v = min(max(v*h-.5, 0.), h-1.001); iu, iv = int(u), int(v); a, b = u-iu, v-iv
                for j in range(3): F[y, x, j] += g*((I[iv, iu, j]*(1-a)+I[iv, iu+1, j]*a)*(1-b)+(I[iv+1, iu, j]*(1-a)+I[iv+1, iu+1, j]*a)*b)
def kaleido(t, L, H, K, A, B_, blue, n=6, a=(.28, .45, .3), b=(.28, .5, 1.2), shut=.46):
    W = int(round(H*ASP)); F = np.zeros((H, W, 3), np.float32); K1 = 3*K; T1 = L-.6; A, B_ = np.float32(A), np.float32(B_)
    for q in range(K1):
        x = clamp((t+((q+.5)/K1-.5)*shut)/T1); m = inout(x/.42)*(1-inout((x-.58)/.42)); fold(F, A, B_, m, smooth((x-.30)/.40), 1.5*inout(x), .55*math.sin(math.pi*x), n, J(q+1, 2)-.5, J(q+1, 3)-.5, np.float32(a), np.float32(b))
    return F/K1
NEW = ('tiles', 'prism', 'beams', 'twist', 'drum', 'liquid', 'kaleido')
def draw(kind, t, L, H, K, A, B_, X, blue, small=None, shut=.46):
    A, B_ = [np.float32(q) if q.shape[0] == H else np.float32(cv2.resize(q, (int(round(H*ASP)), H), interpolation=cv2.INTER_AREA)) for q in (A, B_)]; hit = X.get('hit', (.5, .45))
    if kind == 'tiles': return tiles(t, L, H, K, A, B_, blue, hit, shut=shut)
    if kind in ('prism', 'beams'): return prism(t, L, H, K, A, B_, blue, tall=kind == 'prism', way=X.get('way', 1), shut=shut)
    if kind == 'twist': return twist(t, L, H, K, A, B_, blue, way=X.get('way', 1), shut=shut)
    if kind == 'drum': return drum(t, L, H, K, A, B_, small, blue, shut=shut)
    if kind == 'liquid': return liquid(t, L, H, K, A, B_, blue, hit, shut=shut)
    return kaleido(t, L, H, K, A, B_, blue, shut=shut)

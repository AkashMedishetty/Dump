"""Letters for the wrap-up that do more than stand there. All of them are real shapes in the room: what is nearer than they are covers them, what is farther is covered by them.
"beam"  every letter shoots out of the far wall to its place, its long tail follows     "echo"  the word comes with a row of its own shadows, one behind the other, and they close up
"slice" the word is cut into level slices that come from both sides and fit together     "ring"  the words run round somebody on a ring, behind and in front
"floor" the word lies on the floor, people stand on it                                    "steps" every letter stands on its own step
"on"    the word lies on a wall, a bus, a screen, exactly in its plane
Every way gives parts: points and normals in the room, triangles, how solid, and between which heights. A normal twice as long belongs to a face, a normal of length 1 to a side.
Materials: "lacquer" (blue, with a clear coat that mirrors the room), "clear" (thick clear glass: one sees the room through it, bent), "chrome" (a blue mirror)."""
import math, numpy as np, cv2
from numba import njit
from wrap import pic
WIDE, ASP = 1.389, 9/16.
clamp = lambda x: min(1., max(0., x)); smooth = lambda x: (lambda t: t*t*(3-2*t))(clamp(x)); out3 = lambda x: 1-(1-clamp(x))**3; out5 = lambda x: 1-(1-clamp(x))**5; inout = lambda x: (lambda u: u*u*u*(u*(6*u-15)+10))(clamp(x))
@njit(fastmath=True, cache=True)
def solid(Q, A, F3, B, W, H, ylo, yhi, zlo, zhi):
    """Triangles into B: 1 / distance, normal 3, place 3; only the part between two distances (ylo..yhi) and two heights."""
    B[:] = 0.
    for n in range(F3.shape[0]):
        a, b, c = F3[n, 0], F3[n, 1], F3[n, 2]; wa, wb, wc = Q[a, 2], Q[b, 2], Q[c, 2]
        if wa <= 0. or wb <= 0. or wc <= 0.: continue
        if max(A[a, 4], A[b, 4], A[c, 4]) < ylo or min(A[a, 4], A[b, 4], A[c, 4]) >= yhi or max(A[a, 5], A[b, 5], A[c, 5]) < zlo or min(A[a, 5], A[b, 5], A[c, 5]) >= zhi: continue
        xa, ya, xb, yb, xc, yc = Q[a, 0], Q[a, 1], Q[b, 0], Q[b, 1], Q[c, 0], Q[c, 1]; x0, x1, y0, y1 = min(xa, xb, xc), max(xa, xb, xc), min(ya, yb, yc), max(ya, yb, yc)
        if x1 < 0 or y1 < 0 or x0 > W-1 or y0 > H-1: continue
        D = (xb-xa)*(yc-ya)-(xc-xa)*(yb-ya)
        if abs(D) < 1e-9: continue
        i = 1./D; X0, X1, Y0, Y1 = max(0, int(math.ceil(x0))), min(W-1, int(x1)), max(0, int(math.ceil(y0))), min(H-1, int(y1)); e = -1e-5
        for y in range(Y0, Y1+1):
            for x in range(X0, X1+1):
                s = ((x-xa)*(yc-ya)-(xc-xa)*(y-ya))*i; t = ((xb-xa)*(y-ya)-(x-xa)*(yb-ya))*i; r = 1.-s-t
                if s >= e and t >= e and r >= e:
                    w = r*wa+s*wb+t*wc
                    if w > B[y, x, 0]:
                        ra, sb, tc = r*wa, s*wb, t*wc; z = 1./w; py = (ra*A[a, 4]+sb*A[b, 4]+tc*A[c, 4])*z; pz = (ra*A[a, 5]+sb*A[b, 5]+tc*A[c, 5])*z
                        if py < ylo or py >= yhi or pz < zlo or pz >= zhi: continue
                        B[y, x, 0] = w
                        for k in range(6): B[y, x, k+1] = ra*A[a, k]+sb*A[b, k]+tc*A[c, k]
def sky(I, w=256):
    """What letters mirror: in front the room itself, behind the lens the same room, dimmer, and three long soft lamps. I: the picture (linear). Directions: across = angle from straight back, down = angle up."""
    h = w//2; P = cv2.GaussianBlur(cv2.resize(np.float32(I), (108, 192), interpolation=cv2.INTER_AREA), (0, 0), 2.2); az = (np.arange(w)+.5)/w*2*math.pi-math.pi; el = math.pi/2-(np.arange(h)+.5)/h*math.pi; az, el = np.meshgrid(az, el); dx, dy, dz = np.sin(az)*np.cos(el), -np.cos(az)*np.cos(el), np.sin(el)          # az 0: straight back to the lens (-y)
    q = np.maximum(np.abs(dy), .30); u = np.clip(.5+dx/q*WIDE*.9, 0, 1); v = np.clip(.5-dz/q*WIDE*ASP*.9, 0, 1); u = np.where(dy < 0, 1-u, u); E = cv2.remap(P, np.float32(u*107), np.float32(v*191), cv2.INTER_LINEAR); E = E*np.where(dy < 0, .55, 1.)[..., None]; E = cv2.GaussianBlur(E, (0, 0), 2.)
    for a, b, wa, wb, k in ((-.62, .10, .085, 1.0, 4.6), (-.86, .10, .03, 1.0, 3.2), (.95, .35, .10, .9, 2.4), (0., 1.15, 1.1, .12, 2.2)): E += (k*np.exp(-np.abs((az-a)/wa)**6-np.abs((el-b)/wb)**6))[..., None]
    return np.float32(E)
@njit(fastmath=True, inline='always')
def look(E, x, y, z):
    h, w = E.shape[:2]; u = (math.atan2(x, -y)/(2*math.pi)+.5)*w-.5; v = (.5-math.asin(max(-1., min(1., z)))/math.pi)*h-.5; v = min(max(v, 0.), h-1.001); iu, iv = int(math.floor(u)), int(v); a, b = u-iu, v-iv; i0, i1 = iu % w, (iu+1) % w; k0, k1, k2, k3 = (1-a)*(1-b), a*(1-b), (1-a)*b, a*b
    return E[iv, i0, 0]*k0+E[iv, i1, 0]*k1+E[iv+1, i0, 0]*k2+E[iv+1, i1, 0]*k3, E[iv, i0, 1]*k0+E[iv, i1, 1]*k1+E[iv+1, i0, 1]*k2+E[iv+1, i1, 1]*k3, E[iv, i0, 2]*k0+E[iv, i1, 2]*k1+E[iv+1, i0, 2]*k2+E[iv+1, i1, 2]*k3
@njit(fastmath=True, cache=True)
def paint(B, F, S, E, R, o, base, kind, size, fx, lamps, fade, turn=0.):
    """kind 0 lacquer, 1 clear, 2 chrome, 3 plain. S: the picture behind the letters (a copy of F), E: what they mirror, turn: how far the lamps in it have wandered, size: height of a letter in metres."""
    H, W = F.shape[:2]
    for y in range(H):
        for x in range(W):
            w = B[y, x, 0]
            if w <= 0.: continue
            z = 1./w; nx, ny, nz, px, py, pz = B[y, x, 1]*z, B[y, x, 2]*z, B[y, x, 3]*z, B[y, x, 4]*z, B[y, x, 5]*z, B[y, x, 6]*z; n = math.sqrt(nx*nx+ny*ny+nz*nz); face = min(1., max(0., n-1.)); n = 1./max(1e-6, n); nx *= n; ny *= n; nz *= n
            if kind == 3:
                k = .30+.70*face
                for j in range(3): F[y, x, j] += (base[j]*k-F[y, x, j])*fade
                continue
            vx, vy, vz = o[0]-px, o[1]-py, o[2]-pz; n = 1./max(1e-6, math.sqrt(vx*vx+vy*vy+vz*vz)); vx *= n; vy *= n; vz *= n
            c = nx*vx+ny*vy+nz*vz
            if c < 0: nx, ny, nz, c = -nx, -ny, -nz, -c
            rx, ry, rz = 2*c*nx-vx, 2*c*ny-vy, 2*c*nz-vz; ct, st = math.cos(turn), math.sin(turn); e0, e1, e2 = look(E, rx*ct-ry*st, rx*st+ry*ct, rz); q = (1-min(1., c))**5
            if kind == 0:
                f = .085+.915*q; k = .12+.86*face
                for j in range(lamps.shape[0]): lx, ly, lz = lamps[j, 0]-px, lamps[j, 1]-py, lamps[j, 2]-pz; n = 1./math.sqrt(lx*lx+ly*ly+lz*lz); k += .55*(1-face)*max(0., (nx*lx+ny*ly+nz*lz)*n)
                r0, r1, r2 = base[0]*k+f*e0*.48, base[1]*k+f*e1*.68, base[2]*k+f*e2*1.05                   # light on blue lacquer stays blue, never lilac
            elif kind == 2:
                f = .80+.20*q; r0, r1, r2 = e0*f*.62+base[0]*.10, e1*f*.80+base[1]*.10, e2*f*1.10+base[2]*.16
            else:
                a = R[0, 0]*nx+R[1, 0]*ny+R[2, 0]*nz; b = R[0, 1]*nx+R[1, 1]*ny+R[2, 1]*nz; k = size*fx*w*.42; f = .04+.96*q; m = 1-min(1., c); r0 = r1 = r2 = 0.
                for j in range(3):
                    kk = k*(1.+.07*(j-1)); u = min(max(x-a*kk, 0.), W-1.001); v = min(max(y+b*kk, 0.), H-1.001); iu, iv = int(u), int(v); p, t = u-iu, v-iv; d = (S[iv, iu, j]*(1-p)+S[iv, iu+1, j]*p)*(1-t)+(S[iv+1, iu, j]*(1-p)+S[iv+1, iu+1, j]*p)*t; d = d*(.90-.45*m)+base[j]*(.055+.75*m*m)
                    if j == 0: r0 = d*(1-f)+f*e0*1.25
                    elif j == 1: r1 = d*(1-f)+f*e1*1.25
                    else: r2 = d*(1-f)+f*e2*1.25
            F[y, x, 0] += (r0-F[y, x, 0])*fade; F[y, x, 1] += (r1-F[y, x, 1])*fade; F[y, x, 2] += (r2-F[y, x, 2])*fade
KIND = dict(lacquer=0, clear=1, chrome=2, plain=3); NOZ = (-1e9, 1e9)
def ready(w):
    """Marks the faces of a word once: their normals become twice as long."""
    if not hasattr(w, 'N2'): w.N2 = w.N*np.float32(1+np.clip((-w.N[:, 1:2]-.80)/.17, 0, 1))
    return w.N2
def beam(w, L, t, far, step=.55, go=6.5, tail=8.):
    """The faces shoot from the far wall to their place, the tails follow. L: place of the word."""
    V, N = w.V+np.float32(L), ready(w); on = np.zeros(w.n, bool); d = max(1e-3, -float(w.box[0][1])); y0 = float(L[1])-d
    for k in range(w.n):
        if not w.has[k]: continue
        m = w.Ki[k]; tk = t-step*k; u = tk/go; on[k] = u > 0
        if u <= 0: continue
        f = far+(y0-far)*out5(u)-(.12*w.size*math.sin(math.pi*clamp((tk-go*.8)/5.))); b = far+(f+2*d-far)*inout((tk-go*.45)/tail); b = max(b, f+2*d); q = (V[m, 1]-y0)/(2*d); V[m, 1] = f+q*(b-f)
    return [(V, N, w.F[np.isin(w.K, np.flatnonzero(on))], 1., NOZ)] if on.any() else []
def slices(w, L, t, n=7, go=9.):
    """Level slices of the word come from left and right and fit together."""
    z0, z1 = float(w.box[0][2]), float(w.box[1][2]); W_ = float(w.box[1][0]-w.box[0][0]); o = []; r = np.random.default_rng(3).permutation(n)
    for j in range(n):
        u = clamp((t-.45*r[j])/go)
        if u <= 0: continue
        e = 1-out5(u); x = (1 if j % 2 else -1)*(1.15*W_+.6*w.size)*e; lo, hi = z0+(z1-z0)*j/n, z0+(z1-z0)*(j+1)/n; o.append((w.V+np.float32(L)+np.float32([x, 0, 0]), ready(w), w.F, 1., (L[2]+lo-(1. if j == 0 else 0), L[2]+hi+(1. if j == n-1 else 0))))
    return o
def echo(w, L, t, k, n=7, gap=.42):
    """The word and its shadows, one behind the other; they close up. k: share of the way of the word itself (it rides on the wave)."""
    g = gap*float(L[1])*(1-inout((t-5.)/11.)); o = []
    for j in range(n if g > .01 else 0, -1, -1): P = np.float32(L)*np.float32(k)+np.float32([0, g*j, 0]); o.append((w.V+P, ready(w), w.F, .66**j*clamp((t-.7*j)/2.), NOZ))
    return o
def floor(w, x, y, z, t, long=2.2, go=11.):
    """The word lies at the height z, its foot at the distance y, drawn out in depth like letters on a road; light runs over it from near to far."""
    V, N = w.V, ready(w); P = np.stack([V[:, 0]+x, (V[:, 2]-w.box[0][2])*long+y, V[:, 1]*-.35+z], 1); M = np.stack([N[:, 0], N[:, 2], -N[:, 1]], 1); a = float(P[:, 1].min()); b = float(P[:, 1].max()); e = a+(b-a+.02)*inout(clamp((t+1.5)/go)); return [(np.float32(P), np.float32(M), w.F, 1., NOZ, (a-1, e))] if t > -1.5 else []
def steps(w, A, B, t, late=.8):
    """Letters stand one behind the other, the first at A (far), the last at B (near); each comes up out of its step, a little too high, and settles."""
    V, N = np.zeros_like(w.V), ready(w).copy(); on = np.zeros(w.n, bool); n = max(1, w.n-1); A, B = np.float32(A), np.float32(B); clipz = []; o = []
    for k in range(w.n):
        if not w.has[k]: continue
        u = clamp((t-late*k)/8.)
        if u <= 0: continue
        m = w.Ki[k]; q = k/n; P = A*(1-q)+B*q; e = 1+2.4*(u-1)**3+1.4*(u-1)**2; c = np.float32([w.c[k][0], 0, w.box[0][2]]); h = float(w.box[1][2]-w.box[0][2]); a = .9*(1-out3(u))*(1 if k % 2 else -1); co, si = math.cos(a), math.sin(a); R = np.float32([[co, -si, 0], [si, co, 0], [0, 0, 1]]); X = (w.V[m]-c)@R.T; X[:, 2] -= h*1.05*(1-e); F3 = np.arange(len(X), dtype=np.int32).reshape(-1, 3); o.append((np.float32(X+P), np.float32(N[m]@R.T), F3, 1., (float(P[2])-.004, 1e9)))
    return o
def on(w, m, r, up, n, t, go=11., way=1):
    """The word in a plane: m: its middle, r, up, n: right, up and out of the plane. It slides along the plane to its place."""
    u = clamp(t/go)
    if u <= 0: return []
    M = np.float32(np.stack([r, -np.array(n), up], 1)); W_ = float(w.box[1][0]-w.box[0][0]); X = w.V+np.float32([way*2.2*W_*(1-out5(u)), 0, 0]); return [(np.float32(X@M.T+np.float32(m)), np.float32(ready(w)@M.T), w.F, 1., NOZ)]
class Ring:
    """Words on an upright ring, to be read from outside. make(text) gives a Word of one letter; r: radius, size: height of the letters, gap: share of the size between two letters."""
    def __init__(s, t, r, size, make, gap=.06):
        G = {c: make(c) for c in set(t) if c != ' '}; wid = [float(G[c].box[1][0]-G[c].box[0][0])+gap*size if c != ' ' else .26*size for c in t]; n = max(1, int(round(2*math.pi*r/sum(wid)))); full = sum(wid)*n; r = full/(2*math.pi); s.r = r; V, N, F = [], [], []; a = 0.; k = 0
        s.mid = sum(wid[:len(t.split(' ')[0])])/2/r                                        # the middle of the first word, as an angle
        for _ in range(n):
            for c, b in zip(t, wid):
                m = a+b/2; a += b
                if c == ' ': continue
                g = G[c]; an = m/r; co, si = math.cos(an), math.sin(an); q = g.V-np.float32([(g.box[0][0]+g.box[1][0])/2, 0, 0]); M = np.float32([[co, si, 0], [-si, co, 0], [0, 0, 1]])                 # an = 0 stands between the lens and the middle, facing the lens; it grows to the right
                V.append(np.float32((q-np.float32([0, r, 0]))@np.float32([[co, si, 0], [-si, co, 0], [0, 0, 1]]))); N.append(np.float32(ready(g)@np.float32([[co, si, 0], [-si, co, 0], [0, 0, 1]]))); F.append(g.F+k); k += len(g.V)
        s.V, s.N, s.F = np.concatenate(V), np.concatenate(N), np.int32(np.concatenate(F)); s.size = size
    def at(s, c, t, turn=.052, tilt=.16, front=13., go=10.):
        """Parts at t: the ring opens from a point, turns on, leans a little. At t = front the first word faces the lens."""
        u = clamp(t/go)
        if u <= 0: return []
        k = 1+1.9*(u-1)**3+.9*(u-1)**2; a = -s.mid-turn*(t-front)-1.7*(1-out3(u)); co, si = math.cos(a), math.sin(a); R = np.float32([[co, -si, 0], [si, co, 0], [0, 0, 1]]); T = np.float32([[1, 0, 0], [0, math.cos(tilt), -math.sin(tilt)], [0, math.sin(tilt), math.cos(tilt)]]); b = .05*math.sin(t*.09); Q = np.float32([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]]); M = Q@T@R; return [(np.float32(s.V@M.T*max(k, .02)+np.float32(c)), np.float32(s.N@M.T), s.F, 1., NOZ)]

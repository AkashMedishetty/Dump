"""Letters for the wrap-up that do more than stand there. All of them are real shapes in the room: what is nearer than they are covers them, what is farther is covered by them.
"beam"  every letter shoots out of the far wall to its place, its long tail follows     "echo"  the word comes with a row of its own shadows, one behind the other, and they close up
"slice" the word is cut into level slices that come from both sides and fit together     "ring"  the words run round somebody on a ring, behind and in front
"floor" the word lies on the floor (or on the steps), people stand on it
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
    for a, b, wa, wb, k in ((-.75, .55, .16, .75, 3.6), (.95, .35, .10, .9, 2.4), (0., 1.15, 1.1, .12, 2.2)): E += (k*np.exp(-np.abs((az-a)/wa)**6-np.abs((el-b)/wb)**6))[..., None]
    return np.float32(E)
@njit(fastmath=True, inline='always')
def look(E, x, y, z):
    h, w = E.shape[:2]; u = (math.atan2(x, -y)/(2*math.pi)+.5)*w-.5; v = (.5-math.asin(max(-1., min(1., z)))/math.pi)*h-.5; v = min(max(v, 0.), h-1.001); iu, iv = int(math.floor(u)), int(v); a, b = u-iu, v-iv; i0, i1 = iu % w, (iu+1) % w; k0, k1, k2, k3 = (1-a)*(1-b), a*(1-b), (1-a)*b, a*b
    return E[iv, i0, 0]*k0+E[iv, i1, 0]*k1+E[iv+1, i0, 0]*k2+E[iv+1, i1, 0]*k3, E[iv, i0, 1]*k0+E[iv, i1, 1]*k1+E[iv+1, i0, 1]*k2+E[iv+1, i1, 1]*k3, E[iv, i0, 2]*k0+E[iv, i1, 2]*k1+E[iv+1, i0, 2]*k2+E[iv+1, i1, 2]*k3
@njit(fastmath=True, cache=True)
def paint(B, F, S, E, R, o, base, kind, size, fx, lamps, fade):
    """kind 0 lacquer, 1 clear, 2 chrome. S: the picture behind the letters (a copy of F), E: what they mirror, size: height of a letter in metres."""
    H, W = F.shape[:2]
    for y in range(H):
        for x in range(W):
            w = B[y, x, 0]
            if w <= 0.: continue
            z = 1./w; nx, ny, nz, px, py, pz = B[y, x, 1]*z, B[y, x, 2]*z, B[y, x, 3]*z, B[y, x, 4]*z, B[y, x, 5]*z, B[y, x, 6]*z; n = 1./max(1e-6, math.sqrt(nx*nx+ny*ny+nz*nz)); nx *= n; ny *= n; nz *= n; vx, vy, vz = o[0]-px, o[1]-py, o[2]-pz; n = 1./max(1e-6, math.sqrt(vx*vx+vy*vy+vz*vz)); vx *= n; vy *= n; vz *= n
            c = nx*vx+ny*vy+nz*vz
            if c < 0: nx, ny, nz, c = -nx, -ny, -nz, -c
            rx, ry, rz = 2*c*nx-vx, 2*c*ny-vy, 2*c*nz-vz; e0, e1, e2 = look(E, rx, ry, rz); q = (1-min(1., c))**5
            if kind == 0:
                f = .055+.945*q; face = min(1., max(0., (-ny-.80)/.17)); k = .14+.86*face
                for j in range(lamps.shape[0]): lx, ly, lz = lamps[j, 0]-px, lamps[j, 1]-py, lamps[j, 2]-pz; n = 1./math.sqrt(lx*lx+ly*ly+lz*lz); k += .55*(1-face)*max(0., (nx*lx+ny*ly+nz*lz)*n)
                r0, r1, r2 = base[0]*k+f*e0, base[1]*k+f*e1, base[2]*k+f*e2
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
KIND = dict(lacquer=0, clear=1, chrome=2)
def beam(w, L, t, far, step=.55, go=6.5, hold=1.0, tail=8.):
    """Points of the word (in the room), t pictures after its start: the faces shoot from the far wall to their place, the tails follow. Gives points, normals, letters that are there."""
    V, N = w.V+np.float32(L), w.N.copy(); on = np.ones(w.n, bool); y1 = float(L[1]); d = max(1e-3, -float(w.box[0][1])); y0 = y1-d
    for k in range(w.n):
        if not w.has[k]: continue
        m = w.Ki[k]; tk = t-step*k; u = tk/go; on[k] = u > 0
        if u <= 0: continue
        f = far+(y0-far)*out5(u)+(-.10*w.size*math.sin(math.pi*clamp((tk-go)/5.)) if tk > go else 0.); b = far+(f+2*d-far)*inout((tk-go*.62-hold)/tail); b = max(b, f+2*d); q = (V[m, 1]-y0)/(2*d); V[m, 1] = f+q*(b-f)
    return V, N, on
def ring(words, r, make):
    """Letters on a circle, readable from outside. make(text) gives a Word; the ring stands upright round 0, 0, 0."""
    pass

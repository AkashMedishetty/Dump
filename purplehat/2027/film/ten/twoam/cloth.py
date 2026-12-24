"""Cloth of "2 a.m.": the duvet that lies on the bed and is pulled away (duvet.npz), and the same blue flying into a steel frame, where it is pulled taut (flight.npz).
Own solver: many small steps on a regular grid, position based. python ten/twoam/cloth.py [duvet|flight]          centimetres, 24 frames a second"""
import os, sys, math, time, numpy as np, numba as nb
from scipy.ndimage import gaussian_filter as blur, map_coordinates
OUT = '/opt/phe/work/twoam/'; BED = -26.                                                   # height of the sheet; the top of the bedside table is 0
OFF = ((0, 1, 1.), (1, 0, 1.), (1, 1, .6), (1, -1, .6), (0, 2, .25), (2, 0, .25), (0, 4, .06), (4, 0, .06))
@nb.njit(fastmath=True)
def step(P, Q, L, off, K, dt, n, H, res, hx, hy, G, p0, p1, it, mu, air, grav, lin, wind):
    """One frame. H: height of the ground as a raster; G: points that are led from p0 to p1; air: drag along the normal; lin: general drag; wind: speed of the air."""
    NY, NX = P.shape[:2]; hh, hw = H.shape; m = off.shape[0]
    for s in range(n):
        u = (s+1)/n
        for y in range(NY):
            for x in range(NX):
                if G[y, x]:
                    for k in range(3): Q[y, x, k] = P[y, x, k]; P[y, x, k] = p0[y, x, k]+(p1[y, x, k]-p0[y, x, k])*u
                    continue
                vx, vy, vz = (P[y, x, 0]-Q[y, x, 0])/dt, (P[y, x, 1]-Q[y, x, 1])/dt, (P[y, x, 2]-Q[y, x, 2])/dt; xa, xb, ya, yb = max(x-1, 0), min(x+1, NX-1), max(y-1, 0), min(y+1, NY-1)
                ax, ay, az = P[y, xb, 0]-P[y, xa, 0], P[y, xb, 1]-P[y, xa, 1], P[y, xb, 2]-P[y, xa, 2]; bx, by, bz = P[yb, x, 0]-P[ya, x, 0], P[yb, x, 1]-P[ya, x, 1], P[yb, x, 2]-P[ya, x, 2]; nx, ny, nz = ay*bz-az*by, az*bx-ax*bz, ax*by-ay*bx; l = math.sqrt(nx*nx+ny*ny+nz*nz)+1e-9; nx /= l; ny /= l; nz /= l; q = ((vx-wind[0])*nx+(vy-wind[1])*ny+(vz-wind[2])*nz)*min(air*dt, .5); vx -= q*nx; vy -= q*ny; vz -= q*nz
                vz -= grav*dt; d = 1.-lin*dt
                for k in range(3): Q[y, x, k] = P[y, x, k]
                P[y, x, 0] += vx*d*dt; P[y, x, 1] += vy*d*dt; P[y, x, 2] += vz*d*dt
        for i in range(it):
            for o in range(m):
                dy, dx = off[o, 0], off[o, 1]; k = K[o]; rev = (i+s) % 2; x0, x1 = max(0, -dx), NX-max(0, dx)
                for yy in range(NY-dy):
                    y = NY-dy-1-yy if rev else yy
                    for xx in range(x0, x1):
                        x = x1-1-(xx-x0) if rev else xx; w0, w1 = 0. if G[y, x] else 1., 0. if G[y+dy, x+dx] else 1.
                        if w0+w1 == 0: continue
                        a, b, c = P[y+dy, x+dx, 0]-P[y, x, 0], P[y+dy, x+dx, 1]-P[y, x, 1], P[y+dy, x+dx, 2]-P[y, x, 2]; l = math.sqrt(a*a+b*b+c*c)+1e-9; r = L[o, y, x]
                        if o > 3 and l > r: continue                                                          # the long ones only keep it from folding sharply
                        e = (l-r)/l*k/(w0+w1); P[y, x, 0] += a*e*w0; P[y, x, 1] += b*e*w0; P[y, x, 2] += c*e*w0; P[y+dy, x+dx, 0] -= a*e*w1; P[y+dy, x+dx, 1] -= b*e*w1; P[y+dy, x+dx, 2] -= c*e*w1
        for y in range(NY):
            for x in range(NX):
                i, j = int((P[y, x, 1]-hy)/res), int((P[y, x, 0]-hx)/res)
                if 0 <= i < hh and 0 <= j < hw and P[y, x, 2] < H[i, j]:
                    P[y, x, 2] = min(H[i, j], P[y, x, 2]+.8)
                    for k in range(2): P[y, x, k] -= (P[y, x, k]-Q[y, x, k])*mu
def rest(X, Y):
    """Lengths of a flat sheet with these places."""
    P = np.stack([X, Y], -1); L = np.zeros((len(OFF),)+X.shape); NY, NX = X.shape
    for o, (dy, dx, _) in enumerate(OFF): x0, x1 = max(0, -dx), NX-max(0, dx); L[o, :NY-dy, x0:x1] = np.linalg.norm(P[dy:, x0+dx:x1+dx]-P[:NY-dy, x0:x1], axis=-1)
    return L
O_, K_ = np.array([o[:2] for o in OFF]), np.array([o[2] for o in OFF])
ITEMS = ((-7.8, -36., 8, 8., 3.), (6., -36., 9., 8., 10.), (-7., -54., 9., 9., 6.), (7., -54., 8., 8., 3.), (0., -70., 17., 5., 2.))          # what lies under it: x, y, half sizes, height
def duvet(n=30):
    """0: at rest. From frame 1 the far hem is taken and thrown over the lens."""
    res = 1.; hx, hy = -160., -330.; yy, xx = np.mgrid[0:360, 0:320]*res; xx = xx+hx; yy = yy+hy; H = np.full(xx.shape, BED+1.2); M = 11.*np.exp(-(((xx-1)/19)**4+((yy+54)/36)**4))                       # the hump: as if somebody slept there
    H = np.maximum(H, BED+1.2+M); H[(yy < -215) | (np.abs(xx) > 100)] = -70.; H[yy > -1.5] = BED+1.2; g = np.random.default_rng(5); sx = 1.6; x, y = np.arange(-118., 118.1, sx), np.arange(-206., -4., sx); X, Y = np.meshgrid(x, y); L = rest(X*1.09, Y*1.08)
    N = sum(blur(g.normal(0, 1, X.shape), s)*a*s for s, a in ((3., 3.0), (7, 5.))); Z = map_coordinates(H, [(Y-hy)/res, (X-hx)/res], order=1, mode='nearest'); P = np.stack([X, Y, np.maximum(Z, BED)+2.5+N], -1).astype(float); Q = P.copy(); G = np.zeros(X.shape, bool); G[:1] = G[-1:] = True; G[:, :1] = G[:, -1:] = True; z3 = np.zeros(3)
    for f in range(34): step(P, Q, L, O_, K_, 1/24/16, 16, H, res, hx, hy, G, P, P, 7, .3, 9., 981. if f > 5 else 300., 3. if f < 20 else 9., z3)
    H2 = np.full(xx.shape, BED+.6)
    for a, b, w, d, h in ITEMS: H2[(abs(xx-a) < w) & (abs(yy-b) < d)] = BED+h
    H2[(yy < -215) | (np.abs(xx) > 100)] = -70.
    Q = P.copy(); S = [P.astype(np.float32).copy()]; G = (Y > -14.); p0 = P.copy()
    def lead(f):                                                                            # the hem goes up, then towards us and over our heads
        u = f/13.; q = P0.copy(); w = 1+.35*np.cos(X/75.*1.4); q[..., 2] += (120.*u**1.35*w); q[..., 1] -= 330.*u**2.2*w; q[..., 0] *= 1-.10*min(u, 1); return q
    P0 = P.copy()
    for f in range(n-1): step(P, Q, L, O_, K_, 1/24/20, 20, H2, res, hx, hy, G, lead(f), lead(f+1), 6, .12, 5., 700., .4, z3); S.append(P.astype(np.float32).copy())
    np.savez(OUT+'duvet.npz', P=np.array(S), n=np.array(X.shape), uv=np.stack([X*1.075, Y*1.06], -1)); print('duvet', X.shape, P[..., 2].max())
W_, H_, IN, FOOT = 600., 680., 14., 42.                                                          # the cloth in its frame; gap between cloth and tube; height of its lower edge above the floor
def flight(n=56):
    """The backdrop: stands in the x-z plane at y = 0, lower edge at FOOT. It comes from over the lens (y = -900), its upper corners first."""
    sx = 7.6; x, z = np.linspace(-W_/2, W_/2, int(W_/sx)+1), np.linspace(0, H_, int(H_/sx)+1); X, Z = np.meshgrid(x, z); L = rest(X, Z); E = np.stack([X, 0*X, Z+FOOT], -1); s = (Z/H_)                                     # end
    A = np.stack([X*.80+40*np.sin(Z/90.), -760-(1-s)*560+30*np.sin(X/70.), 520+90*np.sin(X/110.+1)+60*np.sin(Z/80.)-(1-s)*40], -1)                                                         # start: a sheet in the air above and behind the lens
    P = A.astype(float); Q = P-np.array([0, 38., 6.])/24*1.; NY, NX = X.shape; G = np.zeros(X.shape, bool); z3 = np.zeros(3); H0 = np.full((2, 2), -1e4)
    lp = 6; edge = np.zeros(X.shape, bool); edge[-1, ::lp] = edge[0, ::lp] = True; edge[::lp, 0] = edge[::lp, -1] = True; edge[-1, -1] = edge[0, -1] = edge[-1, 0] = edge[0, 0] = True
    corner = np.zeros(X.shape, bool); corner[-1, 0] = corner[-1, -1] = corner[0, 0] = corner[0, -1] = True; S = [P.astype(np.float32).copy()]
    t0 = np.where(Z > H_-1, 0., 5.)+0*X; T1 = 19.; att = np.full(X.shape, 1e9)
    k = 0                                                                                    # loops along the edge: round the frame, clockwise from the upper left, four at a time on sixteenths
    ring = [(NY-1, i) for i in range(0, NX)]+[(i, NX-1) for i in range(NY-2, -1, -1)]+[(0, i) for i in range(NX-2, -1, -1)]+[(i, 0) for i in range(1, NY-1)]; loops = [r for r in ring if edge[r]]
    for j, r in enumerate(loops): att[r] = 0. if corner[r] else 20.+2.75*int(j/len(loops)*7)
    grab = P.copy()
    def where(f, base):
        q = base.copy(); u = np.clip((f-t0)/(T1-t0), 0, 1); e = 1-(1-u)**2.2; e = e[..., None]; arc = np.sin(np.pi*u)[..., None]*np.array([0, 0, 60.]); w = np.clip((f-T1)/2., 0, 5); over = 9.*np.exp(-w)*np.sin(np.clip(f-T1, 0, 30)*1.5) if f > T1 else 0.
        c = A*(1-e)+E*e+arc; c[..., 1] += over; q[corner] = c[corner]; return q
    for f in range(n-1):
        G[:] = corner; new = (att <= f+1) & ~corner; G |= new; p0, p1 = where(f, P), where(f+1, P); v = np.minimum(1, np.maximum(0, (f+1-att)/2.75+.45))[..., None]; p1 = np.where(new[..., None], P*(1-v)+E*v, p1); p0 = np.where(new[..., None], P, p0)
        step(P, Q, L, O_, K_, 1/24/26, 26, H0, 1., 0., 0., G, p0, p1, 9, 0., 2.6 if f < 22 else 7., 420. if f < 20 else 260., .5 if f < 22 else 3.5, z3); S.append(P.astype(np.float32).copy())
    np.savez(OUT+'flight.npz', P=np.array(S), n=np.array(X.shape), uv=np.stack([X/W_+.5, Z/H_], -1), loops=np.array(loops), att=np.array([att[r] for r in loops])); print('flight', X.shape, 'last y', P[..., 1].min().round(1), P[..., 1].max().round(1), 'loops', len(loops))
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); t = time.time()
    for k in sys.argv[1:] or ('duvet', 'flight'): dict(duvet=duvet, flight=flight)[k](); print('%.0f s' % (time.time()-t), flush=True)

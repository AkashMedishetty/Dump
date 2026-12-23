"""The silk over the secret. Settles over a tall rounded thing on the table; then a thread at its top is pulled: up, and away. Position based, own solver, collides with a rounded box and the table.   python sim_silk.py <out.npz>"""
import sys, math, time, numpy as np, numba as nb
B = np.array([8.5, 6.5, 15.]); RB = 2.5; CZ = 17.5; STEP = .86; HALF = 45.; OFF = np.array(((0, 1), (1, 0), (1, 1), (1, -1), (0, 2), (2, 0))); K = np.array((1., 1., .55, .55, .12, .12))
@nb.njit(fastmath=True, parallel=True)
def sweep(P, L, G, K, OFF):
    NY, NX = P.shape[:2]
    for o in range(6):
        dy, dx = OFF[o]; per = 2*(dy if dy else dx) if o not in (2, 3) else 2
        for ph in range(per):
            if dy:                                                                                   # rows that never touch each other are done at the same time
                for i in nb.prange((NY-dy-ph+per-1)//per):
                    y = ph+i*per
                    if (y % per) >= per: continue
                    for x in range(max(0, -dx), NX-max(0, dx)): pull(P, L[o, y, x], K[o], y, x, y+dy, x+dx, G)
            else:
                for y in nb.prange(NY):
                    for x in range(ph, NX-dx, per): pull(P, L[o, y, x], K[o], y, x, y, x+dx, G)
@nb.njit(fastmath=True, inline='always')
def pull(P, l0, k, y, x, v, u, G):
    a, b, c = P[v, u, 0]-P[y, x, 0], P[v, u, 1]-P[y, x, 1], P[v, u, 2]-P[y, x, 2]; l = math.sqrt(a*a+b*b+c*c)+1e-9; w0 = 0. if G[y, x] else 1.; w1 = 0. if G[v, u] else 1.
    if w0+w1 == 0: return
    e = (l-l0)/l*k/(w0+w1); P[y, x, 0] += a*e*w0; P[y, x, 1] += b*e*w0; P[y, x, 2] += c*e*w0; P[v, u, 0] -= a*e*w1; P[v, u, 1] -= b*e*w1; P[v, u, 2] -= c*e*w1
@nb.njit(fastmath=True, parallel=True)
def move(P, Q, dt, G, d, t):
    NY, NX = P.shape[:2]; V = (P-Q)/dt; R = P.copy()
    for y in nb.prange(NY):
        for x in range(NX):
            if G[y, x]: Q[y, x] = P[y, x]; continue
            vx, vy, vz = V[y, x]
            if 0 < y < NY-1 and 0 < x < NX-1:
                ax, ay, az = R[y, x+1]-R[y, x-1]; bx, by, bz = R[y+1, x]-R[y-1, x]; nx, ny, nz = ay*bz-az*by, az*bx-ax*bz, ax*by-ay*bx; l = math.sqrt(nx*nx+ny*ny+nz*nz)+1e-9; nx /= l; ny /= l; nz /= l; wx = 24.*math.sin(R[y, x, 2]*.09+t*9)+12*math.sin(R[y, x, 0]*.13+t*13); q = ((vx-wx)*nx+(vy-.6*wx)*ny+vz*nz)*min(7.*dt, .5); vx -= q*nx; vy -= q*ny; vz -= q*nz
            vz -= 981.*dt; Q[y, x] = P[y, x]; P[y, x, 0] += vx*d*dt; P[y, x, 1] += vy*d*dt; P[y, x, 2] += vz*d*dt
@nb.njit(fastmath=True, parallel=True)
def collide(P, Q, G, B, r, cz, mu):
    NY, NX = P.shape[:2]
    for y in nb.prange(NY):
        for x in range(NX):
            if G[y, x]: continue
            px, py, pz = P[y, x, 0], P[y, x, 1], P[y, x, 2]-cz; qx, qy, qz = max(abs(px)-B[0], 0.), max(abs(py)-B[1], 0.), max(abs(pz)-B[2], 0.); d = math.sqrt(qx*qx+qy*qy+qz*qz); hit = False
            if d < r and d > 1e-6: s = (r-d)/d; P[y, x, 0] += math.copysign(qx*s, px); P[y, x, 1] += math.copysign(qy*s, py); P[y, x, 2] += math.copysign(qz*s, pz); hit = True
            elif d <= 1e-6:
                a = (B[0]+r-abs(px), B[1]+r-abs(py), B[2]+r-abs(pz)); m = min(a); hit = True
                if m == a[2]: P[y, x, 2] += math.copysign(m, pz)
                elif m == a[1]: P[y, x, 1] += math.copysign(m, py)
                else: P[y, x, 0] += math.copysign(m, px)
            if P[y, x, 2] < .15: P[y, x, 2] = .15; hit = True
            if hit:
                for k in range(3): P[y, x, k] -= (P[y, x, k]-Q[y, x, k])*mu
def main(out):
    T0 = time.time(); x = np.arange(-HALF, HALF+.1, STEP); n = len(x); X, Y = np.meshgrid(x, x); g = np.random.default_rng(3); from scipy.ndimage import gaussian_filter as gf; Z = CZ+B[2]+RB+.8+gf(g.normal(0, 1, X.shape), 5)*6; a = -.5; P = np.stack([X*math.cos(a)-Y*math.sin(a), X*math.sin(a)+Y*math.cos(a), Z], -1); Q = P.copy(); L = np.zeros((6, n, n))
    for o, (dy, dx) in enumerate(OFF): L[o] = STEP*math.hypot(dy, dx)
    G = np.zeros((n, n), bool); S = []; SUB = 24; dt = 1/24/SUB
    def frame(i, mu, d, path=None):
        for s in range(SUB):
            move(P, Q, dt, G, d, i/24)
            if path: P[G] = P0+path(i+(s+1)/SUB)
            for _ in range(9): sweep(P, L, G, K, OFF)
            collide(P, Q, G, B, RB, CZ, mu)
    for i in range(46): frame(i, .25, .996 if i < 34 else .985)
    S.append(P.astype(np.float32).copy()); print('settled %.0f s' % (time.time()-T0), P.min((0, 1)).round(1), P.max((0, 1)).round(1), flush=True)
    G[:] = np.hypot(X, Y) < 1.9; P0 = P[G].copy(); path = lambda t: np.array([22.*(t/22)**2.2, 12.*(t/22)**2, 0]) + np.array([0, 0, 96.*(t/22)**1.9])
    for i in range(30): frame(i, .06, .9985, path); S.append(P.astype(np.float32).copy())
    np.savez(out, P=np.array(S).reshape(len(S), -1, 3), n=n); print('done %.0f s' % (time.time()-T0), S[-1].min((0, 1)), S[-1].max((0, 1)))
if __name__ == '__main__': main(sys.argv[1])

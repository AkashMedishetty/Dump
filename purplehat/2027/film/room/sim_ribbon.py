"""Cloth for r11_open: a satin ribbon, pulled tight between two people outside the picture, is cut on local frame 24. The tension lets go, both halves spring apart and fall. Own small solver (many tiny steps, position based).
python sim_ribbon.py <out.npz>     centimetres; the ribbon stands upright: x along it, z up, y towards the hall"""
import sys, math, time, numpy as np, numba as nb
NX, NZ, LX, LZ, XC, CUT, F0, F1 = 211, 23, 104., 12.6, 9.6, 24, -20, 37
@nb.njit(cache=True, fastmath=True)
def solve(P, Q, W, C, R, K, dt, n, g, t, cut, z0, ends):
    """C: pairs, R: rest lengths, K: how much of the error is put right (0..1), cut: the moment at which a pair breaks (1e9 never)."""
    N = P.shape[0]; V = np.zeros_like(P)
    for s in range(n):
        tt = t+s*dt*24.
        for i in range(N): 
            for k in range(3): V[i, k] = (P[i, k]-Q[i, k])/dt
        # air: drags hardest on what moves flat against it
        for iz in range(NZ-1):
            for ix in range(NX-1):
                a, b, c = iz*NX+ix, iz*NX+ix+1, (iz+1)*NX+ix
                if cut[a] < tt and ix == int(z0): continue
                ux, uy, uz = P[b, 0]-P[a, 0], P[b, 1]-P[a, 1], P[b, 2]-P[a, 2]; vx, vy, vz = P[c, 0]-P[a, 0], P[c, 1]-P[a, 1], P[c, 2]-P[a, 2]; nx, ny, nz = uy*vz-uz*vy, uz*vx-ux*vz, ux*vy-uy*vx; l = math.sqrt(nx*nx+ny*ny+nz*nz)+1e-9; nx /= l; ny /= l; nz /= l; wx = (4. if tt < 24 else 16.)*math.sin(tt*.21+P[a, 0]*.05); q = V[a, 0]*nx+(V[a, 1]-wx)*ny+V[a, 2]*nz; q = min(max(q*7.*dt, -40.), 40.); V[a, 0] -= q*nx; V[a, 1] -= q*ny; V[a, 2] -= q*nz
        for i in range(N):
            if W[i] > 0:
                V[i, 2] -= g*dt
                for k in range(3): V[i, k] *= (1.-.9*dt); Q[i, k] = P[i, k]; P[i, k] += V[i, k]*dt
            else: 
                for k in range(3): Q[i, k] = P[i, k]
        for it in range(14):
            for j in range(C.shape[0]):
                if cut[C.shape[0]*0+NX*NZ+j] < tt: continue
                a, b = C[j, 0], C[j, 1]; w = W[a]+W[b]
                if w == 0: continue
                dx, dy, dz = P[b, 0]-P[a, 0], P[b, 1]-P[a, 1], P[b, 2]-P[a, 2]; l = math.sqrt(dx*dx+dy*dy+dz*dz)+1e-9; e = (l-R[j])/l*K[j]/w
                P[a, 0] += dx*e*W[a]; P[a, 1] += dy*e*W[a]; P[a, 2] += dz*e*W[a]; P[b, 0] -= dx*e*W[b]; P[b, 1] -= dy*e*W[b]; P[b, 2] -= dz*e*W[b]
def main(out):
    T0 = time.time(); x, z = np.linspace(-LX/2, LX/2, NX), np.linspace(-LZ/2, LZ/2, NZ); X, Z = np.meshgrid(x, z); g = np.random.default_rng(5); Y = .3*np.sin(X*.11+Z*.10)+.12*np.sin(X*.31-Z*.2+1); P = np.stack([X, Y, Z-.5*(1-(X/(LX/2))**2)], -1).reshape(-1, 3); W = np.ones(len(P)); I = np.arange(NX*NZ).reshape(NZ, NX); W[I[:, 0]] = 0; W[I[:, -1]] = 0; cx = int(np.searchsorted(x, XC))-1; C, R, K, cut = [], [], [], []; dx, dz = x[1]-x[0], z[1]-z[0]
    when = lambda iz: CUT-1.4+1.4*iz/(NZ-1)
    for di, dj, k, r in ((0, 1, 1., dx*.9925), (1, 0, 1., dz), (1, 1, .55, None), (1, -1, .55, None), (0, 2, .10, dx*1.988), (0, 5, .045, dx*4.965), (2, 0, .25, dz*2), (4, 0, .10, dz*4)):
        for iz in range(NZ-di):
            for ix in range(max(0, -dj), NX-max(0, dj)): C.append((I[iz, ix], I[iz+di, ix+dj])); R.append(r if r else math.hypot(dx, dz)); K.append(k); a, b = min(ix, ix+dj), max(ix, ix+dj); cut.append(when(iz) if a <= cx < b else 1e9)
    o = np.random.default_rng(1).permutation(len(C)); C, R, K, cut = np.array(C)[o], np.array(R)[o], np.array(K)[o], np.array(cut)[o]; cq = np.r_[np.array([when(i//NX) for i in range(NX*NZ)]), cut]; Q = P.copy(); S = []; n = 70; dt = 1/24/n
    for f in range(F0, F1):
        S.append(P.astype(np.float32).copy()); solve(P, Q, W, C, R, K, dt, n, 981., float(f), cq, float(cx), 0)
        if f % 6 == 0: print(f, '%.1f s' % (time.time()-T0), P.min(0).round(1), P.max(0).round(1), flush=True)
    np.savez(out, P=np.array(S), f0=F0, n=np.array([NZ, NX]), cx=cx, uv=np.stack([(X/LX+.5), (Z/LZ+.5)], -1).reshape(-1, 2).astype(np.float32))
if __name__ == '__main__': main(sys.argv[1])

"""One fat dark-blue cloud, worked out once: heaps of balls with a cauliflower skin, light carried through its body, then looked at from the front. Returns a picture (h, w, 4), linear."""
import os, numpy as np, numba as nb
from scipy.ndimage import zoom, gaussian_filter
CACHE = '/opt/phe/cache/planb-cloud4.npy'
@nb.njit(parallel=True, fastmath=True)
def field(C, R, N1, N2, nx, ny, nz, h):
    D = np.empty((nx, ny, nz), np.float32)
    for i in nb.prange(nx):
        for j in range(ny):
            for k in range(nz):
                x, y, z = i*h, j*h, k*h; s = 0.
                for q in range(len(R)):
                    d = np.sqrt((x-C[q, 0])**2+(y-C[q, 1])**2+(z-C[q, 2])**2)/R[q]
                    if d < 1.5: s = max(s, 1.5-d)
                D[i, j, k] = s-.5+.55*N1[i, j, k]+.24*N2[i, j, k]
    return D
@nb.njit(parallel=True, fastmath=True)
def carry(D, L, step, n):
    nx, ny, nz = D.shape; T = np.empty_like(D)
    for i in nb.prange(nx):
        for j in range(ny):
            for k in range(nz):
                if D[i, j, k] <= 0: T[i, j, k] = 1.; continue
                s = 0.
                for q in range(1, n):
                    a, b, c = int(i+L[0]*step*q+.5), int(j+L[1]*step*q+.5), int(k+L[2]*step*q+.5)
                    if a < 0 or b < 0 or c < 0 or a >= nx or b >= ny or c >= nz: break
                    s += D[a, b, c]
                T[i, j, k] = s*step
    return T
def make():
    if os.path.exists(CACHE): return np.load(CACHE)
    g = np.random.default_rng(8); nx, ny, nz = 420, 190, 330; h = 1/420.; C, R = [], []
    def add(x, y, z, r, lv):
        C.append((x, y, z)); R.append(r)
        if lv:
            for _ in range(9 if lv == 2 else 7):
                a, e = g.uniform(0, 2*np.pi), g.uniform(-.15, 1.45); q = r*g.uniform(.80, 1.0); add(x+q*np.cos(a)*np.cos(e), y+q*np.sin(a)*np.cos(e)*.8, z+q*np.sin(e), r*g.uniform(.34, .52), lv-1)
    for x, z, r in ((.22, .15, .11), (.35, .22, .145), (.52, .30, .185), (.66, .24, .155), (.80, .16, .11), (.46, .47, .13), (.60, .45, .115)): add(x, .225, z, r, 2)
    def noise(c): q = g.normal(0, 1, (c, c//2+2, c)); a = zoom(q, (nx/c, ny/(c//2+2), nz/c), order=3)[:nx, :ny, :nz]; return (a/a.std()).astype(np.float32)
    D = field(np.array(C), np.array(R), np.abs(noise(26))*-.28+.2, np.abs(noise(70))*-.34+.27, nx, ny, nz, h); zz = np.arange(nz)*h; D = np.clip(D*6, 0, 1)*np.clip((zz-.045)/.03, 0, 1)[None, None]
    L = np.array([.74, .30, .60]); L /= np.linalg.norm(L); S = carry(D, L, 2., 60); U = carry(D, np.array([0., -.35, .94]), 3., 45); sun = .82*np.exp(-S*.085)+.18*np.exp(-S*.018); sky = .65*np.exp(-U*.05)+.35*np.exp(-U*.012)
    T = np.ones((nx, nz)); A = np.zeros((nx, nz)); I1 = np.zeros((nx, nz)); I2 = np.zeros((nx, nz))
    for j in range(ny): a = 1-np.exp(-D[:, j]*.42); w = T*a; I1 += w*sun[:, j]; I2 += w*sky[:, j]; T *= 1-a
    A = 1-T; I1, I2 = (np.where(A > .01, q/np.maximum(A, .01), 0) for q in (I1, I2)); hgt = np.clip(zz/.7, 0, 1)[None]
    im = np.stack([I1, I2*(.30+.70*hgt), A], -1).transpose(1, 0, 2).astype(np.float32); im = np.stack([zoom(im[..., q], 3, order=3) for q in range(3)], -1).clip(0, 1); np.save(CACHE, im); return im
def paint(lo=(.012, .030, .135), hi=(.085, .20, .62), gold=(1.5, .82, .40), k=1.):
    I = make(); P = np.array(lo)+(np.array(hi)-lo)*I[..., 1:2]**1.15+k*np.array(gold)*np.clip(I[..., :1]-.03, 0, 1)**1.2; return np.concatenate([P, I[..., 2:]], 2).astype(np.float32)
if __name__ == '__main__':
    import sys, cv2; im = paint(); bg = np.array([.95, .72, .45]); q = im[..., :3]*im[..., 3:]+bg*(1-im[..., 3:]); cv2.imwrite(sys.argv[1], (np.clip(q[::-1], 0, 1)**(1/2.2)*255).astype(np.uint8)[..., ::-1])

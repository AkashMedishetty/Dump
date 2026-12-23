"""Coloured powder in the sun, worked out here: puffs that burst, roll and drift, on a grid; light is followed through the grid towards the sun, then every ray of the lens is followed through it. No volume of the renderer, so no noise.
Units: 100 px of the layout. x right, y away from the lens, z up. O in the middle of the digits."""
import numpy as np, numba as nb, math
LO = np.array([-7.4, -2.6, -12.6]); HI = np.array([7.4, 4.4, 8.8]); H = .055; N = tuple(int(v) for v in np.round((HI-LO)/H))
G = np.random.default_rng(5); LAT = G.uniform(-1, 1, (64, 64, 64)).astype(np.float32)
@nb.njit(fastmath=True, inline='always')
def vn(x, y, z, L):
    ix, iy, iz = math.floor(x), math.floor(y), math.floor(z); fx, fy, fz = x-ix, y-iy, z-iz; fx = fx*fx*(3-2*fx); fy = fy*fy*(3-2*fy); fz = fz*fz*(3-2*fz); a, b, c = int(ix) & 63, int(iy) & 63, int(iz) & 63; a1, b1, c1 = (a+1) & 63, (b+1) & 63, (c+1) & 63
    p = (L[a, b, c]*(1-fx)+L[a1, b, c]*fx)*(1-fy)+(L[a, b1, c]*(1-fx)+L[a1, b1, c]*fx)*fy; q = (L[a, b, c1]*(1-fx)+L[a1, b, c1]*fx)*(1-fy)+(L[a, b1, c1]*(1-fx)+L[a1, b1, c1]*fx)*fy; return p*(1-fz)+q*fz
@nb.njit(fastmath=True, parallel=False)
def fill(D, B, C, R, W, S, t, L, lo, h, mask, mlo, mres):
    """D: density, B: share of blue. C, R, W, S: middle, radius, weight, seed and colour of each puff."""
    nx, ny, nz = D.shape; mh, mw = mask.shape
    for k in range(C.shape[0]):
        r = R[k]*1.45; i0, i1 = max(0, int((C[k, 0]-r-lo[0])/h)), min(nx, int((C[k, 0]+r-lo[0])/h)+1); j0, j1 = max(0, int((C[k, 1]-r-lo[1])/h)), min(ny, int((C[k, 1]+r-lo[1])/h)+1); k0, k1 = max(0, int((C[k, 2]-r-lo[2])/h)), min(nz, int((C[k, 2]+r-lo[2])/h)+1); s = S[k, 0]; f0 = 1.7/R[k]
        for i in range(i0, i1):
            x = lo[0]+(i+.5)*h
            for j in range(j0, j1):
                y = lo[1]+(j+.5)*h
                for m in range(k0, k1):
                    z = lo[2]+(m+.5)*h; dx, dy, dz = x-C[k, 0], y-C[k, 1], z-C[k, 2]; d = math.sqrt(dx*dx+dy*dy+dz*dz)/R[k]
                    if d > 1.45: continue
                    p_ = (dx*S[k, 2]+dz*S[k, 3])*.55; u, v, w = (dx-p_*S[k, 2])*f0+s*7.3, dy*f0+s*3.1, (dz-p_*S[k, 3])*f0+s*5.7-t*.02; n = 0.; a = .5; q = 1.
                    for o in range(6): e = vn(u*q, v*q, w*q+t*.012*o, L); n += a*(1-2*abs(e)*1.3 if o < 2 else e); a *= .62; q *= 2.07
                    g = 1.-d+.62*n-.10
                    if g <= 0: continue
                    g = min(1., g*3.2); g = g*g*(3-2*g)*W[k]; a_ = D[i, j, m]; D[i, j, m] = a_+g; B[i, j, m] += g*S[k, 1]
    for i in range(nx):                                                                      # before the digits the air stays clear
        for m in range(nz):
            x, z = lo[0]+(i+.5)*h, lo[2]+(m+.5)*h; a = int((mlo[1]-z*100)*mres); b = int((x*100-mlo[0])*mres); v = mask[min(max(a, 0), mh-1), min(max(b, 0), mw-1)]
            for j in range(ny):
                y = lo[1]+(j+.5)*h
                if y < .55: q = 1-v*.965; D[i, j, m] *= q; B[i, j, m] *= q
@nb.njit(fastmath=True)
def light(D, T, d, h, k):
    """How much sun is left in every cell: a sweep along the sun's way (d: direction the light flies, d[2] < 0)."""
    nx, ny, nz = D.shape; sx, sy = d[0]/-d[2], d[1]/-d[2]; l = h*math.sqrt(1+sx*sx+sy*sy)*k
    T[:, :, nz-1] = 1.
    for m in range(nz-2, -1, -1):
        for i in range(nx):
            for j in range(ny):
                x, y = i-sx, j-sy; a, b = int(math.floor(x)), int(math.floor(y)); fx, fy = x-a, y-b
                if a < 0 or b < 0 or a >= nx-1 or b >= ny-1: T[i, j, m] = 1.; continue
                t = (T[a, b, m+1]*(1-fx)+T[a+1, b, m+1]*fx)*(1-fy)+(T[a, b+1, m+1]*(1-fx)+T[a+1, b+1, m+1]*fx)*fy; e = (D[a, b, m+1]*(1-fx)+D[a+1, b, m+1]*fx)*(1-fy)+(D[a, b+1, m+1]*(1-fx)+D[a+1, b+1, m+1]*fx)*fy; T[i, j, m] = t*math.exp(-e*l)
@nb.njit(fastmath=True)
def look(D, B, T, lo, h, eye, M, foc, w, hh, sy, y0, y1, k, cb, cw, sun, sky, out):
    """Rays through the slab y0..y1, front to back. out: colour and cover."""
    nx, ny, nz = D.shape; ds = h*1.5
    for r in range(hh):
        for c in range(w):
            a, b = (c+.5-w/2)/foc, -(r+.5-hh/2)/foc+sy; dx, dy, dz = M[0, 0]*a+M[0, 1]*b-M[0, 2], M[1, 0]*a+M[1, 1]*b-M[1, 2], M[2, 0]*a+M[2, 1]*b-M[2, 2]; l = math.sqrt(dx*dx+dy*dy+dz*dz); dx /= l; dy /= l; dz /= l; t0, t1 = (y0-eye[1])/dy, (y1-eye[1])/dy; t = t0+ds*((c*7+r*13) % 16)/16.; A = 1.; R0 = G0 = B0 = 0.
            while t < t1 and A > .015:
                x, y, z = (eye[0]+dx*t-lo[0])/h-.5, (eye[1]+dy*t-lo[1])/h-.5, (eye[2]+dz*t-lo[2])/h-.5; i, j, m = int(math.floor(x)), int(math.floor(y)), int(math.floor(z)); t += ds
                if i < 0 or j < 0 or m < 0 or i >= nx-1 or j >= ny-1 or m >= nz-1: continue
                fx, fy, fz = x-i, y-j, z-m; e = 0.; bl = 0.; li = 0.
                for p in (0, 1):
                    for q in (0, 1):
                        for s in (0, 1): g = (fx if p else 1-fx)*(fy if q else 1-fy)*(fz if s else 1-fz); e += g*D[i+p, j+q, m+s]; bl += g*B[i+p, j+q, m+s]; li += g*T[i+p, j+q, m+s]
                if e < 1e-4: continue
                bl = min(1., bl/e); o = 1-math.exp(-e*k*ds); li2 = .72*li+.28*li**.35
                for ch in range(3):
                    v = (cb[ch]*bl+cw[ch]*(1-bl))*(sun[ch]*li2+sky[ch])*o*A
                    if ch == 0: R0 += v
                    elif ch == 1: G0 += v
                    else: B0 += v
                A *= 1-o
            out[r, c, 0], out[r, c, 1], out[r, c, 2], out[r, c, 3] = R0, G0, B0, 1-A
def puffs(t):
    """The burst: throws in all directions out of one point low behind the digits, quick at first, then hanging in the air."""
    g = np.random.default_rng(21); C, R, W, S = [], [], [], []; e = 1-np.exp(-max(t+3.5, .05)/5.5)
    for k in range(92):
        a = g.uniform(-.15, 1.15)*math.pi if k < 62 else g.uniform(1.05, 1.95)*math.pi; far = g.uniform(1.0, 7.4)*(1. if k < 62 else .85); dep = g.uniform(-1.4, 3.2); blue = 1. if g.uniform() < .74 or dep > 1.6 else g.uniform(0, .5); r1 = g.uniform(.75, 2.1); s = far*(e+.010*t); C.append([math.cos(a)*s*.80, .5+dep*e, -2.+math.sin(a)*s*(1. if math.sin(a) > 0 else 1.15)-.0009*t*t]); R.append(r1*(.22+.85*e+.006*t)); W.append((.35+1.0*math.exp(-max(t, 0)/20.))*g.uniform(.55, 1.2)); S.append([k+1., blue, math.cos(a), math.sin(a)])
    return tuple(np.array(v, np.float64) for v in (C, R, W, S))
class Cloud:
    def __init__(s, mask, mlo, mres, d): s.mask, s.mlo, s.mres, s.d = mask.astype(np.float32), np.array(mlo, float), mres, np.array(d, float); s.D, s.B, s.T = (np.zeros(N, np.float32) for _ in range(3))
    def draw(s, t, eye, M, foc, w, h, sy, slabs, cols):
        s.D[:] = 0; s.B[:] = 0; fill(s.D, s.B, *puffs(t), float(t), LAT, LO, H, s.mask, s.mlo, s.mres); light(s.D, s.T, s.d, H, 1.9); O = []
        for y0, y1 in slabs: o = np.zeros((h, w, 4), np.float32); look(s.D, s.B, s.T, LO, H, eye, M, foc, w, h, sy, y0, y1, 3.4, *cols, o); O.append(o)
        return O

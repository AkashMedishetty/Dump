"""A black hole, light by light: every ray of the picture is bent the way it is in curved space (Schwarzschild), through a disc of hot gas that turns. Units: radius of the horizon = 1.
python hole.py <out.jpg> <width> <height> [t]"""
import sys, math, numpy as np, numba as nb, cv2, time; sys.path.insert(0, '/home/user/Dump/purplehat/2027/film')
@nb.njit(fastmath=True, cache=True)
def h3(i, j, k): n = (i*374761393+j*668265263+k*2147483647) & 0xffffffff; n = ((n ^ (n >> 13))*1274126177) & 0xffffffff; return ((n ^ (n >> 16)) & 0xffffff)/16777215.
@nb.njit(fastmath=True, cache=True)
def vn(x, y, z, py):
    """Value noise; it repeats in y every py cells, so that it closes round the disc."""
    i, j, k = math.floor(x), math.floor(y), math.floor(z); a, b, c = x-i, y-j, z-k; a, b, c = a*a*(3-2*a), b*b*(3-2*b), c*c*(3-2*c); i, j, k = int(i), int(j), int(k); j0, j1 = j % py, (j+1) % py
    return ((h3(i, j0, k)*(1-a)+h3(i+1, j0, k)*a)*(1-b)+(h3(i, j1, k)*(1-a)+h3(i+1, j1, k)*a)*b)*(1-c)+((h3(i, j0, k+1)*(1-a)+h3(i+1, j0, k+1)*a)*(1-b)+(h3(i, j1, k+1)*(1-a)+h3(i+1, j1, k+1)*a)*b)*c
@nb.njit(fastmath=True, cache=True)
def gas(r, a, z, t):
    """How much glows at this place of the disc: long threads, drawn out by the turning (the inside turns faster)."""
    w = 2.1/r**1.5; s = 0.; q = 1.; n = 0.
    for ph in range(2):                                                                   # two layers of flow that take over from each other, so that it never winds up
        c = (t*.16+ph*.5) % 1.; g = 1-abs(2*c-1); b = a+w*(c-.5)*9.+ph*2.4; u = b/(2*math.pi); u -= math.floor(u); f = 0.; am = .55; sr = 3.4; sa = 5
        for o in range(5): f += am*vn(r*sr+ph*31, u*sa, o*7.3+ph*3.1, sa); am *= .56; sr *= 1.95; sa *= 2
        n += g*f; q = 1.
    return n
@nb.njit(parallel=True, fastmath=True, cache=True)
def trace(W, H, C, R, U, F, foc, t, RI, RO, sky, k_sky, warm):
    out = np.zeros((H, W, 3), np.float32); hs, ws = sky.shape[0], sky.shape[1]
    for y in nb.prange(H):
        for x in range(W):
            col0 = col1 = col2 = 0.; hits = 0
            for s in range(2):
                sx, sy = (x+.25+.5*s-W/2)/H, (H/2-(y+.75-.5*s))/H; dx, dy, dz = F[0]*foc+R[0]*sx+U[0]*sy, F[1]*foc+R[1]*sx+U[1]*sy, F[2]*foc+R[2]*sx+U[2]*sy; l = 1/math.sqrt(dx*dx+dy*dy+dz*dz); vx, vy, vz = dx*l, dy*l, dz*l; px, py, pz = C[0], C[1], C[2]; hx, hy, hz = py*vz-pz*vy, pz*vx-px*vz, px*vy-py*vx; h2 = hx*hx+hy*hy+hz*hz; tr = 1.; c0 = c1 = c2 = 0.; dead = False
                for i in range(420):
                    r2 = px*px+py*py+pz*pz; r = math.sqrt(r2)
                    if r < 1.0: dead = True; break
                    if r > 46. and px*vx+py*vy+pz*vz > 0: break
                    d = min(max(.045*(r-.85), .012), 1.4)
                    if abs(pz) < 1.2 and r < RO+2: d = min(d, max(.02, .30*abs(pz)+.028))
                    a = -1.5*h2/(r2*r2*r); vx += a*px*d; vy += a*py*d; vz += a*pz*d; px += vx*d; py += vy*d; pz += vz*d; rr = math.sqrt(px*px+py*py); th = .035+.045*rr*.32
                    if rr > RI*.82 and rr < RO and abs(pz) < 3.2*th and tr > .01:
                        den = math.exp(-(pz/th)**2)*min(1., max(0., (rr-RI*.82)/(.42)))*min(1., max(0., (RO-rr)/(RO*.42)))
                        if den > .004:
                            an = math.atan2(py, px); n = gas(rr, an, pz, t); n = min(1.6, max(0., (n-.40)*3.1)); den *= .12+n*n; ph = 1/math.sqrt(rr); bx, by = -py/rr*ph*.74, px/rr*ph*.74; lv = math.sqrt(vx*vx+vy*vy+vz*vz); mu = -(bx*vx+by*vy)/lv; g = math.sqrt(max(.02, 1-1.5/max(rr, 1.51)))/(1-mu); T = (RI/rr)**.72*g; I = den*T**3.4*g*d*5.2; e = 1-math.exp(-den*d*2.4); hot = min(1., max(0., (T-.30)/.72))
                            if warm: q0, q1, q2 = 1.0, .20+.72*hot, .035+.80*hot**1.7
                            else: q0, q1, q2 = .055+.86*hot**1.5, .22+.74*hot, 1.0
                            c0 += tr*I*q0; c1 += tr*I*q1; c2 += tr*I*q2; tr *= 1-e*.62
                if not dead:
                    l = 1/math.sqrt(vx*vx+vy*vy+vz*vz); la = math.asin(max(-1., min(1., vz*l))); lo = math.atan2(vy, vx); fy, fx = (.5-la/math.pi)*(hs-1), (lo/(2*math.pi)+.5)*(ws-1); iy, ix = int(fy), int(fx); wy, wx = fy-iy, fx-ix; iy1, ix1 = min(iy+1, hs-1), (ix+1) % ws
                    for c in range(3):
                        v = (sky[iy, ix, c]*(1-wx)+sky[iy, ix1, c]*wx)*(1-wy)+(sky[iy1, ix, c]*(1-wx)+sky[iy1, ix1, c]*wx)*wy; v *= tr*k_sky
                        if c == 0: c0 += v
                        elif c == 1: c1 += v
                        else: c2 += v
                col0 += c0; col1 += c1; col2 += c2
            out[y, x, 0], out[y, x, 1], out[y, x, 2] = col0/2, col1/2, col2/2
    return out
def stars(h=2048, seed=2, n=26000):
    """A sky without a moon: many faint stars, few bright ones, a band of dust and light across it."""
    g = np.random.default_rng(seed); w = 2*h; A = np.zeros((h, w, 3), np.float32); v = g.normal(size=(n, 3)); m = g.random(n) < .62; v[m, 2] *= .16; R = np.array([[1, 0, 0], [0, .36, -.93], [0, .93, .36]]); v = v@R.T; v /= np.linalg.norm(v, axis=1)[:, None]; y, x = ((.5-np.arcsin(v[:, 2])/np.pi)*(h-1)).astype(int), ((np.arctan2(v[:, 1], v[:, 0])/(2*np.pi)+.5)*(w-1)).astype(int); b = .10/(g.random(n)*.985+.015)**1.15; c = np.stack([.75+.45*g.random(n), .85+.12*g.random(n), .80+.55*g.random(n)], 1); np.add.at(A, (y, x), np.float32(b[:, None]*c)); A = A+cv2.GaussianBlur(A, (0, 0), 1.1)*1.2
    la, lo = np.meshgrid(np.linspace(np.pi/2, -np.pi/2, h//4), np.linspace(-np.pi, np.pi, w//4), indexing='ij'); P = np.stack([np.cos(la)*np.cos(lo), np.cos(la)*np.sin(lo), np.sin(la)], -1)@R; N = np.zeros(la.shape); am = 1.; f = 3.
    for o in range(6): q = g.normal(size=(3, 3)); N += am*np.sin((P@q[0])*f+2*np.sin((P@q[1])*f*1.3)+3*np.sin((P@q[2])*f*.6)); am *= .6; f *= 1.9
    B = np.exp(-(P[..., 2]/.20)**2)*np.clip(.42+.22*N, 0, 1.4); B = np.stack([B*.62, B*.55, B*.72], -1)*.030; return A+cv2.resize(np.float32(B), (w, h), interpolation=cv2.INTER_CUBIC)
def view(W, H, dist, el, az, lens, roll, at=(0, 0, 0), t=0., warm=False, RI=2.55, RO=11., k_sky=1., sky=None):
    e, a = math.radians(el), math.radians(az); C = np.array([dist*math.cos(e)*math.cos(a), dist*math.cos(e)*math.sin(a), dist*math.sin(e)]); F = np.array(at)-C; F /= np.linalg.norm(F); R = np.cross(F, [0, 0, 1.]); R /= np.linalg.norm(R); U = np.cross(R, F); c, s = math.cos(math.radians(roll)), math.sin(math.radians(roll)); R, U = R*c+U*s, U*c-R*s; return trace(W, H, C, R, U, F, lens/36., t, RI, RO, stars() if sky is None else sky, k_sky, warm)
if __name__ == '__main__':
    from phe3d import grade as G; out, W, H = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); t = float(sys.argv[4]) if len(sys.argv) > 4 else 3.; S = stars(); t0 = time.time(); K = [view(W, H, 26., 7., -90., 34., -17., (0, 0, 0), t, w, sky=S) for w in (False, True)]; print('%.1f s for two' % (time.time()-t0)); O = [np.uint8(G.finish3(A, 0, bloom=.22, thr=.8, halo=.05, vig=.16, contrast=1.08, sat=1.05, lilac=.4, deep=5.)*255+.5) for A in K]; cv2.imwrite(out, np.concatenate([O[0], O[1]], 1)[..., ::-1], [1, 92])

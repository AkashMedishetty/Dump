"""The fire: a small flow simulation in the plane of the wall (stable fluid, buoyancy, swirl kept alive), worked out once and kept in the cache.
fire() -> heat (layers, frames, n, n) and age of the same shape, both uint8; x from -W/2 to W/2, z from Z0 to Z0 + W, row 0 at the bottom."""
import os, math, numpy as np
from numba import njit, prange
N, W, Z0, WARM, FR = 448, 700., 60., 26, 84
P = '/opt/phe/cache/wall_fire6.npz'
@njit(fastmath=True, nogil=True)
def advect(q, u, w):
    n = q.shape[0]; o = np.empty_like(q)
    for i in range(n):
        for j in range(n):
            y = min(max(i-w[i, j], 0.), n-1.001); x = (j-u[i, j]) % (n-1); a = int(y); b = int(x); fy = y-a; fx = x-b; o[i, j] = (q[a, b]*(1-fx)+q[a, b+1]*fx)*(1-fy)+(q[a+1, b]*(1-fx)+q[a+1, b+1]*fx)*fy
    return o
def sharp(q, u, w):
    a = advect(q, u, w); b = advect(a, -u, -w); c = a+.5*(q-b); return np.clip(c, 0, None)*.6+.4*a
def simulate(src, seed, rise=1.):
    """src(t, X, Z, noise) -> 0..1 where fuel burns. t in frames, may be negative while it warms up."""
    g = np.random.default_rng(seed); n = N; h = W/n; X, Z = np.meshgrid((np.arange(n)+.5)*h-W/2, Z0+(np.arange(n)+.5)*h); u = np.zeros((n, n)); w = u.copy(); T = u.copy(); A = u.copy(); kx, ky = np.fft.rfftfreq(n)*2*np.pi, np.fft.fftfreq(n)[:, None]*2*np.pi; k2 = kx**2+ky**2; k2[0, 0] = 1; vis = np.exp(-k2*.10); out, age = [], []; S = 3
    kk = np.hypot(np.fft.rfftfreq(n)*n, np.fft.fftfreq(n)[:, None]*n)
    def noise(lo, hi): q = np.fft.irfft2(np.fft.rfft2(g.standard_normal((n, n)))*np.exp(-(lo/(kk+1e-6))**4-(kk/hi)**4), s=(n, n)); return q/q.std()
    B = [noise(5, 26) for _ in range(9)]; C = [noise(6, 40) for _ in range(9)]
    for s in range((WARM+FR)*S):
        t = s/S-WARM; p = (t+WARM)/11.; i = int(p) % 8; e = p-int(p); nb = B[i]*math.cos(e*math.pi/2)+B[i+1]*math.sin(e*math.pi/2); nc = C[i]*math.cos(e*math.pi/2)+C[i+1]*math.sin(e*math.pi/2); f = src(t, X, Z, nb)
        T = np.maximum(T, f*(1+.25*nc)); A = np.where(f > .3, 0., A+1./S); w += (1.5*rise*T)/S; w = np.maximum(w, f*7.5*rise); u += .10*nc*np.minimum(T, 1)/S
        om = np.gradient(w, axis=1)-np.gradient(u, axis=0); ab = np.abs(om); gx, gz = np.gradient(ab, axis=1), np.gradient(ab, axis=0); l = np.hypot(gx, gz)+1e-5; u += .42*(gz/l)*om/S; w -= .42*(gx/l)*om/S
        q = np.fft.rfft2(u), np.fft.rfft2(w); dv = np.fft.rfft2(f*.30*rise-(f*.30*rise).mean()); d = (kx*q[0]+ky*q[1]+1j*dv)/k2; u, w = np.fft.irfft2((q[0]-kx*d)*vis, s=(n, n)), np.fft.irfft2((q[1]-ky*d)*vis, s=(n, n)); sp = 1/(1+(np.hypot(u, w)/19)**4)**.25; u *= .985*sp; w *= .985*sp; w -= w.mean()*0
        us, ws = u/S, w/S; T = sharp(T, us, ws); A = advect(A, us, ws); u, w = advect(u, us, ws), advect(w, us, ws); T = np.maximum(T-(.006+.052*sm(A, 7, 24*rise)*(1.2-np.minimum(T, 1)))/S, 0)
        if s % S == 0 and t >= 0: out.append(np.uint8(np.clip(blur(T), 0, 1.3)/1.3*255)); age.append(np.uint8(np.clip(blur(A)*6, 0, 255)))
    return np.array(out[:FR]), np.array(age[:FR])
R_, SILL, SPR = 125., 130., 395.
sm = lambda x, a, b: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
def blur(q):
    import cv2; return cv2.GaussianBlur(q, (0, 0), .9)
def inner(t, X, Z, n):
    """Along the sill, deep in the niche."""
    go = sm(t, -24, -4); return np.exp(-((Z-SILL-6)/9)**2)*(np.abs(X) < 112*max(go, .05))*sm(n, -.9, .5)*go
def outer(t, X, Z, n):
    """Along the edge of the arch, later along the cornice and up the pilasters."""
    r = np.hypot(X, np.maximum(Z-SPR, 0)); edge = np.exp(-((r-140)/8)**2)*(Z > SILL); a = np.where(Z < SPR, (Z-SILL)/265*.45, .45+.55*np.clip((Z-SPR)/R_, 0, 1)); go = sm(t, 6, 34); s = edge*(a < go*1.02)*sm(n, -.5, .7)*sm(t, 4, 14)*.95
    c = np.exp(-((Z-706)/7)**2)*(np.abs(X) < 300*sm(t, 26, 48))*sm(n, -.1, 1.)*sm(t, 26, 38); q = np.exp(-((np.abs(X)-235)/17)**2)*(Z < 60+520*sm(t, 14, 46))*(Z > 60)*sm(n, .1, 1.1)*sm(t, 14, 26)*.9; return np.maximum(np.maximum(s, c), q)
def fire():
    if not os.path.exists(P):
        from concurrent.futures import ThreadPoolExecutor as Pool
        with Pool(2) as p: a, b = p.map(lambda q: simulate(*q), ((inner, 3, 1.25), (outer, 8, .72)))
        t = P+'%d.npz' % os.getpid(); np.savez(t, h=np.stack([a[0], b[0]]), a=np.stack([a[1], b[1]])); os.replace(t, P)
    z = np.load(P); return z['h'], z['a']
def colour(h, a, tip=26., gain=1.):
    """Heat and age -> light (n, n, 3) and cover (n, n): electric blue, white where it is hottest, gold at the tips."""
    import cv2
    T = h.astype(np.float32)/255*1.3; A = a.astype(np.float32)/6; B = lambda q, r: cv2.GaussianBlur(q, (0, 0), r); T = B(T, 1.1); A = (B(A*T, 5.)+1e-3)/(B(T, 5.)+1e-3); d = np.clip(T/1.05, 0, 1); f = np.clip(.42+1.5*(T-B(T, 5.))+1.1*(T-B(T, 14.)), .10, 1.5)          # age of what burns, not of the air beside it; f: filaments
    g = sm(A, tip*.42, tip*1.0); b = (d**2.1*f)[..., None]*np.array([.012, .125, 1.9], np.float32)*1.1+(np.clip(T-.62, 0, 1)**1.5*np.clip(f-.35, 0, 1)*(1-sm(A, 2, 14)))[..., None]*np.array([2.2, 3.3, 4.2], np.float32)*.42; o = (d**1.5*f)[..., None]*np.array([3.6, 1.95, .10], np.float32)*.68
    return (b*((1-g)**1.5)[..., None]+o*(g**1.5)[..., None])*gain, np.clip(d**1.6, 0, 1)*.30
if __name__ == '__main__':
    import time, cv2; t = time.time(); h, a = fire(); print(h.shape, h.mean((1, 2, 3)) if h.ndim == 4 else '', time.time()-t); R = []
    for f in (4, 20, 36, 50, 62, 74): x = colour(h[0, f], a[0, f])[0]+colour(h[1, f], a[1, f])[0]; R.append(np.uint8(np.clip(1-np.exp(-x*1.2), 0, 1)**.45*255)[::-1, :, ::-1])
    cv2.imwrite('/tmp/o/fire.jpg', np.hstack(R))

"""Fire and smoke for "The lamp.", worked out as light, not drawn: a flame is a hollow sheath of glowing soot round a line that sways, blue at its root, seen through itself; smoke is one thin sheet that rises, stretches and folds, and is bright where it folds.
Pictures are linear light, (h, w, 4): what it gives and how much it covers. One picture spans SPAN flame heights, foot of the flame at (.5, FOOT)."""
import math, numpy as np, numba as nb
SPAN, FOOT = 1.7, .14
def ss(x, a, b): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def wob(x, t, s, k=(1., 2.3, 4.1), w=(1., 1.9, 3.3), a=(.6, .3, .14)):
    """Something that runs up along x and changes with time t (seconds). -1..1"""
    return sum(A*np.sin(2*math.pi*(K*x-W*t)+s*(i+1)*2.399+i) for i, (K, W, A) in enumerate(zip(k, w, a)))
@nb.njit(fastmath=True, parallel=False)
def _near(X, Y, cx, cy, n):
    """Nearest place on the line: how far along (0..1), and how far off."""
    h, w = X.shape; V = np.empty((h, w), np.float32); D = np.empty((h, w), np.float32)
    for i in range(h):
        for j in range(w):
            b = 1e9; bv = 0.
            for k in range(n-1):
                dx, dy = cx[k+1]-cx[k], cy[k+1]-cy[k]; q = dx*dx+dy*dy+1e-12; u = ((X[i, j]-cx[k])*dx+(Y[i, j]-cy[k])*dy)/q; u = 0. if u < 0 else 1. if u > 1 else u; ex, ey = X[i, j]-cx[k]-u*dx, Y[i, j]-cy[k]-u*dy; d = ex*ex+ey*ey
                if d < b: b = d; bv = (k+u)/(n-1)
            V[i, j] = bv; D[i, j] = math.sqrt(b)
    return V, D
def flame(px, t, seed=0., h=1., fat=.125, lean=0., sway=.05, rough=0., soot=1., blue=1., power=1., wick=1., light=4.6, low=0., tip=0.):
    """One flame at the moment t (seconds). h: height against the full one; lean: how far the wind lays it down (1 = flat); sway: how much its tip wanders; rough: torn edges (a match that flares); soot: 0 leaves only the blue."""
    h = max(h, .02); s = SPAN/px; X, Y = np.meshgrid(((np.arange(px)+.5)*s-SPAN/2).astype(np.float32), (SPAN*(1-FOOT)-(np.arange(px)+.5)*s).astype(np.float32)); n = 34; v = np.linspace(0, 1, n)
    a = math.pi/2*(1-np.sign(lean)*min(abs(lean), 1.25)*.93*(1-np.exp(-v*(3.+3*abs(lean)))))+(sway*3.4*v**1.3*wob(v*.55, t*1.15, seed)); st = h/(n-1); cx = np.r_[0, np.cumsum(np.cos(a[1:])*st)]; cy = np.r_[0, np.cumsum(np.sin(a[1:])*st)]
    if rough: X = X+(rough*.09*ss(Y, .02, .5)*wob(Y*1.9+X*1.2, t*1.7, seed+3)).astype(np.float32); Y = Y+(rough*.06*wob(X*3.1+Y*.8, t*1.3, seed+5)).astype(np.float32)
    V, D = _near(X, Y, cx.astype(np.float32), cy.astype(np.float32), n); F = fat*(.45+.55*h**.5)*(1+.10*sway/.05*.4*wob(V*.9, t*1.5, seed+1)+rough*.35*wob(V*1.7, t*2.1, seed+2)); w = F*2.02*(V+.06)**.44*np.maximum(1-V, 0)**1.08*(1+.20*np.exp(-((V-.15)/.16)**2))+.007+.020*tip*ss(V, .55, .95); r = D/w
    e = np.clip(1-r*r, 0, 1); body = e**.85; halo = np.exp(-np.maximum(r-.8, 0)**2/.10)*(1-e)*.10*(1-V)**.4                                                                       # light through the sheath; a breath of light outside it
    so = soot*ss(V, .06-low*.12, .40-low*.18)*(1-.42*V**1.6)*(1-.88*ss(V, .74, 1.03))*(1-.75*tip*ss(V, .70, 1.0)); hole = 1-.80*wick*np.exp(-(r/.62)**2)*np.exp(-((V-.10)/.15)**2); k = np.clip(so*(body+halo*.6)*hole, 0, None); hot = np.clip(e*1.15-V*.55, 0, 1)[..., None]; C = np.float32([1., .47, .030])*(1-hot)+np.float32([1., .79, .24])*hot
    sh = np.exp(-((r-.80)/.36)**2)*(1-ss(V, .02, .40))**1.3+.42*np.exp(-(r/.95)**4)*(1-ss(V, .0, .24)); B = (blue*.30*sh*min(1., h*1.6))[..., None]*np.float32([.045, .20, 1.])                                 # the blue root
    A = light*power*k[..., None]**1.12*C+B*power**.5; A = A*(1-ss(np.abs(X), SPAN*.44, SPAN*.5)*1.)[..., None]; return np.dstack([A.astype(np.float32), np.clip(k*.30, 0, .5).astype(np.float32)])
# ------------------------------------------------ smoke
def _modes(seed, n, k0, k1): g = np.random.default_rng(seed); k = np.exp(g.uniform(math.log(k0), math.log(k1), n)); a = g.uniform(0, 2*math.pi, n); return k*np.cos(a), k*np.sin(a), g.uniform(0, 6.28, n), k**-1.55, g.uniform(-1, 1, n)
@nb.njit(fastmath=True)
def _splat(I, P, sub, q):
    """A sheet given as a grid of points: every cell carries the same smoke, however far it is stretched."""
    na, ns, _ = P.shape; h, w = I.shape
    for i in range(na-1):
        for j in range(ns-1):
            m = q[i]/(sub*sub)
            if m <= 0: continue
            for a in range(sub):
                u = (a+((i*7+j*3) % 5)/5.)/sub; 
                for b in range(sub):
                    v = (b+((i*3+j*5) % 7)/7.)/sub; x = (P[i, j, 0]*(1-u)+P[i+1, j, 0]*u)*(1-v)+(P[i, j+1, 0]*(1-u)+P[i+1, j+1, 0]*u)*v; y = (P[i, j, 1]*(1-u)+P[i+1, j, 1]*u)*(1-v)+(P[i, j+1, 1]*(1-u)+P[i+1, j+1, 1]*u)*v; x0, y0 = int(math.floor(x)), int(math.floor(y))
                    if x0 < 0 or y0 < 0 or x0 >= w-1 or y0 >= h-1: continue
                    fx, fy = x-x0, y-y0; I[y0, x0] += m*(1-fx)*(1-fy); I[y0, x0+1] += m*fx*(1-fy); I[y0+1, x0] += m*(1-fx)*fy; I[y0+1, x0+1] += m*fx*fy
def smoke(px, times, birth, W=12., H=None, seed=1, rise=9., wide=.16, curl=1., calm=2.2, wind=None, dens=1., life=4.5, src=None, soft=.8, per=72):
    """Pictures of the smoke from a wick at every moment in times (seconds). px wide, W cm wide, H cm high, the wick at (W/2, 0). birth(t): how much is given off at the moment t. calm: height in cm where the thread begins to waver. wind(t) -> cm a second sideways. src(t) -> the wick's place (x, z)."""
    H = H or W*16/9; h = int(px*H/W); t0, t1 = min(times)-life*0, max(times); g = _modes(seed, 12, .42, 1.9); dt = 1/per; steps = np.arange(times[0], t1+dt, dt); ns = 26; P = np.zeros((0, ns, 3)); Q = np.zeros(0); B = np.zeros(0); out = []; todo = list(times)
    for t in steps:
        P0 = np.zeros((1, ns, 3)); u = np.linspace(-1, 1, ns); th = 1.1*math.sin(t*1.3+seed); P0[0, :, 0] = wide*u*math.cos(th); P0[0, :, 2] = wide*u*math.sin(th)
        if src: s = src(t); P0[0, :, 0] += s[0]; P0[0, :, 1] += s[1]
        P = np.concatenate([P0, P]); Q = np.r_[max(birth(t), 0.), Q]; B = np.r_[t, B]; keep = t-B < life; P, Q, B = P[keep], Q[keep], B[keep]
        z = P[..., 1]; am = curl*np.clip((z-calm*.25)/(calm*2.2), 0, 1.6)**1.4; vx = np.zeros_like(z); vy = np.zeros_like(z); vz = np.zeros_like(z)
        for kx, ky, ph, A, om in zip(*g): q = kx*(P[..., 0]+.55*P[..., 2])+ky*(z-rise*.72*t)+ph+om*t*1.4; c = A*np.cos(q); vx += c*ky; vy -= c*kx; vz += .5*A*np.sin(q*1.0+ph)*kx
        up = rise*(.55+.45*np.clip(z/3., 0, 1)); P = P+dt*np.stack([am*vx*1.25+(wind(t)*np.clip(z*.35+.15, 0, 1) if wind else 0), up+am*vy*1.0, am*vz*1.6], -1)
        while todo and t >= todo[0]-1e-6:
            todo.pop(0); I = np.zeros((h, px), np.float32); k = px/W; R = np.stack([(P[..., 0]+W/2)*k, h-1-P[..., 1]*k], -1).astype(np.float32); age = t-B; _splat(I, R, 9, (Q*np.exp(-age/life*2.2)*dens*30/ns*(k/45)**2*ss(age, 0, .06)).astype(np.float32)); import cv2; d1 = cv2.GaussianBlur(I, (0, 0), soft*k/45); d2 = cv2.GaussianBlur(I, (0, 0), 3.2*soft*k/45); y = np.linspace(1, 0, h)[:, None]; D = d1*(1-.45*y)+d2*(.22+.45*y); e = np.minimum(np.linspace(0, 1, px), np.linspace(1, 0, px)); D = D*ss(e, 0, .10)[None]*ss(1-y, 0, .10); out.append(1-np.exp(-D*1.6))
    return np.array(out, np.float32)
# ------------------------------------------------ the flare of a match: a small fire that is really simulated
@nb.njit(fastmath=True)
def _adv(q, u, v, dt):
    h, w = q.shape; o = np.zeros_like(q)
    for i in range(h):
        for j in range(w):
            y, x = i-dt*v[i, j], j-dt*u[i, j]; ym, xm = i-.5*dt*v[i, j], j-.5*dt*u[i, j]; a, b = min(max(int(ym+.5), 0), h-1), min(max(int(xm+.5), 0), w-1); y, x = i-dt*v[a, b], j-dt*u[a, b]; y = min(max(y, 0.), h-1.001); x = min(max(x, 0.), w-1.001); a, b = int(y), int(x); f, g = y-a, x-b
            o[i, j] = (q[a, b]*(1-g)+q[a, b+1]*g)*(1-f)+(q[a+1, b]*(1-g)+q[a+1, b+1]*g)*f
    return o
@nb.njit(fastmath=True)
def _press(u, v, p, it, src):
    h, w = u.shape
    for k in range(it):
        for c in range(2):
            for i in range(1, h-1):
                for j in range(1+(i+c) % 2, w-1, 2): p[i, j] += 1.8*(.25*(p[i-1, j]+p[i+1, j]+p[i, j-1]+p[i, j+1]-(.5*(u[i, j+1]-u[i, j-1]+v[i+1, j]-v[i-1, j])-src[i, j]))-p[i, j])
    for i in range(1, h-1):
        for j in range(1, w-1): u[i, j] -= .5*(p[i, j+1]-p[i, j-1]); v[i, j] -= .5*(p[i+1, j]-p[i-1, j])
def burn(frames, feed, W=7., H=12., px=224, seed=2, sub=6, foot=1.2, side=None, rad=.22, lift=1.6):
    """A burning spot at (W/2, foot): feed(f) is what it gives per frame f (0..1 and more). Returns heat and smoke per frame, first row on top."""
    ny = int(px*H/W); g = np.random.default_rng(seed); u, v, T, S, p = (np.zeros((ny, px), np.float64) for _ in range(5)); Y, X = np.mgrid[0:ny, 0:px]; c = px/W; out = []; import cv2
    for f in range(frames):
        q = feed(f)
        for s in range(sub):
            t = f+s/sub; x0 = px/2+(side(t) if side else 0)*c; d = np.hypot(X-x0, Y-foot*c)/(rad*c*(.7+.3*min(q, 2))); spot = np.exp(-d**4)*(1+.7*np.sin(X*.33+t*2.1+seed)*np.sin(Y*.27-t*1.7)); src = np.zeros_like(T)
            if q > 0: T = np.maximum(T, spot*min(1.25, .5+q*.8)*(q > .02)); S = np.maximum(S, spot*q*.6); src = spot*q*.085
            wz = np.gradient(v, axis=1)-np.gradient(u, axis=0); a = np.abs(wz); gy, gx = np.gradient(a); n = np.hypot(gx, gy)+1e-6; e = .22; u += e*gy/n*wz; v -= e*gx/n*wz; v += .30*lift*T*(px/224)-.02*S; r = cv2.GaussianBlur(g.normal(0, 1, (ny, px)), (0, 0), 5); u += r*T*.35
            _press(u, v, p, 26, src); u[:, :2] = u[:, -2:] = 0; u, v, T, S = (_adv(z, u, v, 1.) for z in (u, v, T, S)); T = np.maximum(T*(1-.018)-.0075*(1.3-T), 0); S *= .992; u *= .998; v *= .998
        out.append((T[::-1].copy(), S[::-1].copy()))
    return np.array([o[0] for o in out], np.float32), np.array([o[1] for o in out], np.float32)
def fire_light(T, S, light=8.):
    """Heat to light: soot shines from dark orange to near white, cold smoke only covers."""
    k = np.clip((T-.10)/.80, 0, 1.3)[..., None]; C = np.float32([1., .36, .035])*(1-np.clip(k, 0, 1))+np.float32([1., .74, .30])*np.clip(k, 0, 1); return np.dstack([light*k**1.7*C, np.clip(S*.25, 0, .6)]).astype(np.float32)
def sheet(I, path, exp_=1.): import cv2; a = np.clip(I*exp_, 0, None); a = 1-np.exp(-a*1.1); cv2.imwrite(path, (np.clip(a, 0, 1)**(1/2.2)*255).astype(np.uint8)[..., ::-1])
if __name__ == '__main__':
    import sys, time; o = '/tmp/claude-0/s/667881930674/scratchpad/'; T = time.time(); bg = np.float32([.004, .012, .05])
    F = [flame(420, .3, 1), flame(420, .8, 1, h=.8), flame(420, 1.3, 2, fat=.17, rough=.7, sway=.1), flame(420, .5, 3, lean=.5, h=.8), flame(420, .6, 3, lean=1., h=.55), flame(420, .9, 1, h=.22, soot=.15)]; print('six flames', time.time()-T); T = time.time(); sheet(np.hstack([f[..., :3]+bg*(1-f[..., 3:]) for f in F]), o+'flames.png')
    S = smoke(420, [.5, 1., 1.6, 2.4, 3.2], lambda t: 1. if t < 9 else 0, W=12.); print('smoke', time.time()-T); sheet(np.hstack([s[..., None]*np.float32([.55, .72, 1.])+bg for s in S]), o+'smoke.png'); T = time.time()
    B, K = burn(26, lambda f: 0 if f < 1 else 2.2*math.exp(-(f-1)/5.)+.35); print('burn', time.time()-T); sheet(np.hstack([fire_light(B[i], K[i])[..., :3]+bg for i in (2, 4, 6, 9, 12, 16, 20, 25)]), o+'burn.png')

"""What the frame itself draws in "The next room.": the largest firework ever, the earth that comes out of it, once around the world, and the halo that is a gas flame. Everything else is Blender's."""
from ten.nextroom.lights import *
import functools
HOT, BLUE, ICE = lin('#FFF6E0'), lin('#2F6BFF'), lin('#CFE0FF')
E_ = 11.                                                                                    # light of one town
@functools.lru_cache(1)
def shell():
    """Every spark belongs to a comet of the firework: which direction, how far back in the tail, how far beside it."""
    T = towns(); g = np.random.default_rng(21); K = 300; i = np.arange(K)+.5; z = 1-2*i/K; o = np.pi*(1+5**.5)*i; D = np.stack([np.sqrt(1-z*z)*np.cos(o), np.sqrt(1-z*z)*np.sin(o), z], -1)+g.normal(0, .035, (K, 3)); D /= np.linalg.norm(D, axis=1)[:, None]
    from scipy.spatial import cKDTree
    c = cKDTree(D).query(T['U'], workers=1)[1]; n = T['n']; inner = g.random(n) < .22; Di = D[c].copy(); K2 = 110; j = np.arange(K2)+.5; z2 = 1-2*j/K2; o2 = np.pi*(1+5**.5)*j+1.; D2 = np.stack([np.sqrt(1-z2*z2)*np.cos(o2), np.sqrt(1-z2*z2)*np.sin(o2), z2], -1); c2 = cKDTree(D2).query(T['U'], workers=1)[1]; Di[inner] = D2[c2[inner]]
    speed = np.where(inner, .46, 1.)*(1+np.where(inner, g.normal(0, .02, K2)[c2], g.normal(0, .05, K)[c])); back_ = g.random(n)**1.35; lit = g.random(n); return Di.astype(np.float32), speed.astype(np.float32), back_.astype(np.float32), inner, (T['r3']*.0052).astype(np.float32), lit.astype(np.float32), np.where(inner, c2+K, c)
def gone(tau): return 1-np.exp(-np.maximum(tau, 0)/4.4)
def hang(tau):
    """Where the sparks are, tau frames after the burst; from about frame 20 on time stands still."""
    D, v, b, inner, off, lit, c = shell(); tau = min(tau, 22.+.25*max(0., tau-22)); head = gone(tau)/gone(24.); tail = .72*smooth(ramp(tau, 1, 14)); r = v*head*(1-tail*b); return D*r[:, None]+off*(.25+head*(.5+1.9*b))[:, None]
def morph(t):
    """The way of every spark to its town, 0..1: those near home first, the others a little later."""
    T = towns(); a = np.arccos(np.clip(T['T']@T['T'][T['home']], -1, 1))/np.pi; s = 46+13*a+7*T['r']; u = np.clip((t-s)/17., 0, 1); return u*u*u*(u*(u*6-15)+10)
def where(t, B0):
    """All sparks at frame t of the shot."""
    tau = t-14.; P = hang(tau)
    if t > 45:
        T = towns(); u = morph(t)[:, None]; r = np.linalg.norm(P, axis=1)[:, None]; d = P/np.maximum(r, 1e-3); q = d+(T['T']-d)*u; q /= np.maximum(np.linalg.norm(q, axis=1), 1e-4)[:, None]; r1 = r+(1-r)*np.minimum(1, u*1.25)**.8+.05*np.sin(np.pi*u); P = q*r1
    return P
def towns_light(A, e, e0, k=1., lit=None, body=1., extra=1.):
    """The towns on the round earth, those behind it hidden as far as it is solid."""
    T = towns(); P = T['T']; q = e.w/1080; x, y, z = e.see(P); x0, y0, z0 = e0.see(P); v = e.C-P; vis = (P*v).sum(1)/np.linalg.norm(v, axis=1); m = (vis > 0) & (z > .02) & (z0 > .02) & (x > -60*q) & (x < e.w+60*q) & (y > -60*q) & (y < e.h+60*q)
    f = np.clip(vis[m]/.30, 0, 1)*k; L = T['w'][m]**2*f*(.30+1.9*T['r2'][m]**4); C = (GOLD+(WHITE-GOLD)*(T['r'][m]**3)[:, None])*L[:, None]
    if lit is not None: g = lit[m]; C = C*(g*np.sqrt(g)*smooth(np.clip((g-.25)/.30, 0, 1)))[:, None]+BLUE*(L*np.maximum(1-g/.35, 0)**2*.62)[:, None]             # from gold to blue through the dark, never through grey
    D = e.f/np.maximum(z[m], .02)/(e.f/2.9); s = .60*q*np.clip(D, 1, 5)**.8; lines(A, x0[m], y0[m], x[m], y[m], s, C*(E_*q*q*extra*np.clip(D, 1, 5)**1.25)[:, None]); return m, x, y, z
# ------------------------------------------------------------------ 06: the burst
@functools.lru_cache(1)
def ripple():
    g = np.random.default_rng(2); n = 512; F = np.fft.rfft2(g.normal(size=(n, n))); fy, fx = np.meshgrid(np.fft.fftfreq(n)*n, np.arange(n//2+1), indexing='ij'); k = np.hypot(fx, fy); W = np.where((k > 2) & (k < 60), k**-1.35, 0); a = np.fft.irfft2(F*W, (n, n)); return (a/a.std()).astype(np.float32)
def sea(L, hy, t, low=0.):
    """Below the horizon hy (pixels) the picture is the sea: it mirrors what is above it, broken by small waves."""
    h, w = L.shape[:2]; y0 = int(max(0, np.ceil(hy)))
    if y0 >= h: return L
    q = w/1080; Y, X = np.mgrid[y0:h, 0:w].astype(np.float32); d = np.maximum(Y-hy, .5)/q; dep = 900/(d+5.); N = ripple(); n1 = cv2.remap(N, ((X/q-540)*dep*.012+t*.9) % 511, (dep*9.+t*1.6) % 511, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP); n2 = cv2.remap(N, ((X/q-540)*dep*.045-t*1.3+99) % 511, (dep*31.+t*2.2) % 511, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP); n_ = n1*.65+n2*.35
    a = np.clip(d/60, .1, 1); sx = X+n_*(6+22*a)*q; sy = 2*(hy+low*q)-Y-np.abs(n_)*(10+150*a)*q; R = 0
    for o in (0., 26., 60., 110., 180.): R = R+cv2.remap(L, sx.astype(np.float32), (sy-o*a*q).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)/5
    F = (.42+.50*np.exp(-d/200))*(1+.75*np.clip(n_, -1.25, 1.8)); B = L.copy(); B[y0:] = R*F[..., None]*1.25+lin('#020817')*(.7+.6*np.clip(n_, 0, 2))[..., None]*(.35+.65*np.exp(-d/500))[..., None]; B[y0:] += L[y0:]; e = np.clip((np.arange(h, dtype=np.float32)-hy)/(2*q)+.5, 0, 1)[:, None, None]; return L*(1-e)+B*e
def eye6(t, w, h):
    """The lens drifts round the hanging sparks, so that one sees they are a ball."""
    u = smooth(ramp(t, 12, 74)); D = mix(3.3, 2.36, smooth(ramp(t, 8, 16))) if t < 16 else mix(2.36+.12*ramp(t, 16, 44), HOME['D'], smooth(ramp(t, 40, 76))); return Eye(unit(HOME['lat']-13*(1-u), HOME['lon']-46*(1-u))*D, (0, 0, 0), (0, 0, 1), HOME['lens'], w, h, 5*(1-u))
def burst(t, w, h):
    q = w/1080; T = towns(); e, e0 = eye6(t+.15, w, h), eye6(t-.15, w, h); tau = t-14; body = smooth(ramp(t, 54, 70)); hy = (1010+560*out3(ramp(t, 0, 14))+640*smooth(ramp(t, 40, 66)))*q; S = np.zeros((h, w, 3), np.float32); sky(S, e, .85*smooth(ramp(t, 0, 10))+.15); dy = int(round((hy-1570*q)*min(1, t < 14)))
    if dy: S = np.roll(S, dy, 0); S[:max(0, dy)] = 0
    A = np.zeros((h, w, 3), np.float32)
    if t < 15:                                                                              # what climbs: a head, and glitter that stays behind
        up_, g = e.R[1], np.random.default_rng(8); n = 9000; b = g.random(n)*15-1; pos = lambda s: -1.95*(1-np.clip(s/14., 0, 1)**.62); alive = np.clip(1-(t-b)/7., 0, 1)*(b < t); P = up_*(pos(b))[:, None]+g.normal(size=(n, 3))*(.004+.0065*np.maximum(t-b, 0)**.75)[:, None]-up_*(.0035*np.maximum(t-b, 0)**1.6)[:, None]; m = alive > 0; x, y, _ = e.see(P[m]); dots(A, x, y, .8*q, (GOLD+(HOT-GOLD)*g.random(m.sum())[:, None]**2)*(alive[m]**1.6*E_*3.2*q*q*g.random(m.sum()))[:, None])
        x1, y1, _ = e.see((up_*pos(np.array([t+.25])))[None, 0] if False else np.array([up_*pos(np.array(t+.25))])); x0, y0, _ = e.see(np.array([up_*pos(np.array(t-.6))])); lines(A, x0, y0, x1, y1, 4.*q, ICE[None]*16000*q*q)
    if tau > 0:
        D, v, b, inner, off, lit, c = shell(); P1, P0 = where(t+.15, 0), where(t-.15-1.1*(1-ramp(tau, 0, 9)), 0); u = morph(t); x, y, z = e.see(P1); x0, y0, _ = e0.see(P0); r = np.linalg.norm(P1, axis=1); hot = np.exp(-tau/4.5)
        tw = .45+1.1*np.maximum(0, np.sin(t*(.35+.5*T['r'])+T['r2']*40))**3; few = np.where(lit < .5, 1., .22); F = few*(1.3-.95*b)*tw*(1+4*hot)*np.where(inner, .8, 1.05); F = np.where(b < .035, F*6., F)          # the tail glitters, the head shines
        Cf = np.where(inner[:, None], BLUE*2.9+(ICE-BLUE)*(b[:, None] < .05), GOLD*1.15+(HOT-GOLD)*(np.exp(-b*9)*.8)[:, None])+HOT*2.2*hot
        v_ = e.C-P1; vis = (P1*v_).sum(1)/np.linalg.norm(v_, axis=1); front = np.clip(vis/.30, 0, 1); hid = np.where(vis > 0, 1., 1-body); Ft = T['w']**2*(.30+1.9*T['r2']**4)*(front*body+(1-body)*.6); Ct = GOLD+(WHITE-GOLD)*(T['r']**3)[:, None]
        k = u[:, None]; C = (Cf*(F*(1-.25*body))[:, None]*(1-k)+Ct*Ft[:, None]*k)*(hid*E_*q*q)[:, None]*(1+.9*np.sin(np.pi*u))[:, None]; s = (.72*(1-u)+.60*u)*q*np.clip(2.9/np.maximum(z, .3), .7, 1.5); lines(A, x0, y0, x, y, s, C)
        if tau < 7: X, Y = np.meshgrid(np.arange(w, dtype=np.float32)-w/2, np.arange(h, dtype=np.float32)-h/2); A += HOT*(np.exp(-np.sqrt(X*X+Y*Y)/(22*q*(1+tau*.6)))*1.6*np.exp(-tau/1.2))[..., None]
    A = glow(A*1.12, .10, ((2.5, .75), (9, .25)))
    if body > 0: G, hit, cs, p, N, d = ground(e, 1.); H_ = halo(p, hit, cs); m = up(hit.astype(np.float32), w, h).clip(0, 1)[..., None]; A = A+S*(1-m*body)+up(np.float32(G+H_*smooth(ramp(t, 58, 78))), w, h)*body
    else: A = A+S
    if hy < h: A = sea(A, hy, t, 70*smooth(ramp(t, 6, 15)))
    return A
# ------------------------------------------------------------------ 07: once around, with midnight
WAY = ((17.4, 78.4), (26, 57), (38, 32), (47, 10), (51, -8), (49, -38), (44, -66), (40, -84), (37, -106), (38, -124), (44, -152), (45, 172), (39, 145), (35, 126), (31, 110), (24, 93), (17.4, 78.4))
@functools.lru_cache(1)
def way():
    """The road round the world as points that are equally far apart: home, Europe, the Atlantic, America, the Pacific in the dark, Japan, home."""
    P = unit(*np.array(WAY, float).T); Q = [];
    for a, b in zip(P[:-1], P[1:]): o = np.arccos(np.clip(a@b, -1, 1)); u = np.linspace(0, 1, 200, endpoint=False)[:, None]; Q.append((np.sin((1-u)*o)*a+np.sin(u*o)*b)/np.sin(o))
    Q = np.vstack(Q); n = len(Q); g = np.exp(-.5*((np.arange(n)-n/2)/110.)**2); g /= g.sum(); Q = np.stack([np.fft.ifft(np.fft.fft(Q[:, i])*np.fft.fft(np.fft.ifftshift(g))).real for i in range(3)], 1); Q /= np.linalg.norm(Q, axis=1)[:, None]; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([Q, Q[:1]]), axis=0), axis=1))]; v = np.linspace(0, d[-1], 3601); return np.stack([np.interp(v, d, np.r_[Q[:, i], Q[0, i]]) for i in range(3)], 1)/1.
def on(s):
    """Place and direction on the road at s (0..1, goes on after 1)."""
    W = way(); n = len(W)-1; x = (s % 1.)*n; i = int(x); p = W[i]+(W[(i+1) % n]-W[i])*(x-i); q = W[(i+18) % n]-W[(i-18) % n]; p = p/np.linalg.norm(p); q = q-p*(q@p); return p, q/np.linalg.norm(q)
def turn(R0, R1, u):
    from scipy.spatial.transform import Rotation as Ro, Slerp
    return Slerp([0, 1], Ro.from_matrix(np.stack([R0, R1])))([u]).as_matrix()[0]
N7 = 84
@functools.lru_cache(1)
def stops():
    """How far along the road (0..1) the slow places are: Europe, the east of America, Japan."""
    W = way()[:-1]; f = lambda la, lo: float((W@unit(la, lo)).argmax()/len(W)); return f(45, 17), f(41, -72), f(35, 142)
@functools.lru_cache(1)
def clock7():
    """The ride in frames: on every second beat a place in slow motion, a whip across the sea in between. Returns frames, the lens's way (0..1) and the longitude of midnight, counted westwards from home."""
    a, b, c = stops(); K = [(0, 0.), (11, a-.006), (24, a+.012), (35, b-.004), (48, b+.014), (59, c-.004), (70, c+.010), (84, 1.)]; t = np.linspace(0, N7, 841); s = np.interp(t, *zip(*K)); g = np.exp(-.5*(np.arange(-40, 41)/15.)**2); g /= g.sum(); s = np.convolve(np.pad(s, 40, 'reflect', reflect_type='odd'), g, 'valid'); s = np.clip((s-s[0])/(s[-1]-s[0]), 0, 1)
    lon = np.degrees([np.arctan2(*on(v)[0][[1, 0]]) for v in np.minimum(s, .99999)]); west = np.maximum.accumulate(np.r_[0, np.cumsum(-((np.diff(lon)+180) % 360-180))]); d = np.interp(t, (0, 4, 11, 24, 33, 48, 57, 71, 84), (-3, 6, -8, 40, -10, 42, -10, 40, 40)); return t, s, np.maximum.accumulate(west+d)
def gait(t): T, s, m = clock7(); return float(np.interp(t, T, s))
def eye7(t, w, h):
    s = gait(t); p, q = on(min(s, .99999)); k = smooth(ramp(t, 1, 14))*(1-smooth(ramp(t, 66, 83))); D = np.exp(mix(np.log(HOME['D']-1), np.log(.29), smooth(ramp(t, 0, 13))*(1-smooth(ramp(t, 66, 84)))))+1; d = np.radians(53); f = np.cos(d)*q-np.sin(d)*p; b = p; r = np.cross((0, 0, 1.), b); r /= np.linalg.norm(r); R0 = np.stack([r, np.cross(b, r), b]); r = np.cross(f, p); r /= np.linalg.norm(r); R1 = np.stack([r, np.cross(r, f), -f]); e = Eye(p*D, (0, 0, 0), (0, 0, 1), mix(HOME['lens'], 20., k), w, h); e.R = turn(R0, R1, k); return e
@functools.lru_cache(1)
def born():
    """The frame in which midnight reaches each town."""
    T, s, m = clock7(); X = towns()['T']; lon = np.degrees(np.arctan2(X[:, 1], X[:, 0])); home = np.degrees(np.arctan2(way()[0][1], way()[0][0])); w = (home-lon) % 360.; w = np.where(w > 352, w-360, w); return np.interp(w, m, T, left=-3., right=N7+3.)
@functools.lru_cache(1)
def places():
    """The towns that get a firework of their own: never two close together, the bright ones first."""
    from scipy.spatial import cKDTree
    T = towns(); X = T['T']; g = np.argsort(-T['w']*(.6+.8*T['r'])); la, lo = np.degrees(np.arcsin(X[g, 2])), np.degrees(np.arctan2(X[g, 1], X[g, 0])); c = .8; key = np.floor(la/c).astype(int)*100000+np.floor(lo*np.cos(np.radians(la))/c).astype(int); g = g[np.sort(np.unique(key, return_index=True)[1])]; K = cKDTree(X[g]); gone_ = np.zeros(len(g), bool); keep = []
    for i in range(len(g)):
        if not gone_[i]: keep.append(g[i]); gone_[K.query_ball_point(X[g[i]], .030)] = True
    return np.array(keep)
def beam(A, x, y, r, C):
    """A soft round light without an edge."""
    h, w = A.shape[:2]; R = int(r*7); x0, x1, y0, y1 = max(0, int(x)-R), min(w, int(x)+R+1), max(0, int(y)-R), min(h, int(y)+R+1)
    if x0 < x1 and y0 < y1: X, Y = np.meshgrid(np.arange(x0, x1)+.5-x, np.arange(y0, y1)+.5-y); d = np.hypot(X, Y)/r; A[y0:y1, x0:x1] += (np.exp(-d)*np.clip(1-d/7, 0, 1)**2)[..., None].astype(np.float32)*C
def around(t, w, h):
    q = w/1080; T = towns(); e, e0 = eye7(t+.15, w, h), eye7(t-.15, w, h); k = smooth(ramp(t, 1, 13))*(1-smooth(ramp(t, 68, 82))); A = np.zeros((h, w, 3), np.float32); a = t-born(); s = gait(t)
    lit = np.where(a > 0, .60+.8*np.exp(-np.maximum(a, 0)/4.), 0.); lit = mix(np.ones_like(lit), lit, smooth(ramp(t, 0, 7))*(1-smooth(ramp(t, 70, 81)))); m, x, y, z = towns_light(A, e, e0, 1., lit, extra=mix(1., .62, k))
    near = np.where(m)[0]; near = near[z[near] < 1.0]
    if len(near) and k > .05:                                                               # a town that is near is a handful of lights
        n = 8; o = np.stack([np.roll(T['r3'], j*977, 0)[near] for j in range(n)], 1); P = (T['T'][near][:, None]*1.0004+o*.0036).reshape(-1, 3); x1, y1, z1 = e.see(P); x0, y0, z0 = e0.see(P); u = np.tile(np.linspace(0, 1, n), len(near)); g = lit[near]; L = np.repeat(T['w'][near]**2*(1-np.clip((z[near]-.6)/.40, 0, 1)), n)*(.05+.17*u**2); G = np.repeat(np.minimum(g, 1.6), n)[:, None]; C = ((GOLD+(WHITE-GOLD)*(u**2)[:, None])*G*G**.5+BLUE*.5*np.maximum(1-G, 0)**2)*L[:, None]; ok = (z1 > .03) & (z0 > .03); Z = np.clip(.55/z1, .4, 4); lines(A, x0[ok], y0[ok], x1[ok], y1[ok], (.60*q*Z**.55)[ok], (C*(E_*1.5*q*q*Z**1.1)[:, None])[ok])
    c = places(); c = c[(a[c] > 0) & (a[c] < 16) & (z[c] < 1.5) & (z[c] > .05) & ((T['T'][c]*(e.C-T['T'][c])).sum(1) > -.06)]
    if len(c) and k > .02:                                                                  # where midnight has just been, something goes up: a stem, then a ball of sparks
        g = np.random.default_rng(6); n = 46; F = g.normal(size=(n, 3)); F /= np.linalg.norm(F, axis=1)[:, None]; N = T['T'][c]; size = .019+.032*T['r2'][c]**1.6; ac = a[c]; top = N*(1+size*1.5*(1-np.exp(-ac/1.9)))[:, None]; hue = T['r3'][c, 0]; col = np.where((hue < -.45)[:, None], BLUE*3.2, np.where((hue < .10)[:, None], HOT*1.0, GOLD*1.5)); fade = np.exp(-np.maximum(ac-7, 0)/2.6)*k; x1, y1, z1 = e.see(top); x0, y0, z0 = e.see(N); ok = (z1 > .05) & (z0 > .05) & (ac < 6); Z = np.clip(.6/np.maximum(z1, .05), .3, 3); lines(A, x0[ok], y0[ok], x1[ok], y1[ok], (.6*q*Z**.5)[ok], (GOLD[None]*(np.exp(-ac/2.)*E_*14*q*q*Z)[:, None])[ok])
        o = ac > 1.4; ab = ac[o]-1.4; no = int(o.sum()); kind = np.where(T['r3'][c][o][:, 1] < -.35, 1, np.where(T['r3'][c][o][:, 1] > .75, 2, 0)); G_ = 9; Ea, Eb = eye7(t-.13, w, h), eye7(t+.13, w, h)                        # 0 chrysanthemum: tails of glitter; 1 peony: only the heads, in two shells; 2 willow: long gold threads that fall
        if no:
            v = (.80*(1-np.exp(-ab/np.where(kind == 2, 3.0, 2.3))))[:, None, None]*size[o][:, None, None]; Rn = np.stack([np.roll(F, i, 1)*(1 if i else -1) for i in range(3)])[np.arange(no) % 3]; b = (np.arange(G_)/G_)[None, None, :]; tl = np.where(kind == 1, 0., np.where(kind == 2, .85, .60))[:, None, None]*np.clip(ab/3., 0, 1)[:, None, None]; rad = v*(1-tl*b); sh = np.where((np.arange(n) % 3 == 0)[None] & (kind == 1)[:, None], .52, 1.)[..., None]; fall = (np.where(kind == 2, .0022, .0007)[:, None]*np.maximum(ab-2.5, 0)[:, None]**1.5)[..., None]*(1-.55*b)
            P1 = top[o][:, None, None]+Rn[:, :, None]*(rad*sh)[..., None]-N[o][:, None, None]*fall[..., None]; J = np.random.default_rng(12); jit = J.normal(0, 1, (n, G_, 3))*.007; P1 = P1+jit[None]*size[o][:, None, None, None]*(1+3*b[..., None]); br = np.exp(-b*np.where(kind == 2, 1.1, 2.4)[:, None, None])*np.where(b == 0, 3.4, .75)*np.where((kind == 1)[:, None, None], (b == 0)*2.2, 1.)*(.35+1.3*J.random((n, G_))**2)[None]*(.55+.9*np.maximum(0, np.sin(t*1.7+J.random((n, G_))*40)))[None]; br = br*((1+3.*np.exp(-ab/1.3))*fade[o])[:, None, None]; C = np.repeat(np.where((kind == 2)[:, None], GOLD*1.6, col[o]), n*G_, 0)*br.reshape(-1, 1)
            hot = np.exp(-ab/1.6).repeat(n*G_)[:, None]; C = C*(1-hot*.5)+HOT*br.reshape(-1, 1)*hot*.6; P1 = P1.reshape(-1, 3)
            xa, ya, za = Ea.see(P1); xb, yb, zb = Eb.see(P1); ok = (za > .05) & (zb > .05); Z = np.clip(.6/np.maximum(zb, .05), .3, 3); lines(A, xa[ok], ya[ok], xb[ok], yb[ok], (.56*q*Z**.55)[ok], (C*(E_*3.6*q*q*Z**1.3)[:, None])[ok])
        for i in np.where(ab < 2.5)[0]:                                                      # the flash lights the ground
            xx, yy, zz = (v[0] for v in e.see(top[o][i:i+1]))
            if zz > .05 and -200*q < xx < w+200*q and -200*q < yy < h+200*q: beam(A, xx, yy, 20*q*min(3, .5/zz)*(size[o][i]/.03), col[o][i]*.09*np.exp(-ab[i]/1.0)*k)
    if k > .02:                                                                              # midnight itself: a fine line on the ground, and a low curtain of light that stands on it
        T_, _, W_ = clock7(); lo = np.arctan2(way()[0][1], way()[0][0])-np.radians(np.interp(t, T_, W_)); la = np.radians(np.linspace(-78, 84, 3400)); M = np.stack([np.cos(la)*np.cos(lo), np.cos(la)*np.sin(lo), np.sin(la)], 1); V = (M*(e.C-M)).sum(1) > -.03; n1 = fbm(np.stack([la*26, np.full_like(la, t*.10), la*0], 1).astype(np.float32), 4); x1, y1, z1 = e.see(M*1.0006); ok = V & (z1 > .06); j = np.where(ok[:-1] & ok[1:])[0]; Z = np.clip(.6/z1[j], .3, 3)
        if len(j): Ln = np.hypot(x1[j+1]-x1[j], y1[j+1]-y1[j])/q; lines(A, x1[j], y1[j], x1[j+1], y1[j+1], .8*q*Z**.6, (BLUE*1.2+ICE*.5)[None]*(E_*q*q*2.2*Z*k*Ln*.5)[:, None])
        j = np.where(ok)[0]; H1 = .030*np.clip(.6+n1[j]*.35, .2, 1.2); B1 = np.clip(.42+n1[j]*.8, 0, 1.6)*np.clip(.7+.5*fbm(np.stack([la[j]*300, 0*j+t*.3, 0*j], 1).astype(np.float32), 2), 0, 2); pr = e.see(M[j]*1.001)[:2]
        for u in range(1, 8): nx = e.see(M[j]*(1+H1*(u/7.)**1.3)[:, None])[:2]; lines(A, *pr, *nx, 1.7*q*np.clip(.6/z1[j], .4, 3), (BLUE*1.25+ICE*.10)[None]*(E_*q*q*np.clip(.6/z1[j], .3, 3)*k*.42*B1*np.exp(-u/2.4))[:, None]); pr = nx
        S_ = np.minimum(s+np.linspace(-.060, .030*smooth(ramp(t, 0, 12)), 120), .99999); kk = smooth(ramp(t, 2, 10))*(1-ramp(t, 74, 82)); Q = np.array([on(v)[0] for v in S_]); Sd = np.array([np.cross(*on(v)) for v in S_]); Q = Q*(1+.020+.006*np.sin(S_*140)[:, None])+Sd*(.012*np.sin(S_*95))[:, None]; x1, y1, z1 = e.see(Q); vis = ((Q*(e.C-Q)).sum(1) > -.10) & (z1 > .04); j = np.where(vis[:-1] & vis[1:])[0]                # our message: a blue light, close over the ground
        if len(j): f = (np.linspace(0, 1, 120)**3.2)[j]; Z = np.clip(.5/z1[j], .3, 2.5); Ln = np.hypot(x1[j+1]-x1[j], y1[j+1]-y1[j])/q; lines(A, x1[j], y1[j], x1[j+1], y1[j+1], (.55+1.2*f)*q*Z**.6, (BLUE*2.4+ICE*1.1*f[:, None])*((f*5.5*Ln*Z+.01)*q*q*E_*kk)[:, None]); i = j[-1]+1; Zh = float(np.clip(.5/z1[i], .4, 2.5)); beam(A, x1[i], y1[i], 5.*q*Zh**.6, ICE*9*kk); beam(A, x1[i], y1[i], 14*q*Zh**.6, BLUE*.9*kk)
    A = glow(A*1.12, .10, ((2.5, .75), (9, .25))); G, hit, cs, p, N, d = ground(e, 1.+.8*k, cl=.35+.9*k); H_ = halo(p, hit, cs); mm = up(hit.astype(np.float32), w, h).clip(0, 1)[..., None]; S = np.zeros((h, w, 3), np.float32); sky(S, e, 1., e0 if k > .02 else None); return A+S*(1-mm)+up(np.float32(G+H_), w, h)
# ------------------------------------------------------------------ 08: the halo is a gas flame
_H = np.random.default_rng(31).random(97).astype(np.float32)
def fire(w, h, X0, Y0, R, u, t, k=1.):
    """The ring of light outside a disc of R pixels round X0, Y0. u = 0: air round a planet, quite even; u = 1: gas under a pan, about forty small tongues that lick round the rim."""
    q = w/1080; x0, x1, y0, y1 = max(0, int(X0-R*1.9)), min(w, int(X0+R*1.9)), max(0, int(Y0-R*1.9)), min(h, int(Y0+R*1.9)); A = np.zeros((h, w, 3), np.float32)
    if x1 <= x0 or y1 <= y0: return A
    X, Y = np.meshgrid(np.arange(x0, x1, dtype=np.float32)+.5-X0, np.arange(y0, y1, dtype=np.float32)+.5-Y0); r = np.hypot(X, Y); d = r/R-1; c, s = X/np.maximum(r, 1), Y/np.maximum(r, 1); o = np.maximum(d, 0); rim = np.clip(d*R/(1.6*q)+.5, 0, 1); calm = (.80*np.exp(-o/THIN)+.045*np.exp(-o/.045))[..., None]*lin('#2A63F0')*.62+np.exp(-o/(THIN*.45))[..., None]*lin('#9CC2FF')*.24; out = calm*(1-u)
    if u > 0:                                                                               # each tongue: a pale cone at its root, a clear blue body, a thin dark-blue mantle that tears off
        th = np.arctan2(s, c); n_ = 42; wob_ = fbm(np.stack([c*3., s*3., np.full_like(c, t*.16)], -1), 3); ph = th/(2*np.pi)*n_+.30*wob_; lick = fbm(np.stack([c*13.+3, s*13., o*11.-t*.42], -1), 4, .55); sway = .17*lick*np.clip(o/.10, 0, 1.6); body = cone = edge_ = 0
        for jj in (-1, 0, 1):                                                                # the neighbours reach over, so that nothing is cut off between two tongues
            cell = np.floor(ph)+jj; fr = ph-cell-.5; ci = np.mod(cell, n_).astype(int); g, g2 = _H[ci % 97], _H[(ci*7+3) % 97]; fl = .5+.5*np.sin(t*(1.3+1.4*g)+g2*40)*np.sin(t*(.7+.5*g2)+g*17); hgt = (.112+.050*g+.058*fl+.030*wob_)*(.30+.70*u); v = np.clip(o/np.maximum(hgt, .02), 0, 3); wid = .44*np.sqrt(np.clip(1-v, 0, 1))+.10*np.exp(-v*3); a_ = np.abs(fr+sway)
            body = np.maximum(body, 1/(1+np.exp(np.minimum((a_-wid)/.055, 40)))*np.clip(1.25-v, 0, 1)**.7); cone = np.maximum(cone, np.exp(-(a_/.17)**2)*np.exp(-(v/.42)**2)); edge_ = np.maximum(edge_, np.exp(-((a_-wid)/.075)**2)*np.clip(1.15-v, 0, 1))
        mantle = np.exp(-(o/((.165+.035*wob_)*(.30+.70*u)*1.3))**1.5)*(.50+.50*np.clip(lick+.5, 0, 1.5)); root_ = np.exp(-o/.011)
        out = out+u*(mantle[..., None]*lin('#1238B8')*.55+body[..., None]*lin('#1B52FF')*.95+edge_[..., None]*lin('#4F8DFF')*.50+cone[..., None]*lin('#A9CBFF')*1.0+root_[..., None]*lin('#7FB0FF')*.75)
    A[y0:y1, x0:x1] = out*rim[..., None]*k; return A
def from_earth(A, t, w, h):
    from ten.nextroom import moves as M
    q = w/1080; X0, Y0, k = M.spot(t, *M.FIRE, M.ROTI_Z, w, h); R = RO*k; e = eye0(w, h); e.f *= R/(e.f/np.sqrt(HOME['D']**2-1)); e.cx, e.cy = X0, Y0; u = smooth(ramp(t, 9, 30)); L = fire(w, h, X0, Y0, R, u, t, 1+.9*u)
    # the stars: the same mica that lies in the stone, until the lamp of the kitchen lights the real one
    st = 1-smooth(ramp(t, 22, 42))
    if st > 0:
        fx_, fy_, s_, b_, c_ = flakes(); X1, Y1, k1 = M.spot(t, *M.FIRE, 0., w, h); x, y = X1+fx_*k1, Y1-fy_*k1; m = (x > -9) & (x < w+9) & (y > -9) & (y < h+9) & (np.hypot(x-X0, y-Y0) > R*1.004); C = (lin('#FFFFFF')+(lin('#FFD9A0')-1)*(c_[m, None]**2))*(b_[m]*st*.042*q*q)[:, None]*2.2; dots(L, x[m], y[m], np.maximum(s_[m]*PXCM*.20*(k1/(PXCM*q)), .55)*q, C)
    # the earth in the disc bakes from the edge inwards
    X, Y = np.meshgrid(np.arange(w, dtype=np.float32)+.5-X0, np.arange(h, dtype=np.float32)+.5-Y0); r = np.hypot(X, Y)/R; disc = np.clip((1-r)*R/(1.4*q)+.5, 0, 1); n = fbm(np.stack([X/R*2.6, Y/R*2.6, np.full_like(X, 3.)], -1), 4); front_ = mix(1.55, -.75, smooth(ramp(t, 16, 38))); bake = np.clip((r+n*.16-front_)/.34, 0, 1); bake = bake*bake*(3-2*bake); keep = disc*(1-bake)
    if keep.max() > .003:
        T = towns(); P = T['T']; x, y, z = e.see(P); v = e.C-P; vis = (P*v).sum(1)/np.linalg.norm(v, axis=1); m = vis > 0; f = np.clip(vis[m]/.30, 0, 1); D = R/(400.5*q); C = (GOLD+(WHITE-GOLD)*(T['r'][m]**3)[:, None])*(T['w'][m]**2*f*(.30+1.9*T['r2'][m]**4))[:, None]; E = np.zeros((h, w, 3), np.float32); dots(E, x[m], y[m], .60*q*max(D, .8), C*E_*q*q*D*D); E = glow(E*1.12, .10, ((2.5, .75), (9, .25))); G, hit, cs, p, N, d = ground(e, 1.); inner = halo(p, hit, cs); E = E+up(np.float32((G+inner)*hit[..., None]), w, h)
        ember = np.exp(-((r+n*.16-front_-.17)/.10)**2)*disc*np.clip(ramp(t, 15, 20), 0, 1)*(1-ramp(t, 34, 38)); E = E*(1-.0*bake[..., None])+(ember*np.clip(.6+n, 0, 1.5))[..., None]*lin('#FF7A1E')*.35; L = L+E*keep[..., None]+(ember*bake*.6)[..., None]*lin('#FF7A1E')*.12
    F = film(L, 456+t, vig=0., grain_=0.); a = (keep*1.)[..., None]; B = A.astype(np.float32)*(1-a); return 255-(255-B)*(255-F)/255
# ------------------------------------------------------------------ 01: the button swallows the room (swallow.py moves the room; here is what is behind it, and the button)
def void(t, w, h):
    """What is left when there is no room any more: dark blue, and light that runs into the button. Linear light."""
    from ten.nextroom import moves as M_
    q = w/1080; cx, cy = M_.button(t, w, h); Y, X = np.mgrid[0:h, 0:w].astype(np.float32); X, Y = X+.5-cx, Y+.5-cy; r = np.hypot(X, Y); L = 0
    for d in (-.2, 0., .2): th = np.arctan2(Y, X)+.55*np.log(r/(300*q)+.2)*.5; L = L+fbm(np.stack([np.cos(th)*24, np.sin(th)*24, np.log(r/q+8)*1.1+(t+d)*.62], -1), 3, .55)/3
    f_ = np.clip(1.2-r/(1300*q), 0, 1); return np.float32(lin('#050B26')*(.5+1.4*np.exp(-r/(420*q)))[..., None]+BLUE*(np.clip(L-.55, 0, 1)**1.35*1.5*f_)[..., None]+ICE*(np.clip(L-1.05, 0, 1)**1.5*1.6*f_)[..., None])
def swallow(A, t, w, h):
    from ten.nextroom import moves as M_
    q = w/1080; cx, cy = M_.button(t, w, h); l, a_, m_ = M_.bed(t); ex = M_.seen_from(l, a_, m_, M_.on_glass(M_.BUTTON[0]+66, M_.BUTTON[1]), w, h); Rb = max(6., float(np.hypot(ex[0]-cx, ex[1]-cy))); far = max(np.hypot(x-cx, y-cy) for x in (0, w) for y in (0, h)); B = A.astype(np.float32)
    if 30 <= t < 40: from ten.fx import wave; B = wave(B, cx/q, cy/q, (t-30)*150.+30, 120, 30*np.exp(-(t-30)/5.), .20*np.exp(-(t-30)/5.))
    if t >= 29.5:                                                                           # the button itself: the last thing that is left, and then everything
        X, Y = np.meshgrid(np.arange(w, dtype=np.float32)+.5-cx, np.arange(h, dtype=np.float32)+.5-cy); r = np.hypot(X, Y); s_ = 1-.14*np.exp(-((t-31)/1.4)**2)+.95*smooth(ramp(t, 33, 44)); R = Rb*s_*(1+.05*np.sin(t*1.9)*ramp(t, 34, 40)); R = R+(far*1.15-R)*ramp(t, 49.5, 53.4)**2.2; k = ramp(t, 29.5, 31); body = np.clip((R-r)/(1.3*q)+.5, 0, 1)*k; glow_ = np.exp(-np.maximum(r-R, 0)/(Rb*(.5+1.5*ramp(t, 33, 46))))*(.16+.14*ramp(t, 32, 46))*k; f_ = np.clip(1-r/np.maximum(R, 1), 0, 1)[..., None]; blue = np.float32([37, 99, 235])*(1-.35*f_)+np.float32([96, 156, 255])*.35*f_; B = 255-(255-B)*(1-glow_[..., None]*np.float32([.16, .42, 1.])); B = B*(1-body[..., None])+blue*body[..., None]
        z = R/66.; arrow = 1-ramp(t, 40, 46)
        if arrow > 0:
            S = 4; bx = int(R*1.2)+2; im = np.zeros((2*bx*S, 2*bx*S), np.uint8); L_ = 180-0; ang = np.arctan2(ex[1]-cy, ex[0]-cx); p_ = np.array([(-26, -30), (38, 0), (-26, 30), (-14, 0)], np.float32)*z; p_ = np.stack([p_[:, 0]*np.cos(ang)-p_[:, 1]*np.sin(ang), p_[:, 0]*np.sin(ang)+p_[:, 1]*np.cos(ang)], 1); cv2.fillPoly(im, [np.int32((p_+bx+[cx-int(cx), cy-int(cy)])*S)], 255); im = cv2.resize(im, (2*bx, 2*bx), interpolation=cv2.INTER_AREA).astype(np.float32)/255*arrow*k; x0, y0 = int(cx)-bx, int(cy)-bx; xa, xb, ya, yb = max(0, x0), min(w, x0+2*bx), max(0, y0), min(h, y0+2*bx); g = im[ya-y0:yb-y0, xa-x0:xb-x0, None]; B[ya:yb, xa:xb] = B[ya:yb, xa:xb]*(1-g)+255*g
    return np.clip(B, 0, 255)
# ------------------------------------------------------------------ 11: five metres
def word(s, size, face='ExpandedExtraBold'):
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype('/opt/phe/ttf/AnekLatin-%s.ttf' % face, int(size)); b = f.getbbox(s); im = Image.new('L', (b[2]-b[0]+8, b[3]-b[1]+8), 0); ImageDraw.Draw(im).text((4-b[0], 4-b[1]), s, 255, font=f); return np.asarray(im, np.float32)/255
def measure(A, t, w, h):
    """The line between the two telephones, and what it measures."""
    from ten.nextroom import moves as M_
    if t < 30: return A
    RI = 34.
    q = w/1080; a, b = np.array(M_.plan(t, (*M_.MA, M_.ZC+.9), w, h)), np.array(M_.plan(t, (*M_.YOU, 54.), w, h)); u = smooth(ramp(t, 32, 44)); B = A.astype(np.float32); e = a+(b-a)*u; Y, X = np.mgrid[0:h, 0:w].astype(np.float32); d = e-a; L = max(1., np.hypot(*d)); s_ = np.clip(((X-a[0])*d[0]+(Y-a[1])*d[1])/L**2, 0, 1); r = np.hypot(X-a[0]-s_*d[0], Y-a[1]-s_*d[1]); dash = np.clip(.5+(np.abs(((s_*L/q) % 34)-17)-6)/1.2, 0, 1)*(np.hypot(X-a[0], Y-a[1]) > (RI+4)*q)*(np.hypot(X-b[0], Y-b[1]) > (RI+4)*q)
    def put(m, c): nonlocal B; m = m[..., None]; B = B*(1-m)+np.float32(c)*m
    sh = np.exp(-(r/(9*q))**2)*.35*ramp(t, 31, 34); put(sh, (6, 10, 30)); put(np.clip((3.2*q-r)/1.1+.5, 0, 1)*dash*ramp(t, 31, 33), (255, 255, 255))
    for p, k in ((a, ramp(t, 30, 34)), (b, ramp(t, 43, 47))):                              # a ring round each telephone, and one that runs away from it like a call
        rr = np.hypot(X-p[0], Y-p[1]); z = k*(1+.5*(1-k))
        if k > 0: put(np.clip((3.4*q-np.abs(rr-RI*q*z))/1.1+.5, 0, 1), (255, 255, 255)); c_ = ((t-(30 if p is a else 43)) % 16)/16; put(np.clip((2.2*q-np.abs(rr-(RI+40*c_)*q))/1.1+.5, 0, 1)*(1-c_)**1.5*.8*k, (255, 255, 255))
    k = ramp(t, 31, 35); k = 1+2.2*(k-1)**3+1.2*(k-1)**2 if k > 0 else 0
    if k > 0:
        im = word(reading(t), 92*q); H_, W_ = im.shape; tall = word('5', 92*q).shape[0]; hit = np.exp(-max(0., t-FIVE)/2.6)*(t >= FIVE); k = k*(1+.16*hit); wide = max(W_+88*q, mix(560*q, W_+88*q, smooth(ramp(t, FIVE-7, FIVE)))); cx, cy = (a+b)/2; W2_, H2_ = wide/2*k, (tall/2+30*q)*k; dx, dy = np.abs(X-cx)-(W2_-H2_), np.abs(Y-cy); dd = np.where(dx > 0, np.hypot(dx, dy), dy); put(np.exp(-np.maximum(dd-H2_, 0)/(5*q))*.35*(dd > H2_-1), (4, 6, 18)); put(np.clip(H2_-dd+.5, 0, 1), (255, 255, 255)); im = cv2.resize(im, (max(1, int(W_*k)), max(1, int(H_*k))), interpolation=cv2.INTER_AREA); H_, W_ = im.shape; x0, y0 = int(round(cx-W_/2)), int(round(cy+tall*k/2-H_+4*k if ',' not in reading(t) else cy-tall*k/2-4*k)); m = np.zeros((h, w), np.float32); m[y0:y0+H_, x0:x0+W_] = im; put(m, (37, 99, 235) if hit > .35 else (42, 13, 110))
    return B
FIVE = 46
def reading(t):
    """What the line measures at frame t: from once around the world down to the wall between you."""
    u = ramp(t, 33, FIVE); v = float(np.exp(mix(np.log(40075000.), np.log(5.), u**1.15))); return ('{:,.0f} km'.format(v/1000) if v >= 9950 else '%.1f km' % (v/1000) if v >= 995 else '%d m' % round(v)) if t < FIVE else '5 m'
# ------------------------------------------------------------------ the two shots as pictures
def brand(A, to=263., a=238., k=.22):
    """The set's lamps and the film look push electric blue towards azure. Saturated azure goes back to the blue of the brand (#2563EB); moonlight, steel, pale and dark tints stay as they are. A is 0..255."""
    from room.caps import M1, M2, I1, I2; f = lambda M: M.T.astype(np.float32); x = np.clip(np.asarray(A, np.float32)/255, 0, 1); x = np.where(x <= .04045, x/12.92, ((x+.055)/1.055)**2.4).astype(np.float32); L = np.cbrt(np.maximum(x @ f(M1), 0)) @ f(M2); C, h = np.hypot(L[..., 1], L[..., 2]), np.degrees(np.arctan2(L[..., 2], L[..., 1])) % 360; sm_ = lambda u: (lambda v: v*v*(3-2*v))(np.clip(u, 0, 1))
    g = sm_((h-a)/9)*(1-sm_((h-257.)/5))*sm_((C-.10)/.07)
    if g.max() < .01: return A
    n = np.radians(h+(to-h)*(1-k)*g); C = C*(1+.06*g); L[..., 0] -= .035*g*np.clip((C-.12)/.08, 0, 1); L[..., 1], L[..., 2] = C*np.cos(n), C*np.sin(n); y = np.clip((L @ f(I2))**3 @ f(I1), 0, 1); return 255*np.where(y <= .0031308, y*12.92, 1.055*np.maximum(y, 1e-9)**(1/2.4)-.055)
def still_burns(A, t, w, h):
    """Shot 09: the same flame goes on until the lens has left it."""
    from ten.nextroom import moves as M
    D, (cx, cy) = M.reading_(t); k = M.LENS8/36*h/(D-M.ROTI_Z); X0, Y0, R = w/2+(M.FIRE[1]-cy)*k, h/2+(M.FIRE[0]-cx)*k, RO*k
    if Y0 < -2*R: return A
    F = film(fire(w, h, X0, Y0, R, 1., 72.+t, 1.9), 528+t, vig=0., grain_=0.); return 255-(255-A.astype(np.float32))*(255-F)/255
def picture(A, s, t, P=None):
    h, w = A.shape[:2]
    if s == 'n06_burst': return film(burst(float(t), w, h), 276+t)
    if s == 'n07_around': return film(around(float(t), w, h), 372+t)
    A = brand(A)
    if s == 'n08_roti': return from_earth(A, float(t), w, h)
    if s == 'n09_ping' and t < 30: return still_burns(A, float(t), w, h)
    if s == 'n01_send': return swallow(A, float(t), w, h) if t >= 29 else A
    if s == 'n11_rise': return measure(A, float(t), w, h)
    return A

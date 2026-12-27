"""Points of light at any size of picture, drawn with numba: sparks, stars, and the earth at night made of its towns. The shots 06 to 08 are drawn here and not in Blender, so they stay sharp in 4K.
Everything is linear light until film() turns it into a picture. The earth has the radius 1 and stands still, the camera moves."""
import os, functools, numpy as np, numba as nb, cv2
from phe3d.grade import tone
from phe3d.finish import vignette, grain
H = os.path.dirname(os.path.abspath(__file__))
ramp = lambda t, a, b: float(min(1., max(0., (t-a)/(b-a)))); smooth = lambda u: u*u*(3-2*u); mix = lambda a, b, u: a+(b-a)*u; out3 = lambda u: 1-(1-u)**3
def lin(h): c = np.array([int(h[i:i+2], 16)/255 for i in (1, 3, 5)]); return np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4).astype(np.float32)
def unit(lat, lon): a, o = np.radians(lat), np.radians(lon); return np.stack([np.cos(a)*np.cos(o), np.cos(a)*np.sin(o), np.sin(a)], -1)

# ------------------------------------------------------------------ drawing
@nb.njit(fastmath=True, cache=True)
def _dots(A, x, y, s, C):
    h, w, _ = A.shape
    for i in range(len(x)):
        r = max(s[i], .45); q = -.5/(r*r); k = 1/(6.2831853*r*r); R = int(3*r)+1; cx, cy = x[i], y[i]
        if not (-R < cx < w+R and -R < cy < h+R): continue
        x0, x1, y0, y1 = max(0, int(cx)-R), min(w-1, int(cx)+R), max(0, int(cy)-R), min(h-1, int(cy)+R)
        for yy in range(y0, y1+1):
            dy = yy+.5-cy; ey = np.exp(q*dy*dy)*k
            for xx in range(x0, x1+1):
                dx = xx+.5-cx; e = ey*np.exp(q*dx*dx); A[yy, xx, 0] += e*C[i, 0]; A[yy, xx, 1] += e*C[i, 1]; A[yy, xx, 2] += e*C[i, 2]
@nb.njit(fastmath=True, cache=True)
def _lines(A, x0, y0, x1, y1, s, C):
    h, w, _ = A.shape
    for i in range(len(x0)):
        dx, dy = x1[i]-x0[i], y1[i]-y0[i]; r = max(s[i], .45); L = np.sqrt(dx*dx+dy*dy)
        if max(x0[i], x1[i]) < -4*r or min(x0[i], x1[i]) > w+4*r or max(y0[i], y1[i]) < -4*r or min(y0[i], y1[i]) > h+4*r or L > 4*(w+h): continue
        n = min(int(L/(.9*r))+1, 1400); q = -.5/(r*r); k = 1/(6.2831853*r*r*n); R = int(2.6*r)+1
        for j in range(n):
            u = (j+.5)/n; cx, cy = x0[i]+dx*u, y0[i]+dy*u
            if not (-R < cx < w+R and -R < cy < h+R): continue
            a0, a1, b0, b1 = max(0, int(cx)-R), min(w-1, int(cx)+R), max(0, int(cy)-R), min(h-1, int(cy)+R)
            for yy in range(b0, b1+1):
                ddy = yy+.5-cy; ey = np.exp(q*ddy*ddy)*k
                for xx in range(a0, a1+1): ddx = xx+.5-cx; e = ey*np.exp(q*ddx*ddx); A[yy, xx, 0] += e*C[i, 0]; A[yy, xx, 1] += e*C[i, 1]; A[yy, xx, 2] += e*C[i, 2]
@nb.njit(fastmath=True, cache=True)
def _fbm(P, L, oct_, gain, lac):
    n = len(P); out = np.empty(n, np.float32); m = L.shape[0]
    for i in range(n):
        x, y, z = P[i, 0], P[i, 1], P[i, 2]; a = 1.; v = 0.
        for o in range(oct_):
            fx, fy, fz = np.floor(x), np.floor(y), np.floor(z); u, w, q = x-fx, y-fy, z-fz; u = u*u*(3-2*u); w = w*w*(3-2*w); q = q*q*(3-2*q); a0, b0, c0 = int(fx) % m, int(fy) % m, int(fz) % m; a1, b1, c1 = (a0+1) % m, (b0+1) % m, (c0+1) % m
            v += a*(((L[a0, b0, c0]*(1-u)+L[a1, b0, c0]*u)*(1-w)+(L[a0, b1, c0]*(1-u)+L[a1, b1, c0]*u)*w)*(1-q)+((L[a0, b0, c1]*(1-u)+L[a1, b0, c1]*u)*(1-w)+(L[a0, b1, c1]*(1-u)+L[a1, b1, c1]*u)*w)*q); a *= gain; xx, yy, zz = (.80*x+.48*y-.36*z)*lac+17.3, (-.60*x+.64*y-.48*z)*lac+5.1, (.60*y+.80*z)*lac+31.7; x, y, z = xx, yy, zz
        out[i] = v
    return out
_LAT = np.random.default_rng(99).normal(size=(32, 32, 32)).astype(np.float32)
def fbm(P, oct_=5, gain=.52, lac=2.03): S = P.shape[:-1]; return _fbm(np.ascontiguousarray(P.reshape(-1, 3), np.float32), _LAT, oct_, gain, lac).reshape(S)
f32 = lambda *a: [np.ascontiguousarray(v, np.float32) for v in a]
def dots(A, x, y, s, C): _dots(A, *f32(x, y, np.broadcast_to(s, np.shape(x)), C))
def lines(A, x0, y0, x1, y1, s, C): _lines(A, *f32(x0, y0, x1, y1, np.broadcast_to(s, np.shape(x0)), C))
def glow(A, k=.12, sizes=((6, .5), (22, .3), (80, .2)), tint=None):
    """What a lens does with bright points: a soft light round them, near and far."""
    h, w = A.shape[:2]; q = w/1080; G = 0
    for s, g in sizes:
        z = max(1, int(s*q/3)); S = cv2.resize(A, (max(2, w//z), max(2, h//z)), interpolation=cv2.INTER_AREA); G = G+g*cv2.resize(cv2.GaussianBlur(S, (0, 0), s*q/z), (w, h), interpolation=cv2.INTER_LINEAR)
    return A+k*G*(1 if tint is None else np.float32(tint))
def film(A, f, ev=0., vig=.16, sat=1.06, contrast=1.06, grain_=.012, **k):
    """Linear light to the finished picture, 0..255, with the same grade as the rest of the film."""
    A = np.maximum(A, 0)*2**ev; A = vignette(A, vig); k.setdefault('ink', .012); return grain(tone(A, contrast=contrast, sat=sat, clean=1., **k), grain_*min(1, A.shape[0]/1920+.25), int(f)).astype(np.float32)*255

# ------------------------------------------------------------------ the camera
class Eye:
    """A camera at C that looks at A; up: what is above. lens in mm as in Blender (36 mm for the height of the picture)."""
    def __init__(s, C, A, up, lens, w, h, roll=0.):
        s.C = np.asarray(C, float); b = s.C-np.asarray(A, float); b /= np.linalg.norm(b); r = np.cross(up, b); r /= np.linalg.norm(r); u = np.cross(b, r); a = np.radians(roll); s.R = np.stack([r*np.cos(a)+u*np.sin(a), u*np.cos(a)-r*np.sin(a), b]); s.f = lens/36*h; s.w, s.h = w, h; s.cx, s.cy = w/2, h/2
    def see(s, P):
        """World to picture: x, y in pixels, distance along the view (negative: behind the lens)."""
        q = (P-s.C)@s.R.T; z = np.maximum(-q[:, 2], 1e-4); return s.cx+s.f*q[:, 0]/z, s.cy-s.f*q[:, 1]/z, -q[:, 2]
    def far(s, D): q = D@s.R.T; z = np.maximum(-q[:, 2], 1e-4); return s.cx+s.f*q[:, 0]/z, s.cy-s.f*q[:, 1]/z, -q[:, 2]      # directions without a distance: the stars
    def rays(s, step=1):
        x, y = np.meshgrid((np.arange(0, s.w, step, dtype=np.float32)+step/2-s.cx)/s.f, -(np.arange(0, s.h, step, dtype=np.float32)+step/2-s.cy)/s.f); d = x[..., None]*np.float32(s.R[0])+y[..., None]*np.float32(s.R[1])-np.float32(s.R[2]); return d/np.linalg.norm(d, axis=2, keepdims=True)

# ------------------------------------------------------------------ the earth
@functools.lru_cache(1)
def towns():
    Z = np.load(H+'/towns.npz'); T, U = Z['T'].astype(np.float32)/32767, Z['U'].astype(np.float32)/32767; T /= np.linalg.norm(T, axis=1)[:, None]; U /= np.linalg.norm(U, axis=1)[:, None]; g = np.random.default_rng(5); n = len(T); return dict(T=T, U=U, w=Z['w'].astype(np.float32)/120, home=int(Z['home']), n=n, r=g.random(n).astype(np.float32), r2=g.random(n).astype(np.float32), r3=g.normal(size=(n, 3)).astype(np.float32))
@functools.lru_cache(1)
def land(): return cv2.GaussianBlur(cv2.imread(H+'/land.png', 0), (0, 0), .8).astype(np.float32)/255
GOLD, WHITE, SKY = lin('#FFB52A'), lin('#FFF0CA'), lin('#4F8BFF')
def ball(e, step=2):
    """Where the lens sees the earth: hit (0..1, soft at the edge), the normal there, cosine to the eye, and how near the ray passes the middle (in radii), at a coarser step."""
    d = e.rays(step); C = np.float32(e.C); b = (d*C).sum(2); c = (C*C).sum()-1; q = b*b-c; p = np.sqrt(np.maximum((C*C).sum()-b*b, 0)); hit = q > 0; t = -b-np.sqrt(np.maximum(q, 0)); N = C+d*t[..., None]; return hit & (b < 0), N, -(N*d).sum(2), np.where(b < 0, p, 9.), d
def clouds(N):
    """Thin clouds on the ball, by moonlight."""
    q = N*3.1; w = np.stack([fbm(q+7, 3), fbm(q+19, 3), fbm(q+41, 3)], -1); a = fbm(N*np.float32([4.2, 4.2, 6.5])+w*.55, 6, .58); return np.clip((a-.18)*.75, 0, 1)**1.35
def ground(e, k=1., dawn=None, step=2, cl=.35):
    """The dark earth itself: land a little lighter than the sea, the air thicker towards the edge."""
    hit, N, cs, p, d = ball(e, step); la = np.arcsin(np.clip(N[..., 2], -1, 1)); lo = np.arctan2(N[..., 1], N[..., 0]); L = land(); h, w = L.shape; m = cv2.remap(L, ((lo/np.pi+1)/2*w-.5).astype(np.float32), ((.5-la/np.pi)*h-.5).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    sea, soil = lin('#050B1C'), lin('#0E1A33'); A = (sea+(soil-sea)*m[..., None])*(.55+.45*np.clip(cs, 0, 1))[..., None]; air = np.exp(-np.clip(cs, 0, 1)/.16)[..., None]; A = A+SKY*air*.10; A = A+(lin('#16264A')*.62*clouds(N)[..., None]*cl*np.clip(cs*1.6+.12, 0, 1)[..., None]*hit[..., None] if cl else 0); A = np.where(hit[..., None], A*k, 0).astype(np.float32); return A, hit, cs, p, N, d
THIN = .010
def halo(p, hit, cs, k=1., thin=THIN, wide=.045):
    """The thin blue line of air round the earth: brightest just above the edge, gone after a few hundredths of the radius."""
    o = np.maximum(p-1, 0); a = np.where(hit, .75*np.exp(-np.clip(cs, 0, 1)/.13), .80*np.exp(-o/thin)+.045*np.exp(-o/wide)).astype(np.float32)[..., None]; core = np.where(hit, np.exp(-np.clip(cs, 0, 1)/.05), np.exp(-o/(thin*.45))).astype(np.float32)[..., None]; return k*(a*lin('#2A63F0')*.62+core*lin('#9CC2FF')*.24)
# ------------------------------------------------------------------ stars that are something else
LENS8, D8 = 50., 54.5                                                                     # the lens over the counter at frame 456, and how far above the stone it is: then the roti has the size of the earth
RO, PXCM = 7.45, 48.9                                                                     # the roti's radius in cm; pixels (of 1080) on one cm of the counter when the earth is seen whole
@functools.lru_cache(1)
def flakes():
    """The mica in the kitchen counter, in cm round the middle of the roti: x, y, size, light, colour (0 white, 1 gold). As long as nobody knows it is a counter, they are the stars."""
    g = np.random.default_rng(11); n = 30000; x, y = g.uniform(-36, 36, n), g.uniform(-172, 172, n); s = .028*(1-g.random(n))**-.42; s = np.minimum(s, .19); return x, y, s, np.minimum((s/.028)**1.7, 26)*g.uniform(.4, 1.3, n), g.random(n)
HOME = dict(lat=17., lon=77., D=3.86, lens=28.)                                           # where the lens stands when the earth is seen whole
def eye0(w, h, D=None): return Eye(unit(HOME['lat'], HOME['lon'])*(D or HOME['D']), (0, 0, 0), (0, 0, 1), HOME['lens'], w, h)
@functools.lru_cache(1)
def stars():
    """The same mica as directions in the sky, seen from HOME, and other stars everywhere else."""
    x, y, s, b, c = flakes(); e = eye0(1080, 1920); k = (np.abs(x) < 46) & (np.abs(y) < 60); d = np.stack([x[k]*PXCM/e.f, y[k]*PXCM/e.f, -np.ones(k.sum())], 1); d /= np.linalg.norm(d, axis=1)[:, None]; g = np.random.default_rng(3); n = 9000; q = g.normal(size=(n, 3)); q /= np.linalg.norm(q, axis=1)[:, None]; q = q[(q@e.R.T)[:, 2] > -.80]; m = len(q); s2 = .028*(1-g.random(m))**-.42; s2 = np.minimum(s2, .19)
    return np.vstack([d@e.R, q]).astype(np.float32), np.r_[s[k], s2], np.r_[b[k], np.minimum((s2/.028)**1.7, 26)*g.uniform(.4, 1.3, m)], np.r_[c[k], g.random(m)]
def sky(A, e, k=1., prev=None):
    D, s, b, c = stars(); q = e.w/1080; x, y, z = e.far(D); v = z > .05; C = (lin('#FFFFFF')+(lin('#FFD9A0')-1)*(c[v, None]**2))*(b[v]*k*.042*q*q)[:, None]
    if prev is not None: x0, y0, z0 = prev.far(D); lines(A, x0[v], y0[v], x[v], y[v], np.maximum(s[v]*PXCM*.20, .55)*q, C*2.2)
    else: dots(A, x[v], y[v], np.maximum(s[v]*PXCM*.20, .55)*q, C*2.2)
def up(A, w, h): return cv2.resize(A, (w, h), interpolation=cv2.INTER_CUBIC) if A.shape[:2] != (h, w) else A

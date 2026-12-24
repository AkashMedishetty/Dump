"""Makes cloud.png, once: a small dark-blue storm cloud with gold on one edge. A density field in numpy, light marched through it. python ten/planb/cloud.py <out.png> [k: size of the grid]"""
import sys, math, numpy as np
from scipy.ndimage import zoom, map_coordinates
from PIL import Image
K = float(sys.argv[2]) if len(sys.argv) > 2 else 1.; n = tuple(int(v*K) for v in (520, 150, 270)); hx, hy, hz = 2.05, .72, 1.02; g = np.random.default_rng(12); ax = [np.linspace(-a, a, k, dtype=np.float32) for a, k in zip((hx, hy, hz), n)]; X, Y, Z = np.meshgrid(*ax, indexing='ij'); D = np.full(X.shape, 9., np.float32); B = []; dx = 2*hx/n[0]
for i in range(70):
    u = g.uniform(-1, 1); x = 1.45*u; r = g.uniform(.16, .40)*(1-.45*abs(u)); top = .95*(1-abs(u-.12)**1.6); z = -.58+r*.55+g.uniform(0, 1)**.75*max(top, .05); B.append((x, g.normal(0, .13), z, r))
B += [(x, 0, z, r) for x, z, r in ((0, -.05, .52), (.45, -.1, .50), (-.45, -.2, .40), (.85, -.25, .36), (.1, .25, .40), (-.95, -.38, .22), (1.2, -.36, .24))]
for x, y, z, r in B: q = np.sqrt((X-x)**2+(Y-y)**2+(Z-z)**2)-r; h = np.clip(.5+.5*(D-q)/.07, 0, 1); D = D*(1-h)+q*h-.07*h*(1-h)
def fbm(cell, o, bill=False):
    """Noise in octaves; bill: round like cauliflower."""
    N = np.zeros(X.shape, np.float32); a = 1.
    for k in range(o):
        m = tuple(max(3, int(2*b/cell*2**k)+2) for b in (hx, hy, hz)); q = g.normal(0, 1, m).astype(np.float32); C = np.meshgrid(*[np.linspace(0, a_-1.001, b_, dtype=np.float32) for a_, b_ in zip(m, n)], indexing='ij'); z = map_coordinates(q, C, order=1 if min(m) < 4 else 3, mode='nearest'); N += a*((1-2.2*np.abs(z)) if bill else z); a *= .5
    return N/N.std()
d = -(D-.060*fbm(.34, 4, True)-.022*fbm(.12, 2)); base = np.clip((Z+.60+.03*fbm(.5, 2))/.10, 0, 1); den = np.clip(d/.05, 0, 1)*base; print('density', den.mean(), flush=True)
def depth(L, steps, ds):
    """Optical depth from every point towards the light L."""
    I = np.meshgrid(*[np.arange(k, dtype=np.float32) for k in n], indexing='ij'); T = np.zeros(X.shape, np.float32); s = 0.
    for i in range(steps): h = ds*1.22**i; s += h; T += h*map_coordinates(den, [I[a]+L[a]*s/dx for a in range(3)], order=1, mode='constant'); 
    return T
sun = np.array([-.82, .40, .40]); sun = sun/np.linalg.norm(sun)                         # the lens looks along +y here; the light comes from the left, a little from behind
Ts = depth(sun, 11, .016); Tu = depth(np.array([.05, -.35, .93]), 8, .03); sg = 13.; gold, white, blue, navy = (np.array(c, np.float32) for c in ((1.35, .78, .32), (1., .92, .80), (.018, .070, .34), (.004, .013, .080)))
A = np.zeros((n[0], n[2], 3), np.float32); T = np.ones((n[0], n[2]), np.float32); st = 34.*2*hy/n[1]
for j in range(n[1]):
    a = 1-np.exp(-den[:, j]*st); ts, tu = Ts[:, j], Tu[:, j]; lit = np.exp(-sg*ts)*1.+.09*np.exp(-sg*.30*ts)+.02*np.exp(-sg*.09*ts); pow_ = 1-.75*np.exp(-sg*1.6*(ts+.02)); up = np.exp(-6.5*tu)*.75+.30*np.exp(-1.6*tu); zz = np.clip((Z[:, j]+.6)/1.3, 0, 1); c = (lit*pow_)[..., None]*gold*.95+up[..., None]*blue*(.22+1.0*zz)[..., None]+navy; A += (T*a)[..., None]*c; T *= 1-a
al = 1-T; C = A/np.maximum(al, 1e-4)[..., None]; C = np.moveaxis(C, 0, 1)[::-1]; al = al.T[::-1]; C = np.clip(C/(1+.35*C.max(2, keepdims=True)), 0, 1); v = np.where(C <= .0031308, C*12.92, 1.055*np.maximum(C, 1e-9)**(1/2.4)-.055); im = np.dstack([v, al]); Image.fromarray(np.uint8(np.clip(im, 0, 1)*255+.5)).resize((1560, int(1560*n[2]/n[0])), Image.LANCZOS).save(sys.argv[1]); print(im.shape)

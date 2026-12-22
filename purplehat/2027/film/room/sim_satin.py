"""Cloth for r08_dress: heavy satin lies over solid letters 3 cm high, every letter readable through it; on local frame 12 somebody takes the far right corner and pulls it away. Own solver: many tiny steps on a regular grid, position based, with friction on the letters and the floor.
python sim_satin.py <out.npz>     centimetres"""
import sys, os, math, time, numpy as np, numba as nb
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as blur, map_coordinates
SX, X0, X1, Y0, Y1 = .36, -45., 45., -54., 82.; TTF = '/opt/phe/ttf/AnekLatin-ExpandedExtraBold.ttf'; LINES, SIZE, LEAD, HI = ('We', 'dress', 'it.'), 15.2, .93, 3.0
OFF = ((0, 1, 1.), (1, 0, 1.), (1, 1, .6), (1, -1, .6), (0, 2, .16), (2, 0, .16), (0, 5, .035), (5, 0, .035))
def letters_mask(res=.1, x0=-60., x1=60., y0=-70., y1=100.):
    """The letters on the floor as a raster: rows run with y. The same places as in dress_words.py (the block is centred on the origin, lines centred on their middle)."""
    w, h = int((x1-x0)/res), int((y1-y0)/res); im = Image.new('L', (w, h), 0); d = ImageDraw.Draw(im); px = SIZE/res
    q = np.load('/opt/phe/work/sim/words.npz'); T, F = q['V'], q['F']
    for f in F: d.polygon([((T[i, 0]-x0)/res, (T[i, 1]-y0)/res) for i in f], fill=255)
    return np.asarray(im, np.float32)/255 > .5, res, x0, y0
@nb.njit(fastmath=True)
def step(P, Q, L, off, K, dt, n, H, res, hx, hy, G, p0, p1, it, mu):
    NY, NX = P.shape[:2]; hh, hw = H.shape
    for s in range(n):
        u = (s+1)/n
        for y in range(NY):
            for x in range(NX):
                if G[y, x]:
                    for k in range(3): Q[y, x, k] = P[y, x, k]; P[y, x, k] += (p1[k]-p0[k])/n
                    continue
                vx, vy, vz = (P[y, x, 0]-Q[y, x, 0])/dt, (P[y, x, 1]-Q[y, x, 1])/dt, (P[y, x, 2]-Q[y, x, 2])/dt
                if 0 < y < NY-1 and 0 < x < NX-1:
                    ax, ay, az = P[y, x+1, 0]-P[y, x-1, 0], P[y, x+1, 1]-P[y, x-1, 1], P[y, x+1, 2]-P[y, x-1, 2]; bx, by, bz = P[y+1, x, 0]-P[y-1, x, 0], P[y+1, x, 1]-P[y-1, x, 1], P[y+1, x, 2]-P[y-1, x, 2]; nx, ny, nz = ay*bz-az*by, az*bx-ax*bz, ax*by-ay*bx; l = math.sqrt(nx*nx+ny*ny+nz*nz)+1e-9; nx /= l; ny /= l; nz /= l; q = (vx*nx+vy*ny+vz*nz)*min(5.*dt, .5); vx -= q*nx; vy -= q*ny; vz -= q*nz
                vz -= 981.*dt; d = 1.-.6*dt; Q[y, x, 0], Q[y, x, 1], Q[y, x, 2] = P[y, x, 0], P[y, x, 1], P[y, x, 2]; P[y, x, 0] += vx*d*dt; P[y, x, 1] += vy*d*dt; P[y, x, 2] += vz*d*dt
        for i in range(it):
            for o in range(off.shape[0]):
                dy, dx = off[o, 0], off[o, 1]; k = K[o]; rev = (i+s) % 2
                for yy in range(NY-dy):
                    y = NY-dy-1-yy if rev else yy
                    for xx in range(max(0, -dx), NX-max(0, dx)):
                        x = (NX-max(0, dx)-1-(xx-max(0, -dx))) if rev else xx
                        a, b, c = P[y+dy, x+dx, 0]-P[y, x, 0], P[y+dy, x+dx, 1]-P[y, x, 1], P[y+dy, x+dx, 2]-P[y, x, 2]; l = math.sqrt(a*a+b*b+c*c)+1e-9; w0, w1 = 0. if G[y, x] else 1., 0. if G[y+dy, x+dx] else 1.
                        if w0+w1 == 0: continue
                        e = (l-L[o, y, x])/l*k/(w0+w1); P[y, x, 0] += a*e*w0; P[y, x, 1] += b*e*w0; P[y, x, 2] += c*e*w0; P[y+dy, x+dx, 0] -= a*e*w1; P[y+dy, x+dx, 1] -= b*e*w1; P[y+dy, x+dx, 2] -= c*e*w1
        for y in range(NY):
            for x in range(NX):
                i, j = int((P[y, x, 1]-hy)/res), int((P[y, x, 0]-hx)/res); h = .12
                if 0 <= i < hh and 0 <= j < hw: h += H[i, j]
                if P[y, x, 2] < h:
                    P[y, x, 2] = min(h, P[y, x, 2]+.35)
                    for k in range(2): P[y, x, k] -= (P[y, x, k]-Q[y, x, k])*mu
def main(out, frames=26):
    T0 = time.time(); M, res, hx, hy = letters_mask(); din, dout = edt(M)*res, edt(~M)*res; solid = np.where(M, HI-.42*np.clip(1-din/.42, 0, 1)**2, 0).astype(np.float64); x, y = np.arange(X0, X1, SX), np.arange(Y0, Y1, SX); X, Y = np.meshgrid(x, y); drape = np.where(M, HI+.16-.30*np.exp(-din/.5), HI*(.80*np.exp(-(dout/.62)**1.25)+.12*np.exp(-dout/2.6)))
    g = np.random.default_rng(4); n = lambda s, a: blur(g.normal(0, 1, drape.shape), (s[0]/res, s[1]/res))*a*math.sqrt(4*math.pi*s[0]*s[1])/res*.28; yy, xx = np.mgrid[0:drape.shape[0], 0:drape.shape[1]]*res; xx, yy = xx+hx, yy+hy; far = 1-np.exp(-dout/3.2)
    def ridge(ax, ay, bx, by, a, w): d = np.array([bx-ax, by-ay]); l = np.hypot(*d); d = d/l; s = (xx-ax)*d[0]+(yy-ay)*d[1]; c = -(xx-ax)*d[1]+(yy-ay)*d[0]+1.1*np.sin(s*.13+ax); return a*np.exp(-(c/(w*(.55+.9*np.clip(s/l, 0, 1))))**2)*np.clip(s/6, 0, 1)*np.clip((l-s)/10, 0, 1)
    fold = sum(ridge(*r) for r in ((-20, 12, -48, 40, .8, 2.6), (-9, 24, -26, 78, .9, 3.0), (14, 22, 40, 74, 1.0, 3.2), (4, 26, 10, 84, .7, 2.4), (25, 2, 50, 22, .8, 2.6), (25, -6, 52, -22, .8, 2.6), (9, -24, 26, -58, .9, 2.8), (-8, -24, -24, -58, .8, 2.6), (-24, -5, -50, -24, .8, 2.6))); Z = blur(drape, .22/res)+fold*far+.35*np.abs(n((5., 5.), 1.))*far+.12
    Zs = map_coordinates(Z, [(Y-hy)/res, (X-hx)/res], order=1, mode='nearest'); P = np.stack([X, Y, Zs], -1).astype(np.float64); Q = P.copy(); NY, NX = X.shape; off = np.array([o[:2] for o in OFF]); K = np.array([o[2] for o in OFF]); L = np.zeros((len(OFF), NY, NX))
    for o, (dy, dx, _) in enumerate(OFF): x0, x1 = max(0, -dx), NX-max(0, dx); L[o, :NY-dy, x0:x1] = np.linalg.norm(P[dy:, x0+dx:x1+dx]-P[:NY-dy, x0:x1], axis=-1)
    L[:] *= 1.016; B = np.zeros((NY, NX), bool); B[:2] = B[-2:] = True; B[:, :2] = B[:, -2:] = True; o3 = np.zeros(3)
    for f in range(16): step(P, Q, L, off, K, 1/24/22, 22, solid, res, hx, hy, B, o3, o3, 7, .10)
    for f in range(6): step(P, Q, L, off, K, 1/24/22, 22, solid, res, hx, hy, B, o3, o3, 7, .45)
    Q = P.copy(); G = np.hypot(X-36, Y-70) < 8.; S = [P.astype(np.float32).copy()]; path = lambda t: np.array([70., 92., 74.])*(t/17.)**1.65
    for f in range(frames-1):
        step(P, Q, L, off, K, 1/24/22, 22, solid, res, hx, hy, G, path(f), path(f+1), 7, .18); S.append(P.astype(np.float32).copy())
        if f % 5 == 0: print(f, '%.0f s' % (time.time()-T0), P.min((0, 1)).round(0), P.max((0, 1)).round(0), flush=True)
    np.savez(out, P=np.array(S).reshape(frames, -1, 3), n=np.array([NY, NX])); print('done', NY*NX, 'points')
if __name__ == '__main__':
    H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(H)]
    import bpy; from phe3d.core import *; from room.dress_words import words
    reset(); V, F, b = [], [], 0
    for o in words(1., None):
        me = o.data; me.calc_loop_triangles(); v = np.array([q.co[:] for q in me.vertices]); V.append(v); F += [[i+b for i in t.vertices] for t in me.loop_triangles if abs(t.normal[2]) > .5]; b += len(v)
    os.makedirs(os.path.dirname(sys.argv[1]), exist_ok=True); np.savez('/opt/phe/work/sim/words.npz', V=np.vstack(V), F=np.array(F)); print('letters', np.vstack(V).min(0).round(1), np.vstack(V).max(0).round(1)); main(sys.argv[1])

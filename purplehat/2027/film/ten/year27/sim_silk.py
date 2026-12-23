"""Cloth for August: heavy silk lies over the four digits, 3 cm high, every digit readable through it; then somebody takes the far right corner and pulls it away. The solver is the one of room/sim_satin.py.
python ten/year27/sim_silk.py <out.npz>     centimetres, the digits lie on the floor, y runs up in the picture"""
import sys, os, time; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(os.path.dirname(H))]
from room.sim_satin import *
from ten.year27.things import raster
K_, HI_, SX, X0, X1, Y0, Y1, PULL = .07, 3.0, .38, -48., 48., -88., 66., 6
def main(out, frames=34):
    T0 = time.time(); res = .1; hx, hy = -60., -100.; m = raster(1., 1080, 1920); w, h = 1200, 1800; X, Y = np.meshgrid(np.arange(w)*res+hx, np.arange(h)*res+hy); M = map_coordinates(m, [770-Y/K_, 540+X/K_], order=1, mode='constant') > .5; din, dout = edt(M)*res, edt(~M)*res; solid = np.where(M, HI_-.42*np.clip(1-din/.42, 0, 1)**2, 0).astype(np.float64); drape = np.where(M, HI_+.16-.30*np.exp(-din/.5), HI_*(.80*np.exp(-(dout/.62)**1.25)+.12*np.exp(-dout/2.6))); xx, yy = X, Y
    g = np.random.default_rng(4); n = lambda s, a: blur(g.normal(0, 1, drape.shape), (s[0]/res, s[1]/res))*a*math.sqrt(4*math.pi*s[0]*s[1])/res*.28; far = 1-np.exp(-dout/3.2)
    def ridge(ax, ay, bx, by, a, w): d = np.array([bx-ax, by-ay]); l = np.hypot(*d); d = d/l; s = (xx-ax)*d[0]+(yy-ay)*d[1]; c = -(xx-ax)*d[1]+(yy-ay)*d[0]+1.1*np.sin(s*.13+ax); return a*np.exp(-(c/(w*(.55+.9*np.clip(s/l, 0, 1))))**2)*np.clip(s/6, 0, 1)*np.clip((l-s)/10, 0, 1)
    fold = sum(ridge(*r) for r in ((-20, 30, -34, 66, .9, 2.6), (-4, 30, -8, 70, .8, 2.6), (14, 30, 26, 70, 1.0, 3.0), (28, 20, 52, 40, .8, 2.6), (28, -8, 54, -20, .8, 2.6), (20, -30, 40, -74, 1.1, 3.0), (4, -30, 10, -86, .9, 2.8), (-14, -30, -18, -86, 1., 3.), (-27, -28, -46, -70, .9, 2.8), (-29, 0, -56, 4, .8, 2.6))); Z = blur(drape, .22/res)+fold*far+.35*np.abs(n((5., 5.), 1.))*far+.12
    x, y = np.arange(X0, X1, SX), np.arange(Y0, Y1, SX); X, Y = np.meshgrid(x, y); Zs = map_coordinates(Z, [(Y-hy)/res, (X-hx)/res], order=1, mode='nearest'); P = np.stack([X, Y, Zs], -1).astype(np.float64); Q = P.copy(); NY, NX = X.shape; off = np.array([o[:2] for o in OFF]); K = np.array([o[2] for o in OFF]); L = np.zeros((len(OFF), NY, NX))
    for o, (dy, dx, _) in enumerate(OFF): x0, x1 = max(0, -dx), NX-max(0, dx); L[o, :NY-dy, x0:x1] = np.linalg.norm(P[dy:, x0+dx:x1+dx]-P[:NY-dy, x0:x1], axis=-1)
    L[:] *= 1.016; B = np.zeros((NY, NX), bool); B[:2] = B[-2:] = True; B[:, :2] = B[:, -2:] = True; o3 = np.zeros(3); step(P.copy(), Q.copy(), L, off, K, 1/24/22, 1, solid, res, hx, hy, B, o3, o3, 1, .1); print('ready', NY, NX, '%.0f s' % (time.time()-T0), flush=True)
    for f in range(16): step(P, Q, L, off, K, 1/24/22, 22, solid, res, hx, hy, B, o3, o3, 7, .10); f == 0 and print('one frame', '%.0f s' % (time.time()-T0), flush=True)
    for f in range(6): step(P, Q, L, off, K, 1/24/22, 22, solid, res, hx, hy, B, o3, o3, 7, .45)
    Q = P.copy(); G = np.hypot(X-38, Y-58) < 9.; S = [P.astype(np.float32).copy()]; path = lambda t: np.array([74., 96., 78.])*(max(0, t)/17.)**1.65
    for f in range(frames-1):
        step(P, Q, L, off, K, 1/24/22, 22, solid, res, hx, hy, G, path(f), path(f+1), 7, .18); S.append(P.astype(np.float32).copy())
        if f % 5 == 0: print(f, '%.0f s' % (time.time()-T0), P.min((0, 1)).round(0), P.max((0, 1)).round(0), flush=True)
    np.savez(out, P=np.array(S).reshape(frames, -1, 3), n=np.array([NY, NX])); print('done', NY*NX, 'points')
if __name__ == '__main__': os.makedirs(os.path.dirname(sys.argv[1]), exist_ok=True); main(sys.argv[1])

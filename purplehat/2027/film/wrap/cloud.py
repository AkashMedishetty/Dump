"""A room of take.py becomes a cloud of Gaussian splats that lives: python wrap/cloud.py <name> [pictures before the stop, 30]        /opt/phe/cut/venv
What people hide is painted in by LaMa (Apache 2.0, opencv_zoo); every splat is one point of the frozen picture with its own two edges in the room; and it knows where it was in the pictures before (its track), so time can run at any speed.
Writes <work>/v3/<name>.npz: P place, U, V edges, C colour (HLG 16 bit), B the same as a print, A opacity, L layer; Fx, Fy tracks on a coarse grid."""
import sys, os; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = ['/opt/phe/cut', H_, os.path.dirname(H_)]
import numpy as np, cv2, time
from wrap import hdr
from layers import print_
WORK = os.environ.get('WRAP', '/opt/phe/work/wrap'); WIDE = 1.389; _s = None
def lama(I, M):
    """I: picture 0..1, RGB; M: what is to be painted in (bool). Worked out in 512 x 512, only the hole is taken from it."""
    global _s
    import onnxruntime as ort
    if _s is None: o = ort.SessionOptions(); o.intra_op_num_threads = int(os.environ.get('OMP_NUM_THREADS', 2)); _s = ort.InferenceSession(WORK+'/dl/lama.onnx', o, providers=['CPUExecutionProvider'])
    h, w = M.shape; x = cv2.resize(np.float32(I), (512, 512), interpolation=cv2.INTER_AREA); m = np.float32(cv2.resize(np.float32(M), (512, 512), interpolation=cv2.INTER_AREA) > .02); n = [q.name for q in _s.get_inputs()]; y = _s.run(None, {n[0]: x.transpose(2, 0, 1)[None], n[1]: m[None, None]})[0][0]; y = y.transpose(1, 2, 0) if y.shape[0] == 3 else y; y = y/255. if y.max() > 4 else y; y = cv2.resize(np.float32(y), (w, h), interpolation=cv2.INTER_CUBIC); s = cv2.GaussianBlur(np.float32(cv2.dilate(np.uint8(M), np.ones((7, 7), np.uint8))), (0, 0), 3.*w/1080)[..., None]; s = np.where(M[..., None], 1., s); return np.clip(np.float32(I)*(1-s)+y*s, 0, 1)
def main(name, back=30):
    t0 = time.time(); D = WORK+'/v2/'+name; d = np.load(D+'/room.npz'); n = int(d['n']); w, h = map(int, d['size']); k = w/1080.; W, H = 1080, 1920; f = W*WIDE; os.makedirs(WORK+'/v3', exist_ok=True); out = {q: [] for q in 'PUVCBALuv'}; gone = np.zeros((H, W), np.float32); still = cv2.imread(D+'/still.png')
    small = lambda q, p: (lambda pp: cv2.resize(q, (W+2*pp, H+2*pp), interpolation=cv2.INTER_AREA))(int(round(p/k))) if k > 1.01 else q
    G = []; ref = None
    for i in range(n):
        p0 = int(d['pads'][i]); p = int(round(p0/k)); I = small(np.float32(cv2.imread('%s/L%d.png' % (D, i), -1))/65535., p0); Z = small(d['z%d' % i], p0); c, a = np.ascontiguousarray(I[..., 2::-1]), I[..., 3]; q = 190 if i == n-1 else 60; cut = lambda x: x[p-q:p+H+q, p-q:p+W+q] if p >= q else cv2.copyMakeBorder(x, q-p, q-p, q-p, q-p, cv2.BORDER_REPLICATE); c, a, Z = cut(c), cut(a), cut(Z)
        hid = np.zeros(a.shape, bool); hid[q:q+H, q:q+W] = cv2.dilate(np.uint8(gone > .03), np.ones((9, 9), np.uint8)) > 0
        if i and hid.any(): F = c[q:q+H, q:q+W]; c = c.copy(); c[q:q+H, q:q+W] = lama(F, hid[q:q+H, q:q+W])
        if i == n-1: m = np.ones(a.shape, bool); m[q+3:q+H-3, q+3:q+W-3] = False; c = lama(c, m)
        # what lies hidden behind a nearer layer may be coarser
        lum = hdr.light(c); ref = ref or print_(hdr.light(np.float32(c[q:q+H, q:q+W])))[1]; bw = hdr.signal(print_(lum, ref)[0])
        hh, ww = Z.shape; v, u = np.mgrid[0:hh, 0:ww].astype(np.float32); Z = np.float32(np.exp(cv2.GaussianBlur(np.log(Z), (0, 0), .8))); X = np.float32(np.stack([(u-q-W/2)/f*Z, Z, -(v-q-H/2)/f*Z], -1)); gu, gv = np.gradient(X, axis=1).astype(np.float32), np.gradient(X, axis=0).astype(np.float32); base = Z/f; st = None
        for g in (gu, gv): L = np.linalg.norm(g, axis=-1); st = np.maximum(st, L/base) if 'st' in dir() and st is not None else L/base; g *= np.minimum(1., 16.*base/np.maximum(L, 1e-9))[..., None]
        a = np.where(a > .965, 1., a); a = np.where((st > 9) & (a < .9), 0., a)                      # quite closed inside; no crumbs at the edges
        seen = np.zeros(a.shape, bool); seen[q:q+H, q:q+W] = ~hid[q:q+H, q:q+W]; fine = seen; yy, xx = np.mgrid[0:hh, 0:ww]; coarse = ~fine & (yy % 2 == 0) & (xx % 2 == 0)
        for sel, s, blur in ((fine & (a > .02), 1., 0), (coarse & (a > .02), 2., 1)):
            cc, bb = (cv2.boxFilter(c, -1, (2, 2)), cv2.boxFilter(bw, -1, (2, 2))) if blur else (c, bw); out['P'].append(X[sel]); out['U'].append(gu[sel]*s); out['V'].append(gv[sel]*s); out['C'].append(np.uint16(np.clip(cc[sel], 0, 1)*65535)); out['B'].append(np.uint16(np.clip(bb[sel], 0, 1)*65535)); out['A'].append(np.float32(a[sel])); out['L'].append(np.full(int(sel.sum()), i*2+blur, np.uint8)); out['u'].append(np.float32(u[sel]-q)); out['v'].append(np.float32(v[sel]-q))
        G.append((c, a, q)); gone = np.maximum(gone, a[q:q+H, q:q+W])
    # tracks: from the frozen picture back through time, step by step, on a grid of half the size
    import glob; J = [1000-j for j in range(back+1) if os.path.exists('%s/live/%04d.avif' % (D, 1000-j))]; g8 = lambda j: cv2.cvtColor(np.uint8(cv2.resize(np.float32(cv2.imread('%s/live/%04d.avif' % (D, j), -1)), (W//2, H//2), interpolation=cv2.INTER_AREA)/1023.*255), cv2.COLOR_BGR2GRAY); FL = [np.zeros((H//2, W//2, 2), np.float32)]
    if len(J) > 1:
        dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); y, x = np.mgrid[0:H//2, 0:W//2].astype(np.float32); a0 = g8(J[0]); R0 = a0
        for j in J[1:]: b = g8(j); s = dis.calc(a0, b, None); F0 = FL[-1]; F1 = F0+cv2.remap(s, x+F0[..., 0], y+F0[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); F1 = cv2.medianBlur(F1.astype(np.float32), 5); FL.append(np.float32(np.dstack([cv2.bilateralFilter(F1[..., q], 7, 3., 3.) for q in (0, 1)]))); a0 = b
    # what stands still (everything behind the first layer) moves only as the phone moved: one even motion, and what is left of its own, smoothed
    c, al, q = G[0]; fg = cv2.resize(al[q:q+H, q:q+W], (W//2, H//2), interpolation=cv2.INTER_AREA); m = fg < .05; y, x = np.mgrid[0:H//2, 0:W//2].astype(np.float32); K = np.stack([x[m], y[m], np.ones(int(m.sum()), np.float32)], 1)[::17]; BG = []
    for f_ in FL:
        t = f_[m][::17]; w_ = np.ones(len(t), bool)
        for _ in range(4): S_ = np.linalg.lstsq(K[w_], t[w_], rcond=None)[0]; e_ = np.linalg.norm(K@S_-t, axis=1); w_ = e_ <= max(.35, np.quantile(e_, .7))
        BG.append(np.float32([S_[0], S_[1], S_[2]]))                                          # [x, y, 1] @ this = movement
    BG = np.stack(BG)*np.float32([[[1.], [1.], [2.]]])                                       # for points of the full picture
    FL = np.float16(np.stack(FL)*2)                                                              # points of the full picture; [pictures before the stop, v/2, u/2, 2]
    o = {q: np.concatenate(v) for q, v in out.items()}; np.savez(WORK+'/v3/%s.npz' % name, F=FL, still=BG, **o); see = [cv2.resize(hdr.see(hdr.light(c*a[..., None]+.5*(1-a[..., None]))), (300, 533), interpolation=cv2.INTER_AREA) for c, a, _ in G]; mv = np.linalg.norm(np.float32(FL[-1]), axis=-1); cv2.imwrite(WORK+'/v3/%s.jpg' % name, np.hstack(see+[cv2.resize(cv2.applyColorMap(np.uint8(np.clip(mv*3, 0, 255)), cv2.COLORMAP_VIRIDIS), (300, 533))]), [1, 88]); print(name, len(o['P']), 'splats', [int((o['L'] == q).sum()) for q in range(2*n)], len(J), 'pictures of time, movement up to %.0f points' % np.quantile(mv, .99), '%.0f s' % (time.time()-t0), flush=True)
if __name__ == '__main__': main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 30)

"""A room of take.py becomes a cloud of Gaussian splats that lives: python wrap/cloud.py <name> [pictures before the stop, 24]        /opt/phe/cut/venv
What people hide is painted in by LaMa (Apache 2.0, opencv_zoo); every point of the frozen picture and of what lies behind it is one splat with its own two edges in the room; and it knows where it was in the pictures before (its track), so time can run at any speed.
Writes <work>/v3/<name>/: c<i>.avif colour (HLG 10 bit), a<i>.png opacity, z<i>.png distance (log, 16 bit), h<i>.png hidden places; who.png people; room.npz (margins, tracks). world.py makes the splats of it."""
import sys, os, glob; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = ['/opt/phe/cut', H_, os.path.dirname(H_)]
import numpy as np, cv2, time, pickle
from wrap import hdr
WORK = os.environ.get('WRAP', '/opt/phe/work/wrap'); W, H = 1080, 1920; _s = None; MARGIN = 260
def lama(I, M):
    """I: picture 0..1, RGB; M: what is to be painted in (bool). Worked out in 512 x 512, only the hole is taken from it."""
    global _s
    import onnxruntime as ort
    if _s is None: o = ort.SessionOptions(); o.intra_op_num_threads = int(os.environ.get('OMP_NUM_THREADS', 2)); o.log_severity_level = 3; _s = ort.InferenceSession(WORK+'/dl/lama.onnx', o, providers=['CPUExecutionProvider'])
    h, w = M.shape; x = cv2.resize(np.float32(I), (512, 512), interpolation=cv2.INTER_AREA); m = np.float32(cv2.resize(np.float32(M), (512, 512), interpolation=cv2.INTER_AREA) > .02); n = [q.name for q in _s.get_inputs()]; y = _s.run(None, {n[0]: x.transpose(2, 0, 1)[None], n[1]: m[None, None]})[0][0]; y = y.transpose(1, 2, 0) if y.shape[0] == 3 else y; y = y/255. if y.max() > 4 else y; y = cv2.resize(np.float32(y), (w, h), interpolation=cv2.INTER_CUBIC); s = cv2.GaussianBlur(np.float32(cv2.dilate(np.uint8(M), np.ones((7, 7), np.uint8))), (0, 0), 3.*w/1080)[..., None]; s = np.where(M[..., None], 1., s); return np.clip(np.float32(I)*(1-s)+y*s, 0, 1)
def main(name, back=24):
    t0 = time.time(); D = WORK+'/v2/'+name; O = WORK+'/v3/'+name; os.makedirs(O, exist_ok=True); d = np.load(D+'/room.npz'); n = int(d['n']); w, h = map(int, d['size']); k = w/1080.; gone = np.zeros((H, W), np.float32); pads = []; see = []; al0 = None
    small = lambda q, p: (lambda pp: cv2.resize(q, (W+2*pp, H+2*pp), interpolation=cv2.INTER_AREA))(int(round(p/k))) if k > 1.01 else q
    who = cv2.resize(np.float32(pickle.load(open(D+'/base.pkl', 'rb'))[2]), (W, H), interpolation=cv2.INTER_AREA); cv2.imwrite(O+'/who.png', np.uint8(np.clip(who, 0, 1)*255+.5))
    for i in range(n):
        p0 = int(d['pads'][i]); p = int(round(p0/k)); I = small(np.float32(cv2.imread('%s/L%d.png' % (D, i), -1))/65535., p0); Z = small(d['z%d' % i], p0); c, a = np.ascontiguousarray(I[..., 2::-1]), I[..., 3]; q = MARGIN if i == n-1 else 60; cut = lambda x: x[p-q:p+H+q, p-q:p+W+q] if p >= q else cv2.copyMakeBorder(x, q-p, q-p, q-p, q-p, cv2.BORDER_REPLICATE); c, a, Z = cut(c), cut(a), cut(Z)
        hid = np.zeros(a.shape, bool); hid[q:q+H, q:q+W] = cv2.dilate(np.uint8(gone > .03), np.ones((9, 9), np.uint8)) > 0
        if i and hid.any(): F = c[q:q+H, q:q+W]; c = c.copy(); c[q:q+H, q:q+W] = lama(F, hid[q:q+H, q:q+W])
        if i == n-1: m = np.ones(a.shape, bool); m[q+3:q+H-3, q+3:q+W-3] = False; c = lama(c, m)
        al0 = a[q:q+H, q:q+W] if i == 0 else al0; cv2.imwrite('%s/c%d.avif' % (O, i), np.uint16(np.clip(c[..., ::-1]*1023+.5, 0, 1023)), [cv2.IMWRITE_AVIF_QUALITY, 95, cv2.IMWRITE_AVIF_DEPTH, 10, cv2.IMWRITE_AVIF_SPEED, 8]); cv2.imwrite('%s/a%d.png' % (O, i), np.uint8(a*255+.5)); cv2.imwrite('%s/z%d.png' % (O, i), np.uint16(np.clip((np.log(np.clip(Z, .1, 100.))+2.4)/7.2*65535, 0, 65535))); cv2.imwrite('%s/h%d.png' % (O, i), np.uint8(hid)*255); pads.append(q); see.append(cv2.resize(hdr.see(hdr.light(c)*a[..., None]+.5*(1-a[..., None])), (225, 400), interpolation=cv2.INTER_AREA)); gone = np.maximum(gone, a[q:q+H, q:q+W])
    # tracks: from the frozen picture back through time, step by step, on a grid of a quarter of the size (worked out in half)
    J = [1000-j for j in range(back+1) if os.path.exists('%s/live/%04d.avif' % (D, 1000-j))]; g8 = lambda j: cv2.cvtColor(np.uint8(cv2.resize(np.float32(cv2.imread('%s/live/%04d.avif' % (D, j), -1)), (W//2, H//2), interpolation=cv2.INTER_AREA)/1023.*255), cv2.COLOR_BGR2GRAY); FL = [np.zeros((H//2, W//2, 2), np.float32)]
    if len(J) > 1:
        dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); y, x = np.mgrid[0:H//2, 0:W//2].astype(np.float32); a0 = g8(J[0])
        for j in J[1:]: b = g8(j); s = dis.calc(a0, b, None); F0 = FL[-1]; F1 = F0+cv2.remap(s, x+F0[..., 0], y+F0[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); F1 = cv2.medianBlur(F1.astype(np.float32), 5); FL.append(np.float32(np.dstack([cv2.bilateralFilter(F1[..., q], 7, 3., 3.) for q in (0, 1)]))); a0 = b
    # what stands still (everything behind the first layer) moves only as the phone moved: one even motion
    fg = cv2.resize(al0, (W//2, H//2), interpolation=cv2.INTER_AREA); m = fg < .05; m = m if m.mean() > .05 else np.ones_like(m); y, x = np.mgrid[0:H//2, 0:W//2].astype(np.float32); K = np.stack([x[m], y[m], np.ones(int(m.sum()), np.float32)], 1)[::17]; BG = []
    for f_ in FL:
        t = f_[m][::17]; w_ = np.ones(len(t), bool)
        for _ in range(4): S_ = np.linalg.lstsq(K[w_], t[w_], rcond=None)[0]; e_ = np.linalg.norm(K@S_-t, axis=1); w_ = e_ <= max(.35, np.quantile(e_, .7))
        BG.append(np.float32([S_[0], S_[1], S_[2]]))
    BG = np.stack(BG)*np.float32([[[1.], [1.], [2.]]]); FQ = np.stack([np.int16(np.clip(cv2.resize(f_, (W//4, H//4), interpolation=cv2.INTER_AREA)*2*32, -32000, 32000)) for f_ in FL])                      # movement in points of the full picture, times 32
    np.savez_compressed(O+'/room.npz', n=n, pads=pads, F=FQ, still=BG, cuts=d['cuts']); mv = np.abs(FQ[-1]).max(-1)/32.; cv2.imwrite(WORK+'/v3/%s.jpg' % name, np.hstack(see+[cv2.resize(cv2.cvtColor(np.uint8(who*255), cv2.COLOR_GRAY2BGR), (225, 400)), cv2.resize(cv2.applyColorMap(np.uint8(np.clip(mv*3, 0, 255)), cv2.COLORMAP_VIRIDIS), (225, 400))]), [1, 86]); print(name, n, 'layers', len(J), 'pictures of time, movement up to %.0f points' % np.quantile(mv, .99), '%.1f MB' % (sum(os.path.getsize(f) for f in glob.glob(O+'/*'))/1e6), '%.0f s' % (time.time()-t0), flush=True)
if __name__ == '__main__': main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 24)

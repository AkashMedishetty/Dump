"""Depth (Depth Anything V2 small, Apache 2.0) and people (Robust Video Matting) of a clip."""
import onnxruntime as ort, numpy as np, cv2, sys, os, time
o = ort.SessionOptions(); o.intra_op_num_threads = 4; M = os.path.dirname(os.path.abspath(__file__))+'/models/'
def sess(n): return ort.InferenceSession(M+n, o, providers=['CPUExecutionProvider'])
def frames(p, a=0, n=None, st=1):
    c = cv2.VideoCapture(p); i = 0; out = []
    while True:
        k, f = c.read()
        if not k or (n and len(out) >= n): break
        if i >= a and (i-a) % st == 0: out.append(f)
        i += 1
    return out
_d = None
def depth(im, side=518):
    """Inverse depth, near is large. im: BGR."""
    global _d; _d = _d or sess('depth_anything_v2_vits_dynamic.onnx'); h, w = im.shape[:2]; k = side/min(h, w); H, W = [int(round(x*k/14))*14 for x in (h, w)]; x = cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC)[..., ::-1].astype(np.float32)/255; x = ((x-[.485, .456, .406])/[.229, .224, .225]).astype(np.float32).transpose(2, 0, 1)[None]; d = _d.run(None, {_d.get_inputs()[0].name: x})[0].squeeze(); return cv2.resize(d, (w, h), interpolation=cv2.INTER_CUBIC)
_m = None
def metres(im, side=518):
    """Distance in metres (the indoor model)."""
    global _m; _m = _m or sess("depth_anything_v2_vits_indoor_dynamic.onnx"); h, w = im.shape[:2]; k = side/min(h, w); H, W = [int(round(x*k/14))*14 for x in (h, w)]; x = cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC)[..., ::-1].astype(np.float32)/255; x = ((x-[.485, .456, .406])/[.229, .224, .225]).astype(np.float32).transpose(2, 0, 1)[None]; d = _m.run(None, {_m.get_inputs()[0].name: x})[0].squeeze(); return cv2.resize(d, (w, h), interpolation=cv2.INTER_CUBIC)
_r = None
def people(F, model='rvm_resnet50_fp32.onnx', ratio=None):
    global _r; _r = _r or sess(model); rec = [np.zeros([1, 1, 1, 1], np.float32)]*4; out = []; h, w = F[0].shape[:2]; ds = np.array([ratio or min(1, 512/max(h, w))], np.float32)
    for f in F: fgr, pha, *rec = _r.run(None, {'src': (f[..., ::-1].astype(np.float32)/255).transpose(2, 0, 1)[None].copy(), 'r1i': rec[0], 'r2i': rec[1], 'r3i': rec[2], 'r4i': rec[3], 'downsample_ratio': ds}); out.append(pha[0, 0])
    return out

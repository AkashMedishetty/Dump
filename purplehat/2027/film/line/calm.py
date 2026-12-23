"""Takes the flicker out of large areas: where a quarter of the picture would flash more than three times a second, the coarse light of each frame is drawn towards that of its neighbours. Detail and colour stay.
python calm.py <frames> <out> <first-last> [strength]          several ranges: 48-96,250-292. Frames outside are linked. WORDS=<folder of the word layer>: the words keep their own brightness."""
import sys, os, numpy as np, cv2
src, out, rng = sys.argv[1:4]; k = float(sys.argv[4]) if len(sys.argv) > 4 else .7; os.makedirs(out, exist_ok=True); N = len([f for f in os.listdir(src) if f.endswith('.jpg')]); R = [tuple(map(int, r.split('-'))) for r in rng.split(',')]; done = set()
rd = lambda f: cv2.imread('%s/%04d.jpg' % (src, f)).astype(np.float32)/255
for a, b in R:
    F = range(max(0, a-6), min(N, b+6)); L = np.stack([cv2.GaussianBlur(cv2.resize(((rd(f)**2.2)*[.0722, .7152, .2126]).sum(2).astype(np.float32), (36, 64), interpolation=cv2.INTER_AREA), (0, 0), 3.) for f in F])+.012; g = np.log(L); w = np.exp(-(np.arange(-6, 7)/2.3)**2/2); w /= w.sum(); s = np.stack([(np.pad(g, ((6, 6), (0, 0), (0, 0)), 'edge')[i:i+13]*w[:, None, None]).sum(0) for i in range(len(g))])
    for f in range(a, b):
        e = min(1., (f-a+1)/6., (b-f)/6.); q = np.exp((s[f-F[0]]-g[f-F[0]])*k*e/2.2); I = rd(f); q = cv2.resize(q.astype(np.float32), (I.shape[1], I.shape[0]), interpolation=cv2.INTER_CUBIC)[..., None]; J = I*q; J = np.where(q > 1, 1-(1-I)*np.clip(1-(q-1)*I/np.maximum(1-I, .05), 0, 1), J)
        if os.environ.get('WORDS'): m = cv2.imread('%s/%04d.png' % (os.environ['WORDS'], f)).max(2).astype(np.float32)/255; h = I.shape[1]/1080; m = np.clip(cv2.GaussianBlur(cv2.dilate(m, np.ones((round(3*h),)*2)), (0, 0), h), 0, 1)[..., None]; J = J*(1-m)+I*m
        cv2.imwrite('%s/%04d.jpg' % (out, f), np.uint8(np.clip(J, 0, 1)*255+.5), [cv2.IMWRITE_JPEG_QUALITY, 95, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, 0x111111]); done.add(f)
for f in range(N):
    p = '%s/%04d.jpg' % (out, f)
    if f not in done and not os.path.exists(p): os.link('%s/%04d.jpg' % (src, f), p)                # the same file under a second name, which Windows allows too

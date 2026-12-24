"""Safety of the final: lamps and beams that rush past make parts of the picture jump in brightness. Here every region is held near its own mean over a third of a second; shapes and colours stay.
python ten/way/steady.py <folder of %04d.jpg> <out folder> [strength]          only the frames in PARTS are written"""
import sys, os, numpy as np, cv2
PARTS = ((197, 252, 198, 264), (500, 530, 440, 528))                  # from, to, and the shot they lie in (never across a cut)
def lin(a): a = a.astype(np.float32)/255; return np.where(a <= .04045, a/12.92, ((a+.055)/1.055)**2.4)
def enc(a): return np.where(a <= .0031308, a*12.92, 1.055*np.clip(a, 0, 1)**(1/2.4)-.055)
def main(src, out, k=.85, sig=4.5):
    os.makedirs(out, exist_ok=True)
    for a, b, lo, hi in PARTS:
        F = list(range(max(a, lo)-12, min(b+12, hi))); F = [f for f in F if lo <= f < hi]; L = []
        for f in F: p = lin(cv2.resize(cv2.imread('%s/%04d.jpg' % (src, f)), (54, 96), interpolation=cv2.INTER_AREA)); L.append(cv2.GaussianBlur(p @ np.float32([.0722, .7152, .2126]), (0, 0), 5.))
        L = np.stack(L); n = len(F)
        for i, f in enumerate(F):
            if not a <= f < b: continue
            w = np.exp(-.5*((np.arange(n)-i)/sig)**2); S = np.tensordot(w/w.sum(), L, 1); e = k*min(1., (f-a+1)/4., (b-f)/8.); g = np.clip((S/np.maximum(L[i], .01))**e, .45, 1.22); A = cv2.imread('%s/%04d.jpg' % (src, f)); h, w_ = A.shape[:2]; G = cv2.resize(g, (w_, h), interpolation=cv2.INTER_CUBIC)[..., None]; x = lin(A); y = x*G; m = y.max(2, keepdims=True); y = np.where(m > .85, y*(1-.15*np.exp(-(m-.85)/.15))/np.maximum(m, 1e-6), y); y = np.where(G <= 1, x*G, y); cv2.imwrite('%s/%04d.jpg' % (out, f), np.uint8(np.clip(enc(y), 0, 1)*255+.5), [cv2.IMWRITE_JPEG_QUALITY, 97, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, 0x111111])
if __name__ == '__main__': main(*sys.argv[1:3], *(float(x) for x in sys.argv[3:]))

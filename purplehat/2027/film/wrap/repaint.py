"""What lies behind things once more, with a wider border, so that no thin line of their edges stays in the background: python wrap/repaint.py <room> ...        /opt/phe/cut/venv
Reads v3/<room>/c<i>.avif and h<i>.png, keeps the first version as c<i>o.avif."""
import sys, os, shutil, time; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = ['/opt/phe/cut', H_, os.path.dirname(H_)]
import numpy as np, cv2
from wrap import cloud
for n in sys.argv[1:]:
    t = time.time(); O = cloud.WORK+'/v3/%s/' % n; L = len([f for f in os.listdir(O) if f[0] == 'c' and f[1:-5].isdigit()]); k = 0
    for i in range(1, L):
        h = cv2.imread(O+'h%d.png' % i, 0) > 0
        if not h.any(): continue
        p, o = O+'c%d.avif' % i, O+'c%do.avif' % i
        if not os.path.exists(o): shutil.copy(p, o)
        c = np.float32(np.minimum(cv2.imread(o, -1)[..., ::-1], 1023))/1023.; q = (c.shape[1]-1080)//2; a = cv2.imread(O+'a%d.png' % i, 0)[q:q+1920, q:q+1080] > 20; e = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (29, 29)); m = (cv2.dilate(np.uint8(h[q:q+1920, q:q+1080]), e) > 0); F = c[q:q+1920, q:q+1080]; N = cloud.lama(F, m)
        # where the layer itself ends, its own border stays
        c = c.copy(); w = cv2.GaussianBlur(np.float32(cv2.dilate(np.uint8(h[q:q+1920, q:q+1080]), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (23, 23)))), (0, 0), 2.2)[..., None]*a[..., None]; c[q:q+1920, q:q+1080] = F*(1-w)+N*w; cv2.imwrite(p, np.uint16(np.clip(c[..., ::-1]*1023+.5, 0, 1023)), [cv2.IMWRITE_AVIF_QUALITY, 95, cv2.IMWRITE_AVIF_DEPTH, 10, cv2.IMWRITE_AVIF_SPEED, 8]); k += 1
    print(n, k, 'layers %.0f s' % (time.time()-t), flush=True)

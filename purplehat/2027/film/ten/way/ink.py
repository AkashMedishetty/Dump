"""The mark on white: strokes and lettering in the brand's indigo #2A0D6E. The grade makes navy of a dark indigo in daylight; here it is put right in the finished picture.
ink.png: where strokes (red) and letters (green) are in frame AT of the film; ink.json: two dots of the mark in every frame, so that the mask can go along with the lens.
python ten/way/ink.py <folder of frames without words> <lines of ten/where.py>          makes both files again"""
import os, sys, json, numpy as np, cv2; H = os.path.dirname(os.path.abspath(__file__)); AT, T0 = 640, 528; _C = {}
lin = lambda a: np.where(a <= .04045, a/12.92, ((np.maximum(a, 0)+.055)/1.055)**2.4); enc = lambda a: np.where(a <= .0031308, a*12.92, 1.055*np.maximum(a, 1e-9)**(1/2.4)-.055)
NAVY, INDIGO = lin(np.float32([7, 54, 115])/255), lin(np.float32([42, 13, 110])/255); PAPER = .72; step = lambda t, a, b: float(np.clip((t-a)/(b-a), 0, 1)**2*(3-2*np.clip((t-a)/(b-a), 0, 1)))
lum = lambda x: x @ np.float32([.2126, .7152, .0722])
def cover(x, q):
    """How much of a pixel is dark stroke: only near something as dark as a stroke, so a shadow on the floor stays what it is."""
    L = lum(x); core = np.clip((.095-L)/.03, 0, 1).astype(np.float32); k = max(3, int(5*q) | 1); near = cv2.GaussianBlur(cv2.dilate(core, np.ones((k, k), np.uint8)), (0, 0), .8*q); return np.clip((PAPER-L)/(PAPER-.05), 0, 1)*np.clip(near, 0, 1)
def load():
    if not _C: _C['m'] = cv2.imread(H+'/ink.png').astype(np.float32)[..., ::-1]/255; _C['p'] = {int(k): np.float64(v) for k, v in json.load(open(H+'/ink.json')).items()}
    return _C['m'], _C['p']
def sim(f, P):
    """From picture AT to picture f: (scale and turn as one complex number, shift)."""
    a, b = int(np.floor(f)), int(np.ceil(f)); a, b = min(max(a, min(P)), max(P)), min(max(b, min(P)), max(P)); p = P[a]+(P[b]-P[a])*(f-np.floor(f)); z = lambda v: v[0]+1j*v[1]; h0, e0, h1, e1 = z(P[AT][:2]), z(P[AT][2:]), z(p[:2]), z(p[2:]); k = (e1-h1)/(e0-h0); return k, h1-k*h0
def carried(f, w, h, ch):
    """The mask of frame AT as the lens sees it at f, with half a frame of exposure."""
    M, P = load(); q = w/1080; s = 0; n = 9 if f > 674 else 1
    for d in (np.linspace(-.25, .25, n) if n > 1 else (0.,)): k, c = sim(f+d, P); s = s+cv2.warpAffine(M[..., ch], np.float64([[k.real*q, -k.imag*q, c.real*q], [k.imag*q, k.real*q, c.imag*q]]), (w, h), flags=cv2.INTER_LINEAR)/n
    return s
def put_right(A, t):
    """A frame of the mark scene (0..255), t from its first frame."""
    if t < 40: return A
    f = T0+t; h, w = A.shape[:2]; q = w/1080; x = lin(A.astype(np.float32)/255); s = carried(f, w, h, 2)*step(t, 40, 54)
    if t < 147: y0, y1 = int(1005*q), int(1190*q); c = np.zeros((h, w), np.float32); c[y0:y1] = cover(x[y0:y1], q); X = np.arange(w)/q; c *= ((X > 180) & (X < 900))[None]; s = np.maximum(s, c)
    else: s = np.maximum(s, carried(f, w, h, 1))
    return np.clip(enc(np.maximum(x+s[..., None]*(INDIGO-NAVY), 0))*255, 0, 255)
if __name__ == '__main__':
    P = {}
    for l in open(sys.argv[2]): d = json.loads(l); P[d['f']] = d['h'][:2]+d['E'][:2]
    json.dump(dict(sorted(P.items())), open(H+'/ink.json', 'w')); x = lin(cv2.imread('%s/%04d.jpg' % (sys.argv[1], AT))[..., ::-1].astype(np.float32)/255); c = cover(x, 1.); M = np.zeros(x.shape, np.float32); M[680:985, 120:960, 2] = c[680:985, 120:960]; M[1005:1190, 180:900, 1] = c[1005:1190, 180:900]
    b = (x[..., 2] > .55); M[..., 2] *= ~cv2.dilate(b.astype(np.uint8)*(x[..., 0] < .1), np.ones((3, 3), np.uint8)).astype(bool); cv2.imwrite(H+'/ink.png', np.uint8(M[..., ::-1]*255+.5))

"""The last pass: the ending, the brand's blue kept blue, and the words laid over the film.
python caps.py <frames> <words (type.js)> <out> [a-b]      frames: %04d.jpg 0..619; everything is drawn at the size of the frames"""
import os, sys, numpy as np, cv2; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H+'/..', H]
from room.caps import true_blue
from line.edit import CUTS
import end, fx
MATTE, POP = os.environ.get('MATTE'), os.environ.get('POP')                                                             # what passes in front of the words, and over the bars (depth.py)
WHITE, INDIGO, BLUE, LIGHT = np.float32([255, 255, 255]), np.float32([42, 13, 110]), np.float32([37, 99, 235]), np.float32([79, 139, 255])
INK = dict(l01_drop=lambda t: sm((21.5-t)/2)+sm((t-49)/4), l02_out=1, l03_head=lambda t: float(t >= 37), l04_on=lambda t: float(t < 6), l05_air=1, l06_power=0, l07_sky=0, l08_bass=0, l09_life=0, l10_up=0, l11_dead=lambda t: float(t < 69), l12_finish=0, l13_drop=lambda t: float(t >= 113))      # 0: white words, 1: indigo words
NAMES = {}                                                                                                                  # the service name, when it differs
FLOOR = dict(l07_sky=(1130, 1330, .80))                                                      # below the words the picture steps back: from y, full at y, how much
def sm(u): u = np.clip(u, 0, 1); return u*u*(3-2*u)
def shot(f):
    for s, a, b in CUTS:
        if a <= f < b: return s, f-a
def bright(A):
    """Where large parts of the picture are light (1) or dark (0). A bright name on a badge does not count."""
    h, w = A.shape[:2]; B = cv2.resize(A, (60, 60*h//w), interpolation=cv2.INTER_AREA); u = sm(((B*[.2126, .7152, .0722]).sum(2)-150)/30).astype(np.float32); u = cv2.morphologyEx(u, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)), borderType=cv2.BORDER_REPLICATE); return cv2.resize(u, (w, h), interpolation=cv2.INTER_LINEAR)[..., None]
def lay(A, T, f, M=None):
    """red = words, green = names, blue = electric blue, white = white whatever lies behind (type.html)"""
    s, t = shot(f); h, w = A.shape[:2]; T = T.astype(np.float32)/255; A = A.astype(np.float32); q = w/1080
    if T.max() < .004: return A
    if M is not None: y = np.arange(h, dtype=np.float32)/q; M = (M*sm((y-330)/40)[:, None])[..., None]; g_ = np.maximum(T[..., 1]-T[..., 0], 0); T = T*(1-M); T[..., 1] = np.maximum(T[..., 1], g_)          # the countdown and the name of the service always stay in front
    v = INK[s]; m = float(np.clip(v(t) if callable(v) else v, 0, 1)); ink = WHITE*(1-m)+INDIGO*m; m2 = NAMES.get(s, m); ink2 = WHITE*(1-m2)+INDIGO*m2; n = np.minimum(T[..., 0], T[..., 1]); r, g, b = T[..., 0]-n, T[..., 1]-n, T[..., 2]; to = 255.*m
    if s == 'l01_drop' and 19 < t < 60: u = bright(A); ink = WHITE*(1-u)+INDIGO*u
    if s == 'l11_dead' and t < 69: u = bright(A) if t < 39 else float(t < 60.5); ink2 = WHITE*(1-u)+INDIGO*u          # on the clock always dark, on the bar always white
    if s in FLOOR: y0, y1, k = FLOOR[s]; y = np.arange(h, dtype=np.float32)/q; k = (sm((y-y0)/(y1-y0))*k)[:, None, None]; A = A*(1-k)+to*k
    if s not in ('l01_drop', 'l13_drop'): k = np.minimum(cv2.GaussianBlur(np.maximum(r, g), (0, 0), 26*q)*1.25, 1)[..., None]*(.40 if m < .5 else .34); A = A*(1-k)+to*k                    # and a little more right behind them
    for c, x in ((b, BLUE), (g, ink2), (r, ink), (n, WHITE)): c = c[..., None]; A = A*(1-c)+x*c
    return np.clip(A, 0, 255)
def read(p): return cv2.imread(p)[..., ::-1]
def matte(d, f, A):
    p = '%s/%04d.png' % (d, f); return cv2.resize(cv2.imread(p, 0), (A.shape[1], A.shape[0]), interpolation=cv2.INTER_LINEAR).astype(np.float32)/255 if d and os.path.exists(p) else None
def main(src, words, out, a=0, b=760):
    W = read('%s/%04d.png' % (words, a)).shape; up = lambda A: A if A.shape[1] >= W[1] else cv2.resize(A.astype(np.float32), (W[1], W[0]), interpolation=cv2.INTER_CUBIC).clip(0, 255)        # drafts: small frames are drawn at the size of the words
    os.makedirs(out, exist_ok=True); page = last = None
    for f in range(a, b):
        p = '%s/%04d.jpg' % (src, f)
        if f < 620:
            if not os.path.exists(p): continue
            A = up(true_blue(read(p))); s, t = shot(f); A = fx.picture(A.astype(np.float32), s, t, matte(POP, f, A))
        else:
            if page is None: page, first, last = (up(true_blue(read(src+'/%04d.jpg' % i))) for i in (12, 0, 619))
            A = end.picture(f, last.astype(np.float32), page.astype(np.float32), first)
        T = read('%s/%04d.png' % (words, f)); T = T if T.shape == A.shape else cv2.resize(T, (A.shape[1], A.shape[0]), interpolation=cv2.INTER_AREA); cv2.imwrite('%s/%04d.jpg' % (out, f), np.uint8(lay(A, T, f, matte(MATTE, f, A))+.5)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 95, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, 0x111111])
if __name__ == '__main__': a, b = map(int, sys.argv[4].split('-')) if len(sys.argv) > 4 else (0, 760); main(*sys.argv[1:4], a, b)

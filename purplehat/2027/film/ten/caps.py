"""The last pass of a film: the brand's blue kept blue, the frame's own tricks (ten/<film>/fx.py), and the words laid over.
FILM=inn python ten/caps.py <frames> <words (type.js)> <out> [a-b] [step]      frames: %04d.jpg; everything is drawn at the size of the words or the frames, whichever is larger
The film's edit.py says: INK = {scene: 0 white words, 1 indigo words, 'auto' whatever reads, or a function of t}, NAMES (the same for the small print), FLOOR = {scene: (y0, y1, strength)}: below the words the picture steps back."""
import os, sys, importlib, numpy as np, cv2; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(H)]
from room.caps import true_blue
from line.caps import WHITE, INDIGO, BLUE, sm, bright, read, matte
from ten.film import E, NAME, shot, LAST, END
try: FX = importlib.import_module('ten.%s.fx' % NAME)
except ModuleNotFoundError as e:
    if e.name != 'ten.%s.fx' % NAME: raise
    FX = None
blue_ = (lambda A: A) if os.environ.get('RAW') else true_blue                                                            # RAW=1: the frames come from a finished film, their colours stay as they are
MATTE, POP = os.environ.get('MATTE'), os.environ.get('POP'); G = lambda n, d=None: getattr(E, n, {} if d is None else d)
def ink(v, t, A, u=[None]):
    v = v(t) if callable(v) else v
    if v == 'auto': k = bright(A); return WHITE*(1-k)+INDIGO*k, None
    v = float(np.clip(v, 0, 1)); return WHITE*(1-v)+INDIGO*v, v
def lay(A, T, f, M=None):
    """red = words, green = small print, blue = electric blue, magenta = indigo, white = white"""
    s, t = shot(f); h, w = A.shape[:2]; T = T.astype(np.float32)/255; A = A.astype(np.float32); q = w/1080
    if T.max() < .004: return A
    n = np.minimum(T[..., 0], T[..., 1]); i = np.maximum(np.minimum(T[..., 0], T[..., 2])-n, 0); r, g, b = T[..., 0]-n-i, T[..., 1]-n, np.maximum(T[..., 2]-n-i, 0)
    if M is not None: y = np.arange(h, dtype=np.float32)/q; r = r*(1-M*sm((y-330)/40)[:, None])                         # the pill and the name of the service always stay in front
    c1, m = ink(G('INK').get(s, 0), t, A); c2, m2 = ink(G('NAMES').get(s, G('INK').get(s, 0)), t, A)
    if m is not None:                                                                                                    # a little step back of the picture right behind the words
        to = 255.*m
        if s in G('FLOOR'): y0, y1, k = G('FLOOR')[s]; y = np.arange(h, dtype=np.float32)/q; k = (sm((y-y0)/(y1-y0))*k)[:, None, None]; A = A*(1-k)+to*k
        k = np.minimum(cv2.GaussianBlur(np.maximum(r, g), (0, 0), 26*q)*1.25, 1)[..., None]*(.36 if m < .5 else .30)*G('HALO', 1.); A = A*(1-k)+to*k
    for c, x in ((b, BLUE), (i, INDIGO), (g, c2), (r, c1), (n, WHITE)): c = c[..., None]; A = A*(1-c)+x*c
    return np.clip(A, 0, 255)
def main(src, words, out, a=0, b=END, step=1):
    os.makedirs(out, exist_ok=True); D = importlib.import_module('ten.%s.end' % NAME) if LAST < END else None
    for f in range(a, b, step):
        p, w = '%s/%04d.jpg' % (src, f), '%s/%04d.png' % (words, f)
        if not os.path.exists(w) or (f < LAST and not os.path.exists(p)): continue
        T = read(w); up = lambda A: A if A.shape[1] >= T.shape[1] else cv2.resize(A.astype(np.float32), (T.shape[1], T.shape[0]), interpolation=cv2.INTER_CUBIC).clip(0, 255); s, t = shot(f)
        A = up((read if s in G('RAW', ()) else lambda q: blue_(read(q)))(p)).astype(np.float32) if f < LAST else D.picture(f, lambda i: up(blue_(read('%s/%04d.jpg' % (src, i)))))
        if FX: A = FX.picture(A, s, t, matte(POP, f, A))
        T = T if T.shape == A.shape else cv2.resize(T, (A.shape[1], A.shape[0]), interpolation=cv2.INTER_AREA); cv2.imwrite('%s/%04d.jpg' % (out, f), np.uint8(lay(A, T, f, matte(MATTE, f, A))+.5)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 95, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, 0x111111])
if __name__ == '__main__': a, b = map(int, sys.argv[4].split('-')) if len(sys.argv) > 4 else (0, END); main(*sys.argv[1:4], a, b, int(sys.argv[5]) if len(sys.argv) > 5 else 1)

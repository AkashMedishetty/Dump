"""A last touch on single pictures of "Sorry we're late." (called by ten/caps.py for every picture): where the sea turns into the street, large white patches on the wet road came and went more than three times a second. They step back a little. And where the white football flies past behind the white words, it flies through a shadow."""
import numpy as np, cv2
CALM = {'ride': (0, 14, .13), 'duck': (98, 107, .15)}                                          # scene: first picture, last+1, how bright a large patch in the lower third may be (linear light)
SHADE = {'hole': (9, 25, (50, 290, 780, 570), .56)}                                             # scene: first picture, last+1, where (on 1080 x 1920), how deep
def shade(A, a, b, box, k, t):
    h, w = A.shape[:2]; q = w/1080; e = 60.; f = lambda v, lo, hi: np.clip((v-lo+e)/(2*e), 0, 1)*np.clip((hi+e-v)/(2*e), 0, 1); s = lambda v: v*v*(3-2*v)
    m = s(f(np.arange(h, dtype=np.float32)/q, box[1], box[3]))[:, None]*s(f(np.arange(w, dtype=np.float32)/q, box[0], box[2]))[None]; k *= min(1., (t-a+1)/3., (b-t)/3.); return np.float32(A)*(1-k*m[..., None])
def picture(A, s, t, M=None):
    if s in SHADE and SHADE[s][0] <= t < SHADE[s][1]: return shade(A, *SHADE[s], t)
    if s not in CALM or not CALM[s][0] <= t < CALM[s][1]: return A
    h, w = A.shape[:2]; top = CALM[s][2]; x = np.clip(np.float32(A)/255, 0, 1); L = np.where(x <= .04045, x/12.92, ((x+.055)/1.055)**2.4); Y = L@np.float32([.2126, .7152, .0722]); k = max(1, w//135); B = cv2.GaussianBlur(cv2.resize(Y, (w//k, h//k), interpolation=cv2.INTER_AREA), (0, 0), .075*w/k); B = cv2.resize(B, (w, h), interpolation=cv2.INTER_LINEAR)
    y = np.clip((np.arange(h, dtype=np.float32)/h-.60)/.12, 0, 1); y = (y*y*(3-2*y))[:, None]; g = 1-y*(1-np.minimum(1., top/np.maximum(B, 1e-4))**.9); L = np.clip(L*g[..., None], 0, 1); return np.where(L <= .0031308, L*12.92, 1.055*L**(1/2.4)-.055)*255

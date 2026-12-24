"""The frame plays along: at the blow the picture itself is struck, an embossed print for four frames; between pencil and book it turns over like a page."""
from ten.fx import *
smooth_ = lambda u: u*u*(3-2*u)
def struck(A, k):
    """The picture as a relief, lit from the upper left."""
    h, w = A.shape[:2]; q = w/1080; L = cv2.GaussianBlur(A.astype(np.float32).mean(2), (0, 0), 2.2*q); s = max(1, int(round(5*q))); e = (np.roll(np.roll(L, s, 0), s, 1)-np.roll(np.roll(L, -s, 0), -s, 1)); G = np.clip(.5+e/150., 0, 1)[..., None]; B = np.where(G < .5, BLUE*.55+(BLUE-BLUE*.55)*G*2, BLUE+(WHITE-BLUE)*(G*2-1)); return A*(1-k)+B*k
def leaf(A, u):
    """The whole frame as a page that is turned from right to left; its white back shows, a shadow runs ahead. u: 0..1"""
    h, w = A.shape[:2]; X = (np.arange(w, dtype=np.float32)+.5)/w; Y = ((np.arange(h, dtype=np.float32)+.5)/h)[:, None]; f = (1.32-1.75*u)+.20*(Y-.5)                 # the fold
    r = .20*(1-.35*u); d = X[None]-f; t = np.clip(d/r, -1, 1); out = A.astype(np.float32); curl = np.clip(1-np.abs(d/r), 0, 1); sh = np.exp(-np.maximum(-d, 0)/.10)*(d < 0)*.42*min(1, u*5); out = out*(1-sh[..., None]); lit = .74+.25*smooth_(np.clip(d/r, 0, 1))+.10*np.clip(1-np.abs(d/r-.25)*4, 0, 1); P = np.float32([252, 252, 255])*np.clip(lit, .55, 1.0)[..., None]; m = np.clip(d*w/1.5+.5, 0, 1)[..., None]; return np.clip(out*(1-m)+P*m, 0, 255)
def picture(A, s, t, P=None):
    if s == 'm05_hall' and 32 <= t < 36: return struck(A, (1., 1., .75, .35)[min(3, int(t-32))])
    if s == 'm03_pencil' and t >= 72: return leaf(A, smooth(ramp(t, 71, 80.5)))
    if s == 'm04_book' and t < 3: return A*(1-(1-t/3.))+WHITE*(1-t/3.)
    return A

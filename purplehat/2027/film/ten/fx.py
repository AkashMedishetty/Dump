"""What the frame itself can do, for all ten films: bars that close to a slit, a wave that runs through the picture. Used by ten/<film>/fx.py."""
import numpy as np, cv2
BLUE, NIGHT, WHITE, INDIGO = np.float32([37, 99, 235]), np.float32([17, 9, 46]), np.float32([255, 255, 255]), np.float32([42, 13, 110])
ramp = lambda t, a, b: min(1., max(0., (t-a)/(b-a))); out3 = lambda u: 1-(1-u)**3; in3 = lambda u: u**3; smooth = lambda u: u*u*(3-2*u); mix = lambda a, b, u: a+(b-a)*u
def back(u, s=1.7): u -= 1; return u*u*((s+1)*u+s)+1
def bars(A, fn, t, col, P=None):
    """fn(t) -> middle, half height, slope in degrees. Half a frame of exposure: between two moments the edge is a ramp as wide as its way. P: what does not care about frames."""
    h, w = A.shape[:2]; q = w/1080; X, Y = np.meshgrid((np.arange(w, dtype=np.float32)+.5)/q-540, (np.arange(h, dtype=np.float32)+.5)/q); m = 0; K = [fn(t+d) for d in np.linspace(-.25, .25, 9)]
    for (c0, h0, a0), (c1, h1, a1) in zip(K[:-1], K[1:]): cy, hh, an = (c0+c1)/2, (h0+h1)/2, np.radians((a0+a1)/2); m = m+np.clip((hh-np.abs((Y-cy)*np.cos(an)-X*np.sin(an)))/max(1/q, abs(h1-h0)+abs(c1-c0))+.5, 0, 1)/8
    if P is not None: m = np.maximum(m, P)
    m = m[..., None]; return A*m+col*(1-m)
def wave(A, x, y, r, width, amp, glow=0.):
    """A ring of radius r round x, y (pixels of 1080 x 1920) bends the picture as it passes."""
    h, w = A.shape[:2]; q = w/1080; X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); dx, dy = X-x*q, Y-y*q; d = np.hypot(dx, dy)+1e-3; e = (d-r*q)/(width*q); s = -amp*q*e*np.exp(.5-e*e*.5*1.6)*1.3; B = cv2.remap(A.astype(np.float32), (X+dx/d*s).astype(np.float32), (Y+dy/d*s).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    return np.clip(B*(1+glow*np.exp(-e*e*1.2))[..., None], 0, 255)

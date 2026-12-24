"""The clicker is pressed: the whole picture is a slide, and the next one pushes it out. And the lens of camera 2 has seen better days."""
import os, sys, functools
from ten.fx import *
@functools.lru_cache(2)
def last(w, h):
    """The last picture of the third clicker, for the push."""
    for a in sys.argv[1:]:
        p = os.path.join(a, '0491.jpg')
        if os.path.exists(p): return cv2.resize(cv2.imread(p)[..., ::-1], (w, h), interpolation=cv2.INTER_CUBIC).astype(np.float32)
def picture(A, s, t, P=None):
    h, w = A.shape[:2]; A = A.astype(np.float32)
    if s == 'k08_camera2':
        y = np.arange(h, dtype=np.float32)/h*1920; g = np.random.default_rng(900+int(t)); A = A*(1-.055*(np.sin(y*math_pi/3.) > 0))[:, None, None]; A = A+cv2.resize(g.normal(0, 1, (480, 270)).astype(np.float32), (w, h), interpolation=cv2.INTER_NEAREST)[..., None]*5.
        if t < 7:
            O = last(w, h); e = out3(ramp(t+.6, 0, 7)); x = int(round(w*(1-e)))
            if O is not None and x > 0: B = np.empty_like(A); B[:, :x] = O[:, w-x:]; B[:, x:] = A[:, :w-x]; k = int(w*.10*(1-e)); A = cv2.blur(B, (k*2+1, 1)) if k > 1 else B
    return np.clip(A, 0, 255)
math_pi = 3.14159265

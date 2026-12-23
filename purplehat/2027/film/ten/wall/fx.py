"""The frame plays along: at the third knock the picture itself splits along the crack and shifts; on the last hit a ring runs through everything."""
from ten.fx import *
CRACK = [(-40, 830), (120, 700), (250, 735), (400, 590), (520, 640), (640, 520), (800, 560), (930, 430), (1120, 470)]
def split(A, t):
    h, w = A.shape[:2]; q = w/1080; d = t-30; k = 34*(1 if d < 3 else 1-smooth(ramp(d, 3, 6))); X, Y = np.meshgrid((np.arange(w, dtype=np.float32)+.5)/q, (np.arange(h, dtype=np.float32)+.5)/q); x, y = zip(*CRACK); c = np.interp(X[0], x, y)[None]+6*np.sin(X[0]*.21)[None]; o = A.copy().astype(np.float32); out = np.full_like(o, 255.)
    up = cv2.warpAffine(o, np.float32([[1, 0, -k*q], [0, 1, -k*.55*q]]), (w, h), borderMode=cv2.BORDER_REFLECT); dn = cv2.warpAffine(o, np.float32([[1, 0, k*q], [0, 1, k*.55*q]]), (w, h), borderMode=cv2.BORDER_REFLECT); cu = np.interp(X[0]+k, x, y)[None]-k*.55; cd = np.interp(X[0]-k, x, y)[None]+k*.55; mu = np.clip(cu-Y+.5, 0, 1)[..., None]; md = np.clip(Y-cd+.5, 0, 1)[..., None]; out = out*(1-mu)+up*mu; return out*(1-md)+dn*md
def picture(A, s, t, P=None):
    if s == 'a05_fourth' and 30 <= t < 36: return split(A, t)
    if s == 'a08_dark' and 0 <= t < 12: return wave(A, 540, 800, 60+125*t, 95+5*t, 26*np.exp(-t/7.), .16*np.exp(-t/6.))
    return A

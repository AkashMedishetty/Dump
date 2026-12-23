"""The frame plays along: when the thread parts, the picture itself is cut in two and slips; the gust that takes the kite again runs through everything as a ring."""
from ten.fx import *
def cut(A, d, gap):
    """Cut along a slanted line; the halves slip along it by d and part by gap (pixels of 1080 x 1920)."""
    h, w = A.shape[:2]; q = w/1080; an = np.radians(-24.); T = np.float32([np.cos(an), np.sin(an)]); N = np.float32([-np.sin(an), np.cos(an)]); X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); s = (X-600*q)*N[0]+(Y-760*q)*N[1]; g = gap*q/2; up = (s < 0)[..., None]
    def mv(sx, sg): return cv2.remap(A.astype(np.float32), X-sx*d*q*T[0]-sg*g*N[0], Y-sx*d*q*T[1]-sg*g*N[1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    B = np.where(up, mv(-1, -1), mv(1, 1)); m = np.clip(g-np.abs(s)+.5, 0, 1)[..., None]*(gap > .5); return B*(1-m)+WHITE*m
def picture(A, s, t, P=None):
    if s == 'u5_snap' and t < 9: e = float(np.exp(-max(0, t-2)/1.8)); return cut(A, 74*e*min(1, (t+1)/2), 26*e)
    if s == 'u6_down' and t >= 100: d = t-100; return wave(A, 560, 640, 40+150*d, 120+6*d, 34*np.exp(-d/8.), .12*np.exp(-d/5.))
    return A

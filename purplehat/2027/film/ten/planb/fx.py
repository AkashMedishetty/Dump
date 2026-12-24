"""The frame plays along once: at the click a ring runs through the picture, and the rain is there. Where a caption stands on something bright or busy, the picture steps back a little below it."""
from ten.fx import *
from ten.planb.edit import CUTS
A0 = {s: a for s, a, b in CUTS}; NIGHT_, LIGHT_ = np.float32([.30, .34, .52]), None; SHADE = ((112, 152, .62, 1240), (302, 358, .52, 1200), (398, 433, .52, 1270), (472, 504, .55, 1260))          # from, until, how much, where it begins
def picture(A, s, t, P=None):
    f = A0[s]+t; h, w = A.shape[:2]
    if 392 <= f < 404: d = f-392; A = wave(A, 420, 800, 50+110*d, 100+5*d, 18*np.exp(-d/5.), .08*np.exp(-d/5.))
    for a, b, k, y0 in SHADE:
        if a-8 < f < b+6 and (b != 504 or f < 504) and (b not in (433, 358) or f < b+1): u = k*smooth(ramp(f, a-8, a+2))*(1-smooth(ramp(f, b-4, b+6))); y = np.arange(h, dtype=np.float32)*1080/w; m = np.clip((y-y0+130)/200, 0, 1); m = (m*m*(3-2*m)*u)[:, None, None]; A = A*(1-m+m*NIGHT_)
    return A

"""The frame plays along once: when the letters snap into shape a soft ring runs through the picture. And where a caption stands on something light, the picture steps back below it: the white into blue, wood and skin into shadow."""
from ten.fx import *
from ten.firstpaper.edit import CUTS
A0 = {s: a for s, a, b in CUTS}; COOL, WARM = np.float32([.10, .26, .74]), np.float32([.38, .34, .36]); SHADE = ((40, 93, .62, 1290), (150, 188, .45, 1290), (368, 398, .78, 1290), (636, 701, .62, 1330), (838, 892, .35, 1200), (898, 941, .86, 1240), (946, 990, .66, 1240))          # from, until, how much, where it begins
def picture(A, s, t, P=None):
    f = A0[s]+t; h, w = A.shape[:2]
    if s == 'p05_snap' and 4 <= t < 18: d = t-4; A = wave(A, 520, 660, 40+95*d, 110+4*d, 16*np.exp(-d/5.), .06*np.exp(-d/5.))
    for a, b, k, y0 in SHADE:
        if a-8 < f < b+6: u = k*smooth(ramp(f, a-8, a+2))*(1-smooth(ramp(f, b-4, b+6))); y = np.arange(h, dtype=np.float32)*1080/w; m = np.clip((y-y0+130)/200, 0, 1); m = (m*m*(3-2*m)*(1-.35*np.clip((y-1560)/300, 0, 1))*u)[:, None, None]; A = A*(1-m+m*(WARM if a in (40, 636, 838) else COOL))
    return A

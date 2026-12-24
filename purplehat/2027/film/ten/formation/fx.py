"""The moment it fits, the drum is felt: one slow ring runs over the rock."""
from ten.fx import *
def picture(A, s, t, P=None):
    if s == 'f03_date' and 16 <= t < 34: d = t-16; return wave(A, 540, 850, 40+78*d, 150, 20*np.exp(-d/9.), .16*np.exp(-d/7.))
    if s == 'f04_mark' and 90 < t < 200:                                                    # evening comes to the letters a little before it comes to the rock
        k = .34*smooth(ramp(t, 90, 118))*(1-smooth(ramp(t, 150, 176))); h = A.shape[0]; y = np.arange(h, dtype=np.float32)/h*1920; m = np.clip((640-np.abs(y-900))/160, 0, 1)*k; return A*(1-m[:, None, None]*np.float32([.9, .8, .55]))
    return A

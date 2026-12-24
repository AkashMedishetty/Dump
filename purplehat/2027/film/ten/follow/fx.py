"""The frame plays along once: when the dot becomes a number, the knock runs through the picture."""
from ten.fx import *
def pale(A, k):
    """The floor behind the coffee line steps back a little; the case next to it does not."""
    h, w = A.shape[:2]; q = w/1080; x, y = np.arange(w)/q, np.arange(h)/q; s = lambda v, a, b: (lambda u: u*u*(3-2*u))(np.clip((v-a)/(b-a), 0, 1)); m = (s(y, 1190, 1290)*(1-s(y, 1500, 1640)))[:, None]*(1-s(x, 620, 860))[None]; m = (m*k)[..., None].astype(np.float32); return A*(1-m)+np.float32([236, 241, 250])*m
def picture(A, s, t, P=None):
    if s == 'd03_coffee' and 42 < t < 82: return pale(A, .26*smooth(ramp(t, 42, 50))*(1-smooth(ramp(t, 73, 81))))
    if s == 'd04_seat' and 96 <= t < 108: d = t-96; return wave(A, 335, 690, 60+118*d, 95+6*d, 24*np.exp(-d/6.), .14*np.exp(-d/5.))
    return A

"""The frame feels the drum: a ring runs through the picture when the first handful hits the kurta and when the avenue starts."""
from ten.fx import *
EVEN = dict(h03_mic={7: 1.05, 8: 1.12, 9: 1.05, 10: .97, 11: .97}, h03_chair={0: 1.18})          # light, linear: two dips of a tenth that would make one flash too many
def picture(A, s, t, P=None):
    if t in EVEN.get(s, {}): return np.clip(A*EVEN[s][t]**(1/2.2), 0, 255)
    if s == 'h02_kurta' and 11 <= t < 21: d = t-11; return wave(A, 540, 800, 70+118*d, 95+6*d, 26*np.exp(-d/5.), .10*np.exp(-d/4.))
    if s == 'h01_dhol' and 28 <= t < 37: d = t-28; return wave(A, 560, 1380, 80+130*d, 100+6*d, 20*np.exp(-d/5.), .06*np.exp(-d/4.))
    return A

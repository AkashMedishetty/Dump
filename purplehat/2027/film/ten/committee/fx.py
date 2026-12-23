"""The frame plays along: at the blows it is bent by a ring, and when the door flies open two white leaves of light run apart over the picture."""
from ten.fx import *
def picture(A, s, t, P=None):
    if s == 'c02_rao' and 18 <= t < 28: d = t-18; return wave(A, 560, 1180, 40+150*d, 100+6*d, 26*np.exp(-d/5.), .10*np.exp(-d/4.))
    if s == 'c06_all' and 0 <= t < 9: d = t; return wave(A, 540, 900, 40+170*d, 120+6*d, 34*np.exp(-d/5.), .12*np.exp(-d/4.))
    if s == 'c07_door' and t < 9: k = ramp(t, .5, 8.5); g = np.abs((np.arange(A.shape[1], dtype=np.float32)+.5)/A.shape[1]-.5); w = np.exp(-((g-.62*k)/(.035+.12*k))**2)*(1-k)**1.3; w = (w*np.float32(.9))[None, :, None]; return A*(1-w)+255*w
    if s == 'c11_mark' and t >= 116: k = smooth(ramp(t, 115.5, 119.5)); return A*(1-k)+np.float32([247, 249, 253])*k
    if s == 'c12_again' and t < 5: k = 1-smooth(ramp(t, -.5, 4.5)); return A*(1-k)+np.float32([247, 249, 253])*k
    return A

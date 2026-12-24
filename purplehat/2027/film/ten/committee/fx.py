"""The frame plays along: at the blows it is bent by a ring, and when the door flies open two white leaves of light run apart over the picture."""
from ten.fx import *
def sunny(A):
    """More light in the room, warmer wood and lamps; the blues stay blue."""
    x = A/255; y = 1-(1-np.clip(x, 0, 1))**1.24; w = np.clip((x[..., 0]-x[..., 2])*4., 0, 1)[..., None]; return 255*np.clip(y*(1+w*np.float32([.07, .015, -.06])), 0, 1)
def picture(A, s, t, P=None):
    if s != 'c11_mark': A = sunny(A)
    if s == 'c02_rao' and 18 <= t < 28: d = t-18; return wave(A, 560, 1180, 40+150*d, 100+6*d, 26*np.exp(-d/5.), .10*np.exp(-d/4.))
    if s == 'c06_all' and 0 <= t < 9: d = t; return wave(A, 540, 900, 40+170*d, 120+6*d, 34*np.exp(-d/5.), .12*np.exp(-d/4.))
    if s == 'c07_door' and t < 9: k = ramp(t, .5, 8.5); g = np.abs((np.arange(A.shape[1], dtype=np.float32)+.5)/A.shape[1]-.5); w = np.exp(-((g-.62*k)/(.035+.12*k))**2)*(1-k)**1.3; w = (w*np.float32(.9))[None, :, None]; return A*(1-w)+255*w
    if s == 'c11_mark' and t >= 164: k = .90*smooth(ramp(t, 163.5, 169)); return A*(1-k)+np.float32([247, 249, 253])*k
    if s == 'c12_again' and t < 5: k = .72*(1-smooth(ramp(t, -1, 4))); return A*(1-k)+np.float32([247, 249, 253])*k
    return A

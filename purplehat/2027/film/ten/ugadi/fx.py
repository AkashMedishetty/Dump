"""Behind the two lines of the stirring the picture steps back, and comes forward again before the cut, so that 351 and 352 are equally bright."""
from ten.fx import *
def picture(A, s, t, P=None):
    if s != 'u07_stir': return A
    k = .42*smooth(ramp(t, 0, 5))*(1-smooth(ramp(t, 50, 61))); y = (np.arange(A.shape[0], dtype=np.float32)+.5)/A.shape[0]*1920; e = np.clip((y-1100)/400, 0, 1); e = (e*e*(3-2*e)*k)[:, None, None]; g = 1+(GAIN-1)*smooth(ramp(t, 48, 63)); return np.clip(A*(1-e)*g, 0, 255)
GAIN = np.float32([1.045, 1.01, 1.])

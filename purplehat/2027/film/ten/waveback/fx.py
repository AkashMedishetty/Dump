"""Behind the words the wall lies in a soft blue shade; at the high five a ring runs through the picture."""
from ten.fx import *
K = ((-20, 1), (38, 1), (56, 0), (76, 0), (86, 1), (116, 1), (128, 1), (162, 1), (174, 0), (180, 0), (190, 1), (230, 1), (242, 0), (424, 0), (440, 1), (460, 1))
def picture(A, s, t, P=None):
    from ten.film import START
    f = START[s]+t; x, y = zip(*K); u = float(np.interp(f, x, y)); k = .80*u*u*(3-2*u)
    if k > .003:
        h, w = A.shape[:2]; Y = (np.arange(h, dtype=np.float32)+.5)/h*1920; top = 1210 if 180 <= f < 244 else 1330; a = np.where(Y < top, np.exp(-((top-Y)/230)**2), np.where(Y > 1420, np.exp(-((Y-1420)/330)**2), 1.))*k; A = A*np.exp(np.log(np.float32([.085, .33, .93]))[None, None]*(a[:, None, None]*1.1))
    if 300 <= f < 312: d = f-300; return wave(A, 540, 890, 60+122*d, 95+5*d, 30*np.exp(-d/7.), .18*np.exp(-d/6.))
    return A

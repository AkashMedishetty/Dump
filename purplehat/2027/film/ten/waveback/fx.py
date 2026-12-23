"""Behind the words the wall fades into its own white; at the high five a ring runs through the picture."""
from ten.fx import *
K = ((-20, 1), (38, 1), (56, 0), (76, 0), (86, 1), (116, 1), (128, 1), (162, 1), (174, 0), (180, 0), (190, 1), (230, 1), (242, 0), (424, 0), (440, 1), (460, 1))
def picture(A, s, t, P=None):
    from ten.film import START
    f = START[s]+t
    if 326 <= f < 432:                                                                        # the strokes of the mark stand in full sun: back to the brand's own indigo
        q = np.clip((345-A.sum(2))/80, 0, 1)*np.clip((A[..., 2]-A[..., 0]-18)/30, 0, 1); q = (q*q*(3-2*q)*(1-ramp(f, 425, 431)))[..., None]; A = np.clip(A+q*np.float32([-6, -52, -17]), 0, 255)
        d = (np.clip((130-A[..., 0])/40, 0, 1)*np.clip((A[..., 2]-195)/25, 0, 1)*min(ramp(f, 332, 340), 1-ramp(f, 425, 431)))[..., None]; A = np.clip(A+d*np.float32([-24, -31, -6]), 0, 255)          # and its dots to electric blue
    x, y = zip(*K); u = float(np.interp(f, x, y)); k = .86*u*u*(3-2*u)
    if k > .003:
        h, w = A.shape[:2]; Y = (np.arange(h, dtype=np.float32)+.5)/h*1920; top = 1190 if 180 <= f < 244 else 1300; a = np.where(Y < top, np.exp(-((top-Y)/120)**2), np.where(Y > 1415, np.exp(-((Y-1415)/150)**2), 1.))*k*(1. if f < 60 or f > 420 else .72); a = a[:, None, None]; A = A*(1-a)+np.float32([236, 242, 252])*a
    if 300 <= f < 312: d = f-300; return wave(A, 540, 890, 60+122*d, 95+5*d, 30*np.exp(-d/7.), .18*np.exp(-d/6.))
    return A

"""The frame plays along: every trouble arrives with a jolt of the whole picture, and at each stamp a ring runs out from round the handle."""
from ten.fx import *
from ten.handled.edit import DONE
AT = dict(h02_rain=(540, 790), h03_lunch=(540, 860), h04_glass=(540, 850), h05_sound=(540, 760), h06_time=(540, 690), h07_crowd=(540, 850), h08_all=(540, 750))
J = {8: (-30, 6, 1.045), 9: (26, -8, 1.045), 10: (-12, 4, 1.03), 11: (5, 0, 1.012)}
def jolt(A, dx, dy, z=1.0):
    h, w = A.shape[:2]; q = w/1080; M = np.float32([[z, 0, (1-z)*w/2+dx*q], [0, z, (1-z)*h/2+dy*q]]); return cv2.warpAffine(A.astype(np.float32), M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
def picture(A, s, t, P=None):
    if s not in DONE: return A
    if t in J and s != 'h08_all': A = jolt(A, *J[t])                     # never nearer than seven frames to a cut: there the handle does not move by a pixel
    d = t-DONE[s]
    if 2 <= d < 14: A = wave(A, *AT[s], 350+92*(d-2), 105+6*d, 20*np.exp(-(d-2)/6.), .16*np.exp(-(d-2)/5.))
    return A

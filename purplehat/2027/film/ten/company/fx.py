"""The frame plays along: at the clink the picture rings, a fine double image that dies in ten frames; before the silk the film shuts to a slit, and opens on the thread."""
from ten.fx import *
def ring(A, t):
    k = float(np.exp(-t/3.2)); q = A.shape[1]/1080; dx = 26*q*k*np.cos(t*1.9); M = lambda x, s: cv2.warpAffine(A.astype(np.float32), np.float32([[s, 0, (1-s)*A.shape[1]/2+x], [0, s, (1-s)*A.shape[0]*.36]]), (A.shape[1], A.shape[0]), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); B = M(dx, 1+.018*k); C = M(-dx, 1+.018*k); w = .5*min(1., k*1.6); return A*(1-w)+(B+C)*.5*w
def slit(t): return 700., mix(6, 1700, in3(ramp(t, 1, 13))**.8) if t < 13 else 1700., -4*(1-ramp(t, 0, 12))
def shut(t): return mix(960, 700, smooth(ramp(t, 64, 72))), mix(1500, 6, in3(ramp(t, 63, 72))**.6), -4*ramp(t, 63, 72)
def picture(A, s, t, P=None):
    if s == 'c02_two' and 13 <= t < 24: A = ring(A.astype(np.float32), t-13)
    if s == 'c02_two' and t >= 63: return bars(A, shut, t, BLUE, P)
    if s == 'c03_secret' and t < 13: return bars(A, slit, t, BLUE, P)
    return A

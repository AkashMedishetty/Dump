"""The frame plays along: it is pulled long where the arrow points; it is water when we go in; and at "halfway" only the lower half of it is there."""
from ten.fx import *
import numpy as np, cv2
def pull(A, k):
    """The picture stretched downwards, k 0..1: every line smears towards the way we go."""
    if k <= .01: return A
    h, w = A.shape[:2]; B = A.astype(np.float32); Y, X = np.mgrid[0:h, 0:w].astype(np.float32); out = 0; n = 14
    for i in range(n): s = 1+.9*k*i/n; out = out+cv2.remap(B, X, (Y-h*.36)/s+h*.36, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)/n
    return out
_N = {}
def sheet(A, f, k):
    """A sheet of water over the lens: it bends the picture and lets it swim; light in its folds."""
    if k <= .01: return A
    h, w = A.shape[:2]; q = w/1080
    if 0 not in _N: g = np.random.default_rng(5); _N[0] = [cv2.resize(g.normal(0, 1, (n*2+6, n+3)).astype(np.float32), (1080, 2400), interpolation=cv2.INTER_CUBIC) for n in (4, 9, 19)]
    o = int(f*37) % 400; H = sum(a*N[o//(i+1):o//(i+1)+1920] for i, (N, a) in enumerate(zip(_N[0], (1., .30, .04)))); H = cv2.resize(H, (w, h)); gx, gy = cv2.Sobel(H, cv2.CV_32F, 1, 0, ksize=3)*w/8, cv2.Sobel(H, cv2.CV_32F, 0, 1, ksize=3)*w/8; Y, X = np.mgrid[0:h, 0:w].astype(np.float32); m = 2.4*k*q; B = np.stack([cv2.remap(A[..., c].astype(np.float32), X+m*c_*gx, Y+m*c_*gy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT) for c, c_ in enumerate((.985, 1., 1.015))], -1); lum = np.clip((gx*.5-gy*.8)*.055, -.10, .5)*k; return np.clip(B*(1+lum[..., None])+90*np.clip(lum-.12, 0, 1)[..., None], 0, 255)
def edge(t):
    """Where the picture begins, from above: half of it is missing; it gives twice; it is whole."""
    e = 960+16*np.exp(-t/2.5)*np.cos(t*1.7); e = mix(e, 610, back(ramp(t, 21.5, 26), 1.6)); return mix(e, -60, out3(ramp(t, 33, 41)))
def picture(A, s, t, P=None):
    if s == 'w01_sign' and t > 58: return pull(A, in3(ramp(t, 58, 65.5)))
    if s == 'w02_run' and t < 6: return pull(A, (1-ramp(t, 0, 6))**2)
    if s == 'w05_water' and t > 60: return sheet(A, t-66, in3(ramp(t, 60, 65.5)))
    if s == 'w06_walk' and t < 13: return sheet(A, t, (1-ramp(t, 0, 13))**1.6)
    if s == 'w07_half' and t < 42: return bars(A, lambda u: ((edge(max(u, 0.))+2300)/2, (2300-edge(max(u, 0.)))/2, 0), t, WHITE, P)
    return A

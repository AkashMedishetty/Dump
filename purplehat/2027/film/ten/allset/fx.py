"""The frame plays along: at 144 the picture closes to the two round holes of a headset and opens again; at every change of the room it smears sideways into halftone for four frames; the lamp that looks into the lens burns it white."""
from ten.fx import *
THUMP = (12, 24, 47, 60)
EASE = {5: (.92, 0.), 6: (.76, 0.), 7: (1., .38), 8: (.88, 0.), 10: (.90, 0.), 11: (.82, 0.)}          # frames of s04: gain, part of blue
def cups(A, t):
    """Two round holes. t -4..8 round the cut: they close to ear cups, then spring open."""
    h, w = A.shape[:2]; q = w/1080; X, Y = np.meshgrid((np.arange(w, dtype=np.float32)+.5)/q, (np.arange(h, dtype=np.float32)+.5)/q); m = 0; n = 7
    for d in np.linspace(-.25, .25, n):
        s = t+d; r = mix(1250, 205, out3(ramp(s, -5, -1))) if s < 1 else mix(205, 1500, in3(ramp(s, 1, 7))); g = mix(0, 238, ramp(s, -5, -1)) if s < 1 else mix(238, 300, ramp(s, 1, 6)); e = np.minimum(np.hypot(X-540+g, Y-800), np.hypot(X-540-g, Y-800)); m = m+np.clip((r-e)/3+.5, 0, 1)/n
    m = m[..., None]; return A*m+INDIGO*(1-m)
def smear(A, d, side):
    """A tape that jumps: the picture is dragged sideways in bands, and what is dragged turns into dots of blue and white."""
    h, w = A.shape[:2]; q = w/1080; k = (1., .66, .34, .12)[d]; y = np.arange(h)/h; off = side*k*q*(190*np.sin(y*9.+d*2.1)**3+70*np.sin(y*31+d)); L = max(1, int(150*k*q)); B = cv2.blur(A.astype(np.float32), (2*L+1, 1), borderType=cv2.BORDER_REFLECT); X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); B = cv2.remap(B, X+off[:, None].astype(np.float32), Y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    g = 27*q; u, v = (X+Y)*.7071/g, (Y-X)*.7071/g; c = np.hypot(u-np.floor(u)-.5, v-np.floor(v)-.5); lum = cv2.GaussianBlur(B.mean(2), (0, 0), 9*q)/255; dot = np.clip((np.sqrt(np.clip(lum, 0, 1))*.53-c)*g*.7+.5, 0, 1)[..., None]; H = BLUE*(1-dot)+WHITE*dot; band = np.clip(np.abs(off)/(120*q), 0, 1)[:, None, None]*min(1, 1.2*k); return B*(1-band)+H*band
def calm(A, k):
    """Below the word the floor goes darker, so that white reads on white chairs."""
    h = A.shape[0]; y = np.arange(h, dtype=np.float32)/h*1920; u = np.clip((y-1130)/200, 0, 1); m = (u*u*(3-2*u)*k)[:, None, None]; return A*(1-m*np.float32([.80, .58, .22]))
def picture(A, s, t, P=None):
    if s == 's07_all' and t > 10: return calm(A, .85*smooth(ramp(t, 10, 34)))
    if s == 's08_mark' and t < 12: return calm(A, .85*(1-smooth(ramp(t, 0, 12))))
    if s == 's02_up' and t >= 67: return cups(A, t-72)
    if s == 's03_head' and t < 8: return cups(A, t)
    if s == 's04_sun' and int(t) in EASE: k, b = EASE[int(t)]; return (A*k)*(1-b)+BLUE*b                       # tiles cross the lens: their jumps in brightness are softened
    if s == 's05_light' and t > 52: k = in3(ramp(t, 52, 59.5)); return A*(1-k)+WHITE*k
    if s == 's06_re':
        if t < 5: k = 1-smooth(ramp(t, -1, 5)); A = A*(1-k)+WHITE*k
        for i, h in enumerate(THUMP):
            if h <= t < h+4: return smear(A, int(t-h), -1 if i % 2 else 1)
    return A

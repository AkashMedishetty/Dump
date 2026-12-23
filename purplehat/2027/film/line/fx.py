"""The frame itself plays along: it closes to a slit, it feels the pulse, it shuts one step with every tick of the clock, and on the last hit of the bass the picture becomes a print. Drawn over the finished frames, under the words."""
import numpy as np, cv2
BLUE, NIGHT, WHITE = np.float32([37, 99, 235]), np.float32([17, 9, 46]), np.float32([255, 255, 255])
ramp = lambda t, a, b: min(1., max(0., (t-a)/(b-a))); out3 = lambda u: 1-(1-u)**3; smooth = lambda u: u*u*(3-2*u)
def back(u, s=1.7): u -= 1; return u*u*((s+1)*u+s)+1
OPEN = 1250.
def mix(a, b, u): return a+(b-a)*u
def power(t):
    """In the dark the picture is a slanted slit around the plug. The lamps come up, and it springs open."""
    h = mix(OPEN, 470, out3(ramp(t, -1, 7))); h = mix(h, 372, ramp(t, 7, 24)); h = mix(h, OPEN, back(ramp(t, 24, 28.5), 1.2)); return mix(820, 720, ramp(t, 0, 24)), h, mix(-15, -7, ramp(t, 0, 24))*(1-ramp(t, 24, 28))
def life(t):
    """A flat line. The pulse pushes the frame open."""
    h = 13.; e = lambda h0, a, b: a*np.sin(np.pi*ramp(t, h0, h0+b)**.55); h = h+max(0, e(9.4, 250, 7.)); h = mix(h, OPEN, back(ramp(t, 16.4, 21.5), .8)); return LINE(t)[0], h, LINE(t)[1]
def dead(t):
    """Three ticks, three steps."""
    h = OPEN
    for a, to in ((40, 770), (50, 600), (60, 440)): h = mix(h, to, back(ramp(t, a-.3, a+2.6), 1.9))
    return 957., mix(h, OPEN, out3(ramp(t, 69.6, 73))), 0.
LY = [(0, 1036.3, -7.82), (1, 1044.1, -7.23), (2, 1046.1, -6.61), (3, 1050.6, -6.), (4, 1052.6, -5.35), (5, 1055.4, -4.69), (6, 1058.6, -4.), (7, 1061.8, -3.3), (8, 1063.7, -2.57), (9, 1064.9, -1.83), (10, 1067.5, -1.14), (11, 1073.4, -.54), (12, 1083.4, -.06), (13, 1096.6, .31), (14, 1111.3, .58), (15, 1125.4, .78), (16, 1142.5, .84), (17, 1166.4, .68), (18, 1190., .3), (24, 1190., 0.)]          # where the flat line lies (from the camera of l09_life.py): frame, y in the middle, slope in degrees
def LINE(t): T, Y, S = np.array(LY).T; return float(np.interp(t, T, Y)), float(np.interp(t, T, S))
SLIT = dict(l06_power=(power, NIGHT, 0, 30), l09_life=(life, BLUE, 0, 23), l11_dead=(dead, BLUE, 39, 75))
def slit(A, s, t, P=None):
    if s not in SLIT: return A
    fn, col, a, b = SLIT[s]
    if not a <= t < b: return A
    h, w = A.shape[:2]; q = w/1080; X, Y = np.meshgrid((np.arange(w, dtype=np.float32)+.5)/q-540, (np.arange(h, dtype=np.float32)+.5)/q); m = 0
    K = [fn(t+d) for d in np.linspace(-.25, .25, 9)]          # half a frame of exposure: between two moments the edge is a ramp as wide as its way
    for (c0, h0, a0), (c1, h1, a1) in zip(K[:-1], K[1:]): cy, hh, an = (c0+c1)/2, (h0+h1)/2, np.radians((a0+a1)/2); m = m+np.clip((hh-np.abs((Y-cy)*np.cos(an)-X*np.sin(an)))/max(1/q, abs(h1-h0)+abs(c1-c0))+.5, 0, 1)/8
    if P is not None: m = np.maximum(m, P)          # some things do not care about frames
    m = m[..., None]; return A*m+col*(1-m)
def press(A, cell, k=1., ang=15.):
    """White dots on the brand's blue: the picture as our poster."""
    h, w = A.shape[:2]; q = w/1080; c = cell*q; L = cv2.GaussianBlur((A*[.2126, .7152, .0722]).sum(2).astype(np.float32)/255, (0, 0), c*.30); yy, xx = np.mgrid[:h, :w].astype(np.float32)/q; L = L*(1-np.exp(-(np.maximum(np.abs(xx-650)-330, 0)/75)**2-(np.maximum(np.abs(yy-1378)-105, 0)/75)**2));          # the dots keep clear of the word
    a = np.radians(ang); ca, sa = np.cos(a), np.sin(a); X, Y = np.meshgrid(np.arange(w, dtype=np.float32)-w/2, np.arange(h, dtype=np.float32)-h/2); D = np.full((h, w), -1e3, np.float32)
    for oy in (0, .5):          # two grids, one in the gaps of the other
        U, V = (X*ca+Y*sa)/c, (-X*sa+Y*ca)/c; i, j = np.round(U-oy), np.round(V-oy); cx, cy = (i+oy)*c, (j+oy)*c; px, py = cx*ca-cy*sa, cx*sa+cy*ca; l = cv2.remap(L, (px+w/2).astype(np.float32), (py+h/2).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); r = c*.56*np.sqrt(np.clip((l-.035)*2.1*k, 0, 1)); D = np.maximum(D, np.where(r > .4, r-np.hypot(X-px, Y-py), -9))
    m = np.clip(D+.5, 0, 1)[..., None]; return BLUE*(1-m)+WHITE*m
def picture(A, s, t, P=None):
    if s == 'l08_bass' and t >= 30: return press(A, mix(60, 27, out3(ramp(t, 30, 35))), 1.25-.25*ramp(t, 30, 34))
    return slit(A, s, t, P)

"""What the frame does: the lines of a comic that run towards the one thing that matters, and screen tone that closes and opens a scene. Drawn on twos, as in animation."""
from ten.fx import *
import functools
@functools.lru_cache(40)
def wedges(seed, n, w, h, cx, cy, r0, r1):
    """A mask of thin wedges that point at (cx, cy); they begin between r0 and r1 (pixels of 1080)."""
    q = w/1080; g = np.random.default_rng(seed); M = np.zeros((h*2, w*2), np.uint8); a = np.sort(g.uniform(0, 2*np.pi, n)); L = 2400
    for u in a: k = np.radians(g.uniform(.12, .85)); r = g.uniform(r0, r1); P = np.array([(cx+r*.62*np.cos(u), cy+r*np.sin(u)), (cx+L*np.cos(u-k), cy+L*np.sin(u-k)), (cx+L*np.cos(u+k), cy+L*np.sin(u+k))])*q*2; cv2.fillPoly(M, [np.int32(P*16)], 255, cv2.LINE_AA, 4)
    return (cv2.resize(M, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32)/255)[..., None]
def lines(A, t, a, b, cx, cy, r0=520, r1=900, n=120, k=.92, col=WHITE):
    """Focus lines from frame a to b; they come in from the edge and leave the same way."""
    if not a <= t < b: return A
    u = min(1, (t-a+1)/4, (b-t)/4); h, w = A.shape[:2]; m = wedges(int((t-a)//2), n, w, h, cx, cy, r0+(1-u)*900, r1+(1-u)*900); return A*(1-m*k)+col*m*k
def tone(A, u, col=NIGHT, p=54.):
    """Screen tone: dots on a slanted grid that grow from the bottom until nothing else is left. u 0..1"""
    if u <= 0: return A
    h, w = A.shape[:2]; q = w/1080; X, Y = np.meshgrid((np.arange(w, dtype=np.float32)+.5)/q, (np.arange(h, dtype=np.float32)+.5)/q); c, s = np.cos(np.pi/4), np.sin(np.pi/4); a, b = (X*c+Y*s)/p, (-X*s+Y*c)/p; d = np.hypot(a-np.floor(a)-.5, b-np.floor(b)-.5); r = np.clip(u*1.75-(1-Y/1920)*.85, 0, .75); m = np.clip((r-d)*p*q+.5, 0, 1)*(r > .02); m = m[..., None]; return A*(1-m)+col*m
def picture(A, s, t, P=None):
    if s == 'b01_rows' and t >= 38: A = wave(A, 540, 500, (t-38)*70., 120, 20*max(0., 1-(t-38)/16), .10) if t < 54 else A
    if s == 'b02_line': A = lines(A, t, 24, 40, 690, 1030)
    if s == 'b03_page': A = tone(A, (t-54)/6.)
    if s == 'b04_gogo': A = tone(A, 1-(t+1)/7.)
    if s == 'b06_move': A = lines(A, t, 10, 41, 520, 1040, 560, 980, 110, .86); A = wave(A, 520, 1090, (t-42)*62., 90, 16*max(0., 1-(t-42)/14), .10) if 42 <= t < 56 else A
    if s == 'b08_one': A = lines(A, t, 12, 24, 386, 1040)
    return A

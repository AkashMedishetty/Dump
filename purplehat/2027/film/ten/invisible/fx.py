"""Blue shade behind the words, the tape that runs back, and the mark in its exact colours."""
from ten.fx import *
def shade(A, k, top, bot):
    h, w = A.shape[:2]; y = (np.arange(h, dtype=np.float32)+.5)/h*1920; a = np.where(y < top, np.exp(-((top-y)/240)**2), np.where(y > bot, np.exp(-((y-bot)/330)**2), 1.))*k; return A*np.exp(np.log(np.float32([.085, .33, .93]))[None, None]*(a[:, None, None]*1.1))
def back_(A, f):
    """The rewind: the picture is torn sideways in bands and smears upwards."""
    h, w = A.shape[:2]; q = w/1080; r = np.random.default_rng(int(f)); y = np.arange(h); s = np.zeros(h)
    for _ in range(5): c, b, d = r.uniform(0, h), r.uniform(20, 120)*q, r.normal(0, 46)*q; s += d*np.exp(-((y-c)/b)**2)
    X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); B = cv2.remap(A.astype(np.float32), (X+s[:, None]).astype(np.float32), Y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); return cv2.blur(B, (max(1, int(9*q)), max(1, int(46*q))))
def picture(A, s, t, P=None):
    from ten.film import START
    f = START[s]+t; k = .8*smooth(ramp(f, 2, 10))*(1-smooth(ramp(f, 44, 54))) if f < 60 else .8*smooth(ramp(f, 256, 262)) if 256 <= f < 300 else .8*(1-smooth(ramp(f, 320, 332))) if 300 <= f < 345 else 0.
    if s[0] == 'r': A = back_(A, f)
    if k > .003: A = shade(A, k, 1170 if f < 60 else 1290, 1430)
    if s == 'mark':
        g = min(1., max(0., (t-14)/14.)); q = (np.clip((300-A.sum(2))/90, 0, 1)*g)[..., None]; A = A*(1-q)+(A*.35+np.float32(MIX))*q; d = (np.clip((A[..., 2]-A[..., 0]-130)/40, 0, 1)*g)[..., None]; A = A+np.float32((32, 2, 9))*d
    return A
MIX = (35, 1, 80)

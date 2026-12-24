"""The frame plays along: a fingertip leaves its print of breath on the lens and the next picture wipes it off; when the button goes down a ring runs through everything."""
from ten.fx import *
PR = (610., 700., 250., 330.)                                                             # where the print sits on the lens: middle, half width, half height
def print_(h, w):
    q = w/1080; X, Y = np.meshgrid(np.arange(w, dtype=np.float32)/q-PR[0], np.arange(h, dtype=np.float32)/q-PR[1]); a = np.radians(-14); x, y = X*np.cos(a)-Y*np.sin(a), X*np.sin(a)+Y*np.cos(a); e = np.sqrt((x/PR[2])**2+(y/PR[3])**2)
    c = y+40; ph = np.where(c < 0, np.hypot(x*1.05, c*.92), np.hypot(x*1.05, c*.30))+13*np.sin(x*.018+y*.011)+8*np.sin(y*.026-x*.013); sk = np.maximum(c-60, 0); ph = ph*(1-np.clip(sk/200, 0, 1))+(np.abs(x)*.25+sk*1.0+95)*np.clip(sk/200, 0, 1); r = .5+.5*np.cos(2*np.pi*ph/19.); g = cv2.GaussianBlur(np.random.default_rng(4).random((60, 34)).astype(np.float32), (0, 0), 1.6); g = cv2.resize((g-g.min())/(g.max()-g.min()), (w, h), interpolation=cv2.INTER_CUBIC); return np.clip((r-.32)*2.2, 0, 1)*np.clip((1-e)/.22, 0, 1)*np.clip(.35+1.1*g, 0, 1), np.clip((1.25-e)/.5, 0, 1)
def lens(A, t):
    """t: frames from the touch. It mists over in two frames and dries from the edge."""
    h, w = A.shape[:2]; M, halo = print_(h, w); k = min(1., t/2.); wipe = 1.
    if t > 12: x = np.arange(w, dtype=np.float32)/w*1080; y = np.arange(h, dtype=np.float32)[:, None]/w*1080; f = 1180-(t-12)*150.; wipe = np.clip((f-(x[None]+.45*(y-700)))/70., 0, 1)
    m = (M*k*wipe)[..., None]; s = (halo*k*.55*wipe)[..., None]; q = w/1080; B = cv2.GaussianBlur(A.astype(np.float32), (0, 0), 9*q); A = A*(1-s)+(B*.97+8)*s; return A*(1-.62*m)+(B*.55+np.float32([214, 226, 250])*.45)*.62*m
def shade(A, k):
    """Blue shade on the sequins where the words stand."""
    h, w = A.shape[:2]; q = w/1080; X, Y = np.meshgrid(np.arange(w, dtype=np.float32)/q, np.arange(h, dtype=np.float32)/q); m = np.exp(-(np.maximum(np.abs(X-720)-230, 0)/170)**2-(np.maximum(np.abs(Y-1310)-110, 0)/150)**2)*.88*k; return A*(1-m[..., None]*(1-np.float32([.20, .47, .93])))
def picture(A, s, t, P=None):
    if s == 't02_soft': return shade(A, .6+.4*smooth(ramp(t, 0, 9)))
    if s == 't03_human' and t >= 78: return lens(A, t-78)
    if s == 't04_magic' and t < 16: return lens(A, t+6)
    if s == 't05_down' and 14 <= t < 27: d = t-14; return wave(A, 520, 830, 70+115*d, 95+5*d, 34*np.exp(-d/8.), .10*np.exp(-d/6.))
    if s == 't07_keep':
        for h in (28, 84):                                                                 # the sign has been touched: a soft ring from its last dot
            d = t-h
            if 0 <= d < 16: return wave(A, *DOT[h], 70+62*d, 150+6*d, 7*np.exp(-d/7.), .06*np.exp(-d/6.))
    return A
DOT = {28: (832., 1023.), 84: (830., 1032.)}

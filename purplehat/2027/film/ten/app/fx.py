"""The frame plays along: at 72 and at 414 the picture itself is a tile. It shrinks to a thick rounded square, turns over, and on its back is the next picture. A clap sends a ring through everything."""
from ten.fx import *
SIDE = np.float32([24, 74, 214])
def _pose(d):
    """d: frames from the turn (-5 .. 7). How small (0..1) and how far round (degrees)."""
    if d < 0: u = smooth(ramp(d, -4.2, -.8)); return u, 90*in3(ramp(d, -3., 0))**.8
    return 1-back(ramp(d, .6, 4.8), 1.15), -90*(1-out3(ramp(d, 0, 3.)))
def _tile(A, u, ang, bg):
    h, w = A.shape[:2]; q = w/1080; u_ = min(max(u, 0), 1); z = 1.+max(-u, 0)*.10; hw, hh = mix(540, 455, u_)*z, mix(960, 455, u_)*z; r = max(225*u_, .01); cy = mix(960, 820, u_); a = np.radians(ang); D = 2300.; th = 190*u_; tilt = np.radians(9*u_)
    def P(x, y, z_):
        x, y = x*np.cos(tilt)-y*np.sin(tilt), x*np.sin(tilt)+y*np.cos(tilt); X, Z = x*np.cos(a)+z_*np.sin(a), -x*np.sin(a)+z_*np.cos(a); k = D/(D-Z); return (540+X*k)*q, (cy+y*k)*q
    b = np.linspace(0, np.pi/2, 14); C = np.array([(sx*(hw-r)+r*np.cos(b_+o), sy*(hh-r)+r*np.sin(b_+o)) for sx, sy, o in ((1, 1, 0), (-1, 1, np.pi/2), (-1, -1, np.pi), (1, -1, 1.5*np.pi)) for b_ in b])
    def mask(z_): X, Y = P(C[:, 0], C[:, 1], z_); m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.int32(np.round(np.c_[X, Y]*16))], 255, cv2.LINE_AA, 4); return m.astype(np.float32)[..., None]/255
    out = np.broadcast_to(bg, A.shape).copy()
    if u_ > .02:
        sh = cv2.GaussianBlur(mask(-th/2), (0, 0), max(38*q*u_, .5)); sh = np.roll(sh, (int(60*q*u_), int(26*q*u_)), (0, 1)); out = out*(1-.30*u_*(sh if sh.ndim == 3 else sh[..., None]))+SIDE*.30*u_*(sh if sh.ndim == 3 else sh[..., None])
        for z_ in np.linspace(-th/2, th/2, 48)[:-1]: m = mask(z_); c = SIDE*(1+.9*max(0, 1-abs(z_/(th/2)-.62)*5)+.55*max(0, 1-abs(z_/(th/2)+.8)*7))+90*max(0, 1-abs(z_/(th/2)-.62)*9); out = out*(1-m)+np.minimum(c, 255)*m
    face = np.float32([P(x, y, th/2) for x, y in ((-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh))])
    if abs(np.cos(a)) > .03:
        k = max(2*hw/1080, 2*hh/1920); sx, sy = hw/k*q, hh/k*q; src = np.float32([(w/2-sx, h/2-sy), (w/2+sx, h/2-sy), (w/2+sx, h/2+sy), (w/2-sx, h/2+sy)]); I = cv2.warpPerspective(A.astype(np.float32), cv2.getPerspectiveTransform(src, face), (w, h), flags=cv2.INTER_AREA if k < .6 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); m = mask(th/2); m2 = cv2.erode(m, np.ones((3, 3)), iterations=max(int(4*q*u_), 1)); rim = np.clip(m[..., 0]-m2, 0, 1)[..., None]*.6*u_; out = out*(1-m)+(I*(1-rim)+255*rim)*m
    return out
def turn(A, d, bg):
    if not -4.2 < d < 4.8: return A
    return sum(_tile(A, *_pose(d+e), bg) for e in np.linspace(-.03, .03, 9))/9
def even(A, k, to=.60):
    """Rings rush past under the lens: the brightness of large areas is drawn towards one level, so that they do not flicker. Edges and detail stay."""
    h, w = A.shape[:2]; L = (np.maximum(A, 0)/255.)**2.2; y = cv2.resize((L*np.float32([.2126, .7152, .0722])).sum(2).astype(np.float32), (54, 96), interpolation=cv2.INTER_AREA); y = cv2.resize(cv2.GaussianBlur(y, (0, 0), 5), (w, h), interpolation=cv2.INTER_CUBIC); return np.clip((L*(np.clip(to/np.maximum(y, .05), .6, 2.2)**k)[..., None]), 0, 1)**(1/2.2)*255
def picture(A, s, t, P=None):
    if False and s == 'p06_approach' and t < 34: A = even(A, .92*(1-smooth(ramp(t, 18, 34)))).astype(np.float32)
    if s == 'p01_clap' and t >= 67: return turn(A, t-72+.01, WHITE)
    if s == 'p02_apply' and t < 7: return turn(A, t+.01, WHITE)
    if s == 'p06_approach' and t >= 67: return turn(A, t-72+.01, WHITE)
    if s == 'p07_happy' and t < 7: return turn(A, t+.01, WHITE)
    if s == 'p08_applause' and 18 <= t < 29: d = t-18; return wave(A, 540, 700, 80+120*d, 100+5*d, 28*np.exp(-d/7.), .16*np.exp(-d/5.))
    if s == 'p09_mark' and t >= 162: d = t-162; return wave(A, 540, 740, 60+120*d, 100+5*d, 30*np.exp(-d/8.), .18*np.exp(-d/6.))
    if s == 'p10_again' and t < 6: d = t+6; return wave(A, 540, 740, 60+120*d, 100+5*d, 30*np.exp(-d/8.), .18*np.exp(-d/6.))
    return A

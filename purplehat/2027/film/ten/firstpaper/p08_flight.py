"""512-604: the light runs from the thumb to the wall and the next slide opens; back over the soft dark shapes of the audience, down to the third row. 704-728: "Thank you.\""""
from ten.firstpaper.hall import *
A = START['p08_flight']; BOUNCES = (3, 1); T_ = lambda f: f-A; HITW = 15; MX, MY = 56., 138.                              # the light arrives; where the mother sits
def show(f):
    if f >= START['p10_thanks']: return thanks()
    u = ramp(T_(f), HITW, HITW+8)
    if u <= 0: return title()
    if u >= 1: return chart()
    x = np.linspace(0, 1, PW)[None]; k = np.clip((u*1.3-(1-x))/.12, 0, 1) if 0 else np.clip((u*1.25-np.abs(x-.5)*2)/.15, 0, 1); return np.maximum(title()*(1-k)+chart()*k, .9*np.exp(-((u*1.25-np.abs(x-.5)*2)/.05)**2))
def build(F):
    FR = list(F); th = FR[len(FR)//2] >= START['p10_thanks']; cam = begin(26); world('#0E2A9C', '#040822', .14); stage(FR); each = led_wall(FR, show); audience(range(-1, 8), xs=(-6, 6), y0=230.) if not th else audience(range(-1, 4), xs=(-6, 6), y0=230.)
    if not th:
        P = bez((LX_-10, LY_-8, 188), (180, 1160, 222), (70, 1260, 300), (0, YLED-6, ZL+HL/2), n=40); em = emission('f-run', '#4F86FF', 14.); L_ = Line('run', P, 1.5, em, FR, lambda f: 420*in2(ramp(T_(f), -8, HITW)), tail=lambda f: 420*in2(ramp(T_(f), -1, HITW+5))); L_.o.visible_shadow = False
        pc = path_cam([(-3, (LX_+6, LY_-52, 194), (LX_-40, LY_+60, 196), -3., 30, 5.6, (LX_-20, LY_+10, 190)), (4, (LX_-20, LY_-30, 204), (90, 1300, 280), -6., 28, 5.6, (120, 1220, 250)), (16, (70, 1010, 290), (0, 1330, 400), -3., 24, 8., (0, 1330, 400)), (30, (10, 720, 440), (0, 1330, 380), 2., 23, 8., (0, 1330, 380)), (48, (-10, 380, 420), (6, 1330, 320), 3., 24, 8., (0, 900, 250)), (66, (24, 60, 262), (20, 1100, 220), 0., 26, 6., (30, 500, 120)), (82, (MX-6, 0, 196), (MX, 900, 186), -1., 28, 5., (MX, 420, 120)), (95, (MX-4, 40, 186), (MX, 900, 150), -1., 29, 5., (MX, 300, 100))])
    else: pc = path_cam([(189, (-6, 250, 190), (0, 1330, 345), 0., 26, 8., (0, 1330, 345)), (219, (-2, 330, 202), (0, 1330, 352), 0., 26, 8., (0, 1330, 345))])
    Cam(cam, lambda f: pc(T_(f)), FR); return each, lambda f: dict(bloom=.13+.2*math.exp(-abs(T_(f)-HITW-2)/3.), thr=1.1, halo=.02, vig=.18, contrast=1.07, ink=.03)

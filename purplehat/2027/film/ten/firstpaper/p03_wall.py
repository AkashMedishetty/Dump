"""192-240 and 272-304: the wall behind the lectern. The title comes up with its letters pulled to double width, blurred. A cough. Then they snap into shape."""
from ten.firstpaper.hall import *
A = START['p03_wall']; BOUNCES = (3, 1); T_ = lambda f: f-A; SNAP = START['p05_snap']+2
def show(f):
    t = f-SNAP
    if f < A+7: return title(2.05, 9.)*0
    if t < -1: return title(2.05, 5.)*float(smooth(ramp(f, A+7, A+12)))
    u = min(1., (t+1)/5.); w = 1+1.05*(1-back(u, 2.6)) if u < 1 else 1.; return title(round(w, 3), round(max(0., 5*(1-u*1.6)), 2)) if u < 1 else title()
def lens(f):
    """One slow way towards the wall; the cut to the desk lies in the middle of it."""
    pc = path_cam([(A-3, (-10, -40, 150), (0, 1300, 330), 0., 27, 8., (0, 1000, 200)), (A, (-10, -36, 150), (0, 1300, 330), 0., 27, 8., (0, 1000, 200)), (A+48, (10, 60, 168), (0, 1300, 340), 0., 27, 8., (0, 1000, 200)), (A+80, (20, 250, 196), (0, 1300, 350), 0., 26, 8., (0, 1000, 200)), (A+112, (26, 340, 214), (6, 1300, 352), 0., 26, 8., (0, 1000, 200))]); k = pc(f); k['lens'] /= float(os.environ.get('WIDE', 1)); return k          # WIDE=1.4: the picture on the mother's phone (stage.jpg)
def build(F):
    FR = list(F); cam = begin(26); world('#0E2A9C', '#040822', .14); stage(FR); each = led_wall(FR, show); audience(range(-1, 4), xs=(-6, 6), y0=230.)
    Cam(cam, lens, FR); return each, lambda f: dict(bloom=.13+.22*math.exp(-abs(f-SNAP-3)/2.), thr=1.1, halo=.02, vig=.18, contrast=1.07, ink=.03)

"""75-180: then a street. Somebody has lifted the pot on her head; it sways with her steps. The lens stays with the flame while doors, windows and strings of light go by; others come past the lens and join, one after the other."""
from ten.bonalu.things import *
from ten.bonalu.b01_pot import FL
A = START['b02_steps']; BOUNCES = (4, 2); TREE = True; V_ = 7.; Y0 = 560.
def ypos(f): return Y0+V_*(f-A)
# where they end up beside her, and when each comes past: x, y from her; frame; the side of the lens
JOIN = ((-72, 26, 20, -1), (74, 70, 40, 1), (-60, 190, 52, -1), (62, 235, 62, 1), (-98, 330, 68, -1), (4, 300, 76, 1), (96, 390, 82, 1), (-44, 430, 86, -1), (40, 520, 92, 1), (-100, 560, 96, -1), (98, 640, 99, 1), (-10, 700, 102, -1))
def place(f, i):
    t = f-A; y = ypos(f)
    if i == 0: return mid(y)-4+4*math.sin(t*.05), y
    x, dy, t0, sd = JOIN[i-1]; u = smooth(ramp(t, t0-26, t0+22)); q = y+(-420+(dy+420)*u) if u < 1 else y+dy; x_ = x if abs(x) > 50 else mix(sd*78, x, smooth(ramp(t, t0, t0+22))); return mid(q)+x_, q
def lens(t):
    f = A+t; y = ypos(f); d, rx, ry = gait(f, 0); s = smooth(ramp(t, 0, 10)); base = Vector((mid(y)-4+4*math.sin(t*.05), y, HEAD+1.6))+d*(1-.65*s)+FL
    k = path_cam([(-3, (-13.4, -46.6, -2.6), (0, 0, -1.2), 0., 45, 7.), (0, (-13., -46., -3.), (0, 0, -1.2), 0., 45, 7.), (22, (-24., -64., 5.), (0, 0, -6.), -3., 40, 7.), (46, (-10., -112., 20.), (0, 0, -14.), 3., 34, 8.), (76, (10., -188., 44.), (0, 130, -40.), -2., 28, 9.), (105, (2., -262., 74.), (0, 420, -70.), 1., 26, 10.), (108, (2., -268., 76.), (0, 430, -72.), 1., 26, 10.)])(t); k['loc'] = tuple(base+Vector(k['loc'])); k['focus'] = tuple(base); k['at'] = tuple(base+Vector(k['at'])); return k
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(40); evening(); lane(-100, 4600, 3, F=FR); w = Walkers(FR, 1+len(JOIN), place, range(13), 15000., near=(0, 1, 2)); fl = Flames(FR, lambda f: lens(T_(f))['loc'])
    for i in (0, 1, 2): P = {f: tuple(q) for f, (q, k) in zip(FR, w.root[i][1])}; fl.add('flame%d' % i, 7.6, lambda f, P=P: P[f], lambda f, i=i: dict(h=1., sway=.06, lean=.10*math.sin(f*.21+i)-.05), px=512 if i else 640, k=1.15, lamp=20000., seed=float(i*3))
    l = area('along', (0, 0, 0), (0, 1, 0), 90, 90000., '#FFB565'); l.visible_glossy = False; bake(l, FR, [Matrix.Translation(Vector(lens(T_(f))['loc'])+Vector((-90, 30, 20))) @ (Vector((90, 60, -40)).to_track_quat('-Z', 'Y').to_matrix().to_4x4()) for f in FR])
    Cam(cam, lambda f: lens(T_(f)), FR); return fl.each, lambda f: dict(bloom=.16, thr=1.1, halo=.03, vig=.16, contrast=1.06, ink=.03, sat=1.04)

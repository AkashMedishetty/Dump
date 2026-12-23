"""156-260: the cloth creases, and out of it, like the page of a pop-up book, a paper stage gets up: arch, curtains, three spotlights. Rows of chairs spring up in a wave towards us; hers is the last, and blue. Then the lens flies over them, in through the arch."""
from ten.hi.things import *
A = START['h03_seat']; BOUNCES = (5, 3)
T0S = {0: (2, 5), 1: (5, 19), 2: (9, 26), 3: (12, 27), 4: (17, 29), 5: (27, 34), 6: (30, 37), 7: (33, 40)}
def up(f, k):
    t = f-A; a, b = T0S[k]; u = ramp(t, a, b)
    return u if k == 0 else back(smooth(u)*.45+u*.55, 1.5)+(.018*math.exp(-(t-b)/4.)*math.sin((t-b)*1.4) if t > b else 0)
def seat(f, r, c):
    if r == 3 and c == 3: return back(ramp(f-A, 65, 72), 2.4)
    a = 34+7.*r+.55*abs(c-3.5)+1.2*hash1(r*8+c, 2); return back(ramp(f-A, a, a+7), 2.0)
def height(f, X, Y):
    t = f-A; k = out3(ramp(t, -2, 7))*(1-smooth(ramp(t, 8, 20))); r = np.exp(-np.abs(Y-STAGE-8)/1.6)*2.6+np.exp(-np.abs(Y-STAGE+3)/1.1)*1.2+np.exp(-np.abs(Y-STAGE-19)/1.1)*1.0; return k*r*np.exp(-(X/27.)**4)*(np.abs(X) < 60)
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(30); room(az=212, el=38, at_=(0, 66, 6), leaves=26, pitch=(40., 38.), bar=1.8, shift=(5, 4), spread=36, seed=5, dist=150, power=4.8); cloth(FR, height); marigold(); spectacles()
    stage_(FR, up, lambda f: smooth(ramp(T_(f), 28, 44)), lambda f: 1.); chairs_(FR, seat); area('sky', (24, 10, 60), (0, 66, 8), 50, 22000., '#EAF0FF')
    pc = path_cam([(-3, (-3., 22., 27.), (0, 74., -3.), 5., 30, 8., (0, 72, 2)), (10, (-3.5, 20., 23.), (0, 74., 6.), 4., 30, 8., (0, 72, 6)), (28, (-6., 20., 16.5), (0, 74., 13.), 1., 29, 8., (0, 72, 10)), (50, (-7., 27., 11.5), (0, 72., 11.5), -3., 28, 8., (0, 62, 5)), (68, (-5.2, 35.2, 9.4), (-1.2, 66., 7.2), -2., 28, 9., (HERX[0], HERX[1], 5)), (84, (-4.0, 37.2, 9.2), (-1.0, 66., 7.4), -1., 28, 9., (HERX[0], HERX[1], 5)), (94, (-1.4, 52., 11.5), (0, 80., 11.), 4., 26, 9., (0, 80, 11)), (107, (0, 84.0, 14.), (0, 90., 14.5), 0., 26, 9., (0, 87, 14))])
    Cam(cam, lambda f: pc(T_(f)), FR); return None, lambda f: dict(bloom=.08, vig=.14, contrast=1.08, sat=1.03)

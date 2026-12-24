"""287-350: beside the steps, at the height of a seat. The table goes in without tilting, though the lawn has long ended below it; the chairs take the two steps in pairs, all on the beat."""
from ten.planb.things import *
A = START['p03_steps']; BOUNCES = (7, 2); V_ = 5.6
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(28); deep_rays(7, 6); s = golden(az=207.); garden(FR, front=False, keep=lambda x, y: y > 380 and x > -330); glasshouse(FR, door=lambda f: 1.); K = chair_set(); y = lambda f: 962+V_*T_(f)
    Table(FR, M=lambda f: Matrix.Translation((0, y(f), FL+3.6+.35*math.sin(T_(f)*.22))), sunny=s, hat=lambda f, i: 1., fold=lambda f, i: 1., taut=lambda f: 1.)
    for i in range(10): r, sd = i//2, -1 if i % 2 else 1; chair_at(K, FR, [pace(sd*43, 640-72*r, V_*14, (T_(f)+1.68)/14.) for f in FR])
    pc = path_cam([(-3, (-262, 700, 50), (0, 838, 76), 1.5, 26, .06, (-43, 800, 70)), (20, (-256, 704, 48), (0, 832, 74), .5, 26, .06, (-43, 780, 60)), (44, (-240, 716, 50), (4, 842, 72), -.5, 26, .06, (-43, 800, 60)), (66, (-216, 736, 56), (8, 872, 78), -1., 27, .06, (-43, 850, 60))])
    Cam(cam, lambda f: pc(T_(f)), FR); return None, lambda f: dict(bloom=.10, vig=.14, contrast=1.10, sat=1.05, ev=.15)

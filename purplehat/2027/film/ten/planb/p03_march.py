"""182-245: the lens lies in the grass. The table glides past it, a finger's breadth over the lawn; the chairs come behind, two by two, hopping in step, past the one that is still looking at the cloud."""
from ten.planb.things import *
A = START['p03_march']; BOUNCES = (7, 2); V_ = 5.6
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(28); deep_rays(7, 6); s = golden(); garden(FR, back_=False); cloud(FR, lambda f: (20.+.2*T_(f), -1480.+.5*T_(f), 90.)); K = chair_set(); y = lambda f: 262+V_*T_(f)
    Table(FR, M=lambda f: Matrix.Translation((0, y(f), 3.6+.35*math.sin(T_(f)*.22))), sunny=s, hat=lambda f, i: 1., fold=lambda f, i: 1., taut=lambda f: 1.)
    for i in range(10): r, sd = i//2, -1 if i % 2 else 1; chair_at(K, FR, [pace(sd*43, -118.-72*r, V_*14, (T_(f)+8.68)/14.) for f in FR])
    chair_at(K, M=Matrix.Translation(HEAD+Vector((0, -20, 0))) @ Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Rotation(math.radians(-5), 4, 'X'))
    pc = path_cam([(-3, (120, 655, 19), (40, 330, 52), 2., 26, .06, (45, 470, 40)), (14, (114, 575, 18), (20, 240, 54), 1., 26, .06, (45, 400, 40)), (30, (102, 450, 18), (2, 100, 54), 0., 26, .06, (45, 250, 45)), (43, (84, 356, 19), (-6, 0, 56), -1., 27, .06, (43, 160, 45)), (54, (42, 350, 20), (-6, 0, 60), 0., 27, .06, (43, 190, 45)), (66, (6, 402, 22), (-2, 0, 62), 0., 28, .06, (43, 260, 45))])
    Cam(cam, lambda f: pc(T_(f)), FR); return None, lambda f: dict(bloom=.10, vig=.15, contrast=1.10, sat=1.05, warm=.0, ev=.20)

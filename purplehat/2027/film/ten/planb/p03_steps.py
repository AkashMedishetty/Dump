"""287-350: seen from inside the glasshouse. The table comes up the two steps without tilting, the chairs take them two by two. Behind them the cloud has come up to the wall; far away on the lawn somebody is still looking at it."""
from ten.planb.things import *
A = START['p03_steps']; BOUNCES = (7, 2); V_ = 5.6
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(28); deep_rays(7, 6); s = golden(); garden(FR); glasshouse(FR, plants=False); A_ = pot_tree(1); [put(me, Matrix.Translation((x, y, FL)) @ Matrix.Rotation(x, 4, 'Z'), 'pot') for me in A_ for x, y in ((-150, 1010), (150, 1010))]
    cloud(FR, lambda f: (0., -1330.+1.0*T_(f), 50.+.5*T_(f)), w=1900.); K = chair_set(); y = lambda f: 640+V_*T_(f); z = lambda f: mix(3.6, FL+3.6, smooth(ramp(T_(f), -2, 13)))
    Table(FR, M=lambda f: Matrix.Translation((0, y(f), z(f))), sunny=s, hat=lambda f, i: 1., fold=lambda f, i: 1., taut=lambda f: 1.)
    for i in range(10): r, sd = i//2, -1 if i % 2 else 1; chair_at(K, FR, [pace(sd*43, 372-72*r, V_*14, (T_(f)+1.68)/14.) for f in FR])
    chair_at(K, M=Matrix.Translation(HEAD+Vector((0, 40, 0))) @ Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Rotation(math.radians(-5), 4, 'X')); area('inside', (0, 1180, 300), (0, 1000, 60), 160, 120000., '#FFD9A0')
    pc = path_cam([(-3, (-96, 1236, FL+152), (0, 760, FL+92), 0., 26, .05, (0, 860, 110)), (20, (-98, 1252, FL+156), (2, 780, FL+90), 0., 26, .05, (0, 960, 110)), (44, (-104, 1306, FL+160), (2, 820, FL+88), 0., 27, .05, (0, 960, 110)), (66, (-108, 1380, FL+162), (2, 860, FL+84), 0., 28, .05, (0, 900, 90))])
    Cam(cam, lambda f: pc(T_(f)), FR); return None, lambda f: dict(bloom=.10, vig=.14, contrast=1.10, sat=1.05, warm=.0, ev=.25)

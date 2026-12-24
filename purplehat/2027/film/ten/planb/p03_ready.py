"""140-182: nobody hurries. The candles put on their hats, one after the other; knife and fork close; the cloth pulls itself tight; the table lifts itself a finger's breadth."""
from ten.planb.things import *
A = START['p03_ready']; BOUNCES = (8, 2)
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(35); deep_rays(8, 7); s = golden(); garden(FR, back_=False, trees=False, keep=lambda x, y: y < 260); [tree(tree_mesh(1), x, -1150, 330, 1.35, x, False) for x in (-900, 940)]; cloud(FR, lambda f: (20., -1520., 80.)); K = chair_set()
    hat = lambda f, i: ramp(T_(f), 7*(4-i)-9, 7*(4-i)); fold = lambda f, i: ramp(T_(f), 12+1.8*(4-i % 5), 20+1.8*(4-i % 5)); taut = lambda f: back(ramp(T_(f), 27, 33), 1.5)
    lift_ = lambda f: 3.4*smooth(ramp(T_(f), 34, 42)); Table(FR, M=lambda f: Matrix.Translation((0, 0, lift_(f))), sunny=s, hat=hat, fold=fold, taut=taut)
    [chair_at(K, M=seat_M(i) @ (Matrix.Rotation(math.pi, 4, 'Z') if i == 10 else Matrix())) for i in range(11)]
    for x in (-150, 150): [post(x, y) for y in (-230, 230)]; festoon(FR, lambda f, x=x: sag((x, 230, 298), (x, -230, 298), 40+1.5*math.sin(f*.12+x)), 11, k=lambda f: 11.)
    festoon(FR, lambda f: sag((-150, -230, 298), (150, -230, 298), 40+1.2*math.sin(f*.10)), 8, name='cross', k=lambda f: 11.)
    pc = path_cam([(-3, (27, 208, 108), (0, 96, 90), 2., 35, .07, (0, 122, 86)), (14, (20, 196, 106), (0, 40, 88), 1., 35, .07, (0, 96, 86)), (28, (9, 176, 104), (0, 10, 86), 0., 34, .07, (0, 66, 84)), (44, (-4, 150, 105), (0, -40, 86), -1., 33, .07, (0, 20, 84))])
    Cam(cam, lambda f: pc(T_(f)), FR); return None, lambda f: dict(bloom=.12, vig=.13, contrast=1.10, sat=1.04, warm=.0, ev=.15)

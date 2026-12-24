"""56-140: a dark-blue cloud stands behind the garden wall, very close, very quiet. All chairs turn round and look at it. They turn back. One does not."""
from ten.planb.things import *
A = START['p02_look']; BOUNCES = (7, 2)
def turned_to(i, t):
    """0: at the table .. 1: looking at the cloud."""
    o = (4-i % 5) if i < 10 else 5.; a = 11+2.0*o; b = 55+1.2*o; k = lambda q: back(q, 1.3); return k(ramp(t, a, a+9))-(k(ramp(t, b, b+9)) if i < 10 else 0)
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(28); deep_rays(7, 6); s = golden(); garden(FR, back_=False); cloud(FR, lambda f: (30.-.25*T_(f), -1620.+75*smooth(ramp(T_(f), 62, 84)), 36+44*smooth(ramp(T_(f), 14, 40)))); Table(FR, sunny=s, tm=float); K = chair_set()
    for i in range(11):
        M0 = seat_M(i); yaw = (-90 if i < 5 else 90) if i < 10 else 178; M = []
        for f in FR: t = T_(f); u = turned_to(i, t); v = 3.4*math.sin(math.pi*clamp((u % 1.) if 0 < u < 1 else 0)); M.append(Matrix.Translation((0, 0, v)) @ Matrix.Translation((((-1 if i < 5 else 1)*13*u) if i < 10 else 0, 0, 0)) @ M0 @ Matrix.Rotation(math.radians(yaw*u), 4, 'Z') @ Matrix.Rotation(math.radians(-3.5*smooth(u)*(1 if i < 10 else 1.4)), 4, 'X'))
        chair_at(K, FR, M)
    for x in (-150, 150): [post(x, y) for y in (-230, 230)]
    for x in (-150, 150): festoon(FR, lambda f, x=x: sag((x, 230, 298), (x, -230, 298), 40+1.5*math.sin(f*.12+x)), 11, k=lambda f: 11.)
    festoon(FR, lambda f: sag((-150, -230, 298), (150, -230, 298), 40+1.2*math.sin(f*.10)), 8, name='cross', k=lambda f: 11.)
    pc = path_cam([(-3, (128, 292, 112), (10, -300, 148), 0., 28, .06, (70, 120, 78)), (22, (122, 280, 111), (6, -300, 152), 0., 28, .06, (70, 60, 78)), (44, (98, 222, 116), (0, -320, 160), 0., 28, .06, (40, -60, 80)), (66, (44, 84, 124), (0, -330, 158), -.5, 29, .06, (0, HEAD.y, 80)), (87, (14, -10, 126), (0, -340, 152), 0., 30, .06, (0, HEAD.y, 80))])
    global WHERE; WHERE = {}
    def fn(f): t = T_(f); q = 1-out3(ramp(t, -3, 9)); return whip(pc(t), -58*q, 0)
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.10, vig=.15, contrast=1.10, sat=1.05, warm=.0, ev=.15)

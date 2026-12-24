"""245-287: the lens rides on the table, between the glasses. The glasshouse comes nearer, the strings of bulbs are reeled in overhead, and not a drop is spilled."""
from ten.planb.things import *
A = START['p03_ride']; BOUNCES = (8, 2); V_ = 5.6
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(28); deep_rays(8, 7); s = golden(az=207.); garden(FR, front=False, keep=lambda x, y: y > 200); glasshouse(FR); y = lambda f: 372+V_*T_(f); bob = lambda f: 3.6+.5*math.sin(T_(f)*.22)
    Table(FR, M=lambda f: Matrix.Translation((0, y(f), bob(f))), sunny=s, hat=lambda f, i: 1., fold=lambda f, i: 1., taut=lambda f: 1., lean=lambda f: 0.)
    for x in (-1, 1):                                                                      # the strings: their far end is at the gable, their near end follows
        def way(f, x=x): t = T_(f); q = np.linspace(0, 1, 40)[:, None]; e = 420+13*t; P = np.array((x*118., GY-12, FL+EAVE+20.))*(1-q)+np.array((x*(150-.4*t), e, 292.-1.2*t))*q; P[:, 2] -= 4*(58-.4*t)*(q*(1-q))[:, 0]; P[:, 0] += x*4*np.sin(q[:, 0]*5-t*.35); return P
        festoon(FR, way, 12, k=lambda f: 11.)
    pc = path_cam([(-3, (-24, -196, 101), (2, 60, 98), -1.5, 26, .06, (-12, -120, 86)), (14, (-24, -172, 98), (2, 60, 100), 0., 26, .06, (0, -80, 86)), (30, (-23, -132, 97), (0, 90, 104), 1., 26, .06, (0, 40, 90)), (45, (-21, -92, 97), (0, 120, 110), 0., 26, .06, (0, 160, 90))])
    def fn(f): k = pc(T_(f)); o = Vector((0, y(f), bob(f))); return dict(k, loc=tuple(Vector(k['loc'])+o), at=tuple(Vector(k['at'])+o), focus=tuple(Vector(k['focus'])+o))
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.10, vig=.13, contrast=1.10, sat=1.05, warm=.0, ev=.15)

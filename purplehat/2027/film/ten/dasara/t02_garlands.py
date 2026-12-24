"""78-234: marigolds fly in, one garland to a beat, and every tool gets its own. A fingertip sets a dot of sandal paste. The tape measure puts out its tongue for one, and takes it home."""
from ten.dasara.things import *
BOUNCES = (4, 2); OUTT = (207, 226)
def tongue(f): return 6.4*back(ramp(f, OUTT[0], OUTT[0]+8), 1.2)*(1-ramp(f, OUTT[1], OUTT[1]+2.5)**1.5)
def build(F):
    FR = list(F); cam = begin(40); morning((0, 0, 0), FR=FR, sway=lambda f: 1.2*math.sin(f*.06)); case(FR, lambda f: 100., lambda f: 1.); tools(FR, out=tongue); flowers_on(FR)
    has = lambda a, b: any(a <= f < b for f in FR)
    if has(92, 122): p = TILAK['spanner'][0]; finger_(FR, reach(105, p, (17., -7., 13.)), (-.86, .30, -.40))
    if has(148, 178): p = TILAK['drill'][0]; finger_(FR, reach(161, p, (20., -5., 13.)), (-.86, .22, -.40))
    if has(206, 234): yb = MEAS[1]-3.75-6.4+1.5; finger_(FR, reach(218, (MEAS[0]+.1, yb, .42), (-14., -5., 11.), 9., 7.), (.86, .22, -.40), True); d = tilak((0, 0, 0), r=.5); bake(d, FR, [Matrix.Translation((MEAS[0]+.1, MEAS[1]-3.75-tongue(f)+1.5, .30)) for f in FR], [221 <= f < 229 for f in FR])
    s1, dr, ro = (15.2, 10.4, 0.), (-6.2, -10.2, 0.), (-6.3, 18.6, 0.)
    pc = shots([(77, (2., -40., 92.), (4., -2., 0.), 0., 38, 11., (4, 0, 0), None), (87, (18., -9., 56.), s1, 3., 45, 9., (*S1, .5), smooth), (128, (15., -6., 52.), s1, -1., 46, 9., (*S1, .5), None), (139, (-2., -36., 54.), dr, -3., 45, 9., (-6, -5, 3), smooth), (180, (-8., -32., 51.), dr, 2., 46, 9., (-6, -5, 3), None), (191, (-4., -8., 48.), ro, 3., 42.5, 9., (-5, 19, 1.5), smooth), (236, (-8., -5., 45.), ro, -2., 43, 9., (-5, 19, 1.5), None)])
    Cam(cam, pc, FR); return None, lambda f: dict(bloom=.07, vig=.14, contrast=1.09, sat=1.02)

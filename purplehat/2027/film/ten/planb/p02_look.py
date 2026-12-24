"""70-154: a dark-blue cloud stands behind the garden wall, very close, very quiet. All the chairs have turned round to look at it. They turn back."""
from ten.planb.things import *
A = START['p02_look']; BOUNCES = (4, 2); T_ = lambda f: f-A
TURN = {(1, 0): 44, (-1, 0): 47, (1, 1): 51, (-1, 1): 53, (1, 2): 56, (-1, 2): 60, 'end': 65}
def step(u): """A chair turns in three small hops."""; k = min(2, int(u*3)); v = u*3-k; return (k+smooth(ramp(v, .1, .9)))/3, abs(math.sin(math.pi*v))*(0 < u < 1)
def build(F):
    FR = list(F); cam = begin(30); deep_rays(8, 8); light(1.); lawn(y1=440); garden_wall(); sides(); cloud_plate(FR, lambda f: (40-10*T_(f)/84., YW-420, 86+14*math.sin(T_(f)*.05), 1.+.0006*T_(f)))
    T = Table(); T.flames(FR); wd = walnut('b-pole', axis=2)
    for x, y in ((-150, -250), (150, -250), (-170, 230), (170, 230)): tube('pole', [(x, y, 0), (x, y, 262)], 2.4, wd, 16, 3)
    for a, b in (((-150, -250, 258), (170, 230, 258)), ((150, -250, 258), (-170, 230, 258)), ((-150, -250, 258), (150, -250, 258))): bulbs([(a[0]+(b[0]-a[0])*u, a[1]+(b[1]-a[1])*u, 258-34*4*u*(1-u)) for u in np.linspace(0, 1, 50)], 11 if a[1] != b[1] else 6)
    g = np.random.default_rng(3)
    for sd in (-1, 1):
        for i, y in enumerate((-84, 0, 84)):
            c = chair_(); home = 90*sd; look_ = math.degrees(math.atan2(-520-y, -sd*70*.2-0))+0-90+g.uniform(-4, 4); d = (home-look_+180) % 360-180; ho = []
            for f in FR: u = ramp(T_(f), TURN[sd, i], TURN[sd, i]+13); a, h = step(u); ho.append(Matrix.Translation((sd*(84+4*(1-u)), y, 3.2*h)) @ Matrix.Rotation(math.radians(look_+d*a), 4, 'Z'))
            bake(c, FR, ho)
    c = chair_(); ho = []
    for f in FR: u = ramp(T_(f), TURN['end'], TURN['end']+14); a, h = step(u); ho.append(Matrix.Translation((0, 176, 3.2*h)) @ Matrix.Rotation(math.radians(180+0*a), 4, 'Z'))
    bake(c, FR, ho)
    pc = path_cam([(-3, (132., 500., 186.), (4, -160., 118.), 3., 27, 8., (0, 60, 80)), (0, (130., 494., 184.), (4, -160., 118.), 3., 27, 8., (0, 60, 80)), (40, (84., 408., 146.), (2, -180., 126.), 1., 27, 8., (0, 60, 80)), (87, (26., 318., 120.), (0, -200., 118.), 0., 28, 8., (0, 40, 80))]); Cam(cam, lambda f: pc(T_(f)), FR); return None, lambda f: dict(bloom=.12, vig=.14, contrast=1.08, ev=.2)

"""0-72. Session three begins. 300 chairs, and nobody on them."""
from ten.onbreak.things import *
A = START['b01_gone']; BOUNCES = (5, 3)
END_POSE = dict(loc=(0., -400., 330.), at=(0., 330., -92.), roll=0., lens=27., fstop=11.)
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(27); hall(FR); g = np.random.default_rng(3); pp = paper('o-paper', '#FBFAF5', '#EEEAE0', scale=2.); X, Y = np.meshgrid(np.linspace(-10.5, 10.5, 9), np.linspace(-14.8, 14.8, 12)); Z = 1.6*np.sin(Y*.16+X*.05); o = mesh_obj('sheet', np.stack([X, Y, Z], -1).reshape(-1, 3), [tuple(q) for q in grid(12, 9)], pp, True); M = []
    for f in FR: u = ramp(T_(f), 0, 58); z = mix(236, 1.4, u**1.1); s = math.sin(u*13.); M.append(Matrix.Translation((64+46*s*(1-u*.6), 40-30*u, z)) @ Matrix.Rotation(math.radians(20+60*u), 4, 'Z') @ Matrix.Rotation(math.radians(26*math.cos(u*13.)*(1-u)), 4, 'Y') @ Matrix.Rotation(math.radians(12*s*(1-u)), 4, 'X'))
    bake(o, FR, M); E = END_POSE; pc = path_cam([(-3, (-150., 330., 96.), (60., 1100., 70.), 4., 27., 11.), (6, (-104., 140., 118.), (46., 1000., 78.), 3., 27., 11.), (26, (-14., -310., 300.), (8., 400., -70.), .6, 27., 11.), (44, E['loc'], E['at'], 0., E['lens'], E['fstop']), (74, (0., -412., 332.), E['at'], 0., E['lens'], E['fstop'])]); Cam(cam, lambda f: {**pc(T_(f)), 'focus': (0, 300., 60.)}, FR); return None, lambda f: dict(bloom=.10, vig=.16, contrast=1.08, sat=1.04)

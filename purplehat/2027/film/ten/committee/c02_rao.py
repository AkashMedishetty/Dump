"""72-144: Dr. Rao. Shoots up, the ring of light goes on; a file lands on the table and all the water jumps. Veg. Only veg."""
from ten.committee.things import *
A = START['c02_rao']; BOUNCES = (4, 2); LAND = 90
def file_(FR=None):
    """A fat lever-arch file. Flat on the table, it says which version this is."""
    g = empty('file'); bl = coat('c-file', '#1C55EE', .34, .04, spec=.4); pg = paper('c-pages', '#FBFBFB', '#E6E8EF'); w = principled('c-label', '#FFFFFF', rough=.7); ink = principled('c-ink', '#1B0850', rough=.6, spec=.2)
    rbox('back', 24, 31, .35, .12, bl, loc=(0, 0, .2), parent=g); rbox('cover', 24, 31, .35, .12, bl, loc=(0, 0, 5.6), parent=g); rbox('spine', .4, 31, 5.7, .15, bl, loc=(-11.9, 0, 2.9), parent=g); rbox('paper', 21.5, 29, 4.7, .1, pg, loc=(.6, 0, 2.85), parent=g); rbox('label', 15, 9, .06, .02, w, loc=(0, 5, 5.8), parent=g)
    for s, z, y in (('Lunch', 3.4, 5.6), ('Version 14', 1.7, 2.3)): t = text(s, z/TYPE_K, ink, (0, y, 5.84), (0, 0, 0), 'AnekLatin-ExpandedSemiBold', parent=g); t.data.align_y = 'TOP_BASELINE'
    turned_('ring', [(1.2, -.1), (1.45, -.1), (1.45, .1), (1.2, .1), (1.2, -.1)], chrome('c-steel', '#DDE2EC', .13), 40, g, (-11.95, -9, 2.9), 'x'); return g
def SMALL(g): r = empty('file2'); g.parent = r; g.scale = (.66,)*3; return r
AT = (*(HOME[0]+24*np.array([math.cos(FACE_[0]), math.sin(FACE_[0])])+9.*np.array([-math.sin(FACE_[0]), math.cos(FACE_[0])])), 0.); TURN = FACE_[0]+math.pi/2-.16
def drop_(g, FR):
    g = SMALL(g)
    M, V = [], []
    for f in FR:
        u = clamp((LAND-f)/5.); d = f-LAND; h = 62*u*u if d < 0 else 1.3*math.sin(math.pi*ramp(d, 0, 4))*(d < 4); w = u*26+(2.5*math.exp(-d/2.)*math.cos(d*2) if d > 0 else 0); M.append(Matrix.Translation((AT[0]+9*u, AT[1], h+.05)) @ Matrix.Rotation(TURN+.3*u, 4, 'Z') @ Matrix.Rotation(math.radians(w), 4, 'X')); V.append(f > LAND-6)
    bake(g, FR, M, V)
def build(F):
    FR = list(F); cam = begin(40); room(FR); stand_(FR); drop_(file_(), FR); h = (-35, -34, 40)
    K = lambda t, q, roll, fs, fo, e: (t, q[0], q[1], roll, q[2], fs, fo, e)
    pc = shots([K(72, por(0, 16, 100, 30, 190, 26), 6., 5.6, h, None), K(74, por(0, 16, 100, 30, 180, 26), 5., 5.6, h, None), K(81, por(0, 14, 84, 34, 102, 7.5, 1), -3., 5.6, h, crash), K(90, por(0, 12, 83, 34, 101, 7.5, 1), -2.5, 5.6, h, None), K(102, por(0, 9, 82, 33, 100, 7.5, 1), -1.5, 5.6, h, None), K(107, por(0, 2, 74, 31, 90, 11, 1), 2., 5.6, (-30, -32, 38), crash), K(147, por(0, -2, 71, 30, 87, 11, 1), 1., 5.6, (-30, -32, 38), None)])
    Cam(cam, lambda f: whip(pc(f), -70*in3(ramp(f, 138.5, 145))), FR); return None, lambda f: dict(bloom=.11, vig=.17, contrast=1.10, sat=1.03)

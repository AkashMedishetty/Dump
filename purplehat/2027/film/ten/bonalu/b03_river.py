"""180-285: then a city. The whole lane is full: the lens swims with the flames, between them, then above them; their light runs along the walls."""
from ten.bonalu.things import *
A = START['b03_river']; BOUNCES = (4, 2); TREE = True; V_ = 6.; N_ = 104; Y0 = 500.; COL = (-104, -56, 56, 104)
def place(f, i):
    j, c = i//4, i % 4; y = Y0-60+j*66+30*(c % 2)+22*(hash1(i, 1)-.5)+V_*(f-A); return mid(y)+COL[c]+13*(hash1(i, 2)-.5)+3*math.sin(f*.05+i), y
def lens(t):
    y = float(spline(t, [(-3, Y0-50), (0, Y0), (40, Y0+560), (80, Y0+1000), (105, Y0+1250), (108, Y0+1275)])); s = lambda *K: float(spline(t, K)); z = s((-3, 208), (0, 209), (22, 216), (50, 262), (80, 322), (108, 356)); ya = y+s((0, 420), (60, 560), (108, 420)); return dict(loc=(mid(y)+s((0, -6), (30, 8), (60, -20), (108, 0)), y, z), at=(mid(ya), ya, z-s((0, 26), (40, 60), (75, 150), (108, 235))), roll=s((0, -3), (25, 5), (55, -5), (108, 0)), lens=s((0, 25), (60, 25), (108, 28)), fstop=9., focus=s((0, 170), (40, 260), (108, 420)))
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(26); evening(.95); lane(100, 5600, 3, F=FR); w = Walkers(FR, N_, place, [i for i in range(N_) if i % 3 != 1], 13000.); g = np.random.default_rng(1)
    Cam(cam, lambda f: lens(T_(f)), FR); return None, lambda f: dict(bloom=.20, thr=1.1, halo=.03, vig=.16, contrast=1.06, ink=.03, sat=1.04)

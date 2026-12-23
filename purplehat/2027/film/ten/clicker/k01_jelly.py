"""0-72. Two minutes to ten. On the speakers' table stands a jelly, and the clicker is in it. Somebody bumped the table: everything wobbles."""
from ten.clicker.things import *
A = START['k01_jelly']; BOUNCES = (10, 2)
def table_set(S=15., az=118., el=27., turn=0., power=6.4):
    """A white table in the sun, the sun behind the jelly: it glows, and so does its shadow. Far behind, out of focus, the blue wall with its window."""
    s_ = daylight(az=az, el=el, power=power, hex_='#FFEBCB', sky_hex='#6E9CFF', sky=.55, angle=.5); gobo(s_, (-4, -10, 0), 120, (2, 4), (34., 26.), 2.4, 0, 3, 0, (0, 0), 260); rbox('table', 260, 190, 6, .8, principled('k-cloth', '#F3F4F8', rough=.55, spec=.3), loc=(0, 40, -3)); mesh_obj('wall', [(-900, 330, -200), (900, 330, -200), (900, 330, 500), (-900, 330, 500)], [(0, 1, 2, 3)], principled('k-wall', '#1F5CF2', rough=.9, spec=.1), False).visible_shadow = False
    day = emission('k-day2', '#E6EFFF', 3.2); [setattr(mesh_obj('pane', [(x, 329, 30), (x+62, 329, 30), (x+62, 329, 175), (x, 329, 175)], [(0, 1, 2, 3)], day, False), 'visible_shadow', False) for x in (18, 88, 158)]; area('front', (-46, -70, 52), (0, 0, 5), 46, 80000., '#F2F6FF'); area('side', (70, -20, 40), (0, 0, 5), 30, 11000., '#FFFFFF'); return s_
def cake(F, shape, wob, tilt, led, name, yaw=0., c=(0, -2.3, 5.9)):
    """Plate, jelly and the remote that swims in it."""
    clear_bounces(); plate(13.6); jelly(F, shape, wob, jelly_mat(), Matrix.Translation((0, 0, .58))); r, _ = remote(F, led, name); swimming(F, r, wob, c, tilt, Matrix.Translation((0, 0, .58)), yaw); return r
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(70); table_set(); w = Wob([(-9, 1.15, 10), (34, .75, 200)], 11.4); led = lambda f: 1.+16.*(((T_(f)-4) % 18) < 9); cake(FR, BLOCK, w, 28., led, 'one')
    shoulder(cam, FR, A, 15., mid=.40, size=2.95, side=-7., y=.40, lens=70., snaps=((36, 1.45, .03, .02),), fstop=5.0, seed=1.3, sway=1.2, up=.17, focus=-4.5); return None, lambda f: dict(bloom=.10, vig=.15, contrast=1.10, sat=1.04)

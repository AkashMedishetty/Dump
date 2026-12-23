"""492-534. The next slide is a picture from camera 2, at 9:41. Row 9 was not folded at all."""
from ten.clicker.k02_chair import *
from ten.clicker.k01_jelly import cake
A = START['k08_camera2']; BOUNCES = (10, 2)
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(28); clear_bounces(); s_ = daylight(az=-60, el=48, power=3.2, hex_='#FFFFFF', sky_hex='#7FA6FF', sky=.75, angle=2.); mesh_obj('floor', [(-900, -900, 0), (900, -900, 0), (900, 900, 0), (-900, 900, 0)], [(0, 1, 2, 3)], principled('k-carpet', '#2A62EE', rough=.95, spec=.05), False); B = base(0, 0, math.radians(-90+20)); chair(FR, B, lambda f: 0.); H = 45.7; w = Wob([(A+8, .55, 40), (A+24, .5, 200)], 11.4)
    r = empty('tray'); plate(13.2, Matrix.Translation((0, 0, H))); jl = jelly(FR, BLOCK, w, jelly_mat(density=.24), Matrix.Translation((0, 0, H+.58))); rm, _ = remote(FR, lambda f: 6., 'one'); swimming(FR, rm, w, (0, -2.3, 5.9), 28., Matrix.Translation((0, 0, H+.58))); sp = spoon(); sp.matrix_world = Matrix.Translation((3.6, -2.2, H+12.6)) @ Matrix.Rotation(math.radians(-32), 4, 'Z') @ Matrix.Rotation(math.radians(62), 4, 'Y') @ Matrix.Translation((-1.5, 0, 0))
    g = np.random.default_rng(4)
    for i, (x, y) in enumerate(((128, 20), (40, 170), (165, 190), (-70, 285), (260, 90), (-215, 330))): o = Hero(seat_mats()); [setattr(q, 'matrix_world', base(x, y, math.radians(-90+20)) @ p) for q, p in zip(o.ob, pose(1.))]
    area('top', (0, 100, 420), (0, 0, 0), 260, 900000., '#FFFFFF'); z = lambda f: smooth(ramp(T_(f), 19, 23)); Cam(cam, lambda f: dict(loc=(96., -150., 196.), at=(-3.+3*z(f), 4.-1*z(f), 37.+15*z(f)), lens=34.*(1+1.15*z(f)), fstop=16., focus=(0, 0, 50.), roll=-2.5), FR); return None, lambda f: dict(bloom=.04, vig=.42, contrast=1.16, sat=.70)

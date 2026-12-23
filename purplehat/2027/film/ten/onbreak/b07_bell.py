"""396-420. 11:30. One finger is not needed: it rings by itself."""
from ten.onbreak.things import *
from ten.onbreak.edit import RING
A = START['b07_bell']; T0 = RING-A
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(70); s_ = daylight(az=-140, el=33, power=6.2, hex_='#FFE9C8', sky_hex='#6E9CFF', sky=.5, angle=.5); gobo(s_, (0, 4, 0), 150, (2, 3), (30., 32.), 2.2, 30, 9, 18, (2, 0), 320); rbox('desk', 300, 160, 5, .6, walnut('o-walnut', axis=0), loc=(0, 30, -2.5)); mesh_obj('wall', [(-400, 130, -100), (400, 130, -100), (400, 130, 300), (-400, 130, 300)], [(0, 1, 2, 3)], principled('o-bwall', '#1F5CF2', rough=.9, spec=.1), False); r, d, b = bell(); bake(b, FR, [Matrix.Translation((0, 0, 7.75-.85*math.sin(math.pi*ramp(T_(f), T0-3, T0+3))*(T_(f) < T0+3))) for f in FR]); bake(d, FR, [Matrix.Translation((.10*math.exp(-(T_(f)-T0)/7.)*math.sin((T_(f)-T0)*2.9)*(T_(f) > T0), 0, 2.2)) @ Matrix.Rotation(math.radians(2.6*math.exp(-(T_(f)-T0)/7.)*math.sin((T_(f)-T0)*2.6)*(T_(f) > T0)), 4, 'Y') for f in FR]); area('soft', (-30, -40, 50), (0, 0, 4), 40, 21000., '#FFFFFF')
    Cam(cam, lambda f: dict(loc=(6-.2*T_(f), -58+.25*T_(f), 24-.1*T_(f)), at=(0, 0, 1.2), lens=62., fstop=5., focus=(0, -5., 5.), roll=-3+.1*T_(f)), FR); return None, lambda f: dict(bloom=.14, vig=.16, contrast=1.10, sat=1.04)

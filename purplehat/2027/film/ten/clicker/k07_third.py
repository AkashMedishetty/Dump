"""432-492. The third clicker. Clean, awake, on time."""
from ten.clicker.things import *
from ten.clicker.edit import PRESS
A = START['k07_third']; S = 13.; P0 = PRESS-A
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(70); corner(S, False, 11); down = lambda f: .20*smooth(ramp(T_(f), P0-2, P0))*(1-smooth(ramp(T_(f), P0+3, P0+6))); led = lambda f: 5.+16.*(T_(f) >= P0); r, _ = remote(FR, led, 'three', down=down); rbox('block', 6.4, 4.4, 3.4, .5, principled('k-block', '#1C55EE', rough=.3, coat=.5, coat_rough=.1), 6, loc=(0, 1.9, 1.7))
    def pose_(f): t = T_(f); h = 0.; j = math.exp(-(t-P0)/2.)*math.sin((t-P0)*1.6)*2.2 if t > P0 else 0; q = 3*math.sin(clamp((t-6)/16)*math.pi*2)*(t > 6); return Matrix.Translation((0, -1.0, .1)) @ Matrix.Rotation(math.radians(-16+q), 4, 'Z') @ Matrix.Rotation(math.radians(-9-j), 4, 'X') @ Matrix.Rotation(math.radians(90), 4, 'X') @ Matrix.Translation((0, 6.6, -.92))
    bake(r, FR, [pose_(f) for f in FR]); shoulder(cam, FR, A, S, mid=.46, size=2.55, side=6., x=.5, y=.335, lens=75., snaps=((26, 1.30, .0, -.02),), fstop=3.4, seed=8.8, sway=1., up=.10, focus=-1.); return None, lambda f: dict(bloom=.12, vig=.16, contrast=1.10, sat=1.03)

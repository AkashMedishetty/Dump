"""456-528. The earth is a roti. The lens pulls back from the planet, the halo is a flame, the stars are mica in the stone. The earth itself, its stars and the flame are drawn in fx.py; here is the kitchen under them."""
from ten.nextroom.flat import *
from ten.nextroom.moves import away, aside
A = START['n08_roti']; BOUNCES = (5, 3)
def puff(t): return smooth(ramp(t, 20, 38))*(1+.03*math.sin(t*.9))
def lamp(t): return .02+.98*smooth(ramp(t, 20, 46))
def flick(t): return smooth(ramp(t, 14, 26))*(.85+.15*math.sin(t*2.3)+.10*math.sin(t*5.1+1))
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(LENS8); world('#0B1020', '#1A120C', .25); stone(-60, 110); burner(FIRE); kitchen_things(); telephone(MA, 90, 'hers-dark', .0); roti(FR, lambda f: puff(T_(f))); flame_light(FR, lambda f: flick(T_(f)))
    for o in warm(): dim(o, FR, lambda f: lamp(T_(f)))
    ceiling_lamp(FR, lambda f: lamp(T_(f)))
    Cam(cam, lambda f: over(*aside(T_(f)), away(T_(f))), FR); return None, lambda f: dict(bloom=.05, vig=.14, contrast=1.06, sat=1.04, ink=.012, ev=0.)

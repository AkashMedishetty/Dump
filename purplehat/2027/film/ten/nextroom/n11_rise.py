"""648-708. Straight up, through where the ceiling would be: the kitchen, one wall, your bed. Two telephones, five metres."""
from ten.nextroom.flat import *
import ten.nextroom.moves as mv
A = START['n11_rise']; BOUNCES = (5, 3)
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(LENS8); world('#1B2C60', '#0C1226', .12); stone(-W2, W2); burner(FIRE); kitchen_things(); telephone(MA, 90, 'hers-reply', 1.5); roti(FR, lambda f: 1.); flame_light(FR, lambda f: 1.+.2*math.sin(f*2.3)); kitchen_room(FR); kitchen_wall(FR); walls(); door(); bed_floor(); bedroom(FR, 2.6, 'heard', True); pendant(FR); ceilings(); night(FR, flash=lambda f: .8*max(0, math.sin(f*.21))**6, gold=lambda f: .6*max(0, math.sin(f*.21+2.1))**8); under_door(); crisp()
    def fn(f): D, c, up, lens = mv.rise(T_(f)); return dict(loc=(c[0], c[1], ZC+D), at=(c[0], c[1], ZC), up=up, lens=lens, fstop=11., focus=float(D), roll=0.)
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.015, vig=.12, contrast=1.10, sat=1.05, ink=.010)

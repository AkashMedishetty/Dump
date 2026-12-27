"""708-768. Out of bed, at eye height, through the dark room to the door with the light under it. One step a beat."""
from ten.nextroom.flat import *
import ten.nextroom.moves as mv
from ten.nextroom.edit import START_W as W0
BOUNCES = (6, 3)
def night_room(FR, open_=lambda f: 0.):
    cam = begin(24); world('#22386F', '#0B1226', .12); bed_floor(); walls(); bedroom(FR, 2.4, 'heard', True); root = door(); outside(FR, lambda f: f-708); [setattr(o, 'visible_camera', True) for o in ceilings(('b',))]; crisp(); night(FR, flash=lambda f: .9*math.exp(-((f-708) % 48)/7.), gold=lambda f: .7*math.exp(-((f-708+20) % 48)/7.)); return cam, root
def build(F):
    FR = list(F); cam, root = night_room(FR); under_door(1.1); kitchen_room(FR); pendant(FR); ceilings(('k',))                     # her kitchen is there behind the door, so its light comes through every gap
    def fn(f): l, a, m = mv.walk(f-W0); return dict(loc=tuple(l), at=tuple(a), lens=m, fstop=9., focus=tuple(a), roll=.5*math.sin(math.pi*(f-W0)/24))
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.02, vig=.14, contrast=1.10, sat=1.05, ink=.010)

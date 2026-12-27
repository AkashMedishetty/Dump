"""768-816. The door opens, and we walk in. There is light, hard and warm, the flame, the roti, two cups of tea. Nobody is seen."""
from ten.nextroom.n12_walk import *
def build(F):
    FR = list(F); cam, root = night_room(FR); under_door(1.1, FR, lambda f: 1-smooth(ramp(f, 770, 778))); stone(-W2, W2); burner(FIRE); kitchen_things(False); telephone(MA, 90, 'hers-reply', 1.4); cup(9.0, 274.2, -120, 1, 2); cup(22.6, 273.8, -60, 4, 1); roti(FR, lambda f: 1.); flame_light(FR, lambda f: 1.+.2*math.sin(f*2.3)); kitchen_room(FR); kitchen_wall(FR); [setattr(o, 'visible_camera', True) for o in ceilings(('k',))]; pendant(FR); x0 = DOOR[0]; bake(root, FR, [Matrix.Translation((x0+1, 2., 0)) @ Matrix.Rotation(math.radians(float(mv.swing(f-W0))), 4, 'Z') for f in FR])
    def fn(f): l, a, m = mv.walk(f-W0); return dict(loc=tuple(l), at=tuple(a), lens=m, fstop=9., focus=(0., 285., 100.), roll=0.)
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.02, vig=.14, contrast=1.10, sat=1.05, ink=.010)

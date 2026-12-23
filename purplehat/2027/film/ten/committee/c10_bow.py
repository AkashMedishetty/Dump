"""720-768: they bow, and lay their heads on their name cards. The rings go out, one after the other. The lens goes down into the tablet: plain blue."""
from ten.committee.things import *
from ten.committee.c07_door import opened, dawn
from ten.committee.c08_tablet import on_table, REST_
BOUNCES = (4, 2)
def build(F):
    FR = list(F); cam = begin(35); room(FR, door=opened, fill=1.); stand_(FR); on_table(FR, lambda f: smooth(ramp(f, 744, 752))); dawn(FR, .5); q = (0, 8, 8)
    pc = shots([(717, (6., 136., 74.), (0., 34., 0.), 3., 25, 9., q, None), (748, (2., 128., 80.), (0., 33., 0.), 0., 25.5, 9., q, smooth), (754, (2., 127., 80.), (0., 33.5, 0.), 0., 25.5, 9., q, None), (768, (REST_.x, REST_.y+2.2, 13.5), (REST_.x, REST_.y+1., 0.), 0., 34, 11., (REST_.x, REST_.y, .7), in2), (772, (REST_.x, REST_.y+2., 12.5), (REST_.x, REST_.y+1., 0.), 0., 34, 11., (REST_.x, REST_.y, .7), None)])
    Cam(cam, pc, FR); return None, lambda f: dict(bloom=.10, vig=.15*(1-ramp(f, 758, 768)), contrast=1.08, sat=1.03)

"""648-720: the knot comes loose with a squeak. Everybody goes back to his place. Dr. Rao, small: who are you?"""
from ten.committee.things import *
from ten.committee.c07_door import opened, dawn
from ten.committee.c08_tablet import on_table
BOUNCES = (4, 2)
def build(F):
    FR = list(F); cam = begin(35); room(FR, door=opened, fill=1.); stand_(FR); on_table(FR); dawn(FR, .5); r = (-24, -14, 34)
    pc = shots([(645, (27., 132., 38.), (-3., 22., 10.), 3., 25, 9., (0, 20, 26), None), (668, (24., 128., 33.), (-4., 18., 9.), 1., 26, 9., (0, 10, 26), smooth), (684, (4., 104., 25.), (-21., -22., 15.), -1., 50, 9., r, smooth), (724, (1., 99., 24.), (-21., -22., 15.), 0., 53, 9., r, None)])
    Cam(cam, pc, FR); return None, lambda f: dict(bloom=.10, vig=.16, contrast=1.08, sat=1.03)

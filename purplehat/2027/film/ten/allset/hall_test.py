"""Not part of the film: the empty hall alone, for lighting it."""
from ten.allset.things import *
def build(F):
    cam = begin(24); M = dict(m=MORN, d=DUSK, g=GOLD)[os.environ.get('MOOD', 'm')]; hall(F, lambda f: M)
    Cam(cam, lambda f: dict(loc=(60, -420, 95), at=(-20, 900, 330), roll=0., lens=24., fstop=11., focus=(0, 700, 100)), F); return None, lambda f: dict(bloom=.10, vig=.10, contrast=1.08, sat=1.04)

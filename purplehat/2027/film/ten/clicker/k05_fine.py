"""312-396. The clicker itself. It says it is fine. It is not: every word makes it wobble."""
from ten.clicker.k01_jelly import *
A = START['k05_fine']
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(70); table_set(az=128, el=30); w = Wob([(A+5, .55, 20), (A+11, .60, 160), (A+44, .30, 60), (A+58, .45, 10), (A+66, .45, 170)], 11.4); led = lambda f: 1.+16.*(((T_(f)+4) % 18) < 9); cake(FR, BLOCK, w, 28., led, 'one', 8.)
    shoulder(cam, FR, A, 15., mid=.42, size=1.95, side=16., x=.5, y=.42, lens=75., snaps=((38, 1.30, .04, .10),), fstop=5.0, seed=4.1, sway=1.2, up=.12, focus=-4.5); return None, lambda f: dict(bloom=.10, vig=.15, contrast=1.10, sat=1.04)

"""396-432. The spare. Same fate, prettier mould."""
from ten.clicker.k01_jelly import *
A = START['k06_spare']
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(70); table_set(az=52, el=26); w = Wob([(A-2, 1.0, 0), (A+17, .5, 120)], 11.4); led = lambda f: 1.+16.*(((T_(f)) % 18) < 9); cake(FR, TOWER, w, -24., led, 'two', 0., (0, -1.6, 5.6))
    shoulder(cam, FR, A, 15., mid=.42, size=2.45, side=-14., y=.37, lens=75., snaps=(), fstop=5.0, seed=7.7, sway=1.2, up=.15, focus=-4.5); return None, lambda f: dict(bloom=.10, vig=.15, contrast=1.10, sat=1.04)

"""0-54. In bed, a minute before midnight. The message is typed, the button goes in, and the room is swallowed by it (fx.py). Under the door on the right: a line of warm light."""
from ten.nextroom.flat import *
import ten.nextroom.moves as mv
A = START['n01_send']; BOUNCES = (6, 3)
def burst_(f, a, d=7.): return math.exp(-(f-a)/d)*min(1., (f-a)*.7) if f >= a else 0.
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(34); world('#22386F', '#0B1226', .16); bed_floor(); walls(); root, mt = bedroom(FR, 1.9); door(); under_door(1.25); outside(FR, T_)
    night(FR, lambda f: .55, lambda f: burst_(T_(f), 24)*1.2+burst_(T_(f), 33)*.8+burst_(T_(f), 44), lambda f: burst_(T_(f), 28)*1.1+burst_(T_(f), 39)*.9)
    im = {n: bpy.data.images.load(CACHE+n+'.png') for n in ('yours', 'yours-new', 'yours-down')}; tx = mt.node_tree.nodes[mt['tex']]
    def each(f): t = T_(f); tx.image = im['yours' if t < 24 else 'yours-down' if 30 <= t < 34 else 'yours-new']
    def fn(f): l, a, m = mv.bed(T_(f)); return dict(loc=tuple(l), at=tuple(a), lens=m, fstop=float(mix(5.6, 3.2, smooth(ramp(T_(f), 8, 30)))), focus=tuple(mv.on_glass(640, 1900)), roll=0.)
    Cam(cam, fn, FR); return each, lambda f: dict(bloom=.10, vig=.18, contrast=1.06, sat=1.05, ink=.012)

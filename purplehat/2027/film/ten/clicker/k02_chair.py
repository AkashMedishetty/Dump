"""72-156. First witness: chair 214. "I saw nothing. I was folded." And it shows how."""
from ten.clicker.things import *
from ten.clicker.edit import FOLD
from remember.hero import Hero, pose, base, A1, A2
A = START['k02_chair']; S = 86.
def seat_mats(): C = cast('blue'); return dict(white=C['white'], seat=C['blue'], foot=principled('k-rubber', '#10183A', rough=.6), word=C['on'])
def chair(F, B, fold, lean=lambda f: 0., hop=lambda f: 0.):
    """The chair of the first film, with its number on the back. B: where it stands; fold(f): 0 open, 1 shut."""
    H = Hero(seat_mats()); P = [pose(fold(f), 0., hop(f), lean(f)) for f in F]; [bake(o, F, [B @ p[i] for p in P]) for i, o in enumerate(H.ob)]; u = (A2-A1)/np.linalg.norm(A2-A1); mid = A1+(A2-A1)*.62; n = Vector((0, u[1], -u[0])); up = Vector((0, u[0], u[1])); x = Vector((-1, 0, 0)); M = Matrix((x, up, n)).transposed().to_4x4(); M.translation = Vector((0, mid[0], mid[1]))+n*(-.98)-up*2.05; t = text('214', 6.6, principled('k-num', '#1B0A55', rough=.5), (0, 0, 0), (0, 0, 0), BIG, .05, 'CENTER', H.ob[0]); t.matrix_local = M; return H
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(70); corner(S, True, 2); t0 = FOLD-A
    def fold(f): t = T_(f); return clamp(.985*in3(ramp(t, t0, t0+5)), 0, 1)-(.10*math.exp(-(t-t0-5)/2.)*abs(math.sin((t-t0-5)*1.1)) if t > t0+5 else 0)
    lean = lambda f: .05*smooth(ramp(T_(f), 8, 15))*(1-smooth(ramp(T_(f), 30, 40)))-.035*smooth(ramp(T_(f), t0-7, t0-1))*(T_(f) < t0+2); chair(FR, base(0, 0, math.radians(-90+24)), fold, lean)
    shoulder(cam, FR, A, S, mid=.50, size=2.35, side=6., x=.50, y=.345, lens=70., snaps=((30, 1.42, .0, .10), (t0+3, 1/1.34, .0, -.08)), fstop=1.1, seed=2.2, sway=1., up=.06); return None, lambda f: dict(bloom=.10, vig=.16, contrast=1.10, sat=1.03)

"""888-960. Back at the door, the same place, the same light. Somebody lets us in: the door goes wide open, and we go past, into the light."""
from ten.late.door import *
A = START['l13_in']; T_ = lambda f: f-A; WIDE = (35, 50); GO = 41
def leaf(f): t = ramp(T_(f), *WIDE); return 33.+72.*smooth(t)**1.0
def pose(f):
    t = T_(f); u = smooth(ramp(t, 0, 44)); w = in3(ramp(t, GO-2, 74)); L = Vector((.05-.02*u, -.76+.08*u, .135)).lerp(Vector((-.08, 3.1, .62)), w); a = Vector((.03, .10, 1.05+.05*u)).lerp(Vector((-.02, 5.2, 1.75)), smooth(ramp(t, GO-4, 62))); return dict(loc=tuple(L), at=tuple(a), lens=19.2+1.2*u, fstop=11., focus=tuple(Vector((.1, .3, 1.1)).lerp(Vector((-.05, 4.6, 1.2)), smooth(ramp(t, GO, GO+9)))), roll=0.)
def build(F):
    FR = list(F); cam = begin(19); cam.data.clip_start = .01; cam.data.clip_end = 200; world('#0A1430', '#04070F', .22); h = House(act=('m_gestic_presentation_left_01', 1, 1.5)); h.swing(FR, leaf); h.knock(FR, ()); lo, hi = h.box; h.lo.location = ((lo[0]+hi[0])/2, lo[1]+.06, lo[2]+.05); h.lamp.energy = 62.; sn = Snowfall(); sun('moon', Vector((.45, .70, -.62)), .55, '#9DB9FF', .6); Cam(cam, pose, FR)
    return (lambda f: (sn.lay(f, cam.matrix_world.translation), h.crowd.lay(max(0, T_(f)-20)))), lambda f: dict(haze=0., bloom=.03+.10*ramp(T_(f), 60, 72), halo=.0, vig=.14*(1-ramp(T_(f), 56, 70)), contrast=1.12, ink=.012, ev=.45+3.2*in2(ramp(T_(f), 58, 72)))

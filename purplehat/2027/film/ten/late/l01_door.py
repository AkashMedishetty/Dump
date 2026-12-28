"""0-96. Night, snow, a blue door as high as a tower: we stand very low. Three knocks. Light falls through the gap, somebody looks out."""
from ten.late.door import *
from ten.late.edit import KNOCK, OPEN
A = START['l01_door']; T_ = lambda f: f-A
def leaf(f): t = ramp(f, *OPEN); return 33.*(1-(1-t)**2.2)+(-.5*math.sin((f-OPEN[1])*.6)*math.exp(-(f-OPEN[1])/6.) if f > OPEN[1] else 0.)+sum(.16*math.exp(-(f-h)/1.6) for h in KNOCK if f >= h)
def pose(f): t = T_(f); u = smooth(ramp(t, 0, 96)); return dict(loc=(.06-.02*u, -.80+.10*u, .135), at=(.03, .10, 1.02+.10*u), lens=18.5+.8*u, fstop=11., focus=(.1, .1, 1.1), roll=.0)
def build(F):
    FR = list(F); cam = begin(18.5); cam.data.clip_start = .01; cam.data.clip_end = 200; world('#0A1430', '#04070F', .22); h = House(); h.swing(FR, leaf); h.knock(FR, KNOCK); lo, hi = h.box; h.lo.location = ((lo[0]+hi[0])/2, lo[1]+.06, lo[2]+.05); h.lamp.energy = 62.; sn = Snowfall(); sh = Shaken(KNOCK); moon = sun('moon', Vector((.45, .70, -.62)), .55, '#9DB9FF', .6); Cam(cam, pose, FR)
    for f in FR: k = smooth(ramp(leaf(f), 1., 10.)); h.warm.data.energy = 95*k; h.back.data.energy = 120*k; h.warm.data.keyframe_insert('energy', frame=f); h.back.data.keyframe_insert('energy', frame=f)
    return (lambda f: (sn.lay(f, cam.matrix_world.translation), sh.lay(f, cam.matrix_world.translation), h.crowd.lay(T_(f)))), lambda f: dict(haze=0., bloom=.03, halo=.0, vig=.14, contrast=1.12, ink=.012, ev=.45)

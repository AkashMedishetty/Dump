"""372-396. And another one."""
from ten.twomm.things import *
A = START['b08_one']; BAD, OFF = 6, GAP_(1); X = FEET(BAD)[1]+2.4; T0 = 12
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(40); dojo(sun_=5.6, az=-140., el=33., grid=False, sky=.46); chairs(FR, rows=range(1, 4)); string(FR, -330., 200.)
    for c in range(3, 10): o = seat(one(), c, OFF if c == BAD else 0.); ribs(o, -1); ribs(o, 1)
    def fn(f):
        t = T_(f); u = ramp(t, -4, T0); x = X+112*(1-u)**2.1+(-.9*math.exp(-(t-T0)/2.)*math.sin((t-T0)*1.3) if t > T0 else 0); z = out3(ramp(t, T0, T0+5)); D = mix(17., 13., z); p = math.radians(mix(42, 67, z)); y0 = SY+mix(1.4, .5, z)
        return dict(loc=(x+mix(5., -1.4, z), y0-D*math.cos(p), .5+D*math.sin(p)), at=(x-mix(0, 1.6, z), y0, mix(.9, .5, z)), lens=mix(38., 54., z), fstop=mix(8., 14., z), focus=(x-1.5, SY+.3, .7), roll=mix(5, 0, z))
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.06, vig=.16, contrast=1.10, sat=1.05)

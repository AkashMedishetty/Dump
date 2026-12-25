"""60-108. Along the string that touches every foot. One foot does not touch it."""
from ten.twomm.things import *
A = START['b02_line']; BAD, OFF = 9, GAP_(2); X = FEET(BAD)[0]-2.4; T0 = STOP_ = 24
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(40); dojo(sun_=5.6, az=-140., el=33., grid=False, sky=.46); chairs(FR, rows=range(1, 4)); string(FR, -330., 330.)
    for c in range(4, 11): o = seat(one(), c, OFF if c == BAD else 0.); ribs(o, -1); ribs(o, 1)
    def fn(f):
        t = T_(f); u = ramp(t, -3, T0); x = X-150*(1-u)**1.7+(1.1*math.exp(-(t-T0)/2.2)*math.sin((t-T0)*1.25) if t > T0 else 0); z = out3(ramp(t, T0+3, T0+9)); D = mix(17.5, 15., z); p = math.radians(mix(42, 67, z)); y0 = SY+mix(1.4, .55, z); w = smooth(ramp(t, T0-9, T0+1)); m3 = lambda a, b: tuple(mix(q, r, w) for q, r in zip(a, b))
        A_ = dict(loc=(x-21., SY-8.6, 4.6), at=(x+40., SY+9., 2.2)); B = dict(loc=(x+mix(-5., 1.6, z), y0-D*math.cos(p), .5+D*math.sin(p)), at=(x+mix(0, 1.7, z), y0, mix(.9, .5, z)))                           # beside the string, looking down the row of feet; then round to the one that is wrong
        return dict(loc=m3(A_['loc'], B['loc']), at=m3(A_['at'], B['at']), lens=mix(27., mix(38., 52., z), w), fstop=mix(9., 14., z), focus=mix(34., (Vector(B['loc'])-Vector((x+1.5, SY+.3, .7))).length, w), roll=mix(mix(-9, -4, u), 0, max(z, 0)))
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.06, vig=.16, contrast=1.10, sat=1.05)

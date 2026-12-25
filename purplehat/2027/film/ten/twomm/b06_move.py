"""228-288. Two millimetres. The foot rises, waits, comes forward and touches the string, and the string answers."""
from ten.twomm.things import *
A = START['b06_move']; BAD, OFF = 9, GAP_(2); X = FEET(BAD)[0]; TT = 42
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(50); dojo(sun_=5.6, az=-140., el=27., grid=False, sky=.46); chairs(FR, rows=range(1, 6)); amp = lambda f: 0. if T_(f) < TT else .34*math.exp(-(T_(f)-TT)/7.)*math.cos((T_(f)-TT)*2.75); string(FR, X-46., X+46., lambda f: (-amp(f), .55*amp(f)))
    for c in range(4, 12):
        if c != BAD: o = seat(one(), c); ribs(o, -1); ribs(o, 1)
    o = one(); ribs(o, -1); ribs(o, 1); M = []; xr = FEET(BAD)[1]
    for f in FR:
        t = T_(f); u = smooth(ramp(t, 22, TT-1.5)); tr = .030*math.sin(t*2.62)*ramp(t, 1, 7)*(1-ramp(t, 8, 12)); up = 1.55*(out3(ramp(t, 9, 17))-in2(ramp(t, 33, TT)))+.05*math.sin(t*.9)*ramp(t, 16, 20)*(1-ramp(t, 31, 37)); dy = OFF*(1-u)+.9*math.sin(math.pi*ramp(t, 13, TT))*.55; a = math.atan2(up, 2*WA)
        M.append(Matrix.Translation((xr, 0, 0)) @ Matrix.Rotation(a, 4, 'Y') @ Matrix.Translation((-xr, 0, 0)) @ Matrix.Translation(((BAD-(COLS-1)/2)*DX+tr, dy, 0)) @ FLIP)
    bake(o, FR, M)
    def fn(f):
        t = T_(f); u = smooth(ramp(t, 3, 39)); az = math.radians(mix(-62, 6, u)); el = math.radians(mix(5, 50, u)); D = mix(26, 20, u)-1.6*out3(ramp(t, TT, TT+4)); c = Vector((X+.3, SY+mix(1.6, .9, u), mix(2.4, .8, u))); return dict(loc=tuple(c+Vector((math.sin(az)*math.cos(el), -math.cos(az)*math.cos(el), math.sin(el)))*D), at=tuple(c), lens=mix(40., 50., u), fstop=mix(7., 13., u), focus=(X, SY+.2, .8), roll=mix(-7, 0, u))
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.08, vig=.15, contrast=1.08, sat=1.05)

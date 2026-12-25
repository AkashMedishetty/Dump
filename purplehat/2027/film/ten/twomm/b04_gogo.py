"""168-204. The lights are out, the disc glows, and in front of it stands the one that is wrong."""
from ten.twomm.things import *
A = START['b04_gogo']; BAD, OFF = 9, GAP_(2); X0 = (BAD-(COLS-1)/2)*DX
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(85); dojo(sun_=.03, sky=.035, grid=False, night=1.55); chairs(FR, rows=range(1, 9)); seat(one(), BAD, OFF); [seat(one(), c) for c in range(3, 15) if c != BAD and abs(c-BAD) > 1]
    for s in (-1, 1): o = one(); o.matrix_world = Matrix.Translation(((BAD+s-(COLS-1)/2)*DX+s*3, 0, 0)) @ Matrix.Rotation(math.radians(s*9.), 4, 'Y') @ Matrix.Rotation(math.radians(-s*14), 4, 'Z') @ FLIP
    l = area('rim', (X0-90, 150, 260), (X0, 0, 60), 60, 2.2e6, '#DCE8FF'); l.visible_camera = False; l2 = area('rim2', (X0+130, 90, 190), (X0, 0, 50), 40, 1.1e6, '#4F8BFF'); l2.visible_camera = False; area('front', (X0-60, -420, 210), (X0, 0, 40), 120, 4.2e5, '#7FA2FF').visible_camera = False
    def fn(f):
        t = T_(f); u = ramp(t, -2, 38); s = 1-math.exp(-t/6.); D = mix(640, 520, u)-60*s; ang = math.radians(mix(8., 0., u)); x = X0+27+D*math.sin(ang); return dict(loc=(x, -D*math.cos(ang), mix(17, 9, u)), at=(X0+1, 0, mix(41, 43, u)), lens=85., fstop=4., focus=(X0, 0, 50.), roll=mix(7.5, -3.5, smooth(u)))
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.34, vig=.20, contrast=1.10, sat=1.08)

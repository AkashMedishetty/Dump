"""204-288: sunset. Out of one small light: a tile of the wall. Tiles fly in like cards and lock; the picture on them is a huge sun, and it rises. The lens drops on to the floor and glides towards it. Behind the tall windows it gets evening."""
from ten.allset.things import *
A = START['s04_sun']; BOUNCES = (4, 2); NX, NZ, YW, ZW = 18, 16, 1500., 70.; HERO = (9, 8)
def eve(t): return blend(MORN, dict(DUSK, sky=.12, win=1.0), smooth(ramp(t, 4, 34)))
def when(i, j): return 5.+34.*(math.hypot((i-HERO[0])*1., (j-HERO[1])*1.05)/12.6)**.85+2.2*(hash1(i*31+j, 1)-.5)
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(24); H = hall(F, lambda f: eve(T_(f)), shafts=False); neutral_floor(H); w = Wall(NX, NZ, YW, ZW, FR, lambda f, a, b: sun_pic(a, b, .10+.90*out3(ramp(T_(f), 10, 56)), r=.37)); hx = w.home(*HERO).translation
    for i, j, o in w.tiles:
        t0 = when(i, j); hero = (i, j) == HERO; h = w.home(i, j); r = lambda q: hash1(i*17+j, q)-.5; on = []; M = []
        for f in FR:
            t = T_(f); u = 0. if hero else clamp((t0-t)/11.); e = u**1.6; k = ring(t, t0, 1., 1.5, 2.) if t > t0 else 0.
            M.append(Matrix.Translation(((900*r(1)+(i-HERO[0])*20)*e, -1000*e-30*k*(0 if hero else 1)*.25, (-420+700*r(2))*e*1.0)) @ h @ Matrix.Rotation(math.radians(420*r(3)*u), 4, 'Z') @ Matrix.Rotation(math.radians(520*(r(4)+.25)*u), 4, 'X')); on.append(1. if hero else (0.05 if t < t0 else 1.+1.6*math.exp(-(t-t0)/2.)))
        vis = [hero or T_(f) > t0-11 for f in FR]; bake(o, FR, M, None if all(vis) else vis); bake_value(o, '["on"]', FR, on)
    st = H['steel']; dk = principled('a-ink', '#1A2FA0', rough=.4); rbox('base', w.W+30, 60, ZW-2, 1., dk, loc=(0, YW+28, (ZW-2)/2)); B = []
    # behind it: ladders of truss that carry it
    me = truss_mesh()
    for x in (-w.W/2+60, w.W/2-60, -150, 150): [put(me, None, Matrix.Translation((x, YW+60, k*TL)) @ Matrix.Rotation(-math.pi/2, 4, 'Y')) for k in range(3)]
    # what the wall throws into the room
    P = lambda f: ramp(T_(f), 8, 44)
    a = area('wall', (0, YW-15, ZW+w.H*.55), (0, 0, 60), w.W*.75, 1., '#FFC37A', w.H*.6); b = area('wallb', (0, YW-18, ZW+w.H*.5), (0, 0, 200), w.W, 1., '#3F78FF', w.H)
    for l, e in ((a, 1.5e7), (b, 1.5e7)): l.visible_glossy = False; bake_value(l.data, 'energy', FR, [e*P(f)**1.5+10 for f in FR])
    pc = path_cam([(-3, (hx.x+2., YW-7, hx.z+1), (hx.x+2., YW, hx.z+1), 16., 40, 13.), (0, (hx.x+2., YW-9, hx.z+1), (hx.x+2., YW, hx.z+1), 14., 40, 13.), (5, (hx.x+4, YW-62, hx.z-2), (hx.x, YW, hx.z), 8., 34, 10.), (14, (150, YW-560, 330), (0, YW, 400), -6., 26, 9.), (28, (-60, YW-1130, 170), (0, YW, 330), 4., 24, 9.), (42, (-14, YW-1390, 40), (0, YW, 330), 0., 24, 9.), (58, (0, YW-1330, 22), (0, YW, 318), 0., 24, 9.), (76, (0, YW-1190, 20), (0, YW, 318), 0., 24, 9.), (88, (0, YW-900, 90), (0, YW-60, 560), 0., 23, 9.)])
    Cam(cam, lambda f: pc(T_(f)), FR); return w.each, lambda f: dict(bloom=.13, thr=1.05, vig=.14, contrast=1.10, sat=1.04, clean=1.)

"""0-132: a white suitcase rolls into a huge bright hall and does not know where to go: twelve doors, all the same. A dot of blue light lands beside it and hops. It has somewhere to be. After it, past the columns, round one of them."""
from ten.follow.hall import *
A = START['d01_lost']; BOUNCES = (4, 2)
IN = Way((-900, 80), (-300, 46), (-90, 6), (0, 0)); OUT = Way((0, 0), (110, 22), (420, 30), (800, -8), (1090, 24), (1330, 20), (1452, -130), (1440, -380), (1400, -700)); DROP = np.array([42., -40.])
S_IN = lambda t: go(t, [(-30, IN.L-640.), (-3, IN.L-106.), (0, IN.L-56.), (5, IN.L-22.), (10, IN.L-5.), (15, IN.L), (20, IN.L)])
S_OUT = lambda t: go(t, [(58, 0.), (63, 6.), (72, 92.), (84, 320.), (100, 690.), (114, 1040.), (124, 1290.), (136, 1610.)]); D_OUT = lambda t: go(t, [(54, 60.), (60, 78.), (66, 150.), (72, 215.), (84, 430.), (92, 640.), (100, 790.), (112, 1120.), (124, 1420.), (136, 1750.)])
def case(t):
    if t < 58:
        (x, y), yw = IN.at(S_IN(t)); turn = go(t, [(-3, yw), (9, yw), (15, -20.), (18, -18.), (23, 36.), (27, 37.), (33, -40.), (38, -42.), (43, -34.), (47, -78.), (52, -92.), (58, -84.)]); v = S_IN(t)-S_IN(t-1); a = S_IN(t+1)-2*S_IN(t)+S_IN(t-1); jump = 5.5*math.sin(math.pi*ramp(t, 42.6, 47.5)); return dict(x=x-3*smooth(ramp(t, 43, 47)), y=y, yaw=turn, lean=float(np.clip(1.4*a, -11, 8))+ring_(t, 15, 5., 1.05, 4.)-9*math.sin(math.pi*ramp(t, 42.6, 49)), side=ring_(t, 23, 3.2, 1.1, 3.5)-ring_(t, 33, 3.6, 1.1, 3.5), z=max(0., jump*.45))
    (x, y), yw = OUT.at(S_OUT(t)); a = S_OUT(t+1)-2*S_OUT(t)+S_OUT(t-1); y1, y0 = OUT.at(S_OUT(t)+40)[1], OUT.at(S_OUT(t)-40)[1]; u = smooth(ramp(t, 58, 68)); return dict(x=x-3*(1-u), y=y, yaw=mix(-84., (yw+y1)/2, u), lean=float(np.clip(1.5*a, -10, 10))+ring_(t, 60, 4., .8, 5.), side=float(np.clip(.14*(y1-y0), -8, 8)))
def dot(t):
    if t < 58: j = go(t, [(48, 0.), (54, 1.)]); k = out3(ramp(t, 36, 42)); return dict(p=(DROP[0]+14*j, DROP[1]+18*j, 0), r=mix(3.4, 1., k)*hops(t, (42.01, 48, 54), 5.5))
    d = dot_on(OUT, D_OUT, t, side=go(t, [(60, 0.), (74, 34.), (90, 40.), (104, -26.), (118, 24.), (136, 30.)]), r=hops(t, (54,), 5.5)*(1+.06*math.sin(t*.9))); u = smooth(ramp(t, 56, 63)); q = np.array([DROP[0]+14, DROP[1]+18]); d['p'] = (mix(q[0], d['p'][0], u), mix(q[1], d['p'][1], u), 0); return d
ON = lambda t: .0 if t < 35 else in2(ramp(t, 35, 42))
def lens(t):
    c = case(t); (gx, gy), gw = OUT.at(S_OUT(t)-60); a = math.radians(gw+90); u = smooth(ramp(t, 56, 88)); D = go(t, [(-3, 214.), (16, 206.), (40, 194.), (58, 206.), (76, 190.), (100, 172.), (124, 168.), (136, 150.)]); s0 = np.array([-10+go(t, [(0, -16.), (18, 6.), (30, -10.), (42, 14.), (60, 6.)]), -D, go(t, [(0, 40.), (20, 50.), (60, 58.)])]); side = go(t, [(56, 0.), (88, 40.), (104, 14.), (118, -34.), (130, -50.)]); b = np.array([c['x']-math.cos(a)*D+math.sin(a)*side, c['y']-math.sin(a)*D-math.cos(a)*side, go(t, [(100, 62.), (130, 50.)])])
    r0 = np.arctan2(s0[1]-0., s0[0]-0.); v = s0[:2]*(1-u)+(b[:2]-[c['x'], c['y']])*u; n = np.linalg.norm(v); v = v/n*D; l = (c['x']*u+v[0], c['y']*u+v[1], mix(s0[2], b[2], u)); d = dot(t)['p']; at0 = (go(t, [(-3, -60.), (12, 0.), (38, 4.), (48, 16.), (60, 22.)]), 0, 34.); at1 = (c['x']+math.cos(a)*60+math.sin(a)*10, c['y']+math.sin(a)*60-math.cos(a)*10, 30.)
    return dict(loc=l, at=tuple(mix(np.array(at0), np.array(at1), u)), roll=go(t, [(0, 0.), (60, 0.), (80, -2.5), (104, 1.), (120, 3.), (132, 3.)]), lens=go(t, [(-3, 30.), (58, 31.), (90, 27.), (136, 25.)]), fstop=8., focus=(c['x'], c['y'], 40.))
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(30); s, _ = hall(FR); c = Case(); c.bake(FR, lambda f: case(T_(f))); d = Dot(FR, lambda f: ON(T_(f))); d.bake(FR, lambda f: dot(T_(f))); global WHERE; WHERE = dict(case=(c.root, (0, 0, 40)), dot=(d.root, (0, 0, 0)))
    wiper(FR, lambda f: lens(T_(f)), A+131.5); Cam(cam, lambda f: lens(T_(f)), FR); return None, lambda f: dict(bloom=.09, vig=.13, contrast=1.09, sat=1.03)

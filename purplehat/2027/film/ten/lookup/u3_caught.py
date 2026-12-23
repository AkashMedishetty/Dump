"""130-172: caught up. The blue kite at last, life size, its paper crackling. A white one comes for it, they circle each other, and their two threads cross. The lens drops on to the crossing."""
from ten.lookup.things import *
A = START['u3_caught']; BOUNCES = (4, 2); AZ, EL = 62., 27.; X0 = np.array([0., 0., -150.])           # where the threads cross
def ka(t):
    """The blue one: place, nose, face."""
    p = 2*math.pi*(t-14)/46.*ramp(t, 8, 22); R = 46*smooth(ramp(t, 8, 22)); return np.array([-R*math.cos(p)*.9+5*math.sin(t*.3), 34*math.sin(p)*smooth(ramp(t, 8, 22)), 14*math.sin(p*1.5)+3*math.sin(t*.41)]), (.10+.5*math.sin(t*.20)*ramp(t, 6, 16), .15, 1), (.10*math.sin(t*.33), 1, .30+.12*math.sin(t*.27))
def kb(t):
    u = out3(ramp(t, 5, 19)); p = 2*math.pi*(t-14)/46.*ramp(t, 8, 22); R = 50; q = np.array([R*math.cos(p)*.95, -34*math.sin(p), 24-16*math.sin(p*1.5)]); return np.array([330., 60, 190])*(1-u)+q*u, (.9*(1-u)-.45*math.sin(t*.22+.5), .1, 1), (-.5*(1-u)+.12*math.sin(t*.3), 1, .34)
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(40); s_ = heaven(AZ, EL, 6.4, cover=.52, amb=.62); P = papers(); g = np.random.default_rng(4)
    r1, _ = ours('a', FR, P, n=110, seed=2, amp=1.15); r2, _ = kite('b', *P['white'], FR, n=100, seed=5, amp=1.2); M1, M2 = {f: pose(*ka(T_(f))) for f in FR}, {f: pose(*kb(T_(f))) for f in FR}; bake(r1, FR, [M1[f] for f in FR]); bake(r2, FR, [M2[f] for f in FR])
    def line_(M, foot, side):                                                                # from the kite to the crossing, round the other, and away to its roof
        def at(f): k = np.array(M[f] @ Vector((0, 0, -20))); h = smooth(ramp(T_(f), 14, 24)); x = X0+[side*(1-h)*26, 0, 0]; a = np.linspace(0, 1, 60)[:, None]; b = np.linspace(0, 1, 40)[1:, None]; e = k+np.array(foot); q = x+(np.array(foot))*1.; up_ = k*(1-a)+x*a; dn = x*(1-b)+q*b+[0, 0, 0]; w = 1.5*math.sin(f*2.1)*np.sin(a*math.pi)*(h); return np.vstack([up_+w*np.array([1, 0, 0]), dn])
        return at
    w1 = cotton('t-blue', pitch=.12); w2 = cotton('t-white', '#FFFFFF', '#C9CCD6', pitch=.12); a1, a2 = line_(M1, (330, -640, -1100), -1), line_(M2, (-330, -560, -1100), 1); eye = lambda f: cf(f)['loc']
    pc = path_cam([(-3, (-30, -200, -52), (6, 0, -12), -8., 34, 7.1, (0, 0, 0)), (4, (-18, -140, -36), (2, 0, -12), -3., 35, 7.1, (0, 0, 0)), (14, (22, -158, -52), (10, 0, -14), 7., 33, 8., (0, 0, 0)), (24, (48, -178, -80), (0, 0, -26), 9., 33, 8., (0, -10, 0)), (32, (40, -168, -128), (0, 0, -64), -4., 34, 8., (0, 0, -70)), (38, (12, -64, -156), (0, 0, -138), -16., 38, 11., (0, 0, -150)), (43, (2, -12, -152), (0, 0, -150), -24., 45, 16., (0, 0, -150))])
    cf = lambda f: pc(T_(f)); String('la', a1(FR[0]), .10, w1, FR, eye, .0021, moving=a1); String('lb', a2(FR[0]), .10, w2, FR, eye, .0019, moving=a2)
    it = [(g.normal(0, 1700)+(600 if i % 2 else -700), g.uniform(1400, 6000), g.uniform(-900, 2600), 1.1, i % 3 == 0) for i in range(30)]; flock(FR, it, P); city(AZ, EL, half=22, z0=-9500.)
    area('front', (-120, -260, 60), (0, 0, 0), 160, 60000., '#CFE0FF').visible_glossy = False; Cam(cam, cf, FR)
    return None, lambda f: dict(sun=sun_uv(cam, s_['dir']), haze=.05, bloom=.09, vig=.14, contrast=1.10, sat=1.06)

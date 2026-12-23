"""288-352: a brass ladle stirs once. All six go round, the pale streaks wind up into a spiral, and the lens sinks into it, turning with it. At 352 the spiral is the one that u08 unwinds."""
from ten.ugadi.things import *
from ten.ugadi.u01_sweet import garnish
A = START['u07_stir']; BOUNCES = (10, 2); RL = 6.4; OUT = 40
def ang(t): return math.radians(250-352*smooth(ramp(t, 0, OUT))**.95)
def hf(X, Y, f):
    t = f-A; R = np.hypot(X, Y); TH = np.arctan2(Y, X); k = smooth(ramp(t, 2, 24)); e = 1-.55*ramp(t, 44, 64); q = ramp(t, 58, 64); Z = -1.15*k*e*np.exp(-(R/3.1)**2)+.13*k*e*np.sin(2*TH+4.2*np.log(R+1.2)+t*.30)*np.exp(-((R-4.5)/4.)**2)+.10*k*e*(R/11.)**2; a = ang(t); d = np.hypot(X-RL*math.cos(a), Y-RL*math.sin(a)); w = (1-ramp(t, OUT-6, OUT+4))*ramp(t, -4, 2)
    Z = Z+w*(.42*np.exp(-((d-3.1)/.7)**2)-.35*np.exp(-(d/2.4)**2)); return Z*(1-q)+q*.16*np.sin(R*1.9-(f-352)*.55)
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(50); s_ = daylight(az=28, el=48, power=7.4, hex_='#FFE2B4', sky_hex='#7FA8FF', sky=.55, angle=.6); golden(); leaf_gobo(s_, (-2, -6, 0), 62, F=FR, T=lambda f: 12*math.sin(2*math.pi*f/END), rows=((15.5, 0.),)); cloth(); br = beaten(); bowl(br); curtain(); liq = wet('u-liquid', '#FFFFFF', 1.35, .0, .34, '#C9600F', '#FFE9CC'); pulp(); Pool(liq, FR, hf, lambda f: f)
    cream(FR, lambda f: f, lambda f: (1.+1.5*(1-ramp(f-A, 0, 62))**1.3, 2.2+(352-f)*.105), height=hf, width=12.8, y0=.55, rise=lambda f: -.9*(1-smooth(ramp(f-A, 25, 40)))); garnish(FR, hf)
    # the ladle: a round cup on a long handle that leaves the picture at the upper right
    ld = empty('ladle'); p = [(2.55*math.sin(a), -2.55*math.cos(a)) for a in np.linspace(0, math.pi*.52, 30)]; q = [(2.38*math.sin(a), -2.38*math.cos(a)) for a in np.linspace(math.pi*.52, 0, 30)]; turned_('cup', p+q, br, 100, ld); H_ = bez((2.45, 0, .1), (3.2, 0, 1.2), (5.4, 0, 4.2), (10.4, 0, 8.6), (22., 0, 16.), n=16); w = np.interp(np.linspace(0, 1, len(H_)), [0, .1, 1], [.62, .40, .52]); V, Q = rope(H_, w, 24); V[:, 1] *= 1.5; fast('handle', V, Q, br, True, ld); M_ = []
    for f in FR: t = T_(f); a = ang(t); up_ = 16*in2(ramp(t, OUT-4, OUT+12))+5*(1-out3(ramp(t, -6, 3))); M_.append(Matrix.Translation((RL*math.cos(a), RL*math.sin(a), LEV+1.0+up_)) @ Matrix.Rotation(a*.35+.5, 4, 'Z') @ Matrix.Rotation(math.radians(14), 4, 'Y'))
    bake(ld, FR, M_, None); [bake_vis(o, FR, [T_(f) < OUT+12 for f in FR]) for o in ld.children]
    a = area('fill', (-40, -50, 40), (0, 0, 8), 40, 5200., '#CFE0FF'); a.visible_glossy = False; setattr(area('strip', (-30, -10, 34), (0, 0, 8), 6, 2600., '#FFFFFF', 50), 'visible_glossy', False)
    pc = path_cam([(-3, (0, -22., 41.), (0, -3.2, LEV), 0., 50, 14., (0, 0, LEV)), (14, (0, -17., 41.), (0, -2.6, LEV), 6., 49, 14., (0, 0, LEV)), (36, (0, -7., 36.), (0, -1.4, LEV), 110., 45, 13., (0, 0, LEV)), (54, (0, -2.2, 23.5), (0, -.7, LEV), 330., 41, 9., (0, 0, LEV)), (62, (0, -1.2, 21.), (0, -.6, LEV), 422., 40, 9., (0, 0, LEV)), (66, (0, -1.2, 21.), (0, -.6, LEV), 440., 40, 9., (0, 0, LEV))]); Cam(cam, lambda f: pc(T_(f)), FR); return None, lambda f: dict(bloom=.08, vig=.13, contrast=1.09, sat=1.03)

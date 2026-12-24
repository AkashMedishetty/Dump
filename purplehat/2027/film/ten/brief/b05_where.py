"""192-240: the line is there at once: 4 Where. A blue map pin falls out of the sky, sticks in the card between two words and trembles."""
from ten.brief.things import *
A = START['b05_where']; BOUNCES = (4, 2); S = STAMP['b05_where']; PIN = 24; PX_, PY_ = 4.35, CH/2-CARD.base(3)+.55
def pin_():
    """A map pin as a real thing: a drop of blue enamel with a white eye, a steel point."""
    r = empty('pin'); bl = principled('b-pin', '#1C55EE', rough=.16, coat=.9, coat_rough=.04, spec=.5); R = 1.35; h = 3.6; pr = [(0, .9)]+[(max(.10, R*math.sin(a)*(1. if a > math.pi/2 else 1.)), h-R*math.cos(a)) for a in np.linspace(math.pi*.36, math.pi, 40)]; k = pr[1]; pr = [(.12, .75), (.16, .95), (.42, 1.7), (.80, 2.45)]+pr[1:]; lathe('drop', pr, bl, 96, r); 
    turned_('eye', [(0, -.02), (.62, -.02), (.62, .10), (.55, .16), (0, .16)], principled('b-eye', '#FFFFFF', rough=.25, coat=.6, coat_rough=.08), 64, r, (0, -R+.03, h), 'y'); [setattr(o, 'rotation_euler', (math.pi/2, 0, 0)) for o in r.children if o.name.startswith('eye')]; turned_('needle', [(0, -.55), (.075, -.10), (.085, 1.1), (0, 1.1)], steel(), 20, r); return r
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(40); light(az=158, el=24, at_=(0, -2, 0), power=6.6, shift=(1, 2)); glints((0, -1, 2), 1.); table(); printed_(FR, A, 4, S, 1, (.42, .85)); hd, z = head_(FR, 3, S, out=5); put_(hd, FR, lambda f: TR(0, 0, z(T_(f)))); p = pin_()
    def fn(f):
        t = T_(f)
        if t < 14: return None
        u = t-PIN; h = 34*in2(ramp(-u, 0, 7))**.62 if u < 0 else 0; a = 13*math.exp(-u/7.)*math.sin(u*1.75) if u > 0 else 0; return TR(PX_, PY_, h) @ RY(9+a) @ RX(-7+.6*a) @ RZ(420*ramp(-u, 0, 8))
    put_(p, FR, fn); rd = shot_card(3, x=.3, D=18.2, h=.50, lens=36, dx=2.2, yoff=-.4)
    pc = path_cam([K(-3, dict(loc=(4.2, -16., 9.), at=(-.4, -1.5, .3), lens=34, fstop=10., roll=-5., focus=(-.6, -1.6, .3))), K(6, dict(loc=(4.4, -15.4, 6.4), at=(-.4, -1.6, .8), lens=34, fstop=10., roll=-4., focus=(-.6, -1.6, .5))), K(13, dict(loc=(3.4, -14.8, 8.6), at=(-.2, -1.4, .3), lens=34, fstop=10., roll=-2., focus=(0, -1.2, 0))), K(22, dict(loc=(3.8, -14.4, 8.2), at=(.7, -.6, 1.3), lens=36, fstop=9., roll=-1., focus=(3., -1., .6))), K(32, dict(loc=(.8, -13.8, 6.6), at=(1.3, -.3, 1.5), lens=37, fstop=9., roll=2., focus=(3.2, -1.2, .8))), K(44, dict(loc=(-.9, -13.2, 6.8), at=(1.4, -.3, 1.4), lens=37, fstop=9., roll=3., focus=(3.2, -1.2, .8))), K(51, out_(dict(loc=(-1.1, -13., 7.), at=(1.4, -.3, 1.4), lens=37, fstop=9., roll=3.), 18.))])
    Cam(cam, lambda f: pc(T_(f)), FR); return None, lambda f: dict(bloom=.08, vig=.15, contrast=1.10, sat=1.03)

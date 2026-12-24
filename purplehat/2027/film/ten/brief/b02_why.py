"""48-96: letters rain into a composing stick, clack, clack. The line comes down on thick white card: 1 Why."""
from ten.brief.things import *
A = START['b02_why']; BOUNCES = (4, 2); S = STAMP['b02_why']
def stick(c=G0):
    """A composing stick: steel tray, back, a knee with a screw that holds the line."""
    r = empty('stick', tuple(c)); st = steel(); rbox('floor', 15., LEAD+.7, .22, .05, st, loc=(1.4, .55, .11), parent=r); rbox('back', 15., .28, 1.7, .06, st, loc=(1.4, LEAD-DESC+.32, .85), parent=r); rbox('end', .34, LEAD+.7, 1.9, .06, st, loc=(-6.1, .55, .95), parent=r); rbox('knee', 1.3, LEAD+.3, 1.5, .16, brs(), loc=(.28, .55, .98), parent=r); turned_('screw', [(0, 0), (.55, 0), (.62, .06), (.62, .34), (.55, .4), (.26, .4), (.26, .9), (0, .9)], chrome(), 32, r, (.28, .55, 1.7)); return r
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(40); light(az=158, el=19, at_=(24, 3, 0), power=5.4, shift=(0, 2), bars=(6, 3), dist=150); light2 = glints(tuple(G0+[0, 0, 1.5]), .8); glints((0, 4, 1), .7); window_(tuple(G0+[0, 0, 1.5]), 1, 0.7); table(); printed_(FR, A, 1, S, 1, (.05, .45)); hd, z = head_(FR, 0, S); put_(hd, FR, lambda f: TR(0, 0, z(T_(f)))); stick(G0-[0, 0, .1]); g = np.random.default_rng(6)
    x = 1.35; zb = HT+.12
    for i, (c, t0) in enumerate((('W', 3), ('h', 6), ('y', 9), ('.', 12))):                  # they stand in it as a mirror image
        q = adv(c); o = sort(c); x -= q; tw = g.normal(0, 1, 3)
        def fn(f, x=x, q=q, t0=t0, tw=tw): t = T_(f); u = max(0., t0-t); h = 9.*u*.55+(.42*math.sin(math.pi*ramp(t, t0+.4, t0+3.4)) if t > t0 else 0); return TR(*(G0+[x+q/2-6.0+4.2+tw[0]*.10*u, tw[1]*.12*u, zb+h])) @ RX(tw[0]*8*u) @ RY(180+tw[1]*11*u) @ RZ(tw[2]*5*u) @ TR(-q/2, 0, 0)
        put_(o, FR, fn)
    for i in range(26):                                                                       # the others miss
        c = 'aeinorstmhulWkg'[i % 15]; o = sort(c); a = g.uniform(0, 6.28); R = g.uniform(5.5, 13); px, py = R*math.cos(a), 3.+R*abs(math.sin(a)); t0 = g.uniform(-4, 15); tw = g.normal(0, 1, 3); fl = g.integers(0, 2)
        def fn(f, px=px, py=py, t0=t0, tw=tw, fl=fl): t = T_(f); u = max(0., t0-t); s = max(0, t-t0); h = 6.2*u; bo = .9*abs(math.sin(s*.55))*math.exp(-s/3.5); return TR(*(G0+[px, py, 1.15+h+bo])) @ RZ(tw[2]*60+6*tw[2]*u) @ RX(90+tw[0]*18*u+tw[0]*20*bo) @ RY(tw[1]*24*u) @ TR(-.7, -.6, -HT/2)
        put_(o, FR, fn)
    rd = shot_card(0, x=-2.2, D=13.6, h=.52, lens=37, dx=2.2, yoff=-.1)
    pc = path_cam([K(-3, at_g(dict(loc=(-6., -9., 13.), at=(-2.6, 2., 4.), lens=34, fstop=9., roll=9., focus=(-2., .5, 2.)))), K(8, at_g(dict(loc=(-4.2, -9.6, 7.0), at=(-2.9, 1.0, 2.0), lens=36, fstop=10., roll=3., focus=(-1.8, .4, 2.4)))), K(15, at_g(dict(loc=(-2.4, -9.8, 6.6), at=(-2.8, 1.0, 1.9), lens=36, fstop=10., roll=0., focus=(-1.8, .4, 2.4)))), K(22, dict(loc=(3.4, -8.6, 5.4), at=(-1.2, 5., 1.), lens=36, fstop=10., roll=-5., focus=(-1.5, 5., .5))), K(27, dict(loc=(2.8, -8.2, 7.2), at=(-1.5, 4.9, .4), lens=37, fstop=10., roll=-3., focus=(-1.5, 5.6, 0))), K(34, rd), K(44, dict(rd, loc=tuple(np.array(rd['loc'])+[-1., .8, .3]))), K(51, out_(dict(rd, loc=tuple(np.array(rd['loc'])+[-1., .8, .3])), 16.))])
    Cam(cam, lambda f: pc(T_(f)), FR); return None, lambda f: dict(bloom=.08, vig=.15, contrast=1.10, sat=1.03)

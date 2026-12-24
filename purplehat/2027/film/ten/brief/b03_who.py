"""96-144: the type crowds in. Dozens of small letters shuffle along, push together, until the row is full; the big ones among them say it. 2 For whom."""
from ten.brief.things import *
A = START['b03_who']; BOUNCES = (4, 2); S = STAMP['b03_who']
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(40); light(az=158, el=19, at_=(24, 1, 0), power=5.4, shift=(0, 2), bars=(6, 3), dist=150); glints(tuple(G0+[0, 0, 1.5]), .8); glints((0, 2, 1), .7); window_(tuple(G0+[0, 0, 1.5]), 1.1, 0.5); table(); printed_(FR, A, 2, S, 1, (.15, .6)); hd, z = head_(FR, 1, S); put_(hd, FR, lambda f: TR(0, 0, z(T_(f)))); g = np.random.default_rng(11); st = steel(); ink = typemetal('b-wetdark', '#1B0A55')
    rbox('stop', .8, 16, 1.6, .10, st, loc=tuple(G0+[-5.6, 0, .5])); pu = rbox('push', .8, 15.4, 1.6, .10, brs()); gap = lambda t: .30*(1-back(ramp(t, 13.5, 16.5), 1.6)); put_(pu, FR, lambda f: TR(*(G0+[5.9+9*(1-out3(ramp(T_(f), 2, 15)))+gap(T_(f))*7, 0, .5])))
    def walk(o, x, y, q, n, t1):
        ph = g.uniform(0, 1); tw = g.normal(0, 1, 2); far = 7.+g.uniform(0, 7); bh = HT-CT
        def fn(f):
            t = T_(f); u = out3(ramp(t, t1-15, t1)); st_ = (t*.36+ph) % 1; mv = 1-ramp(t, t1-2, t1); hop = .55*math.sin(math.pi*st_)*mv; return TR(*(G0+[x+q/2+far*(1-u)+gap(t)*n, y, bh+hop])) @ RY(180+7*mv*math.cos(math.pi*2*st_)*tw[0]) @ RX(5*mv*tw[1]*math.sin(math.pi*2*st_)) @ RZ(6*mv*tw[1]) @ TR(-q/2, 0, 0)
        put_(o, FR, fn)
    x = 5.0; W_ = 0
    for i, c in enumerate('For whom.'): q = adv(c); x -= q; walk(sort(c, SZ), x, 0., q, (9-i)*.8, 11+.4*(9-i))
    small = 'aeinorstmhulcdgpwyfkbv'; sz = .92; kq = sz/SZ; rows = [-DESC-.02-(i+1)*LEAD*kq-.02*i+DESC*kq for i in range(6)]+[LEAD-DESC+.02+i*(LEAD*kq+.02)+DESC*kq for i in range(5)]
    for y in rows:
        x = -5.1; n = 0
        while x < 4.7: c = small[g.integers(len(small))]; q = max(adv(c, sz), .3); walk(sort(c, sz, ink), x, y, q, n*.35, 10+g.uniform(0, 4)); x += q+.01; n += 1
    rd = shot_card(1, x=-.0, D=18.6, h=.52, lens=31, dx=2.2, yoff=.0)
    pc = path_cam([K(-3, at_g(dict(loc=(-7., -11., 6.), at=(3., 1., 2.), lens=34, fstop=9., roll=-7., focus=(1, 0, 2.)))), K(6, at_g(dict(loc=(-3., -11.5, 8.), at=(1.2, .8, 1.6), lens=34, fstop=10., roll=-3., focus=(0, 0, 2.)))), K(16, at_g(dict(loc=(.4, -9.4, 12.6), at=(0., .5, 1.6), lens=36, fstop=10., roll=0., focus=(0, 0, 2.)))), K(22, dict(loc=(4.4, -10.4, 5.4), at=(0, 2.6, 1.), lens=33, fstop=10., roll=-4., focus=(0, 2.6, .5))), K(27, dict(loc=(3.4, -10.6, 8.4), at=(0, 2.6, .3), lens=34, fstop=10., roll=-2., focus=(0, 3.2, 0))), K(34, rd), K(44, dict(rd, loc=tuple(np.array(rd['loc'])+[-1.2, .8, .3]))), K(51, out_(dict(rd, loc=tuple(np.array(rd['loc'])+[-1.2, .8, .3])), 16.))])
    Cam(cam, lambda f: pc(T_(f)), FR); return None, lambda f: dict(bloom=.08, vig=.15, contrast=1.10, sat=1.03)

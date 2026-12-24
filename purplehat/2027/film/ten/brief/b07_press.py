"""288-352: the press. Two blocks of blue iron on chrome columns; the upper one carries all five lines and comes down in steps, tock, tock, tock, and with all its weight. The lens is between them. It opens: the finished card."""
from ten.brief.things import *
A = START['b07_press']; BOUNCES = (4, 2); S = STAMP['b07_press']
def gap(t):
    z = 9.5
    for a, b in ((4, 6.6), (10, 4.2), (16, 2.3)): z = mix(z, b, back(ramp(t, a-2, a+1.5), 1.2))
    if t >= S-4: z = mix(2.3, -.10, in3(ramp(t, S-4, S)))
    if t >= S+6: z = -.10+34*in2(ramp(t, S+6, S+16))**.85
    return z
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(34); light(az=150, el=21, at_=(0, 1, 0), power=5.0, shift=(1, 2), pitch=(20., 22.)); glints((0, 0, 4), 1.1); mesh_obj('floor', [(-160, -160, -30), (160, -160, -30), (160, 160, -30), (-160, 160, -30)], [(0, 1, 2, 3)], walnut('b-walnut', axis=0), False); ir, st, ch, br = bed_iron(), steel(), chrome(), brs()
    a, b = card_(0, None, 2), card_(5, None, 1); bake_vis(a, FR, [T_(f) < S for f in FR]); bake_vis(b, FR, [T_(f) >= S for f in FR])
    rbox('bed', 34, 28, 8, .7, ir, loc=(0, 0, -CT-4.02)); rbox('bedface', 30, 24, .3, .06, st, loc=(0, 0, -CT-.16)); [rbox('rib', 1.6, .6, 7, .25, ir, loc=(x, -14.1, -CT-4.2)) for x in (-12, -4, 4, 12)]
    pl = empty('platen'); w = typemetal('b-wet', '#2A0D6E'); [forme(r, w, pl) for r in range(6)]; rbox('chase', 30, 24, .5, .08, st, loc=(0, 0, HT+.26), parent=pl); rbox('block', 34, 28, 8, .7, ir, loc=(0, 0, HT+4.5), parent=pl); [rbox('rib', 1.6, .6, 7, .25, ir, loc=(x, -14.1, HT+4.6), parent=pl) for x in (-12, -4, 4, 12)]
    for x0, x1, y0, y1 in ((-14.6, -13.9, -11.4, 11.4), (13.9, 14.6, -11.4, 11.4)): rbox('furn', x1-x0, y1-y0, HT-.4, .1, br, loc=((x0+x1)/2, 0, HT/2+.3), parent=pl)
    turned_('boss', [(0, 0), (5.2, 0), (5.6, .4), (5.6, 2.2), (5., 2.8), (3.2, 2.9), (3.2, 30), (0, 30)], st, 96, pl, (0, 0, HT+8.4))
    for x in (-15.2, 15.2):
        for y in (-12.2, 12.2): turned_('column', [(0, -20), (1.15, -20), (1.15, 70), (0, 70)], ch, 48, None, (x, y, 0)); turned_('collar', [(0, 0), (1.9, 0), (2.0, .12), (2.0, 1.3), (1.9, 1.4), (0, 1.4)], br, 48, pl, (x, y, HT-.6))
    put_(pl, FR, lambda f: TR(0, 0, gap(T_(f))))
    rd = dict(loc=(2.0, -15.0, 20.5), at=(0., -2.5, 0), lens=36, fstop=11., roll=-2., focus=(0, 0, 0))
    def low(t): g = gap(min(t, S)); z = max(g*.5+.15, .3); return dict(loc=(-3.4+.12*t, -21.5+.16*t, z+.5*max(0, 4-g)*0+.35), at=(.4, 6., z+.1), lens=30, fstop=8., roll=-3.+.12*t, focus=(0, -6., .8))
    k0 = low(S+7); pc = path_cam([K(S+4, low(S+4)), K(S+8, dict(k0, loc=(-2.6, -23., 3.2))), K(S+13, dict(loc=(-.6, -23.5, 12.), at=(0, -1.6, .4), lens=32, fstop=9., roll=-2., focus=(0, -3, 0))), K(S+20, rd), K(S+43, dict(rd, loc=(.9, -14.2, 20.)))])
    def fn(f): t = T_(f); return low(t) if t < S+4 else pc(t)
    for x, y, z, k, h in ((0, -30, 7, 9000., '#EAF0FF'), (-24, 26, 6, 26000., '#FFD9A4'), (22, 27, 5, 16000., '#9DBEFF')): q = area('in', (x, y, z), (0, 0, .6), 16, k, h, 5)
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.08, vig=.16, contrast=1.10, sat=1.03)

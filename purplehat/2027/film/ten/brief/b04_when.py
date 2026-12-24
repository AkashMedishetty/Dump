"""144-192: number wheels of brass spin like the lock of a safe and click in, one after the other: 12.03.27. 3 When."""
from ten.brief.things import *
A = START['b04_when']; BOUNCES = (4, 2); S = STAMP['b04_when']; DATE = '120327'; CLICK = (3, 6, 9, 12, 14, 16); R = 2.5; WD = 1.62
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(40); light(az=158, el=20, at_=(24, 0, 0), power=5.4, shift=(0, 2), bars=(6, 3), dist=150); glints(tuple(G0+[0, -2, 4.]), 1.); glints((0, 1, 1), .7); window_(tuple(G0+[0, 0, 4]), 0.8, 1); table(); printed_(FR, A, 3, S, 1, (.3, .75)); hd, z = head_(FR, 2, S); put_(hd, FR, lambda f: TR(0, 0, z(T_(f))))
    br = brass('b-wheel', '#E6B65A', .20); ik = principled('b-num', '#1B0850', rough=.35, spec=.5); st = steel(); C = G0+[0, 0, 3.6]; X = [(-4.62, -2.92), (-.85, .85), (2.92, 4.62)]; xs = [a for p in X for a in p]
    for x, d, tc, i in zip(xs, DATE, CLICK, range(6)):
        w = empty('wheel'); turned_('w', [(0, -WD/2), (R-.5, -WD/2), (R-.06, -WD/2), (R, -WD/2+.06), (R, WD/2-.06), (R-.06, WD/2), (R-.5, WD/2), (0, WD/2)], br, 120, w, axis='x')
        for n in range(10):
            e = empty('d', (0, 0, 0), w); e.rotation_euler = (math.radians(36*n), 0, 0); t = text(str(n), 1.36/TYPE_K, ik, (0, -R-.004, 0), (math.pi/2, 0, 0), FACE_, .02, 'CENTER', e)
            b = empty('n', (0, 0, 0), w); b.rotation_euler = (math.radians(36*n+18), 0, 0); rbox('notch', WD*.9, .08, .14, .03, st, loc=(0, -R, 0), parent=b)
        def fn(f, x=x, d=int(d), tc=tc, i=i): t = T_(f); u = t-tc; a = -36*d+(u*52*(1 if i % 2 else -1) if u < 0 else 9*(1 if i % 2 else -1)*math.exp(-u/1.6)*math.cos(u*2.1)); return TR(*(C+[x, 0, 0])) @ RX(a)
        put_(w, FR, fn)
    ir = bed_iron(); rbox('foot', 13.4, 4.4, 1.5, .25, ir, loc=tuple(G0+[0, .4, .43])); [rbox('side', .7, 4.0, 6.4, .3, ir, loc=tuple(G0+[s*6.1, .4, 3.0])) for s in (-1, 1)]; turned_('axle', [(0, -7.4), (.5, -7.4), (.5, 7.4), (0, 7.4)], chrome(), 40, None, tuple(C), 'x'); [turned_('knob', [(0, -.5), (1.1, -.5), (1.25, -.35), (1.25, .35), (1.1, .5), (0, .5)], st, 24, None, tuple(C+[s*7.3, 0, 0]), 'x') for s in (-1, 1)]
    for x in (-1.88, 1.88): ball('dot', .20, ik, tuple(C+[x, -R+.1, -.45]), 24); rbox('rail', .28, .5, 5.2, .1, st, loc=tuple(C+[x, -R+.45, 0]))
    rbox('mark', 12.2, .12, .10, .03, principled('b-white', '#FFFFFF', rough=.4), loc=tuple(C+[0, -R-.22, 1.02])); rbox('mark', 12.2, .12, .10, .03, principled('b-white', '#FFFFFF', rough=.4), loc=tuple(C+[0, -R-.22, -1.02]))
    rd = shot_card(2, x=-1.6, D=13.4, h=.45, lens=33, dx=2.2, yoff=.1)
    pc = path_cam([K(-3, at_g(dict(loc=(-9., -11., 6.), at=(-2., 0, 3.4), lens=40, fstop=9., roll=8., focus=(-2., -2.4, 3.6)))), K(7, at_g(dict(loc=(-3.6, -18.4, 6.2), at=(-.4, 0, 3.5), lens=35, fstop=9., roll=3., focus=(0, -2.4, 3.6)))), K(17, at_g(dict(loc=(1.0, -20.6, 5.2), at=(0, 0, 3.3), lens=35, fstop=9., roll=0., focus=(0, -2.4, 3.6)))), K(22, dict(loc=(4., -13., 5.6), at=(-.6, .6, 1.), lens=33, fstop=10., roll=-4., focus=(-1, .6, .5))), K(27, dict(loc=(3., -12.6, 8.4), at=(-1., .4, .3), lens=34, fstop=10., roll=-2., focus=(-1, 1., 0))), K(34, rd), K(44, dict(rd, loc=tuple(np.array(rd['loc'])+[-1.2, .8, .3]))), K(51, dict(rd, loc=tuple(np.array(rd['loc'])+[-1.4, 0., 1.]), at=tuple(np.array(rd['at'])+[0, -4., 0]), focus=tuple(np.array(rd['at'])+[0, -3., 0])))])
    Cam(cam, lambda f: pc(T_(f)), FR); return None, lambda f: dict(bloom=.08, vig=.15, contrast=1.10, sat=1.03)

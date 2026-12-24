"""132-216: down a ramp. The suitcase gets too fast and overtakes its dot; the dot waits. Then a great bright place where everybody has a dot of their own: they cross in front of us, behind us, and nobody touches anybody."""
from ten.follow.things import *
A = START['d02_run']; BOUNCES = (4, 2); ZT, R0, R1 = 215., 0., 1000.                         # the ramp: from this height, from here to there
def zf(y): u = float(np.clip((y-R0)/(R1-R0), 0, 1)); return ZT*(1-smooth(u)*.0-u)
def sl(y): return -math.degrees(math.atan(ZT/(R1-R0)))*smooth(ramp(y, R0-25, R0+25))*(1-smooth(ramp(y, R1-25, R1+25)))
YC = lambda t: go(t, [(-4, -330.), (0, -260.), (10, -40.), (18, 210.), (26, 560.), (34, 960.), (42, 1270.), (54, 1600.), (70, 2060.), (87, 2560.)]); XC = lambda t: go(t, [(-4, 0.), (10, 0.), (22, -14.), (32, 10.), (44, -26.), (56, 24.), (68, -16.), (87, 0.)])
YD = lambda t: go(t, [(-4, -150.), (0, -90.), (10, 130.), (18, 380.), (25, 640.), (31, 800.), (36, 850.), (41, 960.), (47, 1390.), (56, 1790.), (70, 2210.), (87, 2720.)]); XD = lambda t: go(t, [(-4, 48.), (10, 50.), (18, 54.), (28, 60.), (36, 62.), (42, 56.), (49, 38.), (58, 66.), (68, -62.), (76, 40.), (87, 40.)])
def case(t):
    y, x = YC(t), XC(t); v = (YC(t+1)-YC(t-1))/2; dx = (XC(t+1)-XC(t-1))/2; a = YC(t+1)-2*y+YC(t-1); sp = 330*smooth(ramp(t, 35, 47)); return dict(x=x, y=y, z=zf(y), yaw=math.degrees(math.atan2(-dx, v))*1.2+9*math.sin(t*.55)*ramp(t, 16, 26)*(1-ramp(t, 34, 42))+0*sp, slope=sl(y), lean=float(np.clip(.8*a, -9, 9))+2.2*math.sin(t*1.2)*ramp(t, 14, 24)*(1-ramp(t, 34, 40)), side=float(np.clip(-dx*1.1, -8, 8)))
def dot(t):
    x, y = XD(t), YD(t); vx, vy = XD(t+.5)-XD(t-.5), YD(t+.5)-YD(t-.5); v = math.hypot(vx, vy); e = min(v*.011, .5); s_ = math.radians(sl(y)); return dict(p=(x, y, zf(y)), nrm=(0, -math.sin(s_), math.cos(s_)) if abs(s_) > .02 else (0, 0, 1), r=hops(t, (36, 41), 5.)*(1+.05*math.sin(t*.9)), sy=1+e, sx=1/(1+.7*e), dir=0. if abs(s_) > .02 else math.degrees(math.atan2(-vx, vy)))
def crowd():
    """Who crosses when: (colour, y of the lane, direction, frame at which it is on our line, speed). Everyone passes our case with a hand's breadth to spare."""
    g = np.random.default_rng(14); cols = ('#1C55EE', '#F7F8FB', '#24107A', '#BCD2FF', '#1C55EE', '#F7F8FB'); out = []; y, i = 1230., 0
    while y < 3500:
        ts = [t for t in np.arange(20, 100, .25) if YC(t) >= y]; tau = ts[0] if ts else 88+(y-2560)/30.; out.append((cols[i % 6], y+g.uniform(-14, 14), 1 if i % 2 else -1, tau+(-6.2, 17.5, -7.5, -5.6, 18.5)[i % 5]+g.uniform(-.4, .4), g.uniform(15, 20))); y += g.uniform(60, 84); i += 1
    return out
def lens(t):
    y, x = YC(t), XC(t); D = go(t, [(-4, 150.), (6, 168.), (20, 176.), (32, 196.), (44, 196.), (58, 236.), (72, 214.), (80, 172.), (87, 150.)]); X = x*.55+go(t, [(-4, -10.), (12, 20.), (30, -34.), (46, 22.), (64, -26.), (80, 8.)]); yl = y-D; z = zf(yl)+go(t, [(-4, 50.), (8, 62.), (26, 66.), (42, 72.), (56, 128.), (70, 118.), (80, 60.), (84, 50.), (87, 48.)]); return dict(loc=(X, yl, z), at=(x+go(t, [(0, 6.), (28, 14.), (50, 4.)]), y+56, zf(y+56)+go(t, [(-4, 40.), (20, 34.), (44, 30.), (58, 6.), (72, 14.), (84, 42.), (87, 42.)])), roll=go(t, [(-4, 3.), (14, -3.), (30, 3.), (46, -3.), (64, 3.), (87, 0.)]), lens=go(t, [(-4, 25.), (20, 26.), (87, 25.)]), fstop=8., focus=(x, y, zf(y)+40))
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(26); s = daylight(az=238, el=43, power=5.0, hex_='#FFE8CB', angle=.45); skies(Vector(s['dir'])); wh = coat('o-wall', '#F5F7FB', .5, .05, spec=.35); bl = coat('o-dwall', '#1F5BEA', .46, .05, spec=.35); cn = coat('o-col', '#F7F8FB', .34, .05, spec=.45); st = terrazzo(); ch = chrome(); gl = glass_mat(); br = brass()
    X = 330.; quad(-X, X, -900, R0, ZT, st, 'top'); mesh_obj('ramp', [(-X, R0, ZT), (X, R0, ZT), (X, R1, 0), (-X, R1, 0)], [(0, 1, 2, 3)], st, False); quad(-1900, 1900, R1, 5200, 0, st, 'place')
    mesh_obj('grip', [v for i in range(5) for v in ((-X, R0+12+i*9, zf(R0+12+i*9)+.25), (X, R0+12+i*9, zf(R0+12+i*9)+.25), (X, R0+16+i*9, zf(R0+16+i*9)+.25), (-X, R0+16+i*9, zf(R0+16+i*9)+.25))], [(4*i, 4*i+1, 4*i+2, 4*i+3) for i in range(5)], bl, False)
    boxes([(-X-40, -X, -900, R1+30, 0, 560), (X, X+26, -900, R1+30, 0, ZT+0.)], bl, 'side'); mesh_obj('cheek', [(X-.1, R0, ZT), (X-.1, R1, 0), (X-.1, R1, ZT)], [(0, 1, 2)], bl, False)
    for sx, off in ((-1, 9), (1, 9)):                                                       # rails that go down with us, on brackets
        P = [(sx*(X-off), y, zf(y)+92) for y in (-880, R0, R1, R1+26)]; tube('rail', bez(*P, n=6), 2.4, ch, 18, 5); [tube('post', [(sx*(X-off), y, zf(y)), (sx*(X-off), y, zf(y)+91)], 1.6, ch, 12, 4) for y in np.arange(-800, R1, 150) if sx > 0]; [tube('br', [(sx*(X-off), y, zf(y)+90), (sx*X, y, zf(y)+84)], 1.2, ch, 10, 3) for y in np.arange(-800, R1, 150) if sx < 0]
    mesh_obj('pane', [(X-9, -880, ZT+10), (X-9, R0, ZT+10), (X-9, R1, 10), (X-9, R1, 84), (X-9, R0, ZT+84), (X-9, -880, ZT+84)], [(0, 1, 4, 5), (1, 2, 3, 4)], gl, False).visible_shadow = False
    em = emission('o-strip', '#FFF1DA', 5.); q = mesh_obj('strip', [(-X+.4, y, zf(y)+z) for y in (-880, R0, R1) for z in (66, 69)], [(0, 1, 3, 2), (2, 3, 5, 4)], em, False); q.visible_diffuse = False
    H = 900.; roof(-1900, 1900, -900, 4300, H, wh, 380., 520.); W = [(sx*1900-20, sx*1900+20, y-30, y+30, 0, H) for sx in (-1, 1) for y in np.arange(1000, 4300, 330.)]; boxes(W, wh, 'ribs'); [mesh_obj('side', [(sx*1935, 1000, 0), (sx*1935, 4300, 0), (sx*1935, 4300, 420), (sx*1935, 1000, 420)], [(0, 1, 2, 3)], bl, False) for sx in (-1, 1)]
    for x in (-760, 760):
        for y in (1500, 2150, 2800, 3450): turned_('col', [(58, 0), (58, 9), (55, 12), (47, 13), (45, 16), (44.5, H)], cn, 72, None, (x, y, 0)); turned_('band', [(45.3, 118), (45.3, 131)], bl, 72, None, (x, y, 0))
    # the far side: a gallery on white arches in front of blue, sun in it
    boxes([(-1900, 1900, 4240, 4300, 0, H)], bl, 'far'); boxes([(-1900, 1900, 3960, 4240, 385, 425)]+[(-1900, 1900, 3960, 3966, 425, 436)], wh, 'gallery'); P = []
    for i in range(-7, 8): x = i*250; ar = [(-125, 0), (-88, 0)]+[(-88*math.cos(a), 220+88*math.sin(a)) for a in np.linspace(0, math.pi, 20)]+[(88, 0), (125, 0), (125, 386), (-125, 386)]; cut_sheet('arch', np.array(ar)+[x, 0], [], 26, [wh, wh], 1).location = (0, 3966, 0)
    tube('grail', [(-1900, 3972, 520), (1900, 3972, 520)], 2.6, ch, 12, 4); g_ = mesh_obj('gp', [(-1900, 3972, 436), (1900, 3972, 436), (1900, 3972, 516), (-1900, 3972, 516)], [(0, 1, 2, 3)], gl, False); g_.visible_shadow = False
    area('fill', (0, 2200, 860), (0, 2200, 0), 1600, 1.3e6, '#DCE8FF', 1600).visible_glossy = False
    # everybody
    c = Case(); c.bake(FR, lambda f: case(T_(f))); d = Dot(FR); d.bake(FR, lambda f: dot(T_(f))); lm = light_mat('light-all'); n = 0
    for col, y, sg, tau, v in crowd():
        X_ = lambda t, sg=sg, tau=tau, v=v: sg*v*(t-tau); vis = [abs(X_(T_(f))) < 1700 for f in FR]
        if not any(vis): continue
        ph = hash1(int(y), 3)*6; k = Case(col, '#F7F8FB' if col == '#1C55EE' else BLUE_, tag=False, name='o%d' % n, handle=1. if n % 3 else .02); k.bake(FR, lambda f, y=y, sg=sg, X_=X_, ph=ph: dict(x=X_(T_(f)), y=y+12*math.sin(T_(f)*.11+ph), yaw=-90*sg+5*math.cos(T_(f)*.11+ph), lean=1.2*math.sin(T_(f)*.7+ph)), vis); dd = Dot(FR, mat=lm, lamp=False, name='od%d' % n); dd.bake(FR, lambda f, y=y, sg=sg, X_=X_, ph=ph: dict(p=(X_(T_(f))+sg*(92+10*math.sin(T_(f)*.3+ph)), y+12*math.sin((T_(f)+5)*.11+ph), 0), sy=1.18, sx=.9, dir=-90*sg), vis); n += 1
    L_ = lambda f: lens(T_(f)); wiper(FR, L_, A-.5, floor=ZT); wiper(FR, L_, A+83.5, -1, '#24107A'); global WHERE; WHERE = dict(case=(c.root, (0, 0, 40)), dot=(d.root, (0, 0, 0)))
    Cam(cam, L_, FR); return None, lambda f: dict(bloom=.09, vig=.13, contrast=1.09, sat=1.03)

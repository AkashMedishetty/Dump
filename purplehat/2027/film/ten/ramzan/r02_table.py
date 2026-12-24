"""64-192: the lens lifts and races along the table. Water rises in glass after glass, plates slide into line, dates drop in threes, the lamps come down and stop just above; the star light climbs the blue wall as the sun sinks."""
from ten.ramzan.hall import *
A = START['r02_table']; BOUNCES = (14, 2)
el = lambda f: float(spline(f-A, [(0, 13.5), (128, 5.)])); fill_ = lambda f: float(spline(f-A, [(0, 1.5), (128, 1.2)]))
def front(t, a, b, d=.0): return 6900*in2(ramp(t, a, b))-60                                   # how far a wave has run
def when(y, a, b): return a+(b-a)*math.sqrt(clamp((y+60)/6900.))
def pose(f):
    t = f-A; y = float(spline(t, [(-3, -155.), (0, -135.), (12, -62), (28, 40), (64, 420.), (104, 880), (128, 1040), (131, 1055)])); z = float(spline(t, [(-3, 18.), (0, 19), (20, 22), (56, 17.5), (88, 19), (112, 17), (128, 14.2), (131, 13.9)])); x = float(spline(t, [(-3, -4), (0, -4.), (40, 6.5), (84, 5.), (118, 1), (128, 0), (131, 0)])); ax = float(spline(t, [(-3, 0), (10, 0), (44, -62.), (78, -40.), (112, 0), (131, 0)])); az = float(spline(t, [(-3, 6), (0, 6.), (24, 6.), (60, 20.), (100, 30), (128, 15.5), (131, 15.)])); return dict(loc=(x, y, z), at=(x+ax, y+260., az), lens=float(spline(t, [(0, 36), (40, 31), (90, 31), (128, 40), (131, 40.5)])), roll=float(spline(t, [(0, 0), (30, 4.), (66, -3.), (108, 0), (131, 0)])), fstop=5.6, focus=float(spline(t, [(0, 60), (30, 74), (128, 100)])))
def build(F):
    cam = begin(30); FR, G = hall_(F, el, lambda f: 1., fill_, lambda f: 1., lambda f: float(spline(f-A, [(0, 1.), (128, .75)])), lambda f: (.10*(f-A), .16*(f-A)), lambda f: .25); T_ = lambda f: f-A; t0, t1 = T_(FR[0]), T_(FR[-1]); y0 = pose(FR[0])['loc'][1]-40; g = np.random.default_rng(6)
    for i in range(NS):
        y = seat(i)
        if y < y0-60: continue
        w = when(y, 9, 64); pl = when(y, 24, 88); s = lambda f, w=w: (lambda t: 0. if t <= 0 else out3(t/12.)*(1+.05*math.exp(-t/6.)*math.sin(t*.9)))(T_(f)-w)
        for sd in (-1, 1):
            inst(G['glass'], (sd*GX, y, .17), 'glass', i*1.3); quiet(inst(G['thrown'], (sd*GX, y, .24), 'thrown')) if y < 2400 else None; o = inst(G['water'], (sd*GX, y, 1.22), 'water')
            if t0 < w+16: sc = lambda q: Matrix.Translation((sd*GX, y, 1.22)) @ Matrix.Diagonal((.90+.10*q, .90+.10*q, max(q, .01), 1)); bake(o, FR, [sc(s(f)) for f in FR], [s(f) > .02 for f in FR])
            o = inst(G['plate'], (sd*PX_, y, 0), 'plate'); dx, dy = g.uniform(-7, 9)*sd, g.uniform(-9, 9)
            if t0 < pl+14:
                def M(f, dx=dx, dy=dy, pl=pl, y=y, sd=sd): u = 1-back(ramp(T_(f), pl, pl+9), 1.3); return Matrix.Translation((sd*PX_+dx*u, y+dy*u, 0)) @ Matrix.Rotation(u*1.5, 4, 'Z')
                bake(o, FR, [M(f) for f in FR])
            inst(G['chair'], (sd*(HW+27+g.uniform(-2, 2)), y, 0), 'chair', (0 if sd > 0 else math.pi)+g.uniform(-.05, .05)) if y < 3000 else None
        if i % 4 == 2:
            yc = y+PITCH/2; inst(G['small'], (0, yc, .17), 'small'); dw = when(yc, 52, 108)
            for j in range(3):
                a = 2*math.pi*j/3+i; c = Vector((2.6*math.cos(a), yc+2.6*math.sin(a), .5)); o = inst(G['date'][j], c, 'date', a+1.4); d = dw+j*2.4
                if t0 < d+8:
                    def M(f, c=c, a=a, d=d, j=j): u = clamp((T_(f)-(d-7))/7.); k = T_(f)-d; b = 1.1*abs(math.sin(k*.75))*math.exp(-k/2.4) if k > 0 else 0; return Matrix.Translation(c+Vector((0, 0, 46*(1-in2(u))+b))) @ Matrix.Rotation(a+1.4+(1-u)*2.2, 4, 'Z') @ Matrix.Rotation((1-u)*(2.6+j), 4, 'X')
                    bake(o, FR, [M(f) for f in FR], [T_(f) > d-7 for f in FR])
    for n, y in enumerate(LAMP_Y):
        if y < y0-60: continue
        lw = 72+26*math.sqrt(y/6600.)+3*(n % 2); e = empty('lamp'); [inst(me, (0, 0, 0), 'lamp', 0, e) for me in G['lamp']]; bake(e, FR, [Matrix.Translation((0, y, LZ+300*(1-back(ramp(T_(f), lw, lw+17), .9)))) @ Matrix.Rotation(.02*math.sin(T_(f)*.2+n)*(1-ramp(T_(f), lw+10, lw+40)), 4, 'Y') for f in FR])
    for y in HALL_Y:
        for x in (-270, 270): e = empty('hl', (x, y, 235)); e.scale = (1.7, 1.7, 1.7); [inst(me, (0, 0, 0), 'lamp', 0, e) for me in G['lamp']]
    share_light(G); Cam(cam, pose, FR); return None, lambda f: dict(bloom=.10, vig=.14, contrast=1.05, sat=1.05)

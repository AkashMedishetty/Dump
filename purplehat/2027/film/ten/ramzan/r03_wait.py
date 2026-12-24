"""192-256: everything stops. The lens lies at the height of the rims; the last line of sun thins on 300 still surfaces and goes out. Then nothing.
256-320 (r04_now): one drum: rings run over all the water, away from us; the lamps light one after the other, down the table and up into the hall. A hand lifts the first glass."""
from ten.ramzan.hall import *
from ten.ramzan import r02_table as R2
A = START['r03_wait']; B = START['r04_now']; BOUNCES = (14, 2); TREE = True; YC = 1040.
sunk = lambda f: smooth(ramp(f-A, 2, 36)); night = lambda f: ramp(f, B+2, B+44)
def pose(f):
    t = f-A; tr = lambda *K: float(spline(t, K)); x = tr((-3, 0), (0, 0), (26, 19.4), (64, 19.8), (96, 19.8), (118, 22), (131, 27)); y = tr((-3, YC-3), (0, YC), (26, YC+36), (64, YC+41), (96, YC+41), (128, YC+42), (131, YC+42)); z = tr((-3, 14.3), (0, 14.2), (26, 21.4), (64, 20.8), (98, 20.8), (118, 26.5), (128, 74.), (131, 88)); az = tr((-3, 15.5), (0, 15.5), (26, -22.), (98, -22.), (118, 4.), (128, -40), (131, -60)); return dict(loc=(x, y, z), at=(tr((0, 0), (26, 13.), (131, 8)), y+260., az), lens=tr((0, 40), (26, 46), (92, 46), (131, 42)), roll=0., fstop=8., focus=tr((0, 100.), (26, 48.), (92, 48), (131, 60)))
TOUCH, LIFT = 294, 298                                                                       # the hand closes; the glass leaves the table
def lift_(f): t = f-LIFT; return Vector((0, 0, 0)) if t <= 0 else Vector((3.5*smooth(t/26.), -.5*smooth(t/26.), 15.*smooth(t/27.)))
def the_hand(FR, y):
    """A right hand from the right side of the table: fingers round the far side of the glass, the thumb on ours."""
    from ten.firstpaper.hands import Hand, grip, way, sleeve, REST, YOUNG
    c = np.array([GX, y, .17]); P = lambda a, z, o=.06: (c+np.array([(g_out(z)+o)*math.cos(math.radians(a)), (g_out(z)+o)*math.sin(math.radians(a)), z])); D = lambda a: (-math.cos(math.radians(a)), -math.sin(math.radians(a)), 0.)
    goals = dict(index=(P(138, 7.9), D(138)), middle=(P(142, 5.9), D(142)), ring=(P(138, 4.0), D(138)), pinky=(P(124, 2.3), D(124)), thumb=(P(-108, 7.0), D(-108)))
    root = way((-1, .05, -.02), (.10, 1., .12), (GX+11.8, y+3.2, 5.6)); g0 = dict(REST, index=(0, 28, 34, 20), middle=(0, 32, 36, 20), ring=(0, 34, 36, 20), pinky=(0, 34, 34, 18), thumb=(20, 20, 20, 25)); hold, M = grip(goals, root, g0); open_ = {k: ((v[0], v[1]*.45, v[2]*.45, v[3]*.5) if k != 'thumb' and k != 'twist' else v) for k, v in hold.items()}; open_['thumb'] = tuple(np.array(hold['thumb'])*np.array([.6, .1, .3, .4]))
    from ten.firstpaper.hands import mixp
    def pose_h(f): return mixp(open_, hold, smooth(ramp(f, TOUCH-9, TOUCH)))
    def mat(f): u = 1-out3(ramp(f, TOUCH-20, TOUCH-1)); return Matrix.Translation(lift_(f)+Vector((38*u, 5.0*min(1, u*4)*(1 if u < 1 else 1), 7*u))) @ M @ Matrix.Rotation(-.25*u, 4, 'X')
    h = Hand('host', FR, pose_h, mat); sleeve('cuff', cotton('r-cuff', '#F6F4EE', '#DCD8CE', 1.1, .85, .2), (3.7, 3.1), (5.4, 5.0), y0=-1.0, parent=h.root); return h
def build(F):
    cam = begin(40); now = max(F) > B-3; dusk_line = lambda f: float(spline(f-A, [(0, 230.), (40, -190.), (50, -330.)])); FR, G = hall_(F, lambda f: 5.-2.5*ramp(f-A, 0, 40), lambda f: 1-sunk(f), lambda f: 1.2+.25*smooth(ramp(f-A, 0, 46)), lambda f: 1., lambda f: .75*(1-sunk(f)), lambda f: (.10*(f-R2.A), .16*(f-R2.A)), lambda f: .25+.05*smooth(ramp(f-A, 0, 46))+.10*night(f), dusk_line); g = np.random.default_rng(6)
    i0 = 22; first = next(i for i in range(NS) if seat(i) > YC+41+20)
    for i in range(i0, NS):
        y = seat(i)
        for sd in (-1, 1):
            a, w = inst(G['glass'], (sd*GX, y, .17), 'glass', i*1.3), inst(G['water'], (sd*GX, y, 1.22), 'water')
            if i == first and sd > 0 and max(FR) > LIFT: tl = lambda f: Matrix.Translation(lift_(f)) @ Matrix.Translation((GX, y, 0)) @ Matrix.Rotation(-.05*math.sin(math.pi*ramp(f, LIFT, LIFT+26)), 4, 'Y'); bake(a, FR, [tl(f) @ Matrix.Translation((0, 0, .17)) for f in FR]); bake(w, FR, [tl(f) @ Matrix.Translation((0, 0, 1.22)) for f in FR])
            inst(G['plate'], (sd*PX_, y, 0), 'plate')
            if 'thrown' in G and y < 2400: quiet(inst(G['thrown'], (sd*GX, y, .24), 'thrown'))
            if y < 3600: inst(G['chair'], (sd*(HW+27), y, 0), 'chair', 0 if sd > 0 else math.pi)
        if i % 4 == 2:
            yc = y+PITCH/2; inst(G['small'], (0, yc, .17), 'small')
            for j in range(3): a = 2*math.pi*j/3+i; inst(G['date'][j], (2.6*math.cos(a), yc+2.6*math.sin(a), .5), 'date', a+1.4)
    for y in LAMP_Y:
        if y < YC-120: continue
        e = empty('lamp', (0, y, LZ)); [inst(me, (0, 0, 0), 'lamp', 0, e) for me in G['lamp']]
        if now and y < 4200: shine((0, y, LZ+1.), FR, lambda f, y=y: 190000.*smooth(ramp(f, on_at(y), on_at(y)+4)))
    for y in HALL_Y:
        for x in (-270, 270):
            e = empty('hl', (x, y, 235)); e.scale = (1.7, 1.7, 1.7); [inst(me, (0, 0, 0), 'lamp', 0, e) for me in G['lamp']]
            if now and y > YC-400: shine((x, y, 238), FR, lambda f, y=y: 2600000.*smooth(ramp(f, on_at(y), on_at(y)+4)), 8.)
    if max(FR) > TOUCH-20: the_hand(FR, seat(first))
    share_light(G); Cam(cam, pose, FR); return None, lambda f: dict(bloom=.10+.06*night(f), vig=.14, contrast=1.05, sat=1.05)

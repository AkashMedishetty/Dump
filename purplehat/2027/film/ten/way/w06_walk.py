"""330-396: walkway. Up through the water into the aisle of an exhibition: a blue carpet, a glass roof with the sun in it, and four letters taller than anybody: M I C E. The lens goes round them like a person who has somewhere to be."""
from ten.way.things import *
from ten.way.w04_hall import carpet
from room.kit import oak
A = START['w06_walk']; BOUNCES = (4, 2); Y = lambda t: float(spline(t, [(-3, -560.), (0, -260.), (12, 640.), (24, 1620.), (36, 2600.), (48, 3580.), (58, 4480.), (69, 5600.)])); LET = (('M', -390, 1150, 'Meetings'), ('I', 250, 2130, 'Incentives'), ('C', -370, 3110, 'Conferences'), ('E', 350, 4090, 'Exhibitions'))
def giant_chair(loc, yaw, k, mat, seat):
    """An ordinary wooden chair, k times as large as it should be."""
    r = empty('chair', loc); r.rotation_euler = (0, 0, yaw); r.scale = (k, k, k); 
    for x, y, h in ((-20, -19, 44), (20, -19, 44), (-19, 20, 92), (19, 20, 92)): tube('leg', [(x*1.12, y*1.1, 0), (x, y, 44)]+([(x, y+7, h)] if h > 50 else []), 1.7, mat, 20, 5, r)
    slab(rounded(46, 45, 6), 43, 47, 1.6, seat, 'seat', r).location = (0, -22.5, 0); [tube('bar', [(-19, 20+(z-44)/48*7, z), (0, 22.5+(z-44)/48*7, z), (19, 20+(z-44)/48*7, z)], 1.5 if z < 88 else 2.6, mat, 16, 4, r) for z in (60, 74, 89)]; [tube('str', [(a*1.05, b*1.05, 20), (c*1.05, d*1.05, 20)], 1.1, mat, 12, 3, r) for a, b, c, d in ((-20, -19, -19, 20), (20, -19, 19, 20), (-20, 0, 20, 0))]; return r
XK = [(-3, 0.), (8, 70.), (19, 125.), (31, -120.), (43, 125.), (55, -90.), (64, 0.), (69, 0.)]
def path_():
    """The carpet winds between the letters, just as the lens does."""
    ys = np.arange(-1500, 6600, 40.); T = np.array([Y(t) for t in np.arange(-3, 70)]); xs = np.interp(ys, T, [float(spline(t, XK)) for t in np.arange(-3, 70)]); P = np.stack([xs, ys], 1); cp = carpet('y-carp6', half=95., rim=(-2., -1.)); w = principled('y-line6', '#F4F6FB', rough=.9, spec=.06); a = ribbon('path', P, 190., cp, 1.2); [ribbon('ln', P, 6., w, 1.35, None, o) for o in (-80, 80)]
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(20); s_ = daylight(az=226, el=50, power=5.0, hex_='#FFEBD0', angle=.6); sky(((-.5, '#DCE8FF'), (0, '#CFE0FF'), (.3, '#6CA2FF'), (.8, '#1F5BEA')), Vector(s_['dir']), .95, .75, '#FFF1D8', (4., 40.), (.2, 2.)); E_ = 6600.
    fl, k = fresh('y-terr', '#EEF1F7', rough=.10, spec=.5, coat=.3, coat_rough=.05)
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeNewGeometry').outputs['Position']; K_(mix_(rng(noise(P, .35, 3, .6), .60, .66, 0, 1, True), mix_(rng(noise(P, .006, 4, .5), .3, .7, 0, 1), '#F0F3F9', '#DDE4F1'), '#9FB6E6'), b.inputs['Base Color']); K_(rng(noise(P, .02, 4, .6), .3, .7, .07, .2), b.inputs['Roughness'])
    quad(-3000, 3000, -1500, E_, 0, fl); path_(); wh = coat('y-stand', '#F7F9FC', .38, .05, spec=.45); bl = coat('y-standb', PATH, .40, .05, spec=.4); wd = oak('y-oak6', '#B47C44', '#87572B', 0, .35); ink = coat('y-ink6', '#24107A', .3, .05); gl = principled('y-glass6', '#CFE2FF', rough=.05, spec=.6)
    # stands: thick walls, floors, roofs, desks; no two alike
    g = np.random.default_rng(6); y = -1300; i = 0; Wb, Wl, Ws = [], [], []
    while y < E_-300:
        for sx in (-1, 1):
            L_ = g.uniform(560, 900); h = g.uniform(330, 560); X = lambda a, b: (min(sx*a, sx*b), max(sx*a, sx*b)); a, b = (Wb, Wl) if (i+(sx > 0)) % 2 else (Wl, Wb); o = g.uniform(0, 120); a += [(*X(1080, 1100), y+o, y+o+L_, 0, h), (*X(730, 1100), y+o+L_-16, y+o+L_, 0, h)]; Ws += [(*X(724, 1100), y+o, y+o+L_, 0, 9)]; b += [(*X(770, 860), y+o+120, y+o+L_*.62, 9, 108), (*X(762, 868), y+o+112, y+o+L_*.62+8, 108, 114)]
            if i % 2: a += [(*X(730, 1100), y+o, y+o+L_, h, h+26)]
            else: Ws += [(*X(860+j*52, 870+j*52), y+o+L_-60, y+o+L_-20, 9, h-40-j*20) for j in range(4)]
        y += 960; i += 1
    boxes(Wb, bl, 'blue'); boxes(Wl, wh, 'white'); boxes(Ws, wd, 'wood')
    # the four letters, 330 high, each beside the path; its word hangs over the path on a banner
    SZ = 330./advance('H', 1.)*0+470.; fc = carpet('y-letb', PATH) if False else None
    for j, (ch, x, y, w) in enumerate(LET):
        m1 = (bl, wh)[j % 2]; q = solid(ch, 900., m1, 70., 8.)[0]; o = q[1]; o.rotation_euler = (math.pi/2, 0, 0); o.location = (x-q[3]/2, y, 12.); rbox('plinth', q[3]+50, 230, 12, 3, wd, loc=(x, y, 6))
        yb = y+60; rbox('ban', 640, 5, 160, 2, (wh, bl)[1-j % 2], loc=((90, -90)[j % 2], yb, 800)); t = text(w, 84/TYPE_K, wh if j % 2 == 0 else ink, ((90, -90)[j % 2], yb-3, 774), (math.pi/2, 0, 0), 'AnekLatin-ExpandedSemiBold', .3); t.data.align_y = 'TOP_BASELINE'; [tube('wire', [((90, -90)[j % 2]+sx*250, yb, 870), ((90, -90)[j % 2]+sx*250, yb, 1150)], 1.1, chrome(), 8, 2) for sx in (-1, 1)]
    giant_chair((-560, 2130, 0), .5, 3.6, wd, bl); giant_chair((620, 3110, 0), -.45, 3.6, wh, bl)
    # a wall of lamps
    bu, so = emission('y-bulb6', '#FFD79A', 9.), brass(); a = ball('bulb', 10, bu, (0, 0, -99), 20); c = lathe('sock', [(0, 0), (4, 0), (4.5, 8), (0, 9)], so, 16); c.location = (0, 0, -99)
    for r in range(9):
        for k_ in range(12):
            for me, dx in ((a.data, 0), (c.data, 14)): o = link(bpy.data.objects.new('b', me)); o.location = (1075-14+dx-4, 1540+k_*46, 60+r*46); o.rotation_euler = (0, -math.pi/2, 0); o.visible_diffuse = False
    rbox('lampw', 10, 580, 440, 3, ink, loc=(1086, 1540+253, 245))
    for y, r in ((2620, 250), (4600, 290)): o = turned_('halo', [(r-7, 0), (r+7, 0), (r+7, 12), (r-7, 12), (r-7, 0)], emission('y-halo', '#FFF6E8', 5.), 96, None, (0, y, 940)); o.visible_diffuse = False; [tube('w', [(r*math.cos(e), y+r*math.sin(e), 952), (r*math.cos(e), y+r*math.sin(e), 1150)], .9, chrome(), 8, 2) for e in (.5, 2.6, 4.7)]
    # roof: white beams across, glass bars along; daylight falls through
    boxes([(-1500, 1500, y-14, y+14, 1150, 1230) for y in range(-1400, 9000, 520)]+[(x-9, x+9, -1500, 9000, 1235, 1262) for x in range(-1500, 1501, 300)], wh, 'roof'); [mesh_obj('side', [(sx*1500, -1500, 0), (sx*1500, 9000, 0), (sx*1500, 9000, 1240), (sx*1500, -1500, 1240)], [(0, 1, 2, 3)], wh, False) for sx in (-1, 1)]; mesh_obj('endw', [(-1500, E_, 0), (1500, E_, 0), (1500, E_, 1240), (-1500, E_, 1240)], [(0, 1, 2, 3)], bl, False)
    t = text('Hall 3', 520, wh, (-40, E_-6, 330), (math.pi/2, 0, 0), 'AnekLatin-ExpandedExtraBold', 4.); t.data.align_y = 'TOP_BASELINE'; ar = mesh_obj('ar', [(x*1.5, 0, z*1.5) for x, z in ((-26, -165), (26, -165), (26, 60), (108, -22), (145, 15), (0, 160), (-145, 15), (-108, -22), (-26, 60))], [(0, 1, 2, 8), (2, 3, 4, 5), (2, 5, 8), (8, 5, 6, 7)], wh, False); ar.location = (0, E_-8, 965)
    haze(2500, 14000, '#E3EDFF', 1., .55)
    hop = lambda t: 3.2*abs(math.sin(math.pi*t/11.))*ramp(t, 4, 12)
    def fn(f):
        t = T_(f); x = float(spline(t, XK)); y = Y(t); v = float(spline(t+4, XK))-x; e = smooth(ramp(t, 55, 64)); z = float(spline(t, [(-3, -20.), (0, 30.), (5, 118.), (54, 128.), (60, 92.), (66, 34.), (69, 24.)]))+hop(t)*(1-e); return dict(loc=(x, y, z), at=(x*.25+v*3.2, y+mix(900., 60., e), mix(250., -10., e)+hop(t)*(1-e)), roll=float(-.09*v), lens=float(spline(t, [(-3, 17.), (8, 20.), (55, 20.), (69, 22.)])), fstop=11., focus=mix(700., 60., e))
    Cam(cam, fn, FR)
    def each(f): bpy.context.scene.render.motion_blur_shutter = .5-.32*min(ramp(T_(f), 5, 10), 1-ramp(T_(f), 50, 56))          # the four letters stay sharp enough to read
    return each, lambda f: dict(bloom=.10, vig=.13, contrast=1.09, sat=1.04, ev=.5*(1-ramp(T_(f), 0, 6)))

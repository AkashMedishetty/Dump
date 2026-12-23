"""198-270: appear. The lens falls back over a floor of tiles, and behind it, piece after piece, a page stands up as big as a wall: map, picture, headline, buttons, the bar on top."""
from ten.app.things import *
A = START['p04_appear']; BOUNCES = (6, 2)
def hinge(o, FR, T_, x, y, t0, z=0., T=9., s=1.5, w=0.):
    """Lies in the floor, swings up on its foot and rocks. The thing is modelled lying, foot at y = 0."""
    M = []
    for f in FR: u = clamp((T_(f)-t0)/T); a = 90*back(u, s); M.append(Matrix.Translation((x, y, z-.4*(1-u))) @ Matrix.Rotation(math.radians(a), 4, 'X') @ Matrix.Rotation(math.radians(w), 4, 'Z'))
    bake(o, FR, M)
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(28); s_ = daylight(az=222, el=33, power=5.6, hex_='#FFE4BE', angle=.5); gobo(s_, (0, 0, 120), 420, (3, 4), (105., 105.), 6., 40, 15, 80, (30, 0), 0)
    wh, bl, ink = white_(), blue_(), ink_(); milk = principled('a-milk', '#FFFFFF', rough=.35, spec=.4, coat=.3, emit=.10)
    # the floor: big blue tiles with a joint
    me = slab_('t', sq(39.2, r=5., n=6), -4., 0, blue_('a-ftile', '#1F5BEA', .30), .7, None, 3).data; bpy.data.objects.remove(bpy.data.objects['t'])
    for i in range(-9, 10):
        for j in range(-16, 9): o = link(bpy.data.objects.new('ft', me)); o.location = (i*40, j*40, -.03*hash1(i, j)*0)
    mesh_obj('back', [(-1500, 260, -10), (1500, 260, -10), (1500, 260, 1600), (-1500, 260, 1600)], [(0, 1, 2, 3)], floor_blue('a-back', '#1F5BEA', .5), False); plane_('under', -900, 900, -900, 900, principled('a-under', '#0E2F9E', rough=.8), -3.4)
    # the wall behind: the page itself
    PW, PH = 214., 330.
    pg = empty('page'); slab_('sheet', sq(PW, PH, 16.)+[0, PH/2], 0, 9., wh, 1.6, pg); hinge(pg, FR, T_, 0, 60, -2, T=11, s=.7)
    # the picture: a sun over ridges, cut from thick boards
    pic = empty('pic'); w, h = 178., 114.; slab_('frame', sq(w, h, 12.)+[0, h/2], 0, 5., blue_('a-pic', '#2A66F2', .3), 1.2, pic); g = np.random.default_rng(4)
    for k, (amp, y0, col) in enumerate(((15., 62., '#7FA8FF'), (12., 43., '#1C55EE'), (9., 25., '#123FC0'))):
        X = np.linspace(-w/2+.4*k, w/2-.4*k, 60); Y = y0+amp*(np.sin(X*.035+k*2.1)+.45*np.sin(X*.083+k)); P = np.vstack([[(-w/2+12, .3), (w/2-12, .3), (w/2-3.5, 3.8), (w/2-.3, 12)], np.c_[X, Y][::-1], [(-w/2+.3, 12), (-w/2+3.5, 3.8)]]); slab_('ridge', P, 5.+5*k, 10.+5*k, white_('a-ridge%d' % k, col), .5, pic, 3)
    sn = turned_('sun', [(0, 0), (21, 0), (21.6, .6), (21.6, 4.), (20.6, 5.), (0, 5.)], milk, 90, pic, (34, 82, 5.)); hinge(pic, FR, T_, 0, 44, 6, 181., T=10, s=1.2)
    # the headline, letter by letter, out of the floor
    for li, (s, y, z, sz, t0) in enumerate((("See you in", 38., 146., 31.5, 13.), ("Hyderabad.", 38., 114.5, 31.5, 19.))):
        for k, (ch, o, x, w_) in enumerate(solid(s, sz, ink, 4., .45)):
            M = []
            for f in FR: u = clamp((T_(f)-t0-k*.8)/8.); v = back(u, 1.5); M.append(Matrix.Translation((-88.+x-w_/2, y+4., -34.+(z+34.)*v)) @ Matrix.Rotation(math.radians(90*min(v, 1.06)), 4, 'X'))
            bake(o, FR, M)
    # the map with its pin, and two buttons
    mp = empty('map'); mw, mh = 84., 92.; slab_('land', sq(mw, mh, 11.)+[0, mh/2], 0, 5., white_('a-land', '#E9EEF9'), 1.1, mp); road = white_('a-road', '#FFFFFF')
    for P in (((-41, 60), (-18, 52), (6, 62), (41, 50)), ((-16, 1), (-14, 30), (-20, 58), (-12, 91)), ((18, 1), (14, 34), (24, 60), (20, 91)), ((-41, 26), (-10, 30), (20, 22), (41, 28))): Q = bez(*[(x, y, 5.1) for x, y in P], n=16); o = tube('road', Q, 2.5, road, 10, 1, mp); o.scale = (1, 1, .5); o.location = (0, 0, 2.5)
    R_ = bez((-41, 82, 0), (-10, 74, 0), (8, 40, 0), (41, 8, 0), n=20)[:, :2]; ribbon('river', R_, 8., bl, 5.1, mp); pin = empty('pin', (0, 0, 0), mp); pin.location = (15, 48, 5.); br = brass('a-brass', '#E6B457', .12); turned_('stem', [(0, 0), (.9, 1.5), (.9, 15), (0, 15)], br, 24, pin); ball('head', 7., blue_('a-pin', '#1C55EE', .1), (0, 0, 19), 48, pin)
    hinge(mp, FR, T_, 47., 34, 11, 6., T=9, s=1.6)
    for s, y, t0, m, m2 in (('Register', 68., 25, bl, milk), ('Programme', 38., 28, wh, ink)):
        b_ = empty('btn'); slab_('b', sq(82, 25, 12.4, 14)+[0, 12.5], 0, 7., m, 1.6, b_); letters3(s, 11.6, m2, 6.9, 8.2, b_, .2, 'AnekLatin-ExpandedSemiBold', (0, 12.9)); hinge(b_, FR, T_, -47., 34, t0, y, T=8, s=2.)
    ap = glass_tile('app', 25.); hinge(ap, FR, T_, -73., 20., 6, 13.6, T=10, s=2.0)
    # bar on top
    bar = empty('bar'); slab_('bar', sq(196, 20, 9.9, 10)+[0, 10], 0, 5., bl, 1.2, bar)
    for V, F_, kind in flat_mark(20., -78., 10.): mesh_obj('mark', [(x, y, 5.06) for x, y in V], [tuple(q) for q in F_], milk, False, bar)
    for i, s in enumerate(('Speakers', 'Venue', 'Stay')): text(s, 6.6/TYPE_K, milk, (6+36*i, 10.2, 5.06), (0, 0, 0), 'AnekLatin-ExpandedMedium', 0., 'CENTER', bar)
    hinge(bar, FR, T_, 0, 44, 16, 301., T=10, s=1.2)
    global WHERE; WHERE = dict(app=(ap, (0, 0, 5)))
    area('low', (120, -420, 60), (0, 0, 150), 200, 5.5e5, '#BFD2FF'); area('strip', (-300, -160, 260), (0, 0, 150), 60, 7e5, '#FFFFFF', 400)
    pc = path_cam([(-4, (-73.5, 12., 86.), (-73., 21., 10.), 0., 36, 8.), (4, (-72., -26., 74.), (-66., 26., 16.), 4., 30, 8.), (16, (-62., -170., 70.), (-6., 40., 92.), 7., 23, 8.), (30, (-44., -318., 92.), (0., 40., 106.), 3., 25, 8.), (48, (30., -362., 116.), (0., 40., 106.), -2., 26, 8.), (60, (20., -350., 106.), (-10., 40., 96.), -2., 28, 8.), (75, (-71., -62., 30.), (-73., 16., 26.), 0., 34, 8.)])
    Cam(cam, lambda f: pc(T_(f)), FR); return None, lambda f: dict(bloom=.08, vig=.13, contrast=1.09, sat=1.02)

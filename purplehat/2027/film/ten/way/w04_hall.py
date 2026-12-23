"""198-264: hallway. The tunnel is a hotel corridor: blue carpet, white doors, brass numbers, lamps. All of it turns once round the lens, with everything that stands on its floor. At the end a door bursts open: sun."""
from ten.way.things import *
from room.kit import oak
A = START['w04_hall']; BOUNCES = (4, 3); TREE = True; W2, H_, L_ = 118., 268., 7000.; PIT = 620.; OPEN = 52; Y = lambda t: float(spline(t, [(-3, -420.), (0, 0.), (30, 2800.), (52, 4950.), (60, 5850.), (69, 7300.)]))
def carpet(name='y-carp', hex_='#1C55EE', edge='#F4F6FB', half=78., rim=(64., 69.)):
    """Woven runner: a thin white line near each edge; tufts."""
    m, k = fresh(name, hex_, rough=.95, spec=.06, sheen=.5, sheen_tint='#6F9BFF')
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; sp = N('ShaderNodeSeparateXYZ'); K_(P, sp.inputs[0]); x = M('ABSOLUTE', sp.outputs[0]); ln = M('MULTIPLY', M('GREATER_THAN', x, rim[0]), M('LESS_THAN', x, rim[1])); tf = noise(P, 2.2, 3, .7); sh = noise(P, .03, 4, .55); c = mix_(rng(M('ADD', M('MULTIPLY', tf, .5), M('MULTIPLY', sh, .5)), .36, .66, 0, 1, True), '#1746D0', '#2A68F6') if hex_ == PATH else hex_; K_(mix_(ln, c, edge), b.inputs['Base Color']); K_(bump(tf, .5, .5), b.inputs['Normal']); return m
def suitcase(loc, yaw, w, d, h, mat, parent=None):
    r = empty('case', loc, parent); r.rotation_euler = (0, 0, yaw); rbox('shell', w, d, h, 5, mat, loc=(0, 0, h/2+5), parent=r); dk = principled('y-trim', '#1A1540', rough=.4); [rbox('rib', 1.2, d+.8, h-10, .5, mat, loc=(x, 0, h/2+5), parent=r) for x in np.linspace(-w*.34, w*.34, 6)]; rbox('zip', w+.5, 1.2, h+.5, .5, dk, loc=(0, 0, h/2+5), parent=r); tube('hand', [(-9, 0, h+5), (-9, 0, h+34), (9, 0, h+34), (9, 0, h+5)], .9, chrome(), 12, 4, r); [ball('wheel', 2.8, dk, (x, y, 2.8), 16, r) for x in (-w*.38, w*.38) for y in (-d*.3, d*.3)]; return r
def trolley(loc, yaw):
    """The bell cart: brass hoops on a carpeted deck, two blue cases and a white one."""
    r = empty('trolley', loc); r.rotation_euler = (0, 0, yaw); br = brass(); rbox('deck', 58, 104, 7, 2.5, coat('y-deck', PATH, .5, .05), loc=(0, 0, 24), parent=r); rbox('rim', 60, 106, 3, 1.4, br, loc=(0, 0, 22), parent=r)
    for sx in (-1, 1): tube('hoop', bez((sx*26, -48, 27), (sx*26, -48, 120), (sx*24, -40, 158), (sx*14, -20, 176), (0, 0, 182), n=10), 1.7, br, 16, 4, r); tube('hoop', bez((sx*26, 48, 27), (sx*26, 48, 120), (sx*24, 40, 158), (sx*14, 20, 176), (0, 0, 182), n=10), 1.7, br, 16, 4, r)
    ball('knob', 4.5, br, (0, 0, 184), 32, r); [turned_('wheel', [(0, -2), (9, -2), (10, 0), (9, 2), (0, 2)], rubber(), 32, r, (sx*22, sy*42, 10), 'x') for sx in (-1, 1) for sy in (-1, 1)]; bl, wh = coat('y-case', '#1746D8', .35, .05, spec=.5), coat('y-casew', '#F4F6FB', .3, .05, spec=.5)
    suitcase((0, -26, 23), .1, 44, 26, 66, bl, r); suitcase((2, 8, 23), -.08, 42, 24, 58, wh, r); suitcase((-2, 36, 23), .05, 40, 22, 52, bl, r); return r
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(18); world('#BFD6FF', None, .30); wall = paper('y-hwall', '#1F5BEA', '#1A50D6', scale=.12); wh = coat('y-panel', '#F6F7FA', .42, .05, spec=.4); br = brass(); ok_ = oak('y-oak', '#A8743F', '#7A4C26', 1, .30)
    quad(-W2, W2, -1200, L_, 0, ok_); quad(-78, 78, -1200, L_, 1.1, carpet()); quad(-W2, W2, L_, -1200, H_, principled('y-ceil', '#C9DAFF', rough=.8, emit=.20, emit_hex='#BFD4FF')); [mesh_obj('wall', [(sx*W2, -1200, 0), (sx*W2, L_, 0), (sx*W2, L_, H_), (sx*W2, -1200, H_)], [(0, 1, 2, 3)], wall, False) for sx in (-1, 1)]
    B = [(min(sx*W2, sx*(W2-1.6)), max(sx*W2, sx*(W2-1.6)), -1200, L_, 0, 88) for sx in (-1, 1)]+[(min(sx*W2, sx*(W2-3.4)), max(sx*W2, sx*(W2-3.4)), -1200, L_, z0, z1) for sx in (-1, 1) for z0, z1 in ((0, 15), (86, 91), (H_-9, H_))]; boxes(B, wh, 'rail'); no = 401
    ys = np.arange(-900, L_-200, PIT); D_, K1, S_ = [], [], []; dm = coat('y-door', '#FAFBFD', .30, .05, spec=.45); sc = emission('y-shade', '#FFD79A', 5.); num = brass('y-num', '#C98F3A', .3)
    lines = []
    for y in ys:                                                                          # panels under the rail, doors, lamps between them
        for sx in (-1, 1):
            X = lambda d0, d1: (min(sx*(W2-d0), sx*(W2-d1)), max(sx*(W2-d0), sx*(W2-d1))); y0 = y+(PIT/2 if sx > 0 else 0); K1 += [(*X(0, 5.5), y0-56, y0-47, 0, 222), (*X(0, 5.5), y0+47, y0+56, 0, 222), (*X(0, 5.5), y0-56, y0+56, 213, 224)]; D_ += [(*X(0, 2.4), y0-47, y0+47, 1, 213)]; D_ += [(*X(2.4, 3.6), y0-34, y0+34, z0, z1) for z0, z1 in ((20, 92), (112, 196))]
            h = empty('h', (sx*(W2-2.4), y0-sx*-36, 100)); tube('lever', [(0, 0, 0), (-sx*5.5, 0, 0), (-sx*5.5, -sx*13, 0)], 1.1, br, 12, 4, h); t = text(str(no), 13/TYPE_K, num, (sx*(W2-2.0), y0, 170), (math.pi/2, 0, -sx*math.pi/2), 'AnekLatin-ExpandedExtraBold', .5); t.location.x = sx*(W2-4.2); no += 1
            for dy in (-155, 155):
                yy = y0+dy; S_.append((*X(5, 6), yy-6, yy+6, 150, 178)); K1 += [(*X(1.6, 2.8), yy-62, yy+62, z, z+2.2) for z in (22, 74)]+[(*X(1.6, 2.8), yy+a-1.1, yy+a+1.1, 22, 76) for a in (-62, 62)]
                q = empty('sc', (sx*(W2-9), yy, 0)); lathe('shade', [(6.6, 152), (8.2, 178), (7.9, 178), (6.3, 152)], sc, 24, q).visible_diffuse = False; tube('arm', [(sx*9, 0, 148), (0, 0, 144), (0, 0, 153)], 1., br, 12, 4, q); lathe('plate', [(0, 0), (4, 0), (4, 1), (0, 1.2)], br, 24, q, (sx*8.6, 0, 148)).rotation_euler = (0, -sx*math.pi/2, 0)
    sp_ = emission('y-spot', '#FFF6E6', 1.3); [(setattr(o, 'visible_diffuse', False)) for o in [boxes([(-7+0, 7, y-7, y+7, H_-1.6, H_-1) for y in np.arange(-900, L_-100, 310)], sp_, 'spots')]]; boxes([(-13, 13, y-13, y+13, H_-1., H_-.4) for y in np.arange(-900, L_-100, 310)], br, 'spotr'); boxes(K1, wh, 'frames'); boxes(D_, dm, 'doors'); lt = boxes([(sx*(W2-16)-3, sx*(W2-16)+3, -1200, L_, H_-3, H_-2) for sx in (-1, 1)], emission('y-cove', '#FFF0D4', 2.6), 'cove'); lt.visible_diffuse = False
    y_ = Y(T_(FR[len(FR)//2]))
    for y in np.arange(-600, L_, 700):
        if -900 < y-y_ < 5200: a = area('ceil', (0, y, H_-6), (0, y, 0), 200, 4.6e5, '#FFF2E0', 640); a.visible_glossy = False
    for y in ys:
        for sx in (-1, 1):
            for dy in (-155, 155):
                yy = y+(PIT/2 if sx > 0 else 0)+dy
                if -300 < yy-y_ < 2600: a = area('glow', (sx*(W2-14), yy, 180), (sx*W2, yy, 235), 12, 3.2e4, '#FFC47A'); a.visible_glossy = False
    trolley((-74, 2750, 0), .06); suitcase((86, 1720, 0), .3, 44, 26, 66, coat('y-case', '#1746D8', .35, .05, spec=.5)); suitcase((84, 4100, 0), -.2, 42, 24, 58, coat('y-casew', '#F4F6FB', .3, .05, spec=.5)); suitcase((94, 4040, 0), .4, 36, 20, 50, coat('y-case', '#1746D8', .35, .05, spec=.5))
    # the end: two leaves, and all the light there is behind them
    sw = lambda f: 108*back(ramp(T_(f), OPEN, OPEN+9), .8); boxes([(-W2, -92, L_-4, L_+10, 0, H_), (92, W2, L_-4, L_+10, 0, H_), (-92, 92, L_-4, L_+10, 232, H_)], wh, 'jamb')
    for sx in (-1, 1): g = empty('leaf'); boxes([(min(0, -sx*91), max(0, -sx*91), -2.5, 2.5, 1, 231)], dm, 'leaf', g); boxes([(min(-sx*14, -sx*77), max(-sx*14, -sx*77), -4, 4, z0, z1) for z0, z1 in ((22, 96), (116, 214))], dm, 'leafp', g); tube('bar', [(-sx*82, -8, 86), (-sx*82, -8, 142)], 1.6, br, 16, 4, g); bake(g, FR, [Matrix.Translation((sx*92, L_, 0)) @ Matrix.Rotation(math.radians(-sx*sw(f)), 4, 'Z') for f in FR])
    gap = glow('y-gap', '#FFF3DC', FR, lambda f: 3.+9.*ramp(T_(f), OPEN, OPEN+6)); mesh_obj('day', [(-1500, L_+420, -300), (1500, L_+420, -300), (1500, L_+420, 900), (-1500, L_+420, 900)], [(0, 1, 2, 3)], gap, False).visible_diffuse = False; a = area('sun', (0, L_+160, 190), (0, L_-900, 60), 180, 1., '#FFE9C8', 220); a.visible_glossy = False; bake_value(a.data, 'energy', FR, [1.+4.5e6*ramp(T_(f), OPEN, OPEN+7) for f in FR])
    def fn(f):
        t = T_(f); y = Y(t); return dict(loc=(3*math.sin(t*.12), y, 128), at=(0, y+1500, 131), roll=360*smooth(ramp(t, 0, 50)), lens=float(spline(t, [(-3, 15.), (6, 19.), (56, 20.), (69, 22.)])), fstop=11., focus=700.)
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.12+.3*in2(ramp(T_(f), OPEN, 64)), thr=1.1, vig=.15*(1-ramp(T_(f), 54, 62)), contrast=1.08, sat=1.02, ev=.12+1.7*in3(ramp(T_(f), 55, 65.5)))

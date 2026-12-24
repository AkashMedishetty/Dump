"""342-414: approach. The plate's ring is a ring in the floor of a long white foyer. From it a blue line draws itself ahead of us, under the sign, round two corners, to a blue door; it slides open, and behind it are the stairs of the next scene."""
from ten.app.things import *
A = START['p06_approach']; BOUNCES = (5, 3); HW = 190.; H_ = 340.; RR = 47.; L1, L2, L3 = 700., 640., 640.; TC = 120.
def way_pts():
    """The middle of the way: up, round to the right, round to the left."""
    P = [(0, 0)]; a = np.linspace(0, math.pi/2, 24); P += [(TC-TC*math.cos(b), L1-TC+TC*math.sin(b)) for b in a]; P += [(L2-TC+TC*math.sin(b), L1+TC-TC*math.cos(b)) for b in a]; P += [(L2, L1+L3)]; return along(np.array(P, float), 4.)
U_END = L1+L2+L3-4*TC+math.pi*TC
def build(F):
    bpy.context.scene.render.motion_blur_shutter = .20
    FR = list(F); T_ = lambda f: f-A; cam = begin(26); s_ = daylight(az=212, el=61, power=5.2, hex_='#FFE8CC', sky_hex='#8FB4FF', sky=.75, angle=.5); P, U = way_pts(); at = lambda s: np.array([np.interp(s, U, P[:, i]) for i in (0, 1)])
    fl = principled('a-stone', '#F1F2F4', rough=.16, coat=.6, coat_rough=.05, spec=.5); wh = principled('a-wallp', '#F6F6F4', rough=.6, spec=.2); bl = blue_('a-panel', '#1C55EE', .3); plane_('floor', -900, L2+900, -700, L1+L3+900, fl)
    def wall(name, x0, y0, x1, y1, m, z1=H_): return mesh_obj(name, [(x0, y0, 0), (x1, y1, 0), (x1, y1, z1), (x0, y0, z1)], [(0, 1, 2, 3)], m, False)
    y1, y2, x1, x2 = L1-HW, L1+HW, L2-HW, L2+HW
    # walls of the three legs; at the ends of the first and the second a blue one, so that the turn is seen from far
    wall('a', -HW, -700, -HW, y2, wh); wall('b', HW, -700, HW, y1, wh); wall('c', -HW, y2, x1, y2, bl); wall('d', HW, y1, x2, y1, wh); wall('e', x2, y1, x2, L1+L3, bl); wall('g', x1, y2, x1, L1+L3, wh)
    # beams instead of a ceiling: they cut the sun into bars
    V, Fc = [], []
    def box(x0, x1, y0, y1, z0, z1): b = len(V); V.extend([(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]); Fc.extend([tuple(b+i for i in q) for q in ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))])
    for y in np.arange(-660, L1+HW-20, 62.): box(-HW, HW, y, y+13, H_-34, H_)
    for x in np.arange(HW+30, L2+HW, 62.): box(x, x+13, y1, y2, H_-34, H_)
    for y in np.arange(y2+40, L1+L3, 62.): box(x1, x2, y, y+13, H_-34, H_)
    # fins along the walls
    for y in np.arange(-640, y1-20, 124.): box(-HW, -HW+11, y, y+7, 0, H_-34); box(HW-11, HW, y, y+7, 0, H_-34)
    for x in np.arange(HW+60, x2-60, 124.): box(x, x+7, y1, y1+11, 0, H_-34)
    for y in np.arange(y2+60, L1+L3-30, 124.): box(x1, x1+11, y, y+7, 0, H_-34)
    mesh_obj('beams', V, Fc, wh, False)
    # the rings
    s0 = 0.; pos = lambda t: 1.*np.interp(t, *SP) ; n = 1+int((U[-1]-200)/312)
    m = 64; a = np.linspace(0, 2*math.pi, m, endpoint=False); ci = lambda r: np.stack([np.cos(a), np.sin(a)], 1)*r
    def rs(r): q = 3.4; c, s_n = np.cos(a), np.sin(a); k = (np.abs(c)**q+np.abs(s_n)**q)**(-1/q); return np.stack([c, s_n], 1)*(r*k*.94)[:, None]
    def ring_(w, r0=RR, r1=RR-13.): return np.vstack([np.c_[(rs(r)*w+ci(r)*(1-w)), np.full(m, z)] for r, z in ((r0, 0), (r0, 1.4), (r0-.8, 2.0), (r1+.8, 2.0), (r1, 1.4), (r1, 0))])
    Q = [(k*m+i, k*m+(i+1) % m, (k+1)*m+(i+1) % m, (k+1)*m+i) for k in range(5) for i in range(m)]
    for i in range(n):
        s = i*312.; p = at(s); t0 = float(np.interp(s-260, [pos(t) for t in np.arange(-4, 80, .5)], np.arange(-4, 80, .5))) if i else -9.; mt = principled('a-ring%d' % i, '#1C55EE', rough=.25, coat=.8, coat_rough=.04, emit=.01, emit_hex='#2257F5'); e = nodes(mt).inputs['Emission Strength']; bake_value(mt.node_tree, e.path_from_id('default_value'), FR, [(.34*back(ramp(T_(f), t0, t0+4), 3.)+.8*math.exp(-max(T_(f)-t0, 0)/4.)*(T_(f) > t0)) for f in FR])
        o = mesh_obj('ring', ring_(0), Q, mt, True); o.location = (p[0], p[1], .1)
        if i == 0: shape_anim(o, FR, [ring_(0) for f in FR])
        else: bake(o, FR, [Matrix.Translation((p[0], p[1], .1-2.05*(1-back(ramp(T_(f), t0-1, t0+4), 2.)))) for f in FR])
    # the line: it runs ahead of the lens
    hd_ = lambda t: float(np.interp(pos(t)+mix(60., 420., smooth(ramp(t, 1, 14))), (0, U[-1]), (0, U[-1]))); lm = principled('a-line', '#1C55EE', rough=.22, coat=.8, coat_rough=.04, emit=.30, emit_hex='#2257F5'); Line('line', np.c_[P, np.full(len(P), .15)], 11., lm, FR, lambda f: max(hd_(T_(f)), RR+8), lambda f: RR-4., flat=.10, seg=12, step=6.)
    # a hanging sign before the first corner
    sg = empty('sign', (0, L1-90, 212)); slab_('board', sq(292, 78, 20.), 0, 7, bl, 1.5, sg); milk = principled('a-milk', '#FFFFFF', rough=.35, spec=.4, coat=.3, emit=.10); letters3('Hall 2', 47, milk, 6.9, 8.4, sg, .2, 'AnekLatin-ExpandedSemiBold', (-42, 1)); q = [(34, 0), (80, 0)]; o = tube('arrow', [(56, 0, 7.5), (122, 0, 7.5)], 4.4, milk, 16, 5, sg); tube('arrow', [(99, 22, 7.5), (122, 0, 7.5), (99, -22, 7.5)], 4.4, milk, 16, 5, sg); sg.rotation_euler = (math.pi/2, 0, 0); ch = chrome(); [tube('rod', [(x, L1-93.5, 250), (x, L1-93.5, H_-30)], .8, ch, 12, 3) for x in (-80, 80)]
    # the door
    yd = L1+L3; dm = blue_('a-door', '#1C55EE', .2); wall('d1', x1, yd, L2-95, yd, wh); wall('d2', L2+95, yd, x2, yd, wh); wall('d3', L2-95, yd, L2+95, yd, wh).location = (0, 0, 290); dr = empty('door'); slab_('door', sq(196, 292, 6.)+[0, 146], 0, 8, dm, 2., dr); br = brass('a-brass', '#E6B457', .12); tube('grip', [(80, 82, 13), (80, 162, 13)], 2.2, br, 20, 6, dr); letters3('app', 62, milk, 8., 10.4, dr, .3, loc=(-4, 172)); bake(dr, FR, [Matrix.Translation((L2-190.*quint(ramp(T_(f), 50, 65)), yd+3, 0)) @ Matrix.Rotation(math.pi/2, 4, 'X') @ Matrix.Translation((0, 0, -8)) for f in FR]); t_ = dr
    for q in range(9): rbox('step', 700, 60, 24*(q+1), 1.2, wh, loc=(L2, yd+150+q*60, 12.*(q+1))); g_ = slab_part(sq(92, 36, 10.), 0, 8., 1.6, 4); o = mesh_obj('bar', *g_, blue_('a-bar', '#1C55EE', .15), True); o.location = (L2, yd+150+q*60, 24*(q+1)+.1)
    ball('ball', 11, brass('a-ball', '#E9B65A', .06), (L2, yd+210, 48+19.2), 48); mesh_obj('far', [(L2-330, yd+720, 0), (L2+330, yd+720, 0), (L2+330, yd+720, 520), (L2-330, yd+720, 520)], [(0, 1, 2, 3)], wh, False)
    global WHERE; WHERE = dict(door=(t_, (0, 0, 0)))
    area('fill', (-60, 500, 330), (0, 500, 0), 300, 4.5e5, '#DCE8FF', 1200).visible_glossy = False; area('fill', (L2-30, L1+500, 330), (L2, L1+500, 0), 300, 4.5e5, '#DCE8FF', 900).visible_glossy = False
    for o in bpy.data.objects:
        if o.type == 'LIGHT': o.visible_camera = False
    hd = lambda t: float(np.interp(t, (-4, 1, 9, 18, 72), (0, 0, 90, 230, 330)))
    def fn(f):
        t = T_(f); s = pos(t); p = at(s); l = at(s+hd(t)+2.); k = smooth(ramp(t, 0, 11)); e = ramp(t, 58, 71); d = (at(s+60)-p); d2 = (at(s+260)-at(s+160)); bank = 9*clamp((d[0]*d2[1]-d[1]*d2[0])/(60*100)*-1, -1, 1)
        loc = (p[0], p[1]-20*(1-k), mix(182, 118, k)+16*in2(e)); at_ = (l[0], l[1], mix(0, 84, smooth(ramp(t, 1, 12)))+36*in2(e)); g = dict(loc=loc, at=at_, roll=bank, lens=mix(34, 21, smooth(ramp(t, 1, 13))), fstop=16.); g['focus'] = (l[0], l[1], 60.) if t > 6 else (0, 0, 0)
        return g
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.12, vig=.12, contrast=1.08, sat=1.03)
_t = np.arange(-4, 77, 1.); _v = np.array([1.5+22.5*smooth(ramp(t, 0, 16))-9.*smooth(ramp(t, 52, 70)) for t in _t]); _s = np.cumsum(_v); _s = (_s-_s[4])*((U_END-60.)/(_s[-3]-_s[4])); SP = (_t, _s)

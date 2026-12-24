"""66-132: runway. The blue of the wall is the paint of a centre line. A hand above the asphalt, behind an aircraft that is leaving, into the sun; it lifts, we lift, and there is the cloud."""
from ten.way.things import *
from line.l05_air import hull, wing, PITCH_, R as RH, WZ
A = START['w02_run']; BOUNCES = (3, 2)
def jet():
    """The aircraft of "airline", from behind: hull, wings, engines, tail with the mark on it, wheels. Nose towards +y, middle at the origin."""
    root = empty('jet'); m = hull('y-hull'); n = 96; a = np.linspace(0, 2*math.pi, n, endpoint=False); ys = np.r_[np.linspace(-1750, -700, 22), np.linspace(-600, 900, 12), np.linspace(980, 1518, 16)]
    r = lambda y: RH*(1 if y < 900 else math.sqrt(max(0., 1-((y-900)/620)**2.2)))*(1 if y > -800 else max(.10, 1-((-800-y)/950)**1.5*.90)); up_ = lambda y: 0 if y > -800 else (((-800-y)/950)**1.6)*120.
    V = [(r(y)*math.cos(t), y, r(y)*math.sin(t)*1.04+up_(y)) for y in ys for t in a]; k = len(ys); mesh_obj('hull', V, [(i*n+j, (i+1)*n+j, (i+1)*n+(j+1) % n, i*n+(j+1) % n) for i in range(k-1) for j in range(n)]+[tuple(range(n))], m, True, root)
    gl = principled('y-pane', '#0A1230', rough=.05, spec=.8); o_ = [(x, y-17.5) for x, y in rounded(24, 35, 10.5, 6)]; VV, FF = [], []
    for y in np.arange(-780, 900, PITCH_):
        for sd in (1, -1):
            if sd > 0 or True: b = len(VV); VV += [(sd*(RH+1.2)*math.cos(math.asin((WZ+v)/(RH*1.04))), y+u*sd, WZ+v) for u, v in o_]; FF.append(tuple(range(b, b+len(o_))))
    mesh_obj('win', VV, FF, gl, False, root); wt = coat('y-wing', '#F1F4FA', .22, .05, spec=.5); dk = principled('y-fan', '#0A0D18', rough=.4, metal=.6)
    for sd in (1, -1):
        ex = set(bpy.data.objects); wing(sd, wt, dk)
        for o in set(bpy.data.objects)-ex: o.parent = root
        noz = turned_('nozzle', [(30, 0), (47, 0), (51, 60), (46, 62), (30, 62)], principled('y-noz', '#5A6070', rough=.3, metal=1.), 48, root, (sd*640, -28, -245), 'y'); heat = turned_('heat', [(0, 0), (30, 0)], emission('y-heat', '#FFD9A0', 2.4), 40, root, (sd*640, 12, -245), 'y')
        prof = [(0, 0), (.02, .32), (.10, .62), (.30, .72), (.60, .48), (1, .02), (.60, -.48), (.30, -.72), (.10, -.62), (.02, -.32)]; V = [(sd*(40+x), -1290-.62*x-c*u, 70+.12*x+h*w) for x, c, h in ((0, 330, 24), (620, 130, 10), (640, 90, 4)) for u, w in prof]; q = len(prof); F = [(i*q+j, i*q+(j+1) % q, (i+1)*q+(j+1) % q, (i+1)*q+j) for i in range(2) for j in range(q)]; mesh_obj('stab', V, [f if sd > 0 else f[::-1] for f in F], wt, True, root)
    bl = coat('y-fin', PATH, .25, .05, spec=.5); V = [(h*w, -1180-.78*z-c*u, 170+z) for z, c, h in ((-60, 560, 40), (0, 520, 34), (610, 270, 14), (630, 215, 5)) for u, w in prof]; q = len(prof); mesh_obj('fin', V, [((i+1)*q+j, (i+1)*q+(j+1) % q, i*q+(j+1) % q, i*q+j) for i in range(3) for j in range(q)]+[tuple(range(3*q, 4*q))], bl, True, root)
    rb, st = rubber('y-tyre', '#0C0D14', .6), principled('y-strut', '#DDE2EC', rough=.3, metal=.8)
    for x, y, r_, w in ((-265, -120, 58, 40), (265, -120, 58, 40), (0, 980, 38, 24)):
        g = empty('gear', (x, y, -400), root); tube('strut', [(0, 0, 0), (0, 0, 235)], 13, st, 20, 4, g); [turned_('wheel', [(0, -w/2), (r_*.55, -w/2), (r_-8, -w/2), (r_, -w/2+8), (r_, w/2-8), (r_-8, w/2), (0, w/2)], rb, 40, g, (sx*w*.75, 0, 0), 'x') for sx in (-1, 1)]; [turned_('hub', [(0, -w/2-1), (r_*.45, -w/2-1), (r_*.5, w/2+1), (0, w/2+1)], st, 32, g, (sx*w*.75, 0, 0), 'x') for sx in (-1, 1)]
    return root
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(22); cam.data.clip_end = 6e6; s_ = daylight(az=82, el=10.5, power=4.6, hex_='#FFD3A0', angle=.5); d = Vector(s_['dir']); sky(((-.5, '#9CC0FF'), (-.02, '#F6E9D6'), (.03, '#F3EBDD'), (.16, '#A9CCFF'), (.45, '#3F7DF0'), (1., '#1C55EE')), d, .95, .62, '#FFEBCB', (4., 46.), (.42, 9.))
    ap = asphalt('y-asphalt', '#2B303E', '#565E72', .95, .8); cn = asphalt('y-apron', '#8FA0C0', '#B7C5DE', 0., 0., .2); quad(-2.2e6, 2.2e6, -6000, 4e6, -4, cn); quad(-2300, 2300, -3000, 3.2e5, 0, ap)
    bp = road_paint('y-path', PATH, '#22367A', .30, rough=.62, spec=.10, lit=.30); wp = road_paint('y-white', '#F1F3F7', '#545A68', .55, rough=.45); quad(-46, 46, -3000, 3.2e5, .45, bp)
    B = [(sx*(70+i*165)-0, sx*(70+i*165)+sx*92) for sx in (-1, 1) for i in range(1, 11)]; V = [(min(a, b), max(a, b), 1900, 5200, 0, .5) for a, b in B]+[(min(a, b), max(a, b), 60000, 63000, 0, .5) for a, b in B]
    for i in range(24): y = 7600+i*5200; V += [(sx*620-130, sx*620+130, y, y+2300, 0, .5) for sx in (-1, 1)]+[(sx*170-9, sx*170+9, y-1300, y+3300, 0, .5) for sx in (-1, 1)]
    V += [(sx*2100-45, sx*2100+45, -3000, 3.2e5, 0, .5) for sx in (-1, 1)]; boxes(V, wp, 'stripes')
    lm = emission('y-lamp', '#FFE3B4', 16.); lb = emission('y-lampb', '#4F8BFF', 14.); hs = principled('y-house', '#D9DEE8', rough=.35, metal=.6); me = [None, None]                                  # lights: a row on each side
    for i in range(150):
        for sx in (-1, 1):
            k = i % 3 == 0
            if me[k] is None: a = lathe('l', [(0, 0), (13, 0), (12, 5), (7.5, 7)], hs, 24); b = lathe('g', [(7.5, 7), (7.2, 13), (4.4, 17), (0, 18)], lb if k else lm, 24); me[k] = (a.data, b.data); a.location = b.location = (0, -9000, 0)
            for q in me[k]: o = link(bpy.data.objects.new('lamp', q)); o.location = (sx*205, 700+i*1250, 0); o.visible_shadow = False
    g = np.random.default_rng(4); wh = principled('y-wall', '#EEF1F8', rough=.6); gs = coat('y-glass', '#2A62E8', .12, .03, spec=.6); S = []
    for i in range(46): y = 26000+i*5200+g.uniform(0, 3000); S += [(sx*(9500+g.uniform(0, 5000)+i*170), y, g.uniform(1800, 5200), g.uniform(1600, 3400), g.uniform(900, 2100)+i*55*g.uniform(.2, 1.5)) for sx in (-1, 1)]
    towers(S, (wh, gs), 3); tw = empty('tower', (-6800, 46000, 0)); turned_('stem', [(0, 0), (420, 0), (300, 3200), (560, 4000), (560, 4060), (0, 4060)], wh, 48, tw); turned_('cab', [(620, 4060), (780, 4640), (0, 4640)], gs, 24, tw); turned_('roof', [(0, 4640), (840, 4640), (780, 4760), (0, 4800)], wh, 48, tw)
    for sx, y in ((1, 15000), (-1, 21000), (1, 27000)): j2 = boxes([(sx*5200-600, sx*5200+600, y-1800, y+1800, 0, 900)], wh, 'hangar'); boxes([(sx*5200-610, sx*5200+610, y-1500, y+1500, 120, 620)], gs, 'hangar-g')
    j = jet(); Y = lambda t: float(spline(t, [(-3, -420.), (0, 0.), (10, 1900.), (22, 6200.), (34, 13200.), (44, 21000.), (56, 32500.), (69, 46000.)])); JY = lambda t: 3300.+Y(t)+float(spline(t, [(-3, 0.), (30, 0.), (44, 900.), (56, 2600.), (69, 5200.)])); lift = lambda t: float(spline(t, [(-3, 0.), (24, 0.), (34, 260.), (44, 900.), (56, 2700.), (69, 5600.)])); nose = lambda t: 10.5*smooth(ramp(t, 17, 30)); bk = lambda t: 16*smooth(ramp(t, 42, 62))
    bake(j, FR, [Matrix.Translation((900*in2(ramp(T_(f), 42, 69)), JY(T_(f)), 458+lift(T_(f))+math.sin(T_(f)*1.7)*1.5*(1-ramp(T_(f), 20, 28)))) @ Matrix.Rotation(math.radians(bk(T_(f))), 4, 'Y') @ Matrix.Translation((0, -120, -400)) @ Matrix.Rotation(math.radians(nose(T_(f))), 4, 'X') @ Matrix.Translation((0, 120, 400)) for f in FR])
    haze(9000, 170000, '#F1E6D6', .92)
    if T_(max(FR)) > 48:
        for i, (t, x, z, w, c) in enumerate(((58.5, -1500, 300, 2400, .50), (59.5, 1500, 0, 2400, .50), (60.5, -700, -500, 2600, .52), (61.5, 900, 500, 2600, .50), (62.6, -500, 200, 2800, .52), (63.6, 300, -200, 3000, .6), (64.6, 0, 0, 3400, .9), (65.8, 0, 0, 4200, 1.15), (67, 0, 0, 4400, 1.2))): y = Y(t)+700; fog_card((x, Y(t+1.2)+700, Z(t+1.2)+z*.8), w*1.9, w*1.9, fog_mat('fog%d' % i, i+1, ('#FFFFFF', '#EAF1FF')[i % 2], 1.02, c), (math.pi/2, .8*i, 0))
    pc = path_cam([(-3, (0, Y(-3), 13), (0, Y(-3)+16, 0), 0., 24, 8.), (1, (0, Y(1), 13), (0, Y(1)+26, 0), 0., 23, 8.), (9, (6, Y(9), 21), (0, Y(9)+900, 84), 1., 21, 11.), (22, (-14, Y(22), 26), (0, Y(22)+3000, 330), -3., 21, 11.), (34, (10, Y(34), 32), (0, Y(34)+3000, 420), 4., 21, 11.), (44, (0, Y(44), 70), (0, Y(44)+3000, 700), 2., 22, 11.), (56, (0, Y(56), Z(56)), (300, Y(56)+3000, Z(56)+260), 14., 23, 11.), (69, (0, Y(69), Z(69)), (300, Y(69)+3000, Z(69)+500), 9., 24, 11.)])
    def fn(f): t = T_(f); k = pc(t); y = Y(t); dy = y-k['loc'][1]; k['loc'] = (k['loc'][0], y, k['loc'][2]); k['at'] = (k['at'][0], k['at'][1]+dy, k['at'][2]); k['focus'] = float(mix(26., 1500., smooth(ramp(t, 0, 11)))); return k
    Cam(cam, fn, FR); return None, lambda f: dict(sun=sun_uv(cam, s_['dir']), haze=.05, bloom=.10, thr=1.2, halo=.02, vig=.14*(1-ramp(T_(f), 58, 65)), contrast=1.10, sat=1.05, ev=.5*in3(ramp(T_(f), 60, 66)))
def Z(t): return float(spline(t, [(40, 40.), (44, 70.), (56, 1500.), (69, 5200.)]))

"""0-96: a pen drive, FINAL, between two fingertips that are not quite still. It looks for the port, misses, misses, in. 1072-1088: the same, out of the dark: the film begins again."""
from ten.firstpaper.things import *
A = START['p01_drive']; BOUNCES = (4, 2); Z = .81+4.; T_ = lambda f: f-A if f < 900 else f-1088
TRY = ((34, -.16, .62, .10), (52, -.10, -.50, -.36)); IN = 74                                      # frame, where the tip stops, how far beside the port and above it
def tip(t):
    """Where the front of the plug is, against the port."""
    x = float(spline(t, [(-20, -7.2), (0, -7.0), (14, -6.6), (28, -2.2), (34, -.16), (38, -.9), (44, -1.9), (47, -1.5), (52, -.10), (56, -1.0), (64, -2.1), (69, -.7), (IN, 1.18), (100, 1.20)])); y = float(spline(t, [(-20, .5), (0, .5), (20, .75), (34, .62), (42, .2), (52, -.50), (58, -.35), (67, 0.), (100, 0.)])); z = float(spline(t, [(-20, .5), (0, .5), (20, .30), (34, .10), (42, .1), (52, -.36), (58, -.1), (67, 0.), (100, 0.)]))
    k = (1-smooth(ramp(t, 67, 73)))*(1+.5*sum(math.exp(-abs(t-h)/3.) for h in (0, 16, 32, 48, 64))); w = 2*math.pi/24.; return np.array([x+.030*k*math.sin(6.1*w*t), y+k*(.045*math.sin(7.3*w*t)+.030*math.sin(4.1*w*t+1)), z+k*(.040*math.sin(6.7*w*t+2)+.028*math.sin(9.1*w*t))]), k*(1.0*math.sin(5.7*w*t)+.7*math.sin(8.3*w*t+1)), 0
def build(F):
    FR = list(F); cam = begin(60); dark = lambda f: smooth(ramp(T_(f), -14, -3)) if f > 900 else 1.
    world('#1B3C9E', '#0A1550', .30); lectern((90, 60), 4.); lp = laptop(FR); lp.location = (0, 0, 4.)
    dv = drive(FR, lambda f: ramp(T_(f), IN+3, IN+4)*(.75+.25*math.cos((T_(f)-IN)*.9)) if T_(f) > 0 else 0.)
    # the hand holds the drive; both move as one, with the wrist a little late
    gx = -4.75; goals = dict(thumb=((gx+.15, .93, -.05), (0, -1, -.12)), index=((gx-.1, -.93, .02), (0, 1, -.12))); nat = dict(thumb=(18, 10, 20, 15), index=(-2, 38, 42, 22), middle=(0, 52, 56, 30), ring=(1, 60, 60, 32), pinky=(2, 62, 58, 30)); pose, M0 = grip(goals, way((1, -.18, -.42), (-.15, .22, 1), (-17.5, 2.6, 7.)), nat, keep=(.03, .5))
    h = Hand('young', FR, lambda f: pose, None); cu = sleeve('cuff', cotton('f-coat', '#F6F7FA', '#D9DEEA'), (3.5, 2.95), (4.9, 4.6), y0=-1.6, parent=h.root)
    B = []
    for f in FR: p, ro, _ = tip(T_(f)); B.append(Matrix.Translation((p[0], p[1], p[2]+Z)) @ Matrix.Rotation(math.radians(ro), 4, 'X') @ Matrix.Rotation(math.radians(-1.6*ro+3.*(1-smooth(ramp(T_(f), 60, 70)))), 4, 'Z'))
    bake(dv, FR, B); bake(h.root, FR, [b @ M0 for b in B])
    k = area('key', (-16, 26, 34), (-2, 0, 5), 7, 1., '#FFEAD2', 7); bake_value(k.data, 'energy', FR, [21000.*dark(f) for f in FR]); r = area('rim', (10, -34, 22), (-2, 0, 5), 16, 1., '#8FB2FF'); r.visible_glossy = False; bake_value(r.data, 'energy', FR, [9000.*dark(f) for f in FR]); fl = area('fill', (-24, 26, 10), (-3, 0, 5), 14, 1., '#FFE7CC'); bake_value(fl.data, 'energy', FR, [7000.*dark(f) for f in FR])
    sb = area('window', (-30, 40, 30), (-6, 2, 5), 20, 1., '#FFF3E2', 9); sb.data.spread = math.radians(60); bake_value(sb.data, 'energy', FR, [3600.*dark(f) for f in FR])
    bw = principled('f-back', '#1746C8', rough=.8); mesh_obj('hall', [(-400, -150, -80), (400, -150, -80), (400, -150, 200), (-400, -150, 200)], [(0, 1, 2, 3)], bw, False); g = np.random.default_rng(4)
    bl = area('hl', (0, -90, 60), (0, -150, 20), 120, 1., '#3F78FF'); bl.visible_glossy = False; bake_value(bl.data, 'energy', FR, [5.e5*dark(f) for f in FR])
    for i in range(16): b = ball('bokeh', g.uniform(1.0, 1.9), glow('f-bk%d' % i, '#FFC885' if i % 3 else '#A9C6FF', FR, lambda f: 5.5*dark(f)), (g.uniform(-60, 60), g.uniform(-140, -100), g.uniform(-34, 40)), 16); b.visible_diffuse = b.visible_shadow = False
    pc = path_cam([(-20, (-15.2, 13.6, 14.6), (-9.6, .3, 4.2), 3., 62, 22., (-9.8, .9, 5.3)), (0, (-14.9, 13.4, 14.2), (-9.5, .3, 4.1), 3., 62, 22., (-9.8, .9, 5.3)), (16, (-13.6, 13.0, 13.2), (-8.6, .3, 4.), 1., 60, 22., (-9., .7, 5.3)), (34, (-9.6, 13.6, 12.6), (-2.3, .1, 3.7), -3., 56, 20., (-2.4, .2, 5.)), (52, (-8.6, 12.2, 11.4), (-2.2, 0, 3.7), -2., 54, 20., (-2., 0., 4.9)), (IN, (-6.6, 10.6, 11.6), (-2.3, 0, 3.5), 2., 54, 18., (-1.6, 0., 5.)), (98, (-3.6, 6.6, 9.8), (-1.1, 0, 4.2), 5., 60, 14., (-.6, 0, 5.1))])
    Cam(cam, lambda f: pc(T_(f)), FR); return None, lambda f: dict(bloom=.10, vig=.20, contrast=1.08, sat=.93, ev=-9*(1-dark(f))**2 if dark(f) < 1 else 0.)

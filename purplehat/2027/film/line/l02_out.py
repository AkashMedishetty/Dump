"""60-100. outline. The line draws the hall on a sheet of paper, seen from above. Then the drawing stands up: gate after gate folds out of the sheet while the lens dives in and races through."""
from line.kit import *
A = START['l02_out']; BOUNCES = (3, 2)
N = 5; Y0, DY = 10., 16.; TH, DEEP = .30, 2.6                                                     # a gate leaves the picture on every eighth note: closer together they strobe
def gate(i):
    """Opening of gate i as points (x, z) from the left foot over the top to the right foot."""
    k = i % 3; g = 1+.05*i
    if k == 0: w, h, r = 9.4*g, 20.5*g, 2.6                                                  # stage portal with soft corners
    elif k == 1: w, h, r = 10.4*g, 24.*g, 10.4*g                                             # round arch
    else: w, h, r = 11.6*g, 23.*g, 1.                                                       # wide portal
    a = np.linspace(math.pi, math.pi/2, 15 if r > 4 else 7); L_ = np.stack([-w+r+r*np.cos(a), h-r+r*np.sin(a)], 1); return np.vstack([[-w, 0], L_, (L_*[-1, 1])[::-1][(1 if r > w-1e-6 else 0):], [w, 0]])
def lace(P, b, kind):
    """Holes in the band of width b around the opening: a truss, round lamps, or slots."""
    I, u = along(offset(P, .9), .1); O, v = along(offset(P, b-.9), .1); out = []; n = {0: 26, 1: 30, 2: 34}[kind]
    a_ = lambda Q, s, t: Q[int(np.clip(t, 0, 1)*(len(Q)-1))]
    for j in range(n):
        t0, t1 = (j+.10)/n, (j+.90)/n; tm = (j+.5)/n
        if kind == 0: tri = [a_(I, u, t0), a_(I, u, t1), a_(O, v, tm)] if j % 2 else [a_(O, v, t0), a_(O, v, t1), a_(I, u, tm)]; out.append(tri)
        elif kind == 1: c = (a_(I, u, tm)+a_(O, v, tm))/2; q = np.linspace(0, 2*math.pi, 19)[:-1]; out.append([c+1.02*np.array([math.cos(e), math.sin(e)]) for e in q])
        else: out.append([a_(I, u, (j+.24)/n), a_(I, u, (j+.76)/n), a_(O, v, (j+.76)/n), a_(O, v, (j+.24)/n)])
    return [np.array(h) for h in out if min(p[1] for p in h) > .6]
def drawn(name, F, fn):
    """Ink that appears along the attribute 'arc' up to fn(f)."""
    m = ink_blue(name, '#1F5BEA', .5, .0); nt = m.node_tree; N_, K_ = nt.nodes.new, nt.links.new; b = nodes(m); o = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); a = N_('ShaderNodeAttribute'); a.attribute_name = 'arc'; v = N_('ShaderNodeValue'); c = N_('ShaderNodeMath'); c.operation = 'LESS_THAN'; tr, mx = N_('ShaderNodeBsdfTransparent'), N_('ShaderNodeMixShader'); K_(a.outputs['Fac'], c.inputs[0]); K_(v.outputs[0], c.inputs[1]); K_(c.outputs[0], mx.inputs[0]); K_(tr.outputs[0], mx.inputs[1]); K_(b.outputs[0], mx.inputs[2]); K_(mx.outputs[0], o.inputs['Surface']); bake_value(nt, v.outputs[0].path_from_id('default_value'), F, [fn(f) for f in F]); return m
def stroke_(P, w, mat, y, parent):
    Q, u = along(P, .25); e = np.gradient(Q, axis=0); e /= np.maximum(np.linalg.norm(e, axis=1), 1e-9)[:, None]; n = np.stack([-e[:, 1], e[:, 0]], 1); k = len(Q); q = mesh_obj('outline', [(x, y, z) for x, z in np.vstack([Q+n*w/2, Q-n*w/2])], [(j, j+1, k+j+1, k+j) for j in range(k-1)], mat, False, parent); at_ = q.data.attributes.new('arc', 'FLOAT', 'POINT'); v = np.minimum(u, u[-1]-u)/(u[-1]/2); at_.data.foreach_set('value', np.r_[v, v].astype(np.float32)); return q
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(26); s = daylight(az=-46, el=39, power=4.1, hex_='#FFEBCF', sky=.31); pw = paper('l-wall', '#FBFAF7', '#F1EFEA', scale=.5); pf = paper('l-floor', '#FBFAF7', '#F1EFEA', scale=.6); rim = ink_blue('l-rim', '#1F5BEA', .5, 0.); mesh_obj('floor', [(-300, -200, 0), (300, -200, 0), (300, 600, 0), (-300, 600, 0)], [(0, 1, 2, 3)], pf, False)
    up_ = lambda i: 7.5+2.5*i; b = 5.6                                                      # when gate i starts to stand up
    for i in range(N):
        ink = drawn('l-draw%d' % i, FR, lambda f, i=i: ramp(T_(f), up_(i)-9, up_(i)-1)*1.02); P = gate(i); O = offset(P, b); O[0, 1] = O[-1, 1] = 0; o = cut_sheet('gate', np.vstack([O, P[::-1]]), lace(P, b, i % 3), TH, [pw, rim]); cut_sheet('back', np.vstack([O, P[::-1]]), lace(P, b, i % 3), TH, [pw, rim], parent=o).location = (0, DEEP, 0); k = len(P); mesh_obj('inside', [(x, y, z) for y in (TH, DEEP) for x, z in P], [(j, j+1, k+j+1, k+j) for j in range(k-1)], pw, False, o); stroke_(offset(P, .16), .34, ink, -.015, o); stroke_(offset(P, b-.16), .22, ink, -.015, o); y = Y0+DY*i
        bake(o, FR, [Matrix.Translation((0, y, .03+.012*i)) @ Matrix.Rotation(-math.pi/2*(1-back(ramp(T_(f), up_(i), up_(i)+8), 1.25))+math.radians(settle(T_(f), up_(i)+8, 1.1, 4., 1.4)), 4, 'X') for f in FR], [T_(f) >= up_(i)-9 for f in FR])
    yw = Y0+DY*N+14; mesh_obj('wall', [(-200, yw, 0), (200, yw, 0), (200, yw, 260), (-200, yw, 260)], [(0, 1, 2, 3)], principled('l-blue', '#1F5BEA', rough=.9, spec=.05), False)
    blue_ = ink_blue('l-ink', '#1C55EE', .22, .7); head = lambda f: spline(T_(f), [(-3, [16.]), (3, [36.]), (9, [52.]), (15, [72.]), (24, [104.]), (34, [150.]), (42, [190.])])[0]; Line('line', [(0, -30, 0), (0, yw, 0), (0, yw, 60)], .55, blue_, FR, head, flat=.22, step=1.)
    pr = principled('l-print', '#3E74E8', rough=.9, spec=.05); V, Q = [], []                  # the plan printed on the sheet: seats left and right of the aisle, measures
    for side in (-1, 1):
        for r in range(56):
            for c in range(16):
                x, y = side*(2.4+c*1.5), -12+r*2.3
                if any(abs(y+.5-(Y0+DY*i)) < 1.9 for i in range(N)): continue
                k = len(V); V += [(x-.5, y, .012), (x+.5, y, .012), (x+.5, y+1.0, .012), (x-.5, y+1.0, .012)]; Q.append((k, k+1, k+2, k+3))
    mesh_obj('seats', V, Q, pr, False); thin = lambda P: ribbon('thin', P, .10, pr, .013)
    for y in np.arange(-20, yw, DY): thin([(-90, y), (90, y)])
    for x in (-27.5, 27.5): thin([(x, -60), (x, yw)])
    for i, w in enumerate(('12.0 m', '14.4 m', 'Aisle A', '18.0 m', 'Row F', '21.6 m', 'Stage')): text(w, 1.7, pr, ((-28.5 if i % 2 else 28.5), -14+DY*i*1.5, .015), (0, 0, 0), 'AnekLatin-ExpandedMedium', align='RIGHT' if i % 2 else 'LEFT')
    K = [(-3, (3., -30, 27.), (0, -4, 0.), 16., 27, 5., (0, -4, 0)), (5, (1.5, -26, 25.), (0, 6, 1.), 9., 26, 5., (0, 5, 0)), (11, (.7, -22, 17.), (0, 11, 5.), 1., 25, 5., (0, 10, 5)), (16, (0, -16.5, 9.5), (0, 24, 9.), -5., 24, 5., (0, 14, 9)), (20, (-.6, -8.5, 7.2), (0, 38, 10.), -6., 24, 5., (0, 26, 9)), (25, (-.5, 7, 7.), (0, 55, 10.5), -2.5, 24, 5., (0, 42, 9)), (30, (.3, 23, 7.), (0, 72, 11.), 3.5, 24, 5., (0, 58, 9)), (35, (.6, 39, 7.4), (0, yw, 11.), 4.5, 24, 5., (0, 74, 9)), (42, (.2, 62, 9.), (0, yw, 12.), 1., 25, 4., (0, 74, 10))]; pc = path_cam(K); Cam(cam, lambda f: whip(pc(T_(f)), -115*(1-out3(ramp(T_(f), -1, 7)))), FR)
    return None, lambda f: dict(bloom=.08, vig=.16, contrast=1.18, sat=1.06)

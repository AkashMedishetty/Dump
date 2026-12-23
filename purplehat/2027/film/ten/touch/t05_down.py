"""336-392: a big white button in a blue desk. The hand comes down on it, and the room turns inside out: a ring runs from the button, and what was blue is white, and what was white is blue."""
from ten.touch.things import *
from ten.touch.hand import turned as turned_hand
A = START['t05_down']; BOUNCES = (4, 2); HIT = 14; RBN = 5.2
def front(t): return -1. if t < HIT else 3.+9.5*(t-HIT)
def flip(name, a, b_, FR, rough=.4, **kw):
    """A paint that changes from a to b where the ring has passed."""
    m, k = fresh(name, a, rough=rough, **kw)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, *_ = k; sp = N('ShaderNodeSeparateXYZ'); K_(N('ShaderNodeNewGeometry').outputs['Position'], sp.inputs[0]); r = M('SQRT', M('ADD', M('MULTIPLY', sp.outputs[0], sp.outputs[0]), M('MULTIPLY', sp.outputs[1], sp.outputs[1]))); v = N('ShaderNodeValue'); bake_value(m.node_tree, v.outputs[0].path_from_id('default_value'), FR, [front(f-A) for f in FR]); q = M('LESS_THAN', r, v.outputs[0]); K_(mix_(q, a, b_), b.inputs['Base Color']); e = M('SUBTRACT', M('DIVIDE', r, 1.), v.outputs[0]); g = M('MULTIPLY', M('LESS_THAN', M('ABSOLUTE', M('ADD', e, .5)), .75), 2.4); b.inputs['Emission Color'].default_value = (*lin('#FFFFFF'), 1); K_(g, b.inputs['Emission Strength']); return m
BL, WH = '#1F5BEA', '#F5F7FB'
def hop(o, FR, seed, k=1.):
    """Everything on the desk leaves it for a moment, when the wave gets there."""
    M0 = o.matrix_basis.copy(); p = M0.translation; t0 = HIT+(math.hypot(p.x, p.y)-3)/16.; h = lambda i: hash1(seed, i)-.5; T = 8.; out = []
    for f in FR:
        t = f-A-t0; z = 0; a = 0
        if t > 0: u = t/T; z = 3.6*k*4*u*(1-u) if u < 1 else (.8*k*abs(math.sin((t-T)*.75))*math.exp(-(t-T)/3.)); a = min(u, 1)
        out.append(Matrix.Translation((h(1)*1.6*a+p.x*.03*a, h(2)*1.6*a+p.y*.03*a, z)) @ Matrix.Translation(p) @ Matrix.Rotation(math.radians(26*h(3)*a), 4, 'Z') @ Matrix.Rotation(math.radians(18*h(4)*math.sin(math.pi*min(a*1., 1))), 4, 'X') @ Matrix.Rotation(math.radians(18*h(5)*math.sin(math.pi*a)), 4, 'Y') @ Matrix.Translation(-p) @ M0)
    bake(o, FR, out)
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(36); s_ = daylight(az=150, el=35, power=5.4, hex_='#FFE8C8', sky=.45, angle=.5); gobo(s_, (2, 4, 0), 100, (3, 3), (26., 26.), 1.7, 30, 9, 18, (2, 0), 400)
    desk = flip('t-desk', BL, WH, FR, .42, spec=.35); mesh_obj('desk', [(-220, -200, 0), (220, -200, 0), (220, 220, 0), (-220, 220, 0)], [(0, 1, 2, 3)], desk, False)
    turned_('collar', [(RBN+.12, -.2), (RBN+.12, .55), (RBN+.25, .72), (RBN+1.05, .72), (RBN+1.35, .50), (RBN+1.42, 0)], chrome(), 128)
    cap = turned_('button', [(0, 2.62), (1.6, 2.58), (3.2, 2.42), (4.3, 2.12), (4.9, 1.72), (RBN, 1.1), (RBN, -.6)], flip('t-button', WH, BL, FR, .24, coat=.6, coat_rough=.06, spec=.5), 128)
    dn = lambda t: -1.35*(in2(ramp(t, HIT-1.4, HIT)) if t < HIT else (1-back(ramp(t, 21, 27), 2.2))); bake(cap, FR, [Matrix.Translation((0, 0, dn(T_(f)))) for f in FR])
    # what lies about
    a = pencil((-15., 9., .36), (-9., 25., .36)); b = pencil((-17.5, 6., .36), (-14.5, 23.3, .36), hex_='#F5F7FB'); c = tape_roll((14.5, 16., 0)); d = chai((-13.5, -7.5, 0)); ch = chrome(); E_ = [a, b, c, d]
    for i, (x, y, r) in enumerate(((11., -5., .4), (13.4, -3.2, 1.9), (9.5, 11.5, 2.6), (12.2, -8.2, 2.9), (-8.8, 12., .9), (3.2, 15., 1.3), (17., 3., .2))): E_.append(clip((x, y, .06), r, ch, 1.15))
    bd = empty('pads', (2.5, 26., 0)); rbox('p1', 13, 9, .9, .1, flip('t-pad1', WH, BL, FR, .6), loc=(0, 0, .45), parent=bd); rbox('p2', 9, 6.5, 1.2, .1, flip('t-pad2', '#2A0D6E', '#2A0D6E', FR, .5), loc=(-.8, .4, 1.5), parent=bd); E_.append(bd)
    for i, o in enumerate(E_): hop(o, FR, i+3, .8 if o in (d,) else 1.)
    fl = dict(OPEN, I=(4, 6, 4, 5), M=(5, 7, 4, 0), R=(5, 8, 5, -4), P=(3, 9, 5, -9), T=(2, 6, 4, 6), W=(22, 0)); up = dict(OPEN, W=(-12, 0)); R0 = turned_hand(32, 0, 0)
    def pose(f): t = T_(f); return blend(up, fl, smooth(ramp(t, 8, HIT)))
    def where(f):
        t = T_(f); u = 1-in2(ramp(t, 6, HIT))*1. if t < HIT else 0; w = smooth(ramp(t, -4, 6)); o = in2(ramp(t, 23, 36)); lift = 17.*u*w+30*(1-w)*u; r = R0 @ Matrix.Rotation(math.radians(24*u+16*o), 4, 'X'); c = r.to_3x3() @ Vector((.4, 1.2, -2.0)); return Matrix.Translation((-c.x+10*(1-w)*u+16*o, -c.y-14*(1-w)*u-14*o, 2.62+dn(t)+lift+17*o-c.z)) @ r
    Hand(FR, pose, where, 3, sleeve=44.)
    global WHERE; WHERE = dict(button=(cap, (0, 0, 2.6)))
    pc = path_cam([(-3, (-10., -26., 26.), (0., 1., 1.), -7., 34, 7.), (6, (-7., -27., 31.), (0., 1.5, 1.), -4., 34, 7.), (13, (-5., -25., 32.), (0., 1.5, .5), -2., 35, 7.), (18, (-3., -29., 37.), (0., 1., 0.), 1., 34, 7.), (34, (3., -25., 37.), (0., 0.5, 0.), 4., 34, 7.), (46, (3., -18., 27.), (0., 0., 1.), 5., 36, 7.), (58, (0., -3., 9.), (0., 0., 2.), 8., 40, 9.)])
    def fn(f): t = T_(f); k = pc(t); d = Vector(k['at'])-Vector(k['loc']); k['at'] = tuple(Vector(k['at'])+Vector((0, -2.6*(1-ramp(t, 44, 56)), 0))); k['focus'] = (0, 0, 1.6); return k
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.10, vig=.12, contrast=1.10, sat=1.03)

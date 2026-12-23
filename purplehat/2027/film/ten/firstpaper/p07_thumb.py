"""400-512: a clicker, a thumb: nothing. Again: nothing. Then a new one slides over the oak, turns a quarter, and stops exactly under the thumb. Press: blue light."""
from ten.firstpaper.things import *
A = START['p07_thumb']; BOUNCES = (4, 2); T_ = lambda f: f-A; P1, P2, HIT, STOP, PRESS = 8, 24, 55, 64, 80
def dead(t): return (.6+.4*(math.sin(t*2.2) > 0))*(1-ramp(t, 9, 11)) if t < 24 else .8*(24 <= t < 25.5)
def new_at(t):
    """Where the new one is: from the right it slides, meets the old one, turns, and lies where that one lay."""
    u = 1-(1-ramp(t, 43, STOP))**2.3; return np.array([mix(27., 0., u), mix(7.5, 0, u**1.4), 0.]), math.radians(mix(90., 0., smooth(ramp(t, 47, STOP))))
def old_at(t): u = 1-(1-ramp(t, HIT-2, HIT+17))**2.6; return np.array([-17.5*u, -4.2*u, 0.]), math.radians(58*u)
def build(F):
    FR = list(F); cam = begin(50); world('#1A3CA8', '#081048', .30); lectern((120, 90), 0.); led = lambda f: .35+9.*ramp(T_(f), PRESS, PRESS+2)
    a, ka = clicker(FR, '#141B34', lambda f: .10+5*dead(T_(f)), 'oldc', '#7FA6FF'); b, kb = clicker(FR, '#1C55EE', led, 'newc', '#4F86FF')
    down = lambda t: sum((ramp(t, p-3, p)*(1-ramp(t, p+3, p+7))) for p in (P1, P2))+ramp(t, PRESS-3, PRESS)*(1-ramp(t, PRESS+8, PRESS+14)); lift = lambda t: 1.05+1.5*smooth(ramp(t, 34, 42))*(1-smooth(ramp(t, 66, 74)))
    KZ = 1.76
    bake(a, FR, [Matrix.Translation(old_at(T_(f))[0]) @ Matrix.Rotation(old_at(T_(f))[1], 4, 'Z') for f in FR]); bake(b, FR, [Matrix.Translation(new_at(T_(f))[0]) @ Matrix.Rotation(new_at(T_(f))[1], 4, 'Z') for f in FR]); bake(ka, FR, [Matrix.Translation((0, 0, 1.60-.10*sum(ramp(T_(f), p-1, p)*(1-ramp(T_(f), p+3, p+5)) for p in (P1, P2)))) for f in FR]); bake(kb, FR, [Matrix.Translation((0, 0, 1.60-.10*ramp(T_(f), PRESS-1, PRESS)*(1-ramp(T_(f), PRESS+8, PRESS+11)))) for f in FR])
    # the hand lies on the oak beside it, the thumb over the key: solved at rest (up) and pressed
    base = dict(thumb=(8, 10, 12, 16), index=(6, 22, 34, 20), middle=(0, 26, 38, 22), ring=(2, 30, 40, 24), pinky=(5, 32, 40, 24)); root0 = way((.10, 1, -.06), (-.34, 0, 1), (6.6, -9.0, 6.6)); fg = {n: (p, (0, 0, -1)) for n, p in (('index', (3.9, 5.2, .30)), ('middle', (6.1, 5.6, .30)), ('ring', (8.1, 4.6, .30)), ('pinky', (9.9, 2.6, .30)))}
    pose0, M0 = grip({**fg, 'thumb': ((0.1, -.1, KZ-.1), (-.42, .12, -.9))}, root0, base, keep=(.35, .8)); U = reach(pose0, {'thumb': ((.5, -.35, KZ+3.), (-.42, .1, -.9))}, root=M0); Dn = reach(pose0, {'thumb': ((0.05, 0., KZ-.10), (-.42, .12, -.9))}, root=M0); w = 2*math.pi/24.
    def pose(f):
        t = T_(f); d = down(t); u = np.clip((lift(t)-1.05)/3.+.32, 0, 1)*(1-d); p = mixp(Dn, U, u+.012*math.sin(5.9*w*t)*(1-d)); k = 1.2*math.sin(4.7*w*t)*(1-ramp(t, 40, 60)); p['index'] = tuple(np.array(p['index'])+[0, .3*k, 0, 0]); return p
    h = Hand('young', FR, pose, None, long=.02); h.root.matrix_basis = M0; sleeve('cuff', cotton('f-coat', '#F6F7FA', '#D9DEEA'), (3.6, 3.0), (5.2, 4.8), y0=-1.5, parent=h.root)
    area('key', (-26, 18, 30), (0, 0, 1), 8, 24000., '#FFE0B8', 8); fl = area('fill', (-14, -30, 20), (0, 0, 1), 18, 5000., '#FFEBD2'); r = area('rim', (30, 34, 16), (0, 0, 2), 18, 12000., '#8FB2FF'); r.visible_glossy = False
    bl = area('beam', (0, 5.4, 1.0), (0, 40, 1.), 1.6, 1., '#2F6BFF'); bake_value(bl.data, 'energy', FR, [6000.*ramp(T_(f), PRESS, PRESS+2) for f in FR]); bs = glow('f-beam', '#3D7BFF', FR, lambda f: 11.*ramp(T_(f), PRESS, PRESS+1)); L_ = Line('ray', [(0, 4.7, .86), (0, 30, 1.2), (0, 160, 6.)], .16, bs, FR, lambda f: 160*in2(ramp(T_(f), PRESS, PRESS+14))); L_.o.visible_shadow = False
    mesh_obj('hall', [(-900, 260, -300), (900, 260, -300), (900, 260, 500), (-900, 260, 500)], [(0, 1, 2, 3)], principled('f-back', '#1746C8', rough=.8), False); bb = area('hl', (0, 170, 90), (0, 260, 30), 160, 1.1e6, '#3F78FF'); bb.visible_glossy = False; g = np.random.default_rng(6)
    for i in range(14): b_ = ball('bokeh', g.uniform(1.6, 3.), emission('f-bk%d' % (i % 2), '#FFC885' if i % 2 else '#A9C6FF', 5.), (g.uniform(-90, 90), g.uniform(170, 250), g.uniform(4, 60)), 16); b_.visible_diffuse = b_.visible_shadow = False
    pc = path_cam([(-3, (-11.5, 13.5, 15.8), (1.2, -.2, -2.2), 5., 50, 11., (0, 0, 1.9)), (0, (-11.3, 13.4, 15.6), (1.2, -.2, -2.2), 5., 50, 11., (0, 0, 1.9)), (30, (-11.8, 11.6, 19.6), (1.8, -.2, -2.8), 2., 45, 11., (0, 0, 1.9)), (56, (-10.4, 9.6, 23.2), (2.0, .2, -3.2), 0., 42, 11., (0, 0, 1.9)), (76, (-9.6, 8.4, 19.6), (1.2, .2, -2.4), 0., 44, 11., (0, 0, 1.9)), (90, (-11.4, 1.6, 13.4), (-.4, 4., .4), -4., 40, 11., (0, 2., 1.6)), (104, (-2.4, -8.6, 5.2), (0, 40., 3.4), -3., 34, 9., (0, 12., 1.2)), (115, (0., 14., 4.2), (0, 120., 6.), 0., 30, 9., (0, 60., 3.))]); Cam(cam, lambda f: pc(T_(f)), FR); return None, lambda f: dict(bloom=.13, vig=.17, contrast=1.07)

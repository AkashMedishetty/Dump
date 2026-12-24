"""132-264. One thing a second, each hit in the middle of its movement: microphone, folding chair, chai cup, name badge, desk bell, headset. Blue, indigo, white; then the colours we borrow."""
from ten.holi.things import *
BOUNCES = (3, 2); HIT = 4
def T_(x, y, z): return Matrix.Translation((x, y, z))
def R_(a, ax): return Matrix.Rotation(math.radians(a), 4, ax)
def mic(FR, t_):
    from ten.miccheck import things as MC
    m = MC.Mic(True, lit=0); c = m.head.matrix_basis; at = Vector((0, 0, 0)); bpy.context.view_layer.update(); p = m.ball.matrix_world.translation.copy()
    def pose(f): t = t_(f); k = -9*(1-out3(ramp(t, -4, 4)))+ring_down(t, HIT, 13, .62, 7); return T_(0, 0, -p.z) @ R_(k*.4, 'Y') @ T_(0, -p.y, 0) if False else T_(0, 0, -ZC_) @ R_(k, 'Y') @ T_(0, -p.y, ZC_-p.z)
    ZC_ = 60.; bake(m.root, FR, [pose(f) for f in FR]); return kids(m.root)
def chair(FR, t_):
    from ten.clicker.k02_chair import seat_mats
    from remember.hero import Hero, pose, base
    H = Hero(seat_mats()); B = T_(-4, 4, -52) @ base(0, 0, math.radians(-90-28)); P = [pose(clamp(1-back(ramp(t_(f), -2, 7), 1.6), -.03, 1), 0., 11*math.sin(math.pi*ramp(t_(f), -2, 7))**1. , ring_down(t_(f), HIT, .10, .7, 6)) for f in FR]
    for i, o in enumerate(H.ob): bake(o, FR, [B @ p[i] for p in P])
    return H.ob
def cup(FR, t_):
    from ten.onbreak.things import cup_mesh
    e = empty('e'); o = link(bpy.data.objects.new('cup', cup_mesh(4.6, 96, saucer=False)), e); o.location = (0, 0, -3.2); k = 1.35
    bake(e, FR, [T_(-10+10*out3(ramp(t_(f), -4, 5))+.18*max(t_(f)-HIT, 0), 0, 1.2*math.sin(t_(f)*.16)) @ R_(-26+3.4*t_(f)+30*out3(ramp(t_(f), HIT, 14)), 'Y') @ R_(18, 'X') @ R_(-35+4*t_(f), 'Z') @ Matrix.Scale(k, 4) for f in FR]); return [o]
def badge(FR, t_):
    from ten.inn.i06_clip import badge as mk, hook, SL
    root = mk('Holi', 'On the list'); h, g = hook(); e = empty('sw'); root.parent = h.parent = e; root.location = (0, 0, -SL-.1); h.location = (0, 0, 0); q = 26.
    bake(e, FR, [T_(0, 0, q+SL*.5) @ R_(7*math.cos(t_(f)*.18)+ring_down(t_(f), HIT, -20, .42, 11), 'Y') @ T_(0, 0, -q) @ R_(-14+ring_down(t_(f), HIT, 34, .36, 12), 'Z') for f in FR]); return kids(root)
def bell(FR, t_):
    from ten.onbreak.things import bell as mk
    r, d, b = mk(); next(o for o in r.children if o.name.startswith('base')).data.materials[0] = principled('h-base', '#F6F7FB', rough=.3, coat=.5, coat_rough=.1); r.scale = (1.15,)*3; bake(r, FR, [T_(ring_down(t_(f), HIT, 1.2, 1., 5), 0, -6.) @ R_(ring_down(t_(f), HIT, 6, .9, 5), 'Y') @ Matrix.Scale(1.15, 4) for f in FR]); bake(b, FR, [T_(0, 0, 7.75-.75*math.exp(-abs(t_(f)-HIT)/1.4)) for f in FR]); return kids(r)
def headset(FR, t_):
    from ten.allset.s03_head import headset as mk
    a, b = mk(); e = empty('hs'); o = link(bpy.data.objects.new('hs', a), e); c = empty('bm', (9, 0, -17.5), e); p = link(bpy.data.objects.new('bm', b), c); c.rotation_euler = (math.radians(38), 0, 0)
    bake(e, FR, [T_(0, 0, 11.) @ R_(-10+1.2*t_(f)+ring_down(t_(f), HIT, 16, .4, 10), 'Y') @ R_(24-1.5*t_(f)+ring_down(t_(f), HIT, 30, .33, 12), 'Z') @ T_(0, 0, 1.) for f in FR]); return [o, p]
# thing, powder, colour of the ground, throw, scale of the throw, where it goes in, its turn about y (0: from the left, 180: from the right), distance of the lens, of the wall
G = dict(mic=(mic, BLU, WHI, 'knob', .95, (0, 0, 0), 0, 62, 26), chair=(chair, IND, WHI, 'plate', 3.3, (0, 0, 4), 180, 235, 70), cup=(cup, WHI, BLU, 'knob', 1.15, (0, 0, 0), 0, 66, 26), badge=(badge, YEL, BLU, 'plate', 1.0, (0, 0, 0), 180, 68, 17), bell=(bell, RED, WHI, 'knob', 1.35, (0, 0, 0), 0, 84, 40), headset=(headset, GRE, WHI, 'plate', 1.75, (0, 0, -3), 180, 112, 34))
LEN = 50
def build(F):
    FR = list(F); mid = FR[len(FR)//2]; name = next(s for s, a, b in CUTS if a <= mid < b); A = START[name]; k = name[4:]; mk, col, gr, sm, sc, at, turn, D, yw = G[k]; t_ = lambda f: f-A
    cam = begin(LEN); side = 1 if turn == 0 else -1; s_ = big_sun(az=228 if side > 0 else 312, el=36, power=5.4 if gr == WHI else 6.2)
    wall(yw, plaster() if gr == WHI else paper('l-bluecard', '#1F5BEA', '#1A50D6', scale=.35))
    if k == 'bell': rbox('ledge', 500, 60, 200, .8, plaster(), loc=(0, 16, -106.05))
    O = mk(FR, t_); coated(O, FR, col, (side*.95, .25, -.25), lambda f: (.46 if k != 'chair' else .56)*out3(ramp(t_(f), HIT-.5, HIT+7)), scale={'chair': .12}.get(k, .55))
    c = sims.get(sm); M = T_(at[0], at[1]+(6.2 if sm == 'knob' else 3.4)*sc, at[2]) @ R_(turn, 'Z') @ Matrix.Diagonal((sc, sc*(1 if side > 0 else -1), sc, 1)); hit = .044 if sm == 'knob' else .036; w = warp((-6, 0.), (0, .010), (HIT, hit), *(((HIT+3, hit+.016), (HIT+12, hit+.042), (HIT+24, hit+.080)) if sm == 'knob' else ((HIT+3, hit+.022), (HIT+12, hit+.062), (HIT+24, hit+.110))))
    du = Dust(cam, s_, lambda f: [(c, w(t_(f)), M, {0: col})], split=lambda f: at, body=2.6, thin={'chair': 1., 'headset': .8, 'badge': .5, 'mic': .16}.get(k, .32), clear={'chair': 36., 'headset': 13., 'badge': 4.}.get(k, 9.), floor=-6. if k == 'bell' else None)
    h = D*18/LEN; zc = {'chair': .27, 'mic': .27}.get(k, .155)*h                                                          # the thing stands above the words
    def fn(f):
        t = t_(f); u = ramp(t, -3, 24); k_ = path_cam([(-3, (-side*D*.62, -D*.80, D*.10), (side*D*.02, 0, -zc), -side*9, LEN, 18.), (3, (-side*D*.30, -D*.93, D*.04), (0, 0, -zc), -side*3, LEN, 18.), (17, (side*D*.05, -D*.97, 0.), (0, 0, -zc), side*1.5, LEN, 18.), (25, (side*D*.40, -D*.78, -D*.04), (side*D*.02, 0, -zc*.6), side*8, LEN, 18.)])(t); k_['focus'] = (0, -2, 0); q = 34*in3(ramp(t, 18, 23)) if k != 'headset' else 0; p = 34*(1-ramp(t, -1, 3))**3 if k != 'mic' else 0; return whip(k_, -side*q+side*p*0-p*0)
    Cam(cam, fn, FR); return du, lambda f: dict(bloom=.06, vig=.12, contrast=1.08, sat=1.04, clean=0. if col == RED else .75 if col == IND else 1.)

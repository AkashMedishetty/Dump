from ten.bonalu.things import *
def p1():
    c = begin(50); evening(); bonam(); X, Y, Z = setts(-90, 90, -110, 150, .6); mesh_obj('st', np.stack([X, Y, Z-2.2], -1).reshape(-1, 3), grid(*X.shape), wet_stone()); puddle([0], 300, -.75, .05)
    loc = (-14, -104, 13); F_ = Flames([0], lambda f: loc); F_.add('f', 7.6, WICK, lambda f: dict(h=1., sway=.05), px=512, lamp=9000.); F_.each(0); mesh_obj('back', [(-900, 420, -50), (900, 420, -50), (900, 420, 900), (-900, 420, 900)], [(0, 1, 2, 3)], plaster_('b-wall', ('#3F74E0',)))
    doorlight((-150, -60, 70), (0, 0, 20), 90000., 40); doorlight((130, 120, 60), (0, 0, 22), 60000., 30); g = np.random.default_rng(2); e = emission('bulb', '#FFC274', 30.)
    for i in range(24): b = ball('bulb', 2.2, e, (g.uniform(-190, 190), g.uniform(230, 400), g.uniform(60, 330)), 12); b.visible_shadow = b.visible_diffuse = False
    return dict(loc=loc, at=(0, 0, 14), lens=36, fstop=5.6, focus=(0, -10, 20))
def p2():
    k = p1(); return dict(k, loc=(-16, -52, 34), at=(0, 0, 29), lens=40, fstop=8, focus=(0, -11, 26))

def l1():
    c = begin(28); evening(); lane(-200, 2600); r = bonam(); r.location = (mid(200), 200, HEAD+2); S = women(); pd = link(bpy.data.objects.new('pad', pad_mesh())); pd.location = (mid(200), 200, HEAD-.5); o = link(bpy.data.objects.new('w', S[0])); o.location = (mid(200), 200, HEAD)
    loc = (-20, 40, 215); F_ = Flames([0], lambda f: loc); F_.add('f', 7.6, r.matrix_world @ WICK+Vector((mid(200), 200, HEAD+2)), lambda f: dict(h=1., sway=.05), px=512, lamp=30000.); F_.each(0); return dict(loc=loc, at=(mid(700), 700, 190), lens=26, fstop=8, focus=200.)
def l2():
    k = l1(); return dict(k, loc=(-60, 60, 120), at=(mid(900), 900, 130), lens=24)

def w1():
    c = begin(28); evening(); mesh_obj('g', [(-600, -400, 0), (600, -400, 0), (600, 600, 0), (-600, 600, 0)], [(0, 1, 2, 3)], principled('gg', '#5070B0', rough=.4), False); doorlight((-300, -200, 200), (0, 0, 120), 500000., 80)
    for i, d in enumerate(women()): o = link(bpy.data.objects.new('w', d)); o.location = ((i-2)*62, 0, HEAD); r = bonam('b%d' % i, False, i); r.location = ((i-2)*62, 0, HEAD+1.6)
    return dict(loc=(-60, -420, 190), at=(0, 0, 120), lens=36, fstop=11, focus=(0, 0, 100))

def w2():
    k = w1(); return dict(k, loc=(-20, -170, 175), at=(0, 0, 118), lens=36)

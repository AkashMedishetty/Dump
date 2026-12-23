"""500-580: all handled. A wall of handles in raking light: levers, bamboo, copper, chrome, microphones, clock keys, push bars, knobs. They go down in one wave from the middle, clack-clack-clack, like applause."""
from ten.handled.things import *
from ten.handled.h02_rain import bamboo
from ten.handled.h05_sound import mic
A = START['h08_all']; BOUNCES = (3, 2); L0 = 13.2; YB = -6.2; PX_, PZ = 20.6, 13.4; COLS, ROWS = range(-5, 6), range(-10, 11); AISLE = (-3, -4, -5); WAVE = 28; C = Vector((L0/2, 0, 0))          # the grip and how far it stands off; the grid; the rows left free for the word; when the wave starts
def kinds():
    """Every kind as a list of (mesh, its place), pivot at the origin, grip along x from 0 to L0, wall at y = 0."""
    br, ch = gold(), chrome('a-chrome', '#E6EAF2', .10); wh = principled('a-white', '#FBFCFE', rough=.3, coat=.5, spec=.5); bl = principled('a-blue', '#0E37C8', rough=.28, coat=.7, spec=.5); cu = principled('a-copper', '#F0905C', metal=1., rough=.18); out = []
    def disc(r, m, par, x=0., th=.9): o = turned_('disc', [(0, -th), (r-.3, -th), (r-.08, -th+.18), (r, -th+.45), (r, 0), (0, 0)], m, 64, par, (x, 0, 0)); o.rotation_euler = (-math.pi/2, 0, 0); return o
    def post(x, m, par, r=.62, to=YB): o = turned_('post', [(r, 0), (r, -to)], m, 28, par, (x, 0, 0)); o.rotation_euler = (math.pi/2, 0, 0)
    def grip(par, r, m, belly=.12, x=0., L_=L0, e=.8): o = bar(L_, r, m, par, belly, 'grip', 56, e); o.location = (x, YB, 0)
    def lever(m, m2):
        r = empty('k'); disc(3.2, m2, r); tube('neck', bez((0, .3, 0), (0, -2.6, 0), (0, -4.6, 0), (.35, -5.75, 0), (1.5, YB, 0), (3.2, YB, 0), n=8), 1.2, m, 32, 5, r); grip(r, 1.3, m, .14, .6, L0-.6); return r
    def two(m, m2, r_, belly=.12, e=.8): r = empty('k'); [(disc(1.7, m2, r, x), post(x, m2, r)) for x in (1.8, L0-1.8)]; grip(r, r_, m, belly, 0., L0, e); return r
    out.append(lever(br, br)); q = empty('k'); b = empty('b', (L0/2, YB, 0), q); bamboo(b); disc(2.6, br, q, L0/2); post(L0/2, br, q, .8); out.append(q); out.append(two(cu, br, 1.35)); out.append(two(ch, ch, 1.15)); q = empty('k'); b = empty('b', (L0/2, YB, 0), q); b.scale = (.76,)*3; mic(b); disc(2.4, wh, q, L0/2-1); post(L0/2-1, wh, q, .9, YB+1.); out.append(q)
    q = empty('k'); grip(q, 1.5, br, .3); disc(3.4, ch, q, L0/2); post(L0/2, br, q, 1.1); out.append(q); out.append(two(wh, ch, 1.7, 0., .55)); out.append(lever(ch, wh)); out.append(two(bl, wh, 1.45)); out.append(lever(wh, br)); bpy.context.view_layer.update(); R = []
    for r in out:
        L_ = []
        def walk(o):
            for c in o.children:
                if c.type == 'MESH': L_.append((c.data if not c.modifiers else bpy.data.meshes.new_from_object(c.evaluated_get(bpy.context.evaluated_depsgraph_get())), r.matrix_world.inverted() @ c.matrix_world))
                walk(c)
        walk(r); R.append(L_)
    for r in out:
        for c in list(r.children_recursive)+[r]: bpy.data.objects.remove(c)
    return R
PIVOT = {0: 0., 7: 0., 9: 0.}
def dip(x, z, t):
    """The wave: down with a clack, and up again."""
    r = math.hypot(x, z)/PX_; a = 0.
    for t0, k in ((WAVE, 1.), (WAVE+30, .8)): u = t-t0-2.5*r; a += k*34*(back(ramp(u, 0, 3), 1.6)-back(ramp(u, 5, 11), 1.5)) if u > 0 else 0.
    return a
def build(F):
    FR = list(F); w = hold(WAVE); T_ = lambda f: f-A; S = [w(T_(f)) for f in FR]; cam = begin(40); s_ = daylight(az=205, el=27, power=6.6, hex_='#FFE6C4', sky_hex='#7FA8FF', sky=.50, angle=.45); gobo(s_, (C.x, 0, 14.), 420, (3, 5), (58., 58.), 2.6, 40, 21, 40, (6, -4), 900)
    wall_y(0., paper('l-bluecard', '#1F5BEA', '#1A50D6', scale=.35), 500.); K = kinds(); inv = []
    for j in ROWS:
        if j in AISLE: continue
        for i in COLS:
            n = (i*3+j*7) % len(K)
            if (i, j) == (0, 0): n = 0
            elif n == 0: n = 1+(i*5+j) % 9
            x, z = i*PX_+(0 if j % 2 == 0 else PX_/2), j*PZ
            if n == 0 and (i, j) != (0, 0): continue
            g = empty('h'); [link(bpy.data.objects.new('p', me), g).__setattr__('matrix_basis', m) for me, m in K[n]]; pv = PIVOT.get(n, L0/2); inv.append(g); bake(g, FR, [Matrix.Translation((x+pv, 0, z)) @ Matrix.Rotation(math.radians(dip(x, z, t)), 4, 'Y') @ Matrix.Translation((-pv, 0, 0)) for t in S])
    area('front', (-60, -160, 60), (C.x, 0, 0), 110, 1.7e5, '#E6EEFF'); shine((-90, -170, 150), (C.x, 0, 0), 200, 110, 2.8, '#FFF1DA'); shine((120, -150, -40), (C.x, 0, 0), 60, 200, 2., '#FFFFFF')
    global WHERE; e = [empty('e', (x, YB, 0)) for x in (0, L0)]; WHERE = dict(e1=(e[0], (0, 0, 0)), e2=(e[1], (0, 0, 0)))
    E_ = (Vector((0, YB, 0)), Vector((L0, YB, 0))); pinned(cam, FR, T_, [(-4, dict(el=0, lens=34, fstop=8.)), (5, dict(el=0, lens=34)), (18, dict(el=-12, lens=30, n=190, yaw=-24, roll=-8)), (30, dict(el=-4, lens=34, n=136, yaw=-8, roll=-3)), (44, dict(el=2, lens=36, n=124, yaw=3, cy=745)), (62, dict(el=2, lens=36, n=134, yaw=4, cy=745)), (75, dict(el=4, lens=32)), (83, dict(el=8, lens=30))], lambda t: E_)
    return None, lambda f: dict(bloom=.08, vig=.14, contrast=1.09, sat=1.02)

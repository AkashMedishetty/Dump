"""66-144: set up. Truss shoots over the floor from behind the lens and finds its place; the lens goes down to one joint; two pins go home; then the square climbs its chains, and the lamps fly up to it."""
from ten.allset.things import *
A = 72; BOUNCES = (4, 2); SQ = 3*TL; CX, CYQ = 0., 60.+SQ/2; Z0 = 18.; JX = CX-SQ/2+2*TL; P1, P2 = 24, 30; UP0, UP1 = 32., 52.; ZT = 690.
def rise(t): u = ramp(t, UP0, UP1); return Z0+(ZT-Z0)*(u**1.7*(1-u)+back(u, .55)*u)+ring(t, UP1, 5., .9, 4.)*(t >= UP1)-0*u
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(24); hall(F, lambda f: MORN); me = truss_mesh(); root = empty('square'); bake(root, FR, [Matrix.Translation((CX, CYQ, rise(T_(f)))) for f in FR]); h = SQ/2
    seg = []                                                                                 # (start, direction) in the square's own plan
    for i in range(3): seg += [((-h+i*TL, -h+15), 0.), ((-h+i*TL, h-15), 0.), ((-h+15, -h+30+i*(SQ-60)/3), 90.), ((h-15, -h+30+i*(SQ-60)/3), 90.)]
    for k, ((x, y), a) in enumerate(seg):
        home = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(a), 4, 'Z') @ (Matrix.Diagonal(((SQ-60)/3/TL, 1, 1, 1)) if a else Matrix.Identity(4)); t0 = 4.+(0, 1.4, 1., 2.)[k % 4]+.9*(k//4) if not (k in (4, 8)) else (4.+(k == 8)*4.0); M = []; r = lambda q: hash1(k, q)-.5; hero = k == 8
        for f in FR:
            t = T_(f); u = clamp((t0-t)/12.); e = u*u*.35+u*.65; q = ring(t, t0, 1., 1.4, 2.2) if t > t0 else 0
            if hero: d = (TL*.0+26.*clamp((P1-5-t)/9.)**1.5+520*u**2, -260*u, 0)
            else: d = (r(1)*300*e+(3*q if not a else 0), -1050*e+(3*q if a else 0), 34*math.sin(math.pi*min(u*2, 1))*(.4+r(2)))
            M.append(Matrix.Translation(d) @ home @ Matrix.Rotation(math.radians(r(3)*34*u), 4, 'Z') @ Matrix.Rotation(math.radians(r(4)*90*u*u), 4, 'X'))
        bake(put(me, root), FR, M)
    # the joint that we see: a coupler, two holes, two pins
    ch = chrome('a-pin', '#F2F4F8', .05); br = brass(); y_, z_ = -h+15-12.5, 12.5; xj = JX-CX
    for y in (-12.5, 12.5):
        for z in (-12.5, 12.5):
            for x in ((-h+TL, xj)): turned_('egg', [(0, -7.5), (1.9, -7.5), (2.55, -1.6), (2.55, 1.6), (1.9, 7.5), (0, 7.5)], ch, 40, root, (x, -h+15+y, z), 'x')
    for sx, tp in ((-1, P1), (1, P2)):
        x = xj+sx*4.6; pin = empty('pin', (0, 0, 0), root); turned_('p', [(0, -5.4), (.62, -5.2), (.85, 3.2), (.85, 3.3), (1.45, 3.4), (1.55, 3.6), (1.55, 4.7), (1.4, 4.95), (0, 5.0)], ch, 48, pin); lp = [(1.2*math.cos(q), .9+1.2*math.sin(q)-.2, 0) for q in np.linspace(-1.2, 4.3, 20)]; o = tube('clip', [(x_, 0, -4.6-y__*.55) for x_, y__, _ in lp], .14, br, 10, 3, pin)
        turned_('bush', [(1.0, 2.7), (1.75, 2.9), (1.75, 3.15), (.95, 3.2)], br, 40, root, (x, y_, z_+.0)); M = []
        for f in FR: t = T_(f); u = clamp((tp-t)/5.); z = 24.*u*u if t < tp else abs(ring(t, tp, .55, 1.9, 1.6))*.8; M.append(Matrix.Translation((x, y_, z_+z+.1+(1.7 if 0 else 0))) @ Matrix.Rotation(math.radians(200*u+20), 4, 'Z') @ Matrix.Rotation(math.radians(11*u), 4, 'X'))
        bake(pin, FR, M, [T_(f) > tp-7 for f in FR])
    # chains hang from the roof; four hoists climb them, and the square with them
    cm = chain_mesh(960.); al = alu('a-truss', '#DDE2EA', .24, 0, .5)
    for sx in (-1, 1):
        for sy in (-1, 1): x, y = sx*(h-190), sy*(h-15); put(cm, None, Matrix.Translation((CX+x, CYQ+y, 992.))); hoist(root, (x, y, 66.))
    # the lamps
    H = Heads(13.); k = 0
    for sy in (-1, 1):
        for i in range(5):
            x = (i-2)*150.; t0 = 39.+1.5*i+(2.5 if sy > 0 else 0); l = H.add(root, (x, sy*(h-15), -16.)); M = []; r = lambda q, k=k: hash1(k+40, q)-.5
            for f in FR: t = T_(f); u = clamp((t0-t)/9.); q = ring(t, t0, 2.6, 1.3, 2.4) if t > t0 else 0; M.append(Matrix.Translation((x+r(1)*500*u, sy*(h-15)-260*u*u, -16.-480*u**1.3-abs(q)*.6)) @ Matrix.Rotation(math.radians(r(2)*300*u), 4, 'Z') @ Matrix.Rotation(math.radians(r(3)*200*u), 4, 'X') @ Matrix.Diagonal((13., 13., 13., 1)))
            l.root.rotation_mode = 'QUATERNION'; bake(l.root, FR, M, [T_(f) > t0-9 for f in FR]); pose_lamp(l, FR, lambda f, t0=t0, i=i: .5*(i-2)*.4*back(ramp(T_(f), t0, t0+10))+ring(T_(f), t0, .5, .7, 5.)*(T_(f) >= t0), lambda f, t0=t0: .55*back(ramp(T_(f), t0+1, t0+12), 2.4)+ring(T_(f), t0, .35, .9, 4.)*(T_(f) >= t0)); k += 1
    # cables run after it
    cb = principled('a-cable', '#1C55EE', rough=.45, spec=.4)
    for j, sx in enumerate((-1, 1)):
        P = bez((CX+sx*830, CYQ-700, 1.4), (CX+sx*640, CYQ-520, 1.4), (CX+sx*520, CYQ-330, 1.4), (CX+sx*560, CYQ-60, 1.4), (CX+sx*(h+8), CYQ+80, 1.4), n=30); Line('cable', P, 1.4, cb, FR, lambda f, j=j: 1600*out3(ramp(T_(f), 22+3*j, 42+3*j)), step=8.)
        V = []; n = 24; pts = lambda f: [(CX+sx*(h+8+26*math.sin(math.pi*u)*(1-ramp(T_(f), UP0, UP1)*.7)), CYQ+80, 1.4+(max(rise(T_(f))-16, 2.))*u) for u in np.linspace(0, 1, n)]; q = [tube_mesh(pts(f), 1.4, 10, 2) for f in FR]; o = mesh_obj('drop', q[0][0], q[0][1], cb, True)
        if len({len(v[0]) for v in q}) == 1: shape_anim(o, FR, [np.array(v[0]) for v in q])
    J = Vector((JX, CYQ+y_, Z0+z_)); area('macro', (JX-70, 0, 110), tuple(J), 50, 5.5e4, '#FFFFFF').visible_glossy = True
    global WHERE; WHERE = dict(l=(root, (-h, -h, 0)), r=(root, (h, -h, 0)))
    pc = path_cam([(-9, (-60, -540, 58), (0, 300, 80), 6., 21, 9., (0, 60, 20)), (-3, (-40, -470, 44), (0, 300, 60), 5., 22, 9., (0, 60, 20)), (3, (20, -330, 30), (60, 300, 40), 1., 23, 9., (60, 80, 20)), (10, (90, -110, 46), (JX, 80, 24), -5., 30, 9., tuple(J)), (17, (JX-26, J.y-50, 50.), (JX+1, J.y, 28.5), -7., 44, 11., tuple(J)), (24, (JX-22, J.y-45, 47.), (JX+1, J.y, 28.), -8., 47, 11., tuple(J)), (31, (JX-12, J.y-44, 45.), (JX+1, J.y, 27.5), -9., 47, 11., tuple(J)), (36, (JX-60, J.y-120, 40.), (JX-60, J.y+60, 90.), -3., 32, 9., (JX, J.y+60, 90.)), (43, (30, -330, 60), (0, 420, 330), 2., 23, 9., (0, 200, 300)), (53, (4, -500, 92), (0, 480, 480), 0., 21, 9., (0, 300, 600)), (72, (-10, -540, 110), (0, 480, 492), -1., 21, 9., (0, 300, 600))])
    Cam(cam, lambda f: pc(T_(f)), FR); return None, lambda f: dict(bloom=.09, vig=.12, contrast=1.10, sat=1.05)

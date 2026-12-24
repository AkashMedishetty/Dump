"""Behind the lectern: four spare clickers, three microphones, a sewing kit, a shoelace held together with tape, a sandwich with one bite."""
from ten.invisible.things import *
from ten.clicker.things import remote, stage_mic
BOUNCES = (4, 2)
def build(F):
    FR = list(F); sd, T = times(FR); cam = begin(50); world('#1E55FF', '#081E86', .42); w = coat('g-lect', '#F4F6FB', .34, .05, spec=.5); bl = coat('g-lect2', '#1C55EE', .40, .05); [rbox('side', 3.4, 44, 118, .8, w, loc=(s*33, 0, 59)) for s in (-1, 1)]; quad('inner', [(-32, -19, 0), (32, -19, 0), (32, -19, 118), (-32, -19, 118)], bl); [rbox('shelf', 64, 40, 2.6, .5, w, loc=(0, 1, z)) for z in (10, 43, 76)]; rbox('desk', 74, 54, 4, 1.2, w, loc=(0, 0, 118)).rotation_euler = (math.radians(-10), 0, 0)
    # above: the clickers stand in a row like glasses on a bar; one lies
    for i, x in enumerate((-21, -10.5, 0.)): r, k = remote(FR, lambda f, i=i: 1.5+4*(int(T[f]+i*3) % 9 < 3), 'rem%d' % i, body=('#F4F6FB', '#F4F6FB', '#1C55EE')[i], key_=('#1C55EE', '#1C55EE', '#F4F6FB')[i], arrow_=('#FFFFFF', '#FFFFFF', '#1C55EE')[i]); r.matrix_world = Matrix.Translation((-x-10, 6, 77.3+6.6)) @ Matrix.Rotation(math.radians(180), 4, 'Z') @ Matrix.Rotation(math.radians(76), 4, 'X')
    r, k = remote(FR, lambda f: 1.5+4*(int(T[f]+4) % 9 < 3), 'rem3'); r.matrix_world = Matrix.Translation((19, 10, 77.4)) @ Matrix.Rotation(math.radians(64), 4, 'Z')
    n = quad('note', [(23, -18.6, 96), (8, -18.6, 96.6), (8.3, -18.2, 110), (23.2, -18.6, 109.4)], principled('g-note', '#FFD65C', rough=.7)); ink = principled('g-noteink', '#1B0A55', rough=.6); text('Spares', 3.4, ink, (15.7, -18.1, 105), (math.pi/2, 0, math.pi), SEMI); text('of spares', 2.9, ink, (15.7, -18.1, 100.4), (math.pi/2, 0, math.pi), SEMI)
    # middle: three microphones, the sewing kit, the shoelace
    for i, (x, a) in enumerate(((23, 12), (13.5, 4), (3.5, -9))): m = stage_mic(FR, lambda f, i=i: 2.+3*(i == 1), 'mic%d' % i); m.matrix_world = Matrix.Translation((x, 13, 44.4+2.85)) @ Matrix.Rotation(math.radians(a), 4, 'Z') @ Matrix.Rotation(math.radians(-88.5), 4, 'X') if False else Matrix.Translation((x, 13, 44.4+2.85)) @ Matrix.Rotation(math.radians(a), 4, 'Z') @ Matrix.Rotation(math.radians(91.5), 4, 'X') @ Matrix.Rotation(math.pi, 4, 'Z')
    tin = steel_(); g = np.random.default_rng(3); X, Y, Z = -17., 6., 44.3; rbox('tin', 21, 14, 3.4, 1., tin, loc=(X, Y, Z+1.7)); rbox('tinin', 19.6, 12.6, .3, .6, principled('g-tinin', '#0E2A8C', rough=.5), loc=(X, Y, Z+3.5)); lid = rbox('tinlid', 21, 1., 14, .4, coat('g-tinlid', '#1C55EE', .35, .05), loc=(X, Y-7.6, Z+9.6)); lid.rotation_euler = (math.radians(12), 0, 0); text('Just in case', 2.3, principled('g-cw', '#FFFFFF', rough=.5), (X, Y-6.6, Z+9.4), (math.pi/2-.21, 0, math.pi), SEMI)
    for i, c in enumerate(('#FFFFFF', '#1C55EE', '#FFC24E', '#101B4C', '#7FAEFF')):
        x = X-7.6+3.8*i; lathe('spool', [(0, 0), (1.6, 0), (1.6, .4), (1.05, .6), (1.05, 3.4), (1.6, 3.6), (1.6, 4.), (0, 4.)], principled('g-wood', '#D9AE72', rough=.5), 28, None, (x, Y+1.4, Z+3.5)); z = np.linspace(.6, 3.4, 90); lathe('thread', [(1.32+.05*abs(math.sin(q*22)), q) for q in z], principled('g-thr%d' % i, c, rough=.75, sheen=.4), 28, None, (x, Y+1.4, Z+3.5))
    tube('needle', [(X-4, Y+6.6, Z+4.0), (X+4.6, Y+6.2, Z+4.3)], .07, tin, 8, 2); tube('lace', bez((-31, 14, 44.8), (-24, 17, 44.8), (-14, 15, 44.8), (-6, 18, 44.8), n=20), .34, principled('g-lace', '#F6F8FC', rough=.8), 10, 3); lathe('lacetape', [(0, 0), (.62, 0), (.66, .1), (.66, 4.4), (.62, 4.5), (0, 4.5)], principled('g-tapeblue', '#1C55EE', rough=.45), 20, None, (-21.5, 16.5, 44.95)).rotation_euler = (0, math.radians(90), math.radians(-10))
    # below: the sandwich
    lathe('plate', [(0, .5), (9, .5), (12.6, 1.6), (13, 1.5), (9.4, 0), (0, 0)], principled('g-china', '#F7F8FA', rough=.16, coat=.8, coat_rough=.03), 72, None, (4, 8, 11.4)); br, k = fresh('g-bread', '#FBEBCB', rough=.85)
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; K_(bump(noise(P, 2.4, 5, .72), .8, .25), b.inputs['Normal']); K_(mix_(rng(noise(P, 1.3, 5, .7), .35, .7, 0, 1), '#FFF3DA', '#F2D7A2'), b.inputs['Base Color'])
    from mathutils.geometry import tessellate_polygon
    T3 = [(-9.5, -5.5), (9.5, -5.5), (-1.2, 8.5)]; bite = (3.9, 0.1, 3.1)
    def tri_(sc, wav=0.):
        P = []; 
        for (a, b) in zip(T3, T3[1:]+T3[:1]):
            for u in np.linspace(0, 1, 40, endpoint=False): p = (a[0]+(b[0]-a[0])*u, a[1]+(b[1]-a[1])*u); P.append((p[0]*sc, p[1]*sc))
        out = []; 
        for i, (x, y) in enumerate(P):
            d = math.hypot(x-bite[0], y-bite[1])
            if d < bite[2]: a = math.atan2(y-bite[1], x-bite[0]); continue
            out.append((x, y))
        i0 = next(i for i in range(len(out)) if math.dist(out[i], out[(i+1) % len(out)]) > 1.2); a, b = out[i0], out[(i0+1) % len(out)]; t0, t1 = math.atan2(a[1]-bite[1], a[0]-bite[0]), math.atan2(b[1]-bite[1], b[0]-bite[0]); t1 = t1 if t1 > t0 else t1+2*math.pi; t1 = t1-2*math.pi if (t1-t0) < math.pi else t1; arc_ = [(bite[0]+(bite[2]+.28*abs(math.sin(7*(t-t0))))*math.cos(t), bite[1]+(bite[2]+.28*abs(math.sin(7*(t-t0))))*math.sin(t)) for t in np.linspace(t0, t1, 40)[1:-1]]; return out[:i0+1]+arc_+out[i0+1:]
    def slab(z0, z1, mat, sc=1., wav=0.): P = tri_(sc); n = len(P); q = [(x, y, z0+wav*math.sin(i*.9)) for i, (x, y) in enumerate(P)]+[(x, y, z1+wav*math.sin(i*.9)) for i, (x, y) in enumerate(P)]; return mesh_obj('slab', q, [tuple(range(n))[::-1], tuple(range(n, 2*n))]+[(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)], mat, False)
    L = [slab(0, 1.7, br), slab(1.75, 2.0, principled('g-salad', '#5FA24A', rough=.5), 1.07, .16), slab(2.05, 2.7, principled('g-tomato', '#E0533A', rough=.3, coat=.4), .97), slab(2.75, 3.15, principled('g-cheese', '#FFC64A', rough=.45), 1.04), slab(3.2, 4.9, br)]
    for o in L: o.matrix_world = Matrix.Translation((4, 8, 13.2)) @ Matrix.Rotation(math.radians(198), 4, 'Z')
    area('lamp', (-10, 120, 150), (0, 0, 70), 26, 2.2e5, '#FFE7C0'); area('cool', (70, 110, 40), (0, 0, 50), 40, 1.1e5, '#A9C6FF'); area('low', (-40, 90, 20), (4, 8, 14), 20, 2.0e4, '#FFF3E0'); [area('slot', (0, 14, z), (0, 4, z-20), 50, 5200, '#FFE2B4', 5) for z in (74.5, 41.5)]; bokeh(14, (-200, 200, -260, -200, 20, 200), 3, (4, 8), .6, 5.)
    ch = chrome(); tube('goose', bez((-15, -16, 119), (-15, -16, 134), (-13, -12, 146), (-8, -3, 150), n=16), .6, ch, 12, 3)
    # and what else one needs
    from line.props import tape_roll
    tape_roll((-25, 12, 77.4), 4.6, 3.3, 4.8, '#F2F4FA', 'g-r1'); tape_roll((-25, 12, 82.3), 4.6, 3.3, 4.8, '#1C55EE', 'g-r2'); pn = principled('g-batt', '#F4F6FB', rough=.35, coat=.4); tp_ = gold_()
    for i in range(6): q = empty('batt', (24.5-2.7*(i % 3), 14, 11.4+1.3+(2.5 if i > 2 else 0))); lathe('cell', [(0, -2.4), (1.25, -2.4), (1.25, 1.2)], pn, 28, q).rotation_euler = (math.pi/2, 0, 0); lathe('cap', [(1.25, 1.2), (1.25, 2.4), (.5, 2.4), (.5, 2.7), (0, 2.7)], tp_, 28, q).rotation_euler = (math.pi/2, 0, 0)
    bt = principled('g-bottle', '#DCEBFF', rough=.05, trans=.85, ior=1.2, spec=.5); lathe('bottle', [(0, 0), (3.2, 0), (3.4, .4), (3.4, 14), (3.0, 16.4), (1.5, 19), (1.5, 21), (0, 21)], bt, 48, None, (-23, 9, 11.3)); lathe('label', [(3.45, 5), (3.45, 11)], principled('g-label', '#1C55EE', rough=.5), 48, None, (-23, 9, 11.3)); lathe('bcap', [(1.75, 20), (1.75, 22), (0, 22)], principled('g-label', '#1C55EE', rough=.5), 32, None, (-23, 9, 11.3)); drape(900, 700, -520, folds=24, amp=14); area('hallwash', (0, -300, 420), (0, -520, 200), 260, 1.6e6, '#8FB4FF')
    pc = path_cam([(-3, (-22, 214, 92), (0, 0, 63), 2., 50, 5.6), (0, (-20, 208, 90), (0, 0, 63), 1.6, 50, 5.6), (13, (-4, 188, 78), (0, 0, 61.5), 0., 50, 5.6), (18, (0, 176, 72), (0, 0, 57), -.5, 50, 5.6), (28, (5, 76, 33), (3.6, 6, 17.4), 1., 50, 5.6), (36, (4, 70, 31), (3.6, 6, 17.), 1.6, 51, 5.6), (39, (4, 69, 31), (3.6, 6, 17.), 1.8, 51, 5.6)])
    def fn(f): k = pc(T[f]); k['focus'] = k['loc'][1]-11.; k['fstop'] = float(np.interp(T[f], (0, 18, 28), (11, 9, 6.3))); return k
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.12, vig=.18, contrast=1.08, sat=1.03, clean=.75)

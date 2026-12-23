"""144-198: approve. A slider as long as an arm; the tile is its knob. Shoved over, its groove turns blue and a tick of white enamel springs up. Then the lens falls back, and a whole wall of them says yes, in a wave."""
from ten.app.things import *
A = START['p03_approve']; BOUNCES = (8, 2); SW, SH, DX, DZ = 45., 17., 52., 23.; KX = SW/2-SH/2; SHOVE = 9.
def pill_(w, h, n=16): return sq(w, h, h/2-.001, n)
def tick(w, th):
    P = np.array([(-.52, .06), (-.14, -.34), (.55, .42)])*w; r = .115*w; L_, R_ = offset(P, r), offset(P, -r); cap = lambda c, d: [c+r*np.array([d[0]*math.cos(a)-d[1]*math.sin(a), d[0]*math.sin(a)+d[1]*math.cos(a)]) for a in np.linspace(-math.pi/2, math.pi/2, 13)[1:-1]]; e0 = (P[1]-P[0])/np.linalg.norm(P[1]-P[0]); e1 = (P[2]-P[1])/np.linalg.norm(P[2]-P[1])
    return slab_part(np.vstack([R_, cap(P[2], e1), L_[::-1], cap(P[0], -e0)]), 0, th, .35*r, 5)
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(40); s_ = daylight(az=238, el=36, power=5.4, hex_='#FFE6C4', angle=.5); up = Matrix.Rotation(math.pi/2, 4, 'X'); wh = white_(); gr = white_('a-trough', '#DDE4F2', .4); bl = blue_('a-on', '#1C55EE', .25); milk = principled('a-enamel', '#FFFFFF', rough=.18, coat=1., coat_rough=.03, spec=.5, emit=.06)
    plane_('w', -900, 900, -900, 900, white_('a-wallw', '#F2F3F4', .5)).matrix_world = up
    # parts, once: bezel (a ring), trough, blue filling, tick, knob
    a, b, c = pill_(SW+3., SH+3.), pill_(SW+.6, SH+.6), pill_(SW, SH); n = len(a); R = [(a, 0), (a, 1.4), (inset(a, .16), 1.85), (inset(a, .5), 2.0), (inset(b, -.35), 2.0), (inset(b, -.1), 1.85), (b, 1.5), (b, .3)]; V = np.vstack([np.c_[p, np.full(n, z)] for p, z in R]); Fc = [(k*n+i, k*n+(i+1) % n, (k+1)*n+(i+1) % n, (k+1)*n+i) for k in range(len(R)-1) for i in range(n)]
    bez_ = mesh_obj('bezel', V, Fc, wh, True); tr = mesh_obj('trough', np.c_[b, np.full(n, .3)], [tuple(range(n))], gr, False); tk = mesh_obj('tick', *tick(11.5, 1.7), milk, True)
    knob = mesh_obj('knob', *slab_part(sq(14.6, n=8), 1.2, 3.9, .5, 4), blue_('a-knob', '#1C55EE', .16), True); lt = letters3('app', 5.6, principled('a-milk', '#FFFFFF', rough=.35, spec=.4, coat=.3, emit=.10), 3.85, 4.02, None, .02, loc=(0, .16)); dg = bpy.context.evaluated_depsgraph_get(); lm = bpy.data.meshes.new_from_object(lt.evaluated_get(dg)); lm.transform(Matrix.Translation(lt.location)); proto = dict(bezel=bez_.data, trough=tr.data, tick=tk.data, knob=knob.data, let=lm)
    for o in (bez_, tr, tk, knob, lt): bpy.data.objects.remove(o)
    link_ = lambda n_: link(bpy.data.objects.new(n_, proto[n_]))
    # the blue that follows the knob: a pill that grows from the left end
    base = np.array(c); right = base[:, 0] > 0
    def fill(x): v = base.copy(); v[right, 0] += x-KX; return np.c_[v, np.full(n, .42)]
    def x_of(t, t0): return -KX+2*KX*back(ramp(t, t0, t0+8.), .9)
    for i in range(-5, 6):
        for j in range(-11, 12):
            hero = i == 0 and j == 0; d = math.hypot(i*DX, j*DZ); t0 = SHOVE if hero else 25.+d/11.; X, Z = i*DX, j*DZ; G = Matrix.Translation((X, 0, Z)) @ up
            if not hero and T_(FR[-1]) < 20 and d > 120: continue
            for nm in ('bezel', 'trough'): link_(nm).matrix_world = G
            xs = [x_of(T_(f), t0) for f in FR]; fo = mesh_obj('on', fill(xs[0]), [tuple(range(n))], bl, False); fo.matrix_world = G
            if max(xs)-min(xs) > 1e-3: shape_anim(fo, FR, [fill(min(x, KX)) for x in xs])
            if hero:
                k = glass_tile('knob', 14.6); bake(k, FR, [G @ Matrix.Translation((x, 0, 1.2)) for x in xs]); global WHERE; WHERE = dict(knob=(k, (0, 0, 2)))
            else:
                for nm in ('knob', 'let'): bake(link_(nm), FR, [G @ Matrix.Translation((x, 0, 0)) for x in xs])
            t1 = t0+6.; q = link_('tick'); M = []
            for f in FR: u = clamp((T_(f)-t1)/8.); s = back(u, 2.4); M.append(G @ Matrix.Translation((-SW*.235, .2, .42-1.9*(1-min(s, 1))+4.8*max(s-1, 0))) @ Matrix.Rotation(math.radians(-24*(1-s)), 4, 'X'))
            bake(q, FR, M, [T_(f) > t1-.5 for f in FR])
    gobo(s_, (0, 0, 0), 150, (3, 4), (44., 44.), 2.4, 44, 12, 34, (6, 0), 0); area('strip', (-60, -60, 60), (0, 0, 0), 12, 50000., '#FFFFFF', 120); area('low', (50, -90, -50), (0, 0, 0), 60, 26000., '#BFD2FF')
    pc = path_cam([(-4, (-KX+3, -34., 8.), (-KX, 0, .5), 7., 40, 8.), (6, (-KX+5, -40., 11.), (-KX+3, 0, -1.), 8., 38, 8.), (17, (14., -66., 13.), (3., 0, -7.), 5., 34, 8.), (27, (12., -76., 2.), (1.5, 0, -10.), -2., 34, 8.), (42, (-20., -170., -36.), (-2., 0, -12.), -9., 30, 8.), (50, (-14., -205., -30.), (0, 0, -8.), -6., 30, 8.), (58, (0, -120., -4.), (0, 0, 0.), 0., 30, 8.)])
    def fn(f): k = pc(T_(f)); k['focus'] = (k['at'][0], -2, k['at'][2]); return k
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.08, vig=.13, contrast=1.09, sat=1.02)

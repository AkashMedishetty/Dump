"""320-500: the lens has gone up past a lamp and looks down on it. It climbs, and lamp after lamp lights along the tables, until the tables are the PhE mark, white in warm light in the blue hall. At the end it falls back on to that first lamp."""
from ten.ramzan.hall import *
from reels.kit import flat_mark, path, W as WM, DOT, RD
A = START['r05_mark']; BOUNCES = (12, 2); TREE = True; TW = 128.; K = TW/WM; MW = 840*K; CL = 46; DIVE = 163          # table width in cm; the size of the mark; frames of the climb; the fall begins
def ways():
    """Along the middle of every stroke: (points in cm, length)."""
    out = []
    for id_ in ('P', 'h-stem', 'h-arch', 'E-top', 'E-bowl'): u, q, t, n = path(id_, 4.); q = np.asarray(q)*K; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; out.append((q, d))
    return out
def lamps():
    """Where the lamps hang and when each lights: in the order in which the mark is written."""
    P = []; t = -7.; WAY = ways()
    for (q, d), n0 in zip(WAY, (0, 0, 1, 0, 0)):
        n = max(2, int(round(d[-1]/105.))+1); s = np.linspace(0, d[-1], n)[n0:]
        for a in s: P.append((np.interp(a, d, q[:, 0]), np.interp(a, d, q[:, 1]), t, 0)); t += .72
    for i, c in enumerate(DOT.values()): P.append((c[0]*K, c[1]*K, t+2+i*2.5, 1))
    return P
LP = lamps(); HERO = Vector((LP[0][0], LP[0][1], 0.))
def pose(f):
    t = f-A; u = 1-(1-ramp(t, -2, CL))**2.3; v = in3(ramp(t, DIVE, 181)); D0, D1 = 95., 4780.*(1-.045*smooth(ramp(t, CL-14, DIVE))); D = math.exp(mix(math.log(D0), math.log(D1), u)); D = math.exp(mix(math.log(D), math.log(30.), v)); w = smooth(ramp(math.log(D), math.log(620.), math.log(4500.))); c = HERO.lerp(Vector((0, -MW*.165, 0)), w); r = math.radians(-16*math.sin(math.pi*ramp(t, 4, CL))+30*v); tl = .16-.05*w+.95*(1-smooth(ramp(t, -1, 13))); at_ = c+Vector((0, 0, LZ+8)); return dict(loc=(at_.x+D*math.sin(tl)*.0, at_.y-D*math.sin(tl), at_.z+D*math.cos(tl)), at=tuple(at_), up=(math.sin(r), math.cos(r), .02), roll=0., lens=33, fstop=8., focus=float(max(20., D-6)))
def outline(V, F):
    """The rim of a flat sheet as closed loops, counter-clockwise."""
    E = {}; [E.__setitem__((f[i], f[(i+1) % len(f)]), 1) for f in F for i in range(len(f))]; nx = {a: b for a, b in E if (b, a) not in E}; L_ = []
    while nx:
        a, b = nx.popitem(); q = [a]
        while b != a and b in nx: q.append(b); b = nx.pop(b)
        L_.append(np.array([V[i] for i in q]))
    return L_
def even(P, step): P = np.vstack([P, P[:1]]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; s = np.linspace(0, d[-1], max(8, int(d[-1]/step)), endpoint=False); Q = np.stack([np.interp(s, d, P[:, i]) for i in (0, 1)], 1); T = np.roll(Q, -1, 0)-np.roll(Q, 1, 0); T /= np.linalg.norm(T, axis=1)[:, None]; return Q, np.stack([T[:, 1], -T[:, 0]], 1)
def build(F):
    bpy.context.scene.cycles.transmission_bounces = 12; FR = list(F); T_ = lambda f: f-A; cam = begin(33); world('#6F95FF', '#6F95FF', .55); g = np.random.default_rng(4); cl = cotton('r-cloth', '#F6F3EC', '#E9E5DC', 1.7, .85, 0.)
    fl, k = fresh('r-inlay', '#1240D2', rough=.22, coat=.3, coat_rough=.08, spec=.5)
    if k:                                                                                    # the floor: blue stone with fine joints
        b, N, K_, M, rng, noise, mix_, *_ = k; P = N('ShaderNodeSeparateXYZ'); K_(N('ShaderNodeTexCoord').outputs['Object'], P.inputs[0]); j = lambda v: M('LESS_THAN', M('PINGPONG', v, 120.), 1.6); K_(mix_(M('MULTIPLY', M('MAXIMUM', j(P.outputs[0]), j(P.outputs[1])), .6), mix_(rng(noise(N('ShaderNodeTexCoord').outputs['Object'], .0016, 4, .6), .35, .65, 0, 1, True), '#0E36BE', '#1648E2'), '#0A2A9A'), b.inputs['Base Color'])
    mesh_obj('floor', [(-6000, -6000, ZF), (6000, -6000, ZF), (6000, 6000, ZF), (-6000, 6000, ZF)], [(0, 1, 2, 3)], fl, False)
    pl, sm_ = plate_obj(12.6, seg=48), plate_obj(7.2, seg=32); gl = turned_('glass', [(r, z) for r, z in glass_prof()], clear('r-glass', 1.5, '#FBFDFF', .5), 28); wa = turned_('water', water_prof(9.85), clear('r-water', 1.333, '#FBFDFF', .5), 28); ch = chair_mesh(); D3 = [date(3+i, 4.8, 1.2, False) for i in range(3)]; tpl = [pl, sm_, gl, wa]
    for V, Fc, kind in flat_mark(MW):
        mesh_obj('top', [(x, y, 0) for x, y in V], [tuple(q) for q in Fc], cl, False)
        for q in outline(V, Fc):
            S_, n = even(q, 5.); m = len(S_); f_ = np.sin(np.arange(m)*.95+3*np.sin(np.arange(m)*.11)); R = [(0., 0.), (.4, -.6), (1.2+.5*f_, -8.), (2.2+2.6*f_, -40.), (2.8+3.6*f_, ZF+1)]; P = np.stack([np.c_[S_+n*np.broadcast_to(np.asarray(o, float), (m,))[:, None], np.full(m, z)] for o, z in R]); grid_obj('skirt', P[::-1], cl, True)
            C_, n = even(q, 45.)
            for (x, y), (nx, ny) in zip(C_, n):
                a = math.atan2(ny, nx); inst(ch, (x+nx*25, y+ny*25, 0), 'chair', a+g.normal(0, .05)); inst(pl.data, (x-nx*19, y-ny*19, .02), 'plate'); inst(gl.data, (x-nx*39+ny*7, y-ny*39-nx*7, .02), 'glass'); inst(wa.data, (x-nx*39+ny*7, y-ny*39-nx*7, .02), 'water')
    for q, d in ways():
        for a in np.arange(40, d[-1]-20, 105.)+12: x, y = np.interp(a, d, q[:, 0]), np.interp(a, d, q[:, 1]); inst(sm_.data, (x, y, .02), 'small'); [inst(o.data, (x+2.6*math.cos(j*2.1+a), y+2.6*math.sin(j*2.1+a), .35), 'date', j*2.1+a+1.4) for j, o in enumerate(D3)]
    for o in tpl+D3: o.location = (0, 0, -900)
    # the lamps, each with a clock of its own
    LM = lamp_meshes(FR, 1., True)
    for i, (x, y, t0, big) in enumerate(LP):
        on = (lambda f, t0=t0: smooth(ramp(T_(f), t0, t0+5))*(1+.5*math.exp(-max(0, T_(f)-t0-3)/7.))) if i else (lambda f: 1.); s = 1.55 if big else 1.; e = empty('lamp', (x, y, LZ+(30 if big else 0))); e.scale = (s, s, s); own = [inst(me, (0, 0, 0), 'lamp', .3*i, e) for me in LM[:3]]; [bake_value(o, 'color', FR, [on(f) for f in FR]) for o in own]
        shine((x, y, LZ+(28 if big else -1.)), FR, lambda f, on=on, big=big: (330000. if big else 165000.)*on(f), 5.)
    s = sun('moon', (.45, -.5, -.74), 1.15, '#8FB2FF', .30); d = Vector((.45, -.5, -.74)).normalized(); s_ = dict(dir=tuple(d)); o, M_, q = jaali(s_, (0, 0, ZF), 9500, 620., 92., (20, 26), 3000, 8.); bake(o, FR, [Matrix.Translation(q.to_3x3() @ Vector((1.1*T_(f), .5*T_(f), 0))) @ M_ for f in FR]); o.visible_diffuse = False
    Cam(cam, pose, FR); return None, lambda f: dict(bloom=.13, vig=.12, contrast=1.04, sat=1.05)

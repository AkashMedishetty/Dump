"""480-624: out of the dot. It lies on the floor of the entrance hall, at night, and the ways that all the dots have gone are the PhE mark. Then it gets light, the lens comes down with the case, and the film begins again."""
from ten.follow.hall import *
from ten.follow import hall as H_
from remember.floor import path, W, RD, DOT
A = START['d05_mark']; K_M = 1.; DAWN = (98, 134)
E_T = {'P': (5, 26), 'h-stem': (10, 21), 'h-arch': (17, 29), 'E-top': (21, 32), 'E-bowl': (16, 34)}; D_T = {'P': 30, 'h': 33, 'E': 36}
def beam(name, F, k, hex_='#FFFFFF', x=None):
    """White light on the floor, k(f) strong; at 0 it is not there."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K_ = nt.nodes.new, nt.links.new; e, t, mx, o = N('ShaderNodeEmission'), N('ShaderNodeBsdfTransparent'), N('ShaderNodeMixShader'), N('ShaderNodeOutputMaterial'); V = [k(f) for f in F]; bake_value(nt, mx.inputs[0].path_from_id('default_value'), F, [min(1., v) for v in V]); c0, c1 = lin('#1C6BFF'), lin(hex_); X = [(0. if hex_ == '#1C6BFF' else 1.) if x is None else x(f) for f in F]
    _, _, M, rng, noise, mix_, mapping, attr, bump, _ = node_kit(m); P = N('ShaderNodeNewGeometry').outputs['Position']; vn = noise(P, .02, 7, .62, 2.6); gr = M('MULTIPLY', rng(noise(P, 1.1, 5, .75), .3, .7, .74, 1.1), rng(M('ABSOLUTE', M('SUBTRACT', vn, .5)), 0, .03, .72, 1., True)); st = N('ShaderNodeValue'); bake_value(nt, st.outputs[0].path_from_id('default_value'), F, [.85+.9*q for q in X]); K_(M('MULTIPLY', st.outputs[0], gr), e.inputs[1])          # the stone shows through
    [bake_value(nt, e.inputs[0].path_from_id('default_value'), F, [c0[i]+(c1[i]-c0[i])*q for q in X], i) for i in range(3)]; K_(t.outputs[0], mx.inputs[1]); K_(e.outputs[0], mx.inputs[2]); K_(mx.outputs[0], o.inputs[0]); return m
def night(F, w):
    T_ = lambda f: f-A; day = lambda f: float(smooth(ramp(T_(f), *DAWN))); C2 = lambda q: np.array([q[0]*K_M+p.MX, q[1]*K_M+p.MY]); h = W/2*K_M
    # the light: a blue night through the panes, then the sun comes up and climbs to where it stands in the first frame
    s = w['sun']; e1 = s.data.energy; bake_value(s.data, 'energy', F, [e1*day(f)**1.3 for f in F]); M = []
    for f in F: a, e = math.radians(201-16*(1-day(f))), math.radians(34-22*(1-day(f))); d = Vector((-math.cos(a)*math.cos(e), -math.sin(a)*math.cos(e), -math.sin(e))); M.append(d.to_track_quat('-Z', 'Y').to_matrix().to_4x4())
    bake(s, F, M); mo = sun('moon', (1, .42, -.86), 1., '#5E8FFF', .5); bake_value(mo.data, 'energy', F, [.62*(1-day(f)) for f in F]); nt = bpy.context.scene.world.node_tree; bg = [n for n in nt.nodes if n.type == 'BACKGROUND']
    for b in bg: v = b.inputs[1].default_value; bake_value(nt, b.inputs[1].path_from_id('default_value'), F, [v*mix(.20 if b.inputs[0].links else .42, 1., day(f)) for f in F])
    g = next(b for b in bg if not b.inputs[0].links).inputs[0]; c1 = list(g.default_value)[:3]; c0 = lin('#2A5CFF'); [bake_value(nt, g.path_from_id('default_value'), F, [c0[i]+(c1[i]-c0[i])*day(f) for f in F], i) for i in range(3)]
    low = [p.lens_end(f)['loc'][2] < TOP-70 for f in F]; [bake_vis(o, F, low) for o in w['ceil']]
    off = lambda f: 1-float(smooth(ramp(T_(f), 100, 114)))
    if off(F[0]) > 0:
        m = beam('f-beam', F, off); full = [T_(f) >= 38 for f in F]; heads = beam('f-heads', F, off, '#1C6BFF')
        for id_, (a, e) in E_T.items():
            u, q, t, n = path(id_, 4.); q = np.array([C2(v) for v in np.vstack([q[0]-t[0]*W/2, q, q[-1]+t[-1]*W/2])]); L_ = np.linalg.norm(np.diff(q, axis=0), axis=1).sum(); gr = lambda f, a=a, e=e, L_=L_: max(.01, L_*float(smooth(ramp(T_(f), a, e)))) if T_(f) > a else .01; l = Line('S'+id_, np.c_[q, np.full(len(q), .1)], h, m, F, gr, lambda f: 0., .012, 12, 6.); bake_vis(l.o, F, [a < T_(f) < 38 for f in F]); hd = lathe('head', [(0, .8), (26, .8)], heads, 48); bake(hd, F, [Matrix.Translation((*l.at(max(gr(f)-h, 0))[:2], 0)) for f in F], [a < T_(f) < e+1 for f in F]); hd.visible_shadow = l.o.visible_shadow = False
        V, Fm, _ = flat_mark(840., 0, 0)[0]; so = mesh_obj('solid', [(x+p.MX, y+p.MY, .5) for x, y in V], Fm, m, False); so.visible_shadow = False; bake_vis(so, F, full)
        for i_, c in DOT.items():
            x, y = C2(c); t0 = D_T[i_]; sz = (lambda f: 1.+.25*math.exp(-(T_(f)-36)/2.6)*math.cos((T_(f)-36)*1.1)*(T_(f) >= 36)) if i_ == 'E' else (lambda f, t0=t0: max(.001, float(back(ramp(T_(f), t0-3, t0+4), 2.6)))); md = beam('f-d'+i_, F, off, '#FFFFFF', lambda f, t0=t0: float(smooth(ramp(T_(f), t0, t0+5)))); o = lathe('dot', [(0, .9), (RD*K_M, .9)], md, 72); o.visible_shadow = False; bake(o, F, [Matrix.Translation((x, y, 0)) @ Matrix.Diagonal((sz(f), sz(f), 1, 1)) for f in F])
            l = area('dl', (x, y, 5), (x, y, 200), 40, 1., '#CFE0FF'); l.visible_glossy = l.visible_camera = False; bake_value(l.data, 'energy', F, [5e3*off(f)*(T_(f) >= t0) for f in F])
    for x, y in ((484, -1290), (C2(DOT['P'])[0]-60, C2(DOT['P'])[1]-4)):                    # a little light on those who wait
        l = area('wait', (x-60, y-120, 460), (x, y, 30), 160, 1., '#BFD2FF', None, 90); l.visible_glossy = l.visible_camera = False; bake_value(l.data, 'energy', F, [3.2e4*off(f)*float(smooth(ramp(T_(f), 8, 20))) for f in F])
    # two others wait by their own dots, and are off as soon as it is light
    for n_, i_, (dx, dy), yw, t0 in (('gold', 'P', (-60, -4), 14, 98),):
        c = C.Case(w['shells'][n_], size=(37., 22., 49.)); x, y = C2(DOT[i_]); mv = lambda f, t0=t0: 1500*in2(ramp(T_(f), t0, t0+34)); sd = 0; bake(c.root, F, [Matrix.Translation((x+dx+sd*mv(f)*.12, y+dy-mv(f), 0)) @ Matrix.Rotation(math.radians(mix(yw+7*math.exp(-(T_(f)-84)/3.)*math.sin((T_(f)-84)*1.1)*(T_(f) >= 84), 180, float(smooth(ramp(T_(f), t0-6, t0+3))))), 4, 'Z') for f in F])
    Cam(w['cam'], p.lens_end, F); q = lambda f: float(np.interp(T_(f), [0, 98, 134, 144], [1, 1, 0, 0])); return None, lambda f: dict(bloom=.07+.12*q(f), vig=.12+.06*q(f), contrast=1.08, sat=1.03, ev=.45*q(f))
def build(F): return H_.build(F, night)

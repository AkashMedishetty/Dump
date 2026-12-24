"""352-432: a sheet is lifted out of still blue water against the sun. From its lit side it is only white; the lens goes round its edge, and there it stands, inside the paper: the bowl of the E, brighter than the sheet, with the shadow of leaves behind it."""
from ten.mark.things import *
A = START['m06_water']; BOUNCES = (5, 3); SW, SH_ = 14.8, 21.; K = .0880; MID = 13.6
LEAF = (-10.5, 5.5, 1, .42)
def rise(t): return -SH_*.93+ (SH_*.93+3.2)*smooth(ramp(t, -8, 24))**.92+.22*math.sin(max(0, t-22)*.24)*math.exp(-max(0, t-22)/30.)          # height of the lower edge over the water
def sheet_mat():
    """Laid paper: fine lines from the mould, chain lines across, clouds of fibre; where the wire was, the sheet is thin and lets more light through."""
    m, k = fresh('m-laid', '#FFFFFF', rough=.9, spec=.08); b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; nt = m.node_tree
    n = 900; box = (-SW/2, SW/2, 0, SH_); X, Y = mesh_xy(box, n); P = part('E-bowl', K, (0, 0), False, (374., 108.))+[0, 11.4]; d = near(P, X, Y)[0]-LR*K; c = spot('E', K, (0, 0), False, (374., 108.))+[0, 11.4]; wm = np.clip(-d/.07+.5, 0, 1); rim = np.exp(-((d-.02)/.07)**2); laid = .5+.5*np.cos(Y*2*math.pi/.17); chain = np.exp(-(((X+100) % 2.6-1.3)/.045)**2)+.4*np.exp(-(((X+100) % 2.6-1.3)/.22)**2); g = np.random.default_rng(3); cl = sum(a*(lambda q: q/q.std())(gaussian_filter(g.normal(0, 1, X.shape), s)) for a, s in ((.045, 3), (.05, 9), (.04, 30)))
    D = .36+cl+.055*laid*(1-wm)+.07*chain*(1-wm)+.60*wm-.13*rim; im = image('laid', np.stack([D, wm, laid*.5+chain*.5-rim*.6], -1).astype(np.float32)); t = N('ShaderNodeTexImage'); t.image = im; t.interpolation = 'Cubic'; t.extension = 'EXTEND'; K_(N('ShaderNodeUVMap').outputs[0], t.inputs[0]); s = N('ShaderNodeSeparateColor'); K_(t.outputs[0], s.inputs[0]); Po = N('ShaderNodeTexCoord').outputs['Object']; hy = N('ShaderNodeSeparateXYZ'); K_(Po, hy.inputs[0])
    wet = rng(M('ADD', hy.outputs[2], M('MULTIPLY', noise(Po, .35, 4, .6), 7.)), 5., 9., 1, 0, True); K_(bump(M('ADD', s.outputs[2], M('MULTIPLY', noise(Po, 7., 5, .7), 1.2)), .28, .02), b.inputs['Normal']); K_(M('SUBTRACT', .9, M('MULTIPLY', wet, .55)), b.inputs['Roughness']); K_(mix_(M('MULTIPLY', wet, .22), '#FFFFFF', '#C9D6F2'), b.inputs['Base Color'])
    o = next(q for q in nt.nodes if q.type == 'OUTPUT_MATERIAL'); tr, mx = N('ShaderNodeBsdfTranslucent'), N('ShaderNodeMixShader'); cc = N('ShaderNodeCombineColor'); e = M('MAXIMUM', s.outputs[0], .05); K_(e, cc.inputs[0]); K_(M('MULTIPLY', e, .99), cc.inputs[1]); K_(M('MULTIPLY', e, .97), cc.inputs[2]); K_(cc.outputs[0], tr.inputs[0]); mx.inputs[0].default_value = .72; K_(b.outputs[0], mx.inputs[1]); K_(tr.outputs[0], mx.inputs[2]); K_(mx.outputs[0], o.inputs['Surface']); return m
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(40); s_ = daylight(az=70, el=33, power=9.5, hex_='#FFE3B8', sky_hex='#5E93FF', sky=.55, angle=.5)
    _, lv = gobo(s_, (0, 0, 15.), 34, (1, 1), (14., 18.), .01, 46, 21, 20, (-3, 5), 0)
    d_ = Vector(s_['dir']); lv.matrix_world = Matrix.Translation(Vector((0, 0, 14.))-d_*34) @ d_.to_track_quat('-Z', 'Y').to_matrix().to_4x4() @ Matrix.Translation((LEAF[0], LEAF[1], 0)) @ Matrix.Diagonal((LEAF[2]*LEAF[3], LEAF[3], LEAF[3], 1))
    # the sheet: it hangs in two brass clips, bends a little, sways as it comes up
    n, m = 40, 56; u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, m)); mt = sheet_mat(); g = np.random.default_rng(7); ed = lambda q, k: .05*np.sin(q*31+k)+.03*np.sin(q*67+2*k)
    def shape(t): sw = .9*math.exp(-max(0, t-20)/22.); y = (.55*np.sin(u*3.0+t*.10+v*1.3)+.35*np.sin(v*4.5-t*.16+u))*(.25+.75*(1-v))*(.45+sw)+1.3*sw*math.sin(t*.22)*(1-v)**1.5+.35*np.cos((u-.5)*2*math.pi)*v**3; x = (u-.5)*(SW+2*ed(v, 1.)); z = v*SH_+ed(u, 2.)*((v < .01)*1.); return np.stack([x, y, z], -1).reshape(-1, 3)
    S = [shape(T_(f)) for f in FR]; i = np.arange(n*m).reshape(m, n); Q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); o = mesh_obj('sheet', S[0], Q, mt, True); uvs(o, np.stack([u.ravel(), v.ravel()], 1)); shape_anim(o, FR, S) if len(FR) > 1 else None; top = empty('rig'); br = brass('m-clipb', '#EDBB62', .16)
    for x in (-4.6, 4.6): rbox('jaw', 2.2, .7, 1.1, .14, br, loc=(x, .35, SH_+.1), parent=top); tube('wire', [(x, .35, SH_+.6), (x*.98, .35, SH_+60)], .045, br, 10, 3, top); q = turned_('screw', [(0, 0), (.34, 0), (.38, .08), (.38, .42), (.30, .5), (0, .5)], br, 32, top); q.location = (x, -.05, SH_+.1); q.rotation_euler = (math.pi/2, 0, 0)
    M_ = [Matrix.Translation((0, 0, rise(T_(f)))) for f in FR]; bake(o, FR, M_); bake(top, FR, M_)
    # water
    wm, k = fresh('m-water', '#0D3FD6', rough=.03, spec=.6, coat=.5, coat_rough=.02); b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; Po = N('ShaderNodeTexCoord').outputs['Object']; K_(bump(noise(Po, .22, 4, .5), .10, .6), b.inputs['Normal']); q_ = 250; xs = np.linspace(-60, 60, q_); X, Y = np.meshgrid(xs, xs[::-1]); drops = [(g.uniform(-6.6, 6.6), g.uniform(18, 74)) for _ in range(13)]
    def sea(t):
        Z = .05*np.sin(X*.55+Y*.2+t*.16)+.04*np.sin(X*.2-Y*.7+t*.13); r = np.abs(Y)+np.maximum(np.abs(X)-SW/2, 0)*.8; w = ramp(t, -8, -2)*math.exp(-max(0, t-24)/18.); Z = Z+.32*w*np.sin(r*1.5-t*.62)*np.exp(-r/9.)
        for x, t0 in drops:
            e = t-t0-6
            if 0 < e < 30: R = np.hypot(X-x, Y); Z = Z+.30*math.exp(-e/9.)*np.sin((R-e*.85)*2.0)*np.exp(-((R-e*.85)/1.8)**2)
        return np.stack([X, Y, Z], -1).reshape(-1, 3)
    S = [sea(T_(f)) for f in FR]; w = mesh_obj('water', S[0], [(a, c, d_, b_) for a, b_, d_, c in Q_(q_)], wm, True); shape_anim(w, FR, S) if len(FR) > 1 else None
    dm = principled('m-drop', '#DDE9FF', rough=.02, trans=.9, ior=1.33, spec=.6)
    for x, t0 in drops:
        o_ = ball('drip', .15, dm, seg=20); bake(o_, FR, [Matrix.Translation((x, 0, max(-1., rise(T_(f))-.1-.55*max(0, T_(f)-t0)**2*.35 if T_(f) > t0 else rise(T_(f))-.05))) @ Matrix.Diagonal((1, 1, 1.35, 1)) for f in FR], [t0-9 < T_(f) < t0+7 for f in FR])
    # behind it all: deep blue, that keeps no light out
    wl = emission('m-far', '#1F5BEA', .78); far = mesh_obj('far', [(61*math.cos(a), 61*math.sin(a), z) for z in (-1.5, 150) for a in np.linspace(0, 2*math.pi, 65)], [(j, j+1, 66+j, 65+j) for j in range(64)], wl, True); far.visible_shadow = False; far.visible_diffuse = False
    ar = area('front', (-20, -46, 26), (0, 0, 12), 30, 4200., '#CFE0FF'); ar.visible_glossy = False
    global WHERE; WHERE = dict(mark=(o, (0, 0, 11.4)))
    pc = path_cam([(-3, (15., 27., 3.2), (1.5, 0, 6.5), 9., 36, 6.3), (7, (22., 17., 5.), (2., 0, 9.), 6., 36, 6.3), (15, (23.5, 2., 7.5), (1.5, 0, 11.5), 1., 36, 7.), (24, (15., -23., 10.), (0., 0, 11.8), -3.5, 38, 8.), (36, (8., -39.5, 8.6), (0, 0, 8.4), -2., 40, 8.), (52, (-4., -39.6, 9.4), (0, 0, 8.4), 0., 40, 8.), (66, (-13.5, -36.5, 10.4), (0, 0, 8.6), 2., 40, 8.), (74, (-15., -29., 12.6), (0, 0, 12.2), 4., 39, 8.), (82, (-3.6, -20., 15.), (0, 4, 30.), 3., 38, 8.)])
    Cam(cam, lambda f: pc(T_(f)), FR); return None, lambda f: dict(ev=.05, bloom=.08, vig=.15, contrast=1.12, sat=1.04)
def Q_(n): i = np.arange(n*n).reshape(n, n); return np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)

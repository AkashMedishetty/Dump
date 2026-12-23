"""The roof. The lens lies beside the first bowl, runs low between the vessels as the rhythm thickens, climbs when the sun comes, looks down on all of them, and dives back to the first."""
from ten.dot4.things import *
from scipy.interpolate import CubicSpline
BOUNCES = (4, 2); SUN_AZ, SUN_EL = -48., 27.
# t, lens (3), looks at (3), roll, mm
KEYS = ((0, -13, -44, 24, 1, 0, 15, 0, 33), (24, -4, -45, 21, 8, 4, 10, 1, 34), (52, -30, -34, 23, -19, 14, 6, -2, 33), (80, -62, -40, 27, -20, 8, 5, -3, 30), (108, -64, -46, 44, -12, 18, 6, 0, 27), (136, -36, -60, 64, -6, 20, 4, 3, 26), (164, 16, -62, 68, 0, 20, 4, 5, 26), (192, 60, -54, 50, 8, 18, 6, 2, 27), (218, 74, -50, 32, 20, 18, 8, -2, 29), (246, 40, -52, 24, 14, 12, 9, -2, 31), (280, 6, -47, 28, 3, 2, 12, -1, 33))
_K = np.array(KEYS, float); _P = np.vstack([_K+np.r_[312*n, np.zeros(8)] for n in (-1, 0, 1)]); _S = CubicSpline(_P[:, 0], _P[:, 1:])
def eye_(f): v = _S(f % 312); return dict(loc=tuple(v[:3]), at=tuple(v[3:6]), roll=float(v[6]), lens=float(v[7]), fstop=8.)
def shine(f): f = f % 312; return smooth(ramp(f, 128, 176))*(1-smooth(ramp(f, 236, 292)))                        # how far the sun is through
def pour(f): f = f % 312; return smooth(ramp(f, 84, 118))*(1-smooth(ramp(f, 226, 262)))                         # how hard the small rain falls
def floor_():
    """Wet cement, washed blue long ago; it lies a little uneven, and where it is low the water stands."""
    m, k = fresh('n-floor', '#9DA9BC', rough=.6, spec=.5); b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; big = noise(P, .016, 6, .6); mid = noise(P, .09, 7, .65); fine = noise(P, 1.3, 6, .7); wet = rng(M('ADD', M('MULTIPLY', big, .65), M('MULTIPLY', mid, .35)), .42, .56, 1, 0, True)
    K_(mix_(wet, mix_(rng(fine, .3, .7, 0, 1, True), '#C3CBD8', '#A3AEC0'), '#66779A'), b.inputs['Base Color']); K_(rng(wet, 0, 1, .62, .10), b.inputs['Roughness']); K_(bump(M('ADD', M('MULTIPLY', fine, .5), M('MULTIPLY', mid, .8)), .35, .12), b.inputs['Normal']); return m
def ground(x, y): return .55*(np.sin(x*.043+1.1)*np.cos(y*.051-.4)+.55*np.sin(x*.021-y*.033+2.)+.35*np.sin(x*.09+y*.07))
def puddles(FR):
    """The water on the floor, with the rings of the small rain in it."""
    n = 150; X = np.linspace(-150, 150, n); XX, YY = np.meshgrid(X, X+15, indexing='ij'); g = np.random.default_rng(77); T = g.uniform(0, 312, 900); PX, PY = g.uniform(-110, 110, 900), g.uniform(-75, 130, 900); on = g.random(900) < np.array([pour(t) for t in T]); m = principled('n-water', '#33476B', rough=.02, spec=.8, coat=1., coat_rough=.02)
    def at(f):
        Z = np.full((n, n), -.42, float)
        for t, px, py in zip(T[on], PX[on], PY[on]):
            d = (f-t) % 312
            if d < 11: r = np.hypot(XX-px, YY-py); w = 1.6+.12*d; Z += .30*math.exp(-d/4.5)*np.cos((r-1.7*d)*1.7)*np.exp(-((r-1.7*d)/(w+.8))**2)
        return np.stack([XX.ravel(), YY.ravel(), Z.ravel()], 1)
    F = [(i*n+j, (i+1)*n+j, (i+1)*n+j+1, i*n+j+1) for i in range(n-1) for j in range(n-1)]; o = mesh_obj('puddle', at(FR[0]), F, m, True); len(FR) > 1 and shape_anim(o, FR, [at(f) for f in FR]); return o
def steel(name, hex_='#DADDE3', rough=.16, an=.55):
    m, k = fresh(name, hex_, metal=1., rough=rough); b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; sp = N('ShaderNodeSeparateXYZ'); K_(P, sp.inputs[0]); c = N('ShaderNodeCombineXYZ'); K_(sp.outputs[2], c.inputs[0]); g = noise(c.outputs[0], 6., 4, .7); big = noise(P, .2, 6, .62); K_(rng(M('ADD', M('MULTIPLY', g, .5), M('MULTIPLY', big, .5)), .38, .64, rough-.07, rough+.10), b.inputs['Roughness']); K_(bump(g, .05, .03), b.inputs['Normal']); t = N('ShaderNodeTangent'); t.direction_type = 'RADIAL'; t.axis = 'Z'; K_(t.outputs[0], b.inputs['Tangent']); b.inputs['Anisotropic'].default_value = an; return m
def tabla(i, M):
    k, R, h, x, y = VESSELS[i]; e = empty('tabla', (x, y, 0)); body = [(0, .2), (R*.62, .2), (R*.80, 1.2), (R*1.08, h*.30), (R*1.13, h*.42), (R*1.04, h*.86), (R*1.0, h-.9)] if k == 'dayan' else [(0, .2), (R*.45, .2), (R*.72, 2.5), (R*1.04, h*.38), (R*1.14, h*.62), (R*1.08, h*.88), (R*1.0, h-.9)]
    P = bez(*[(a, b, 0) for a, b in body[1:]], n=12)[:, :2]; lathe('body', [(0, .2)]+[tuple(p) for p in P], M['walnut'] if k == 'dayan' else M['steel'], 96, e); lathe('skin', [(0, h), (R*.97, h), (R*1.02, h-.4), (R*1.03, h-1.0)], M['skin'], 96, e); lathe('rim', [(R*.80, h+.02), (R*.84, h+.22), (R*.98, h+.20), (R*1.04, h-.3)], M['skin2'], 96, e); lathe('gajra', [(R*1.05+.55*math.cos(t), h-1.5+.55*math.sin(t)) for t in np.linspace(0, 2*math.pi, 13)], M['skin2'], 96, e)
    o = lathe('syahi', [(0, h+.10), (R*.36, h+.09), (R*.40, h+.01)], M['black'], 72, e); o.location = (0, 0 if k == 'dayan' else R*.22, .02)
    for q in range(16): a = 2*math.pi*q/16; tube('strap', [(R*1.07*math.cos(a), R*1.07*math.sin(a), h-1.6), (R*1.17*math.cos(a+.1), R*1.17*math.sin(a+.1), h*.55), (R*(.86 if k == 'dayan' else .80)*math.cos(a+.2), R*(.86 if k == 'dayan' else .80)*math.sin(a+.2), 1.6)], .28, M['skin2'], 8, 3, e)
    if k == 'dayan':
        for q in range(8): a = 2*math.pi*(q+.5)/8; tube('peg', [(R*1.24*math.cos(a), R*1.24*math.sin(a), h*.36), (R*1.24*math.cos(a), R*1.24*math.sin(a), h*.60)], .85, M['walnut'], 16, 5, e)
def tin(M):
    """A sheet of corrugated iron, leaning on two bricks."""
    _, _, _, x, y = VESSELS[8]; u = np.linspace(0, 58, 175); v = np.linspace(0, 70, 8); V = [(p-29, q-35, 1.05*math.cos(p/7.25*2*math.pi)) for q in v for p in u]; n = len(u); o = mesh_obj('tin', V, [(i*n+j, i*n+j+1, (i+1)*n+j+1, (i+1)*n+j) for i in range(len(v)-1) for j in range(n-1)], M['zinc'], True); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = .14; o.matrix_world = TIN; return o
_T = VESSELS[8]; TIN = Matrix.Translation((_T[3], _T[4], 19)) @ Matrix.Rotation(math.radians(-14), 4, 'Z') @ Matrix.Rotation(math.radians(24), 4, 'X')
def place(j):
    """Where hit j lands, and if the ground there is hard."""
    h, v, a = HIT[j]; k, R, H_, x, y = VESSELS[v]; sx, sy = SPOT[j]
    if k == 'tin': p = TIN @ Vector((sx*50, sy*60, 1.1)); return tuple(p), True
    if k in ('dayan', 'bayan'): return (x+sx*R*.8, y+sy*R*.8, H_+.1), True
    Rw = radius_at(v, level(v)); return (x+sx*Rw, y+sy*Rw, level(v)), False
def rain(FR, n=420):
    """The small rain: thin bright threads, only between lens and wall."""
    g = np.random.default_rng(9); X, Y, Z0 = g.uniform(-130, 130, n), g.uniform(-60, 150, n), g.uniform(0, 1, n); lv = g.random(n); H_ = 312.; m = principled('n-rain', '#E9F1FF', rough=.2, emit=.55, emit_hex='#DCE8FF', alpha=.42); T = 12.; V, F = [], []
    for i in range(n): b = len(V); V += [(-.07, 0, 0), (.07, 0, 0), (.05, 0, 11), (-.05, 0, 11), (0, -.07, 0), (0, .07, 0), (0, .05, 11), (0, -.05, 11)]; F += [(b, b+1, b+2, b+3), (b+4, b+5, b+6, b+7)]
    V = np.array(V, float); I = np.repeat(np.arange(n), 8)
    def at(f): z = H_*(1-((f/T+Z0) % 1))-6; s = np.array([1. if lv[i] < pour(f) else 0. for i in range(n)]); q = V.copy(); q[:, 0] += X[I]; q[:, 1] += Y[I]; q[:, 2] = q[:, 2]*s[I]+z[I]-400*(1-s[I]); return q
    if max(pour(f) for f in FR) <= 0: return
    o = mesh_obj('rain', at(FR[0]), F, m, False); o.visible_shadow = False; len(FR) > 1 and shape_anim(o, FR, [at(f) for f in FR])
def surroundings(M):
    n = 260; X = 420*np.sign(np.linspace(-1, 1, n))*np.abs(np.linspace(-1, 1, n))**1.6; V = [(x, y+60, ground(x, y+60)-.35) for x in X for y in X]; mesh_obj('floor', V, [(i*n+j, (i+1)*n+j, (i+1)*n+j+1, i*n+j+1) for i in range(n-1) for j in range(n-1)], M['floor'], True)
    rbox('wall', 900, 14, 62, 1., M['lime'], 3, (0, 175, 31)); rbox('skirt', 900, 14.6, 26, .3, M['wall'], 3, (0, 175, 13)); rbox('cope', 900, 20, 7, 1.2, M['white'], 3, (0, 175, 65)); rbox('wall2', 14, 700, 62, 1., M['wall'], 3, (-190, 0, 31)); rbox('cope2', 20, 700, 7, 1.2, M['white'], 3, (-190, 0, 65)); rbox('wall3', 14, 700, 62, 1., M['lime'], 3, (205, 0, 31)); rbox('cope3', 20, 700, 7, 1.2, M['white'], 3, (205, 0, 65))
    tube('pipe', [(-420, 158, 30), (420, 158, 30)], 2.2, M['chrome'], 32); [rbox('clip', 1.6, 12, 6, .3, M['chrome'], 2, (x, 162, 30)) for x in range(-360, 400, 90)]
def sky(FR):
    """Heavy blue-grey, and lighter with warm edges when the sun is through."""
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; N, L = nt.nodes.new, nt.links.new; tc = N('ShaderNodeTexCoord'); mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 2.6); nz = N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.7; nz.inputs['Detail'].default_value = 7; nz.inputs['Roughness'].default_value = .58; L(tc.outputs['Generated'], mp.inputs[0]); L(mp.outputs[0], nz.inputs['Vector']); mr = N('ShaderNodeMapRange'); mr.inputs[1].default_value = .36; mr.inputs[2].default_value = .66; L(nz.outputs[0], mr.inputs[0]); cs = []
    for a, b in (('#9DB9E6', '#F4F8FF'), ('#5E9BFF', '#FFF6E6')): m = N('ShaderNodeMix'); m.data_type = 'RGBA'; m.inputs[6].default_value = (*lin(a), 1); m.inputs[7].default_value = (*lin(b), 1); L(mr.outputs[0], m.inputs['Factor']); cs.append(m)
    x = N('ShaderNodeMix'); x.data_type = 'RGBA'; L(cs[0].outputs[2], x.inputs[6]); L(cs[1].outputs[2], x.inputs[7]); L(x.outputs[2], bg.inputs[0]); bake_value(nt, x.inputs['Factor'].path_from_id('default_value'), FR, [shine(f) for f in FR]); bake_value(nt, bg.inputs[1].path_from_id('default_value'), FR, [1.12-.42*shine(f) for f in FR])
def build(F):
    FR = list(F); cam = begin(30); M = dict(floor=floor_(), lime=paper('n-lime', '#F4F5F6', '#DDE2EA', scale=.06, rough=.85), wall=paper('n-wall', '#1F5BEA', '#1A50D6', scale=.10, rough=.75), white=principled('n-white', '#F2F4F8', rough=.55), steel=steel('n-steel'), chrome=chrome('n-chrome', '#E4E7EC', .07), brass=brass('n-brass', '#EDC377', .14), enamel=principled('n-enamel', '#1C55EE', rough=.14, coat=1., coat_rough=.03), liquid=principled('n-blue', '#1249E6', rough=.05, spec=.6, coat=1., coat_rough=.02, sss=.0), walnut=walnut('n-walnut', axis=2, rough=.26), skin=principled('n-skin', '#EFE6D2', rough=.5, spec=.35), skin2=principled('n-skin2', '#D9C6A0', rough=.55), black=principled('n-black', '#15121C', rough=.45), zinc=alu('n-zinc', '#CBD0D8', .24, 1))
    sky(FR); a, e = math.radians(SUN_AZ), math.radians(SUN_EL); s = sun('key', (-math.cos(a)*math.cos(e), -math.sin(a)*math.cos(e), -math.sin(e)), 6., '#FFDDAA', .5); bake_value(s.data, 'energy', FR, [7.2*shine(f) for f in FR]); bpy.context.scene.render.motion_blur_shutter = SHUT
    c = sun('cloud', (.55, .62, -.75), 2., '#EAF1FF', 24.); bake_value(c.data, 'energy', FR, [2.3*(1-shine(f)) for f in FR])          # a brighter place in the clouds
    surroundings(M); puddles(FR); tin(M); [tabla(i, M) for i in (6, 7)]; D = waves()
    for i, (k, R, h, x, y) in enumerate(VESSELS):
        if k in ('tin', 'dayan', 'bayan'): continue
        z0 = float(ground(x, y))*0; o = lathe(k, profile(k, R, h), M['brass' if k == 'lota' else 'enamel' if i == 17 else 'steel'], 120); o.location = (x, y, z0); Rw = radius_at(i, level(i))*.99; V, Q = polar_grid(Rw); S = [np.c_[V, D[i][int(f) % 312]] for f in FR]; w = mesh_obj('liquid', S[0], Q, M['liquid'], True); w.location = (x, y, level(i)+z0); len(FR) > 1 and shape_anim(w, FR, S)
        if k == 'bucket':
            for q in (0, 1): t = np.linspace(0, math.pi, 40); hz = .5; tube('handle', [(x+(R+.8)*math.cos(p), y+(R+.8)*math.sin(p)*math.cos(hz)*-1, h-1.8+(R+.8)*math.sin(p)*-math.sin(hz)*.55) for p in t], .28, M['chrome'], 10) if q == 0 else None
    for j in range(len(HIT)): p, hard = place(j); splash(j, FR, M['liquid'], p, hard)
    rain(FR); Cam(cam, eye_, FR); return None, lambda f: dict(bloom=.08+.05*shine(f), vig=.13, contrast=1.12, sat=1.05, ev=.20*(1-shine(f)))

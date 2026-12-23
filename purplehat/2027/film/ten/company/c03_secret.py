"""150-234: company secret. The table runs on into a dark blue room. Something stands on it under silk. A thread pulls, the silk flows up and away, and where it was there is only light."""
from ten.company.things import *
from room.night import satin
A = START['c03_secret']; BOUNCES = (4, 2); PULL = 26; SIM = '/opt/phe/work/sim/silk.npz'; G_ = (-13.5, -33.)
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(35); deep_rays(8, 8); world('#16339A', '#060C3A', .22); q = np.load(SIM); P = q['P'].astype(float); n = int(q['n']); N_ = len(P)
    lit = lambda f: in2(ramp(T_(f), PULL+4, PULL+17))*(1+.5*math.exp(-max(0, T_(f)-PULL-17)/5.)); on = lambda f: T_(f) < PULL+34
    long_cloth(176., -190, 420, 40., linen('c-linen3', '#F6F7FC', '#E6E8F2', crease=44.)); mesh_obj('wall', [(-900, 420, -100), (900, 420, -100), (900, 420, 700), (-900, 420, 700)], [(0, 1, 2, 3)], coat('c-nightwall', '#1746D8', .6, .06, spec=.25), False)
    i = np.arange(n*n).reshape(n, n); Q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    def at(t): x = max(0., t-PULL)*.92; a = int(min(x, N_-1)); b = min(a+1, N_-1); u = min(x, N_-1)-a; return P[a]*(1-u)+P[b]*u
    o = mesh_obj('silk', at(T_(FR[0])), [tuple(f) for f in Q], satin('c-silk', '#0F45DC', '#4C88FF')); shape_anim(o, FR, [at(T_(f)) for f in FR]); m = o.modifiers.new('s', 'SUBSURF'); m.levels = m.render_levels = 1; bake(o, FR, [Matrix.Identity(4)]*len(FR), [on(f) for f in FR])
    top = P[0].reshape(n, n, 3)[n//2, n//2]; path = lambda t: at(t).reshape(n, n, 3)[n//2, n//2]
    th = tube('thread', [(0, 0, 0), (0, 0, 260)], .10, principled('c-thread', '#FFFFFF', rough=.6), 8, 2); M = []
    for f in FR: t = T_(f); p = Vector(path(t)); d = Vector((.24, .12, 1.)).normalized() if t > PULL else Vector((.02+.18*smooth(ramp(t, 10, PULL)), .06, 1)).normalized(); M.append(Matrix.Translation(p) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4())
    bake(th, FR, M, [on(f) for f in FR])
    hot = glow('c-secret', '#F4F8FF', FR, lambda f: .02+9.*lit(f)); nt = hot.node_tree; lw, mx, tr, pw = (nt.nodes.new(k) for k in ('ShaderNodeLayerWeight', 'ShaderNodeMixShader', 'ShaderNodeBsdfTransparent', 'ShaderNodeMath')); e = next(n for n in nt.nodes if n.type == 'EMISSION'); o_ = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); lw.inputs[0].default_value = .5; pw.operation = 'POWER'; pw.inputs[1].default_value = 3.4; sb = nt.nodes.new('ShaderNodeMath'); sb.operation = 'SUBTRACT'; sb.inputs[0].default_value = 1.; nt.links.new(lw.outputs['Facing'], sb.inputs[1]); nt.links.new(sb.outputs[0], pw.inputs[0]); nt.links.new(pw.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o_.inputs[0])
    s = ball('secret', 1., hot, (0, 0, 18.)); s.scale = (24., 18., 34.); s.visible_shadow = s.visible_diffuse = False
    a = area('blaze', (0, -8, 20), (0, -90, 0), 18, 1., '#F2F6FF', 30); bake_value(a.data, 'energy', FR, [1.+7e4*lit(f) for f in FR]); a.visible_glossy = False; b = area('blaze2', (0, 10, 24), (0, 420, 60), 18, 1., '#DDE8FF', 30); bake_value(b.data, 'energy', FR, [1.+7e5*lit(f) for f in FR]); b.visible_glossy = False
    up_ = area('up', (0, 0, 60), (0, 0, 0), 30, 1., '#F2F6FF'); bake_value(up_.data, 'energy', FR, [1.+3e4*lit(f) for f in FR]); up_.visible_glossy = False
    lamp = area('lamp', (40, 46, 150), (0, 0, 12), 16, 1.7e5, '#FFF3E2', 16, 58); area('soft', (-150, -60, 90), (0, 0, 16), 70, 9.0e4, '#6E97FF', 70); area('edge', (130, 40, 40), (0, 0, 20), 20, 8.0e4, '#BFD2FF', 90); area('wallwash', (0, 330, 10), (0, 420, 120), 160, 3.2e5, '#2D66FF', 10)
    d = (Vector((*G_, 0))-Vector((0, -4, 14.5))).normalized(); fake = dict(dir=tuple(d)); g = tumbler((*G_, 0), rot=.1); throw(fake, (*G_, 0), k=2.2); window_card((-70, -90, 40), (*G_, 6), 30, 50, 1.6, '#BFD0FF')
    ring_of_light(FR, lambda f: 5., lambda f: .10*lit(f))
    global WHERE; WHERE = dict(top=(o, tuple(top)), glass=(g, (0, 0, 9.6)))
    c = path_cam([(-3, (-22., -70., 9.), (-9., 0, 7.), -7., 40, 5.6, (*G_, 6.)), (12, (-15., -78., 11.), (-3., 0, 9.5), -2., 36, 5.6, (-2., -8., 16.)), (PULL, (-6., -86., 12.), (-1., 0, 8.5), 0., 35, 5.6, (0, -8., 16.)), (42, (3., -82., 13.), (0, 0, 11.5), 2., 34, 5.6, (0, -8., 16.)), (62, (9., -72., 14.), (0, 0, 9.), 1., 35, 5.6, (0, -10., 14.)), (76, (5., -46., 17.), (0, 0, 12.), -1., 36, 5.6, (0, -8., 16.)), (87, (0., -21., 18.), (0, 0, 17.), 0., 36, 5.6, (0, -8., 16.))])
    Cam(cam, lambda f: c(T_(f)), FR); return None, lambda f: dict(bloom=.10+.30*min(1, lit(f)), thr=1.1, vig=.18*(1-ramp(T_(f), 60, 82)), contrast=1.10, sat=1.04, ev=1.6*in3(ramp(T_(f), 66, 84)))

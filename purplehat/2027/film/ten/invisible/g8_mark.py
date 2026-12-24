"""The mark, first white on white, hardly to be seen. Then light comes from the side: relief, and its own colours."""
from ten.invisible.things import *
from reels.kit import flat_mark
BOUNCES = (4, 2); MW, MZ, DP = 63., 13.5, 1.9; ON = 6
def build(F):
    FR = list(F); sd, T = times(FR); cam = begin(50); up = lambda f: smooth(ramp(T[f], ON, ON+22)); world('#DCE7FF', None, 1.); bg = bpy.context.scene.world.node_tree; bake_value(bg, bg.nodes['Background'].inputs[1].path_from_id('default_value'), FR, [mix(1.02, .60, up(f)) for f in FR])
    w, k = fresh('g-paperw', '#F6F7FA', rough=.8, spec=.2); b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; K_(bump(M('ADD', noise(P, .5, 6, .65), M('MULTIPLY', noise(P, 4., 3, .6), .3)), .16, .3), b.inputs['Normal']); quad('wall', [(-500, 0, -500), (500, 0, -500), (500, 0, 500), (-500, 0, 500)], w)
    s = daylight(az=192, el=34, power=1., hex_='#FFF0DA', sky_hex='#DCE7FF', sky=1., angle=.6) if False else sun('side', (.80, .34, -.48), 1., '#FFF0DA', .7); vary_(s.data, FR, lambda f: 5.2*up(f)); s['dir'] = tuple(Vector((.80, .34, -.48)).normalized()); G_ = [o for o in gobo(s, (0, 0, 4), 260, (2, 3), (92., 104.), 4.2, 30, 7, 90, (34, 20), 0) if o]; [bake(o, FR, [o.matrix_world @ Matrix.Translation((mix(30, -26, T[f]/108.), 0, 0)) for f in FR]) for o in G_]
    def ink(name, hex_):
        m, k = fresh(name, '#F6F7FA', rough=.7, spec=.12); b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; sp = N('ShaderNodeSeparateXYZ'); K_(N('ShaderNodeNewGeometry').outputs['Position'], sp.inputs[0]); v = N('ShaderNodeValue'); bake_value(m.node_tree, v.outputs[0].path_from_id('default_value'), FR, [mix(-MW/2-24, MW/2+24, smooth(ramp(T[f], ON+5, ON+26))) for f in FR]); K_(mix_(rng(M('SUBTRACT', v.outputs[0], sp.outputs[0]), -9, 9, 0, 1, True), '#F6F7FA', hex_), b.inputs['Base Color']); return m
    st, dt = ink('g-mind', '#1B0850'), ink('g-mblu', '#1C55EE')
    for P_, F_, kind in flat_mark(MW, 0, MZ):
        P_ = np.asarray(P_, float); n = len(P_); A2 = lambda t: sum(P_[t[i]][0]*P_[t[(i+1) % len(t)]][1]-P_[t[(i+1) % len(t)]][0]*P_[t[i]][1] for i in range(len(t))); F_ = [tuple(t) if A2(t) > 0 else tuple(t)[::-1] for t in F_]; E_ = {(t[i], t[(i+1) % len(t)]) for t in F_ for i in range(len(t))}; mesh_obj('mark', [(x, -DP, z) for x, z in P_]+[(x, 0, z) for x, z in P_], F_+[(b, a, a+n, b+n) for a, b in E_ if (b, a) not in E_], st if kind == 'stroke' else dt, False)
    D = 196.; Cam(cam, lambda f: dict(loc=(mix(9, -7, T[f]/99.), -(D+7*(1-T[f]/99.)), mix(3, -1.5, T[f]/99.)), at=(0, 0, 0), lens=50., fstop=11.), FR); return None, lambda f: dict(bloom=.05, vig=.10, contrast=1.06, sat=1.02, clean=.8)

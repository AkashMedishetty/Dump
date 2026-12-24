"""Shared by the sets: hard sun, walls, how powder settles on a thing, time that runs fast and then slow."""
from ten.kit import *
from ten.holi.dust import *
from ten.holi import sims
from phe3d.grade import *
for _n in ('k02_chair', 'i06_clip', 's03_head'): START.setdefault(_n, 0)                    # their scenes ask for it when they are read
def warp(*K):
    """(frame, seconds of the throw), ...: straight pieces, corners rounded a little."""
    x, y = zip(*K); return lambda t: float(np.interp(t, x, y))
def big_sun(az=205., el=34., power=5.6, sky=.62, hex_='#FFF0DA', sky_hex='#7FA6FF'): return daylight(az, el, power, hex_, sky_hex, sky, .6)
def plaster(name='h-white', hex_='#F7F6F2', low='#ECEAE4'):
    """A lime-washed wall: brush marks, small hollows."""
    m, k = fresh(name, hex_, rough=.92, spec=.12)
    if not k: return m
    b, N, K, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; a = noise(mapping(P, (.25, 1., 1.6)), .16, 6, .62, .6); c = noise(P, .9, 6, .68); h = M('ADD', M('MULTIPLY', a, .7), M('MULTIPLY', c, .5)); K(mix_(rng(h, .42, .78, 0, 1, True), low, hex_), b.inputs['Base Color']); K(bump(h, .55, .35), b.inputs['Normal']); return m
def wall(y, mat, s=600.): return mesh_obj('wall', [(-s, y, -s), (s, y, -s), (s, y, s), (-s, y, s)], [(0, 1, 2, 3)], mat, False)
def coated(objs, FR, col, d, amount, scale=.5, edge=.35, reach=0.):
    """Powder settles on these objects on the side that looks against d (world). amount(f) 0..1. Every object gets its own copy of its materials."""
    bpy.context.view_layer.update(); d = -Vector(d).normalized()
    for o in objs:
        if o.type not in ('MESH', 'FONT', 'CURVE') or not o.data.materials: continue
        o.data = o.data.copy(); l = (o.matrix_world.to_3x3().inverted() @ d).normalized(); sc = o.matrix_world.to_scale()[0]
        for i, m0 in enumerate(list(o.data.materials)):
            if m0 is None: continue
            m = m0.copy(); o.data.materials[i] = m; nt = m.node_tree; N, K = nt.nodes.new, nt.links.new; out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); src = out.inputs['Surface'].links[0].from_socket
            tc = N('ShaderNodeTexCoord'); dt = N('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'; K(tc.outputs['Normal'], dt.inputs[0]); dt.inputs[1].default_value = l; z = N('ShaderNodeTexNoise'); z.inputs['Scale'].default_value = scale*sc; z.inputs['Detail'].default_value = 9; z.inputs['Roughness'].default_value = .72; K(tc.outputs['Object'], z.inputs['Vector'])
            def M(op, a, b, c=None):
                q = N('ShaderNodeMath'); q.operation = op
                for j, x in enumerate((a, b, c)):
                    if x is None: continue
                    if isinstance(x, (int, float)): q.inputs[j].default_value = x
                    else: K(x, q.inputs[j])
                return q.outputs[0]
            v = N('ShaderNodeValue'); bake_value(nt, v.outputs[0].path_from_id('default_value'), FR, [float(amount(f))*2.3-1.25 for f in FR]); r = N('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHSTEP'; r.inputs[1].default_value = -edge; r.inputs[2].default_value = edge; K(M('ADD', M('MULTIPLY_ADD', dt.outputs['Value'], .55, v.outputs[0]), M('MULTIPLY', M('SUBTRACT', z.outputs[0], .5), 2.6)), r.inputs[0])
            pg = N('ShaderNodeBsdfDiffuse'); pg.inputs[0].default_value = (*PAL[col], 1); pg.inputs[1].default_value = 1.; mx = N('ShaderNodeMixShader'); K(r.outputs[0], mx.inputs[0]); K(src, mx.inputs[1]); K(pg.outputs[0], mx.inputs[2]); K(mx.outputs[0], out.inputs['Surface'])
def kids(r): return [o for o in [r]+list(r.children_recursive) if o.type != 'EMPTY']
def ring_down(t, t0, a, w=.55, d=7.): return a*math.sin((t-t0)*w)*math.exp(-(t-t0)/d) if t > t0 else 0.

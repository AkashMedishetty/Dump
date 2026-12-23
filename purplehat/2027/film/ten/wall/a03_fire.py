"""150-225. Blue fire with golden tips: up inside the arch, along the cornice, round the pilasters. The stone glows, black edges eat into it. On the hit it is all blown out."""
from ten.wall.things import *
from ten.wall import flames as FL
A = START['a03_fire']; OUT = 64
def layer(name, y, k):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K_ = nt.nodes.new, nt.links.new; im = bpy.data.images.new(name, FL.N, FL.N, alpha=True, float_buffer=True, is_data=True); im.alpha_mode = 'CHANNEL_PACKED'; tx = N('ShaderNodeTexImage'); tx.image = im; tx.interpolation = 'Cubic'; tx.extension = 'CLIP'; e = N('ShaderNodeEmission'); K_(tx.outputs[0], e.inputs[0]); e.inputs[1].default_value = k; t = N('ShaderNodeBsdfTransparent'); inv = N('ShaderNodeInvert'); K_(tx.outputs[1], inv.inputs[1]); K_(inv.outputs[0], t.inputs[0]); ad = N('ShaderNodeAddShader'); K_(e.outputs[0], ad.inputs[0]); K_(t.outputs[0], ad.inputs[1]); o_ = N('ShaderNodeOutputMaterial'); K_(ad.outputs[0], o_.inputs[0])
    X, z0, z1 = FL.W/2, FL.Z0, FL.Z0+FL.W; o = mesh_obj(name, [(-X, y, z0), (X, y, z0), (X, y, z1), (-X, y, z1)], [(0, 1, 2, 3)], m, False); uvs(o, np.array([(0, 0), (1, 0), (1, 1), (0, 1)], float)); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; return im
def char(FR, amount):
    """Soot that grows from the edges the fire touches, with a glowing rim."""
    def hook(k, P, c):
        b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; sp = N('ShaderNodeSeparateXYZ'); K_(P, sp.inputs[0]); x, y, z = sp.outputs; dz = M('MAXIMUM', M('SUBTRACT', z, SPR), 0.); r = M('SQRT', M('ADD', M('MULTIPLY', x, x), M('MULTIPLY', dz, dz))); d1 = M('ADD', M('ABSOLUTE', M('SUBTRACT', r, 134.)), M('MULTIPLY', M('LESS_THAN', z, SILL-10), 400.)); d2 = M('ADD', M('ABSOLUTE', M('SUBTRACT', z, 712.)), M('MULTIPLY', M('ABSOLUTE', x), .10)); d = M('MINIMUM', d1, d2); n = M('MULTIPLY', M('SUBTRACT', noise(P, .035, 7, .68), .5), 260.); v = N('ShaderNodeValue'); v.name = 'char'; q = M('SUBTRACT', M('ADD', d, n), v.outputs[0]); dark = rng(q, -26, 0, 1, 0, True); rim = M('MULTIPLY', rng(q, -13, -3, 0, 1, True), rng(q, -3, 5, 1, 0, True))
        b.inputs['Emission Color'].default_value = (*lin('#3F8BFF'), 1); g = N('ShaderNodeValue'); g.name = 'rim'; K_(M('MULTIPLY', rim, g.outputs[0]), b.inputs['Emission Strength']); return mix_(M('MULTIPLY', dark, .93), c, '#070B22')
    return hook
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(35); M = [plaster_('w-burn', hook=char(FR, None)), plaster_('w-core', cracks=0), plaster_('w-niche', '#1F5BEA', '#1A50D8', .4, spec=.12)]; whole(M); ground(); nt = M[0].node_tree
    alive = lambda t: 1. if t < OUT-1 else 0.; dark = lambda t: smooth(ramp(t, -1, 9))*(1-smooth(ramp(t, OUT, OUT+5)))
    vary(nt, nt.nodes['char'].outputs[0].path_from_id('default_value'), FR, lambda f: -140+205*smooth(ramp(T_(f), 8, 62)) if T_(f) < OUT else -140+205*(1-out3(ramp(T_(f), OUT, OUT+9)))); vary(nt, nt.nodes['rim'].outputs[0].path_from_id('default_value'), FR, lambda f: (5.+1.2*math.sin(f*.7))*ramp(T_(f), 10, 20)*alive(T_(f)))
    world('#1E5BFF', None, 1.); sky_level(FR, lambda f: mix(.9, .16, dark(T_(f))))
    from ten.wall.a01_off import sweep_
    q = Vector(sweep_(75))+Vector((120, -260, 380)); p = spot('projector', q, (0, 0, 640), 1., '#FFF0DC', 95, 3.5, .3); vary(p.data, 'energy', FR, lambda f: 6.e7*(1-dark(T_(f)))**2)
    H, G = FL.fire(); lum = H.astype(float).mean((2, 3)); lum = lum/lum[:, 30:60].mean(1)[:, None]; at_ = lambda l, t: float(np.interp(t, np.arange(FL.FR), np.convolve(np.pad(lum[l], 1, 'edge'), [.25, .5, .25], 'valid')))*(1. if t < OUT else math.exp(-(t-OUT)/1.0))
    for nme, loc, to, sz, e, hx, l in (('in', (0, 60, 190), (0, 100, 420), 130, 1.3e6, '#2F74FF', 0), ('gold', (0, 40, 330), (0, 140, 480), 90, 4.5e5, '#FFC050', 0), ('front', (0, -190, 360), (0, 0, 420), 260, 1.4e6, '#2F74FF', 1), ('corn', (0, -150, 850), (0, 0, 740), 420, .9e6, '#3D7DFF', 1), ('amber', (-190, -120, 520), (-150, 0, 560), 70, 2.2e5, '#FFC050', 1), ('amber2', (190, -120, 480), (150, 0, 560), 70, 2.2e5, '#FFC050', 1)):
        a = area(nme, loc, to, sz, 1., hx); a.visible_glossy = False; a.visible_camera = False; j = sum(map(ord, nme)); vary(a.data, 'energy', FR, lambda f: e*.42*at_(l, T_(f))*(1+.10*math.sin(f*1.3+j)+.07*math.sin(f*2.3+2*j)))
    X_ = np.abs((np.arange(FL.N)+.5)/FL.N-.5)*FL.W; EDGE = (1-FL.sm(X_, 62, 100)).astype(np.float32)[None, :, None]                      # the layer deep in the niche must not touch its round back
    I = [layer('fire-in', 26., 1.0), layer('fire-in2', 95., .8), layer('fire-front', -30., 1.0), layer('fire-front2', -66., .8)]
    def each(f):
        t = T_(f); i = int(clamp(t, 0, FL.FR-1)); up = 1. if t < OUT else max(0., 1-(t-OUT)/4.)
        for im, l, fl, sh in ((I[0], 0, 1, 0), (I[1], 0, -1, 3), (I[2], 1, 1, 0), (I[3], 1, -1, 5)):
            c, a = FL.colour(H[l, max(0, i-sh)], G[l, max(0, i-sh)], 26. if l == 0 else 21.); q = np.dstack([c, a]).astype(np.float32)[:, ::fl]*up; q = q*EDGE if sh == 3 else q; q[:2] = q[-2:] = 0
            if t >= OUT: s = int((t-OUT)*42); q = np.roll(q, s, 0); q[:s] = 0                                          # blown upwards
            im.pixels.foreach_set(np.ascontiguousarray(q).ravel()); im.update()
    pc = path_cam([(-4, (44., -850., 252.), (0, 0, 324.), 0., 35, 11.), pose(0, P150), (22, (56., -800., 215.), (4., 0., 330.), 1.5, 34, 11.), (48, (-44., -745., 195.), (-4., 0., 342.), -1.5, 33, 11.), (OUT, (-46., -700., 235.), (0., 0., 336.), -1., 34, 11.), pose(75, P225), (79, (-28., -682., 292.), (0, 0, 331.), 1.7, 35, 11.)])
    Cam(cam, lambda f: pc(T_(f)), FR); return each, lambda f: dict(bloom=.05*dark(T_(f))+.07, thr=1.1, vig=.16, contrast=1.10, clean=.5)

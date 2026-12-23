"""588-636 December. The digits as cut-glass awards on walnut shelves in gold light, filled to the brim with something that sparkles."""
from ten.year27.things import *
A = START['y12_gala']; K_ = .055; DP = 4.6; BOUNCES = (9, 2)
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(50); world('#FFC76B', None, .05); wood = walnut('y-wood', '#8A5230', '#43230F', 0, .30); g = np.random.default_rng(4)
    gl, k = fresh('y-crystal', '#FFE9BC', rough=.0, trans=1., ior=1.42, spec=.5)
    for i, (c, L_) in enumerate(outlines()): o = solid_digit('d%d' % i, L_, K_, DP, .50, gl); o.data.bevel_resolution = 0; q = smooth_by_angle(o, 20)                      # one flat facet all round: cut, not moulded
    bs = brass('y-brass', '#E6B765', .16)
    for z in (BASE[0]*K_, BASE[1]*K_): rbox('shelf', 140, 22, 1.7, .12, wood, loc=(0, 5.5, z-.86), parent=None); rbox('edge', 140, .16, .34, .05, bs, loc=(0, -5.6, z-.86))
    mesh_obj('wall', [(-140, 17, -140), (140, 17, -140), (140, 17, 140), (-140, 17, 140)], [(0, 1, 2, 3)], walnut('y-wall', '#7A4527', '#3A1D0D', 2, .38, .8), False)
    # warm light washes the wall from behind the shelves, one pool behind each pair
    for z in (BASE[0]*K_, BASE[1]*K_): l = area('wash', (0, 12.5, z+.6), (0, 17.5, z+15), 60, 3600., '#FFB450', 1.2); l.visible_camera = False; m = mesh_obj('glow', [(-60, 16.8, z), (60, 16.8, z), (60, 16.8, z+23), (-60, 16.8, z+23)], [(0, 1, 2, 3)], glowwall(), False); u = m.data.uv_layers.new(name='uv'); u.data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1]); m.visible_diffuse = m.visible_shadow = m.visible_camera = False
    # bubbles: strings of them rise from the foot and from tiny flaws in the glass
    bm = emission('y-bubble', '#FFF6DE', 3.4); b1 = link_out(ball('b', 1., bm, seg=12)); n = 0
    for s in range(150):
        while True:
            p = g.uniform((-430, -430), (430, 430))
            if dist(p)[0] > 9: break
        y = g.uniform(-DP*.36, DP*.36); top = p[1]
        while dist([p[0], top+6])[0] > 7: top += 6
        low = p[1]
        while dist([p[0], low-6])[0] > 7: low -= 6
        H_ = top-low
        if H_ < 40: continue
        v = g.uniform(3.2, 6.); gap = g.uniform(26, 60); ph = g.uniform(0, gap); r0 = g.uniform(.06, .12)
        for j in range(int(H_/gap)+1):
            o = link(bpy.data.objects.new('b', b1)); M, vis = [], []
            for f in FR: d = (ph+j*gap+v*(T_(f)+60)) % (int(H_/gap+1)*gap); r = r0*(.65+.9*d/max(H_, 1)); vis.append(d < H_ and (d+v < (int(H_/gap+1)*gap))); M.append(Matrix.Translation(((p[0]+1.6*math.sin(d*.05+ph))*K_, y, (low+min(d, H_))*K_)) @ Matrix.Scale(r, 4))
            bake(o, FR, M, vis); n += 1
    print('bubbles', n); P_ = type('P', (), dict(M=Matrix.Identity(4))); mirror(P_, (-45, -45, 30), (0, 0, 0), 16, 110, 5., '#FFFFFF'); mirror(P_, (55, -30, 10), (0, 0, 0), 10, 110, 5., '#FFD48A'); mirror(P_, (0, -60, 75), (0, 0, 0), 120, 14, 4., '#FFF0D0')
    area('key', (-40, -60, 60), (0, 0, 0), 26, 26000., '#FFDCA0'); area('foot', (0, -30, -22), (0, 14, -48), 60, 26000., '#FFB860'); Lens(K_, 50, fstop=5.6, size=1.).go(cam, FR); return None, lambda f: dict(bloom=.14, vig=.16, contrast=1.08, sat=1.02)
def glowwall():
    if 'y-glow' in bpy.data.materials: return bpy.data.materials['y-glow']
    m = bpy.data.materials.new('y-glow'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K = nt.nodes.new, nt.links.new; h, w = 160, 320; y, x = np.mgrid[0:h, 0:w]/np.array([h-1, w-1]).reshape(2, 1, 1); a = .10+.90*np.exp(-((1-y)/.42)**1.5)*(.55+.45*np.cos(x*math.pi*14)**2); im = picture('glow', a); t, e, tr, ad, o = [N('ShaderNode'+q) for q in ('TexImage', 'Emission', 'BsdfTransparent', 'AddShader', 'OutputMaterial')]; t.image = im; t.extension = 'EXTEND'; ml = N('ShaderNodeMath'); ml.operation = 'MULTIPLY'; ml.inputs[1].default_value = 2.6; K(t.outputs[0], ml.inputs[0]); K(ml.outputs[0], e.inputs[1]); e.inputs[0].default_value = (*lin('#FFBE3A'), 1); K(tr.outputs[0], ad.inputs[0]); K(e.outputs[0], ad.inputs[1]); K(ad.outputs[0], o.inputs[0]); return m

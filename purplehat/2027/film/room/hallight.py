"""The empty hall. There is nothing in it but light, so its words are made of light: one tall window throws letters instead of a window on the polished floor. Used for the first line, the last line and the mark."""
from room.kit import *
K0 = frame((0, 0, 0), 90., 21., 460., .615, lens=26)                                             # the pose from which the words are square
def polished():
    """The blue floor, poured and polished: it mirrors the windows, softly and not evenly."""
    m, k = fresh('r-floor', BLUE, rough=.12, spec=.5)
    if not k: return m
    m['paint'] = BLUE; b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; big = noise(P, .006, 6, .6); wav = noise(P, .045, 3, .5); K_(quiet(m, mix_(rng(big, .38, .62, 0, 1, True), '#1D55DA', BLUE), '#6F87B8'), b.inputs['Base Color']); b.inputs['Specular Tint'].default_value = (*lin('#6FA4FF'), 1); K_(rng(M('ADD', M('MULTIPLY', big, .6), M('MULTIPLY', noise(P, .35, 6, .7), .4)), .36, .64, .05, .19), b.inputs['Roughness']); K_(bump(wav, .05, 1.2), b.inputs['Normal']); return m
def mark_mask(width, y, w=1080, h=1920, ss=2):
    """The PhE mark, all white, centred, its middle at y (0..1)."""
    im = Image.new('L', (w*ss, h*ss), 0); d = ImageDraw.Draw(im)
    for V, F, kind in flat_mark(width, 0, 0):
        for f in F: d.polygon([((w/2+V[i, 0])*ss, (h*y-V[i, 1])*ss) for i in f], fill=255)
    return np.asarray(im.resize((w, h), Image.BOX), np.float32)/255
def empty_hall(F, masks, sweep, A, power=46., glass=2.2, outside=None):
    """masks: [(picture, first local frame, frame after the last), ...]. sweep(t) -> (turn of the sun in degrees, its size in degrees, its strength)."""
    FR = list(F); w = World('blue', (), ring=False, lit=(0, -40), back=1050., el=21., win=(330, 40, 700), pitch=470., bars=(2, 5), fill=.5, power=power, sky=.22, glass=glass, wall_h=840., half=1000.); w.H.floor.data.materials[0] = polished()
    if outside: next(n for n in bpy.data.materials['out'].node_tree.nodes if n.type == 'EMISSION').inputs[0].default_value = (*lin(outside), 1)      # the sky in the windows
    for o in w.H.obs:
        if abs(o.location.y-(1050+12+3)) < 2.5: o.visible_shadow = False
    to = -w.H.dir; Hs = 42.; nx, ny = 46, 60; g = []
    U, V = np.meshgrid(np.linspace(-.9, 1.9, nx), np.linspace(.36, 1.5, ny)); L_ = floor_points(K0, np.stack([U.ravel(), V.ravel()], 1), 0.)+np.array(to)*Hs/to.z; F_ = [tuple(f) for f in grid(ny, nx)]
    for i, (a, t0, t1) in enumerate(masks):
        m = bpy.data.materials.new('stencil'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K_ = nt.nodes.new, nt.links.new; tx = N('ShaderNodeTexImage'); tx.image = picture('mask%d' % i, a); tx.extension = 'CLIP'; tx.interpolation = 'Cubic'; tr, bl, mx, o_ = N('ShaderNodeBsdfTransparent'), N('ShaderNodeBsdfDiffuse'), N('ShaderNodeMixShader'), N('ShaderNodeOutputMaterial'); bl.inputs[0].default_value = (0, 0, 0, 1); K_(tx.outputs['Color'], mx.inputs[0]); K_(bl.outputs[0], mx.inputs[1]); K_(tr.outputs[0], mx.inputs[2]); K_(mx.outputs[0], o_.inputs[0]); o = mesh_obj('stencil', L_, F_, m, False); uvs(o, np.stack([U.ravel(), 1-V.ravel()], 1)); o.visible_camera = o.visible_diffuse = o.visible_glossy = o.visible_transmission = False; g.append((o, t0, t1))
    w.H.key.visible_glossy = False; key = w.H.key; d0 = Vector(w.H.dir); key.data.color = (1., .185, .031); e0 = key.data.energy*22.         # the floor swallows red and green, so the letters get light that comes back white
   
    def each(f):
        t = f-A; tu, si, st = sweep(t); d = Matrix.Rotation(math.radians(tu), 3, 'Z') @ d0; key.rotation_mode = 'QUATERNION'; key.rotation_quaternion = d.to_track_quat('-Z', 'Y'); key.data.angle = math.radians(si); key.data.energy = e0*st; w.H.dir = d
        for o, a, b in g: o.hide_render = not a <= t < b
    return w, each

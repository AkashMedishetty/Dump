"""The things of "There's an app in applause.": the glass tile, its small and its many relatives. 1 unit = 1 cm. A tile lies on z = 0, face up, its middle at x = y = 0, the letters upright along +y."""
from ten.kit import *
TW, TH, TR = 12., 2.3, 3.0                                                                  # width, thickness, corner of the tile
MB = '#1C55EE'
def sq(w, h=None, r=None, n=10):
    """Rounded rectangle round 0, 0, counter-clockwise."""
    h = h or w; r = r if r is not None else w*TR/TW; return np.array([(x, y-h/2) for x, y in rounded(w, h, r, n)], float)
def inset(P, d):
    """A closed outline (counter-clockwise) moved inwards by d."""
    if abs(d) < 1e-9: return P.copy()
    e = np.roll(P, -1, 0)-P; l = np.linalg.norm(e, axis=1); e = e/np.maximum(l, 1e-9)[:, None]; n = np.stack([-e[:, 1], e[:, 0]], 1); a = np.roll(n, 1, 0); m = a+n; m /= np.maximum(np.linalg.norm(m, axis=1), 1e-6)[:, None]; c = np.clip((m*n).sum(1), .45, 1); return P+m*(d/c)[:, None]
def slab_part(P, z0, z1, b=.3, nb=5, b0=None):
    """A thick plate from an outline, edges rounded by b (below: b0). Returns points, faces; the caps are single faces."""
    P = np.asarray(P, float); n = len(P); b0 = b if b0 is None else b0; R = []; a = np.linspace(0, math.pi/2, nb+1)
    if b0 > 0: R += [(b0*(1-math.sin(t)), z0+b0*(1-math.cos(t))) for t in a]
    else: R += [(0, z0)]
    if b > 0: R += [(b*(1-math.cos(t)), z1-b*(1-math.sin(t))) for t in a]
    else: R += [(0, z1)]
    V = np.vstack([np.c_[inset(P, d), np.full(n, z)] for d, z in R]); F = [(k*n+i, k*n+(i+1) % n, (k+1)*n+(i+1) % n, (k+1)*n+i) for k in range(len(R)-1) for i in range(n)]; F += [tuple(range(n))[::-1], tuple((len(R)-1)*n+i for i in range(n))]; return V, F
def slab_(name, P, z0, z1, mat, b=.3, parent=None, nb=5, b0=None):
    o = mesh_obj(name, *slab_part(P, z0, z1, b, nb, b0), mat, True, parent); q = o.data.polygons; q[len(q)-1].use_smooth = q[len(q)-2].use_smooth = False; return o
# ------------------------------------------------------------------ materials
def clear(name='a-clear', tint=(.93, .97, 1.), shade=(.88, .945, 1.), ior=1.47, rough=.02):
    """Thick clear glass with a breath of blue. The sun goes straight through it (blue shade, no noise)."""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K = nt.nodes.new, nt.links.new; g, t, lp, mx, o = N('ShaderNodeBsdfGlass'), N('ShaderNodeBsdfTransparent'), N('ShaderNodeLightPath'), N('ShaderNodeMixShader'), N('ShaderNodeOutputMaterial')
    g.inputs['Color'].default_value = (*tint, 1); g.inputs['Roughness'].default_value = rough; g.inputs['IOR'].default_value = ior; t.inputs[0].default_value = (*shade, 1); A = N('ShaderNodeMath'); A.operation = 'MAXIMUM'; K(lp.outputs['Is Shadow Ray'], A.inputs[0]); K(lp.outputs['Is Diffuse Ray'], A.inputs[1]); K(A.outputs[0], mx.inputs[0]); K(g.outputs[0], mx.inputs[1]); K(t.outputs[0], mx.inputs[2]); K(mx.outputs[0], o.inputs[0]); return m
def white_(name='a-white', hex_='#FBFBF9', rough=.32): return principled(name, hex_, rough=rough, coat=.5, coat_rough=.06, spec=.45)
def blue_(name='a-blue', hex_=MB, rough=.22): return principled(name, hex_, rough=rough, coat=1., coat_rough=.03, spec=.5)
def ink_(name='a-ink'): return principled(name, '#1B0850', rough=.35, spec=.4, coat=.4, coat_rough=.1)
# ------------------------------------------------------------------ the tile
def letters3(s, size, mat, z0, z1, parent=None, bevel=.04, face='AnekLatin-ExpandedExtraBold', loc=(0, 0)):
    """A solid word lying on z0, up to z1, its middle at loc. size: the em in cm."""
    d = (z1-z0)/2; o = text(s, size/TYPE_K, mat, (loc[0], loc[1], z0+d), (0, 0, 0), face, max(d-bevel, .001), 'CENTER', parent, bevel); return o
def glass_tile(name='app', w=TW, th=TH, P=None, word='app', parent=None, seen=True):
    """The one tile. P: another outline (a bite is missing). Returns its root."""
    root = empty(name, (0, 0, 0), parent); k = w/TW; Q = sq(w, n=14) if P is None else np.asarray(P, float); slab_('shell', Q, 0, th, clear(), .42*k, root, 8)
    slab_('core', inset(Q, .62*k), .16*k, .80*k, blue_('a-core', '#1C55EE', .20), .22*k, root, 5)
    if word: letters3(word, 4.7*k*(1 if word == 'app' else .8), principled('a-milk', '#FFFFFF', rough=.35, spec=.4, coat=.3, emit=.10), .82*k, 1.55*k, root, .07*k, loc=(0, .16*k))
    return root
def letter_tile(s, w=5.2, h=7.4, th=1.7, glass=False, size=6.0, dy=.35):
    """A small tile with a letter on it, lying with its foot at y = 0."""
    root = empty('let'); P = sq(w, h, 1.15, 8)+[0, h/2]
    if glass:
        slab_('shell', P, 0, th, clear(), .30, root, 6); slab_('core', inset(P, .42), .13, .62, blue_('a-core', '#1C55EE', .20), .15, root, 4); letters3(s, size, principled('a-milk', '#FFFFFF', rough=.35, spec=.4, coat=.3, emit=.10), .64, 1.2, root, .05, loc=(0, h/2+dy))
    else:
        slab_('body', P, 0, th, white_(), .26, root, 5)
        if s.strip(): letters3(s, size, ink_(), th-.02, th+.16, root, .03, loc=(0, h/2+dy))
    return root
def stand_(x, y, phi, yaw=0., th=1.7, lift=0.):
    """A tile that stands at x, y with its back foot on the floor and has fallen back by phi degrees (90: it lies, face up). yaw: turned about the upright."""
    return Matrix.Translation((x, y, lift)) @ Matrix.Rotation(math.radians(yaw), 4, 'Z') @ Matrix.Translation((0, th, 0)) @ Matrix.Rotation(math.radians(90-phi), 4, 'X')
def plane_(name, x0, x1, y0, y1, mat, z=0.): return mesh_obj(name, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(0, 1, 2, 3)], mat, False)
def floor_blue(name='a-floor', hex_='#1F5BEA', rough=.42): return coat(name, hex_, rough, .05, spec=.4)
def show(root, FR, vis):
    """Show or hide a thing with everything that hangs on it."""
    for o in [root]+list(root.children_recursive):
        if o.type != 'EMPTY': bake_vis(o, FR, vis)
def put(root, FR, M, vis=None):
    bake(root, FR, M)
    if vis is not None and not all(vis): show(root, FR, vis)

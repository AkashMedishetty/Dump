"""What the six tastes are made of. Wet, translucent things in low morning sun on electric-blue cloth. 1 unit = 1 cm."""
from ten.kit import *
from ten.film import END
from room.kit import merged, tube_part, ball_part, brass, fresh, along
from remember.things import shape_anim
from scipy.ndimage import gaussian_filter, map_coordinates
CACHE = '/opt/phe/cache/ugadi'; os.makedirs(CACHE, exist_ok=True)
def cached(key, fn):
    """Arrays that take long to work out are kept on disk."""
    p = '%s/%s.npz' % (CACHE, key)
    if os.path.exists(p):
        try: return dict(np.load(p, allow_pickle=True))
        except Exception: pass
    d = fn(); q = '%s.%d.npz' % (p, os.getpid()); np.savez(q, **d); os.replace(q, p); return d
def tree(m): return m.node_tree, m.node_tree.nodes.new, m.node_tree.links.new
def out_of(m): return next(q for q in m.node_tree.nodes if q.type == 'OUTPUT_MATERIAL')
def inst_of(name, me, parent=None): return link(bpy.data.objects.new(name, me), parent)
def fast(name, V, Q, mat, smooth=True, parent=None):
    """mesh_obj for large meshes: V (n, 3), Q (m, 3 or 4) as arrays."""
    V, Q = np.asarray(V, np.float32), np.asarray(Q, np.int32); me = bpy.data.meshes.new(name); fill(me, V, Q, smooth)
    for m in (mat if isinstance(mat, (list, tuple)) else [mat]): me.materials.append(m)
    return link(bpy.data.objects.new(name, me), parent)
def fill(me, V, Q, smooth=True):
    k = Q.shape[1]; me.clear_geometry(); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(len(Q)*k); me.loops.foreach_set('vertex_index', Q.ravel()); me.polygons.add(len(Q)); me.polygons.foreach_set('loop_start', np.arange(0, len(Q)*k, k, dtype=np.int32)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.full(len(Q), smooth)); me.update()
def grid_faces(n, m, wrap=False):
    """Faces of n rows of m points; wrap: the last column joins the first."""
    i = np.arange(n*m).reshape(n, m); i = np.c_[i, i[:, :1]] if wrap else i; return np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)

# ------------------------------------------------------------------ materials
def wet(name, tint='#FFFFFF', ior=1.34, rough=.0, dens=0., absorb='#C8641E', shadow='#FFFFFF', bump_=None):
    """Clear liquid or crystal. dens: how much light a centimetre takes away, absorb: the colour that is left. Light falls through it (no black shadows): shadow is its colour."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt, N, K = tree(m); nt.nodes.clear(); o = N('ShaderNodeOutputMaterial'); g = N('ShaderNodeBsdfGlass'); g.inputs['Color'].default_value = (*lin(tint), 1); g.inputs['Roughness'].default_value = rough; g.inputs['IOR'].default_value = ior
    t = N('ShaderNodeBsdfTransparent'); t.inputs[0].default_value = (*lin(shadow), 1); lp = N('ShaderNodeLightPath'); mx = N('ShaderNodeMixShader'); mh = N('ShaderNodeMath'); mh.operation = 'MAXIMUM'; K(lp.outputs['Is Shadow Ray'], mh.inputs[0]); K(lp.outputs['Is Diffuse Ray'], mh.inputs[1]); K(mh.outputs[0], mx.inputs[0]); K(g.outputs[0], mx.inputs[1]); K(t.outputs[0], mx.inputs[2]); K(mx.outputs[0], o.inputs['Surface'])
    if dens: a = N('ShaderNodeVolumeAbsorption'); a.inputs[0].default_value = (*lin(absorb), 1); a.inputs[1].default_value = dens; K(a.outputs[0], o.inputs['Volume'])
    if bump_: tc, nz, bp = N('ShaderNodeTexCoord'), N('ShaderNodeTexNoise'), N('ShaderNodeBump'); nz.inputs['Scale'].default_value = bump_[0]; nz.inputs['Detail'].default_value = 4; bp.inputs['Strength'].default_value = bump_[1]; bp.inputs['Distance'].default_value = bump_[2]; K(tc.outputs['Object'], nz.inputs['Vector']); K(nz.outputs[0], bp.inputs['Height']); K(bp.outputs[0], g.inputs['Normal'])
    return m
def flesh(name, hex_, sss=.6, radius=(1., .5, .2), scale=.4, rough=.3, coat_=.4, spec=.5):
    """Something moist that light goes into."""
    m, k = fresh(name, hex_, rough=rough, coat=coat_, coat_rough=.06, spec=spec)
    if k: I = k[0].inputs; I['Subsurface Weight'].default_value = sss; I['Subsurface Radius'].default_value = radius; I['Subsurface Scale'].default_value = scale
    return m, k
def linen(name='u-linen', hex_='#1C55EE', low='#0F3BC0', pitch=.085, through=0., scale=1.):
    """Woven cloth: threads over and under, some thicker than others."""
    m, k = fresh(name, hex_, rough=.82, spec=.16, sheen=.25, sheen_tint='#7FA6FF')
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; sp = N('ShaderNodeSeparateXYZ'); K_(P, sp.inputs[0]); s = 1/pitch*scale; wob = M('MULTIPLY', noise(P, .8, 3, .5), .9); u, v = M('ADD', M('MULTIPLY', sp.outputs[0], s), wob), M('ADD', M('MULTIPLY', sp.outputs[1], s), wob)
    a, c = M('ABSOLUTE', M('SINE', M('MULTIPLY', u, math.pi))), M('ABSOLUTE', M('SINE', M('MULTIPLY', v, math.pi))); ch = M('GREATER_THAN', M('MULTIPLY', M('SINE', M('MULTIPLY', u, math.pi)), M('SINE', M('MULTIPLY', v, math.pi))), 0.); h = M('ADD', M('MULTIPLY', a, M('ADD', M('MULTIPLY', ch, .6), .4)), M('MULTIPLY', c, M('SUBTRACT', 1., M('MULTIPLY', ch, .6)))); slub = M('ADD', noise(mapping(P, (.12, 3.2, 1.)), 2.2, 3, .6), noise(mapping(P, (3.2, .12, 1.)), 2.2, 3, .6))
    c_ = mix_(M('ADD', M('MULTIPLY', h, .42), M('MULTIPLY', rng(slub, .7, 1.3, 0, 1), .55), None, True), low, hex_); K_(c_, b.inputs['Base Color']); K_(bump(M('ADD', h, M('MULTIPLY', slub, .8)), .55, .035/scale), b.inputs['Normal'])
    if through: nt = m.node_tree; o = out_of(m); tr, mx = N('ShaderNodeBsdfTranslucent'), N('ShaderNodeMixShader'); K_(c_, tr.inputs[0]); mx.inputs[0].default_value = through; K_(b.outputs[0], mx.inputs[1]); K_(tr.outputs[0], mx.inputs[2]); K_(mx.outputs[0], o.inputs['Surface'])
    return m
def beaten(name='u-brass', hex_='#E8B04C', rough=.16, cell=1.05, depth=.05):
    """Brass beaten by hand: flat dents side by side, polished, with a few years of use in it."""
    m, k = fresh(name, hex_, metal=1., rough=rough)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; v = N('ShaderNodeTexVoronoi'); v.feature = 'SMOOTH_F1'; v.inputs['Smoothness'].default_value = .35; v.inputs['Scale'].default_value = 1/cell; K_(P, v.inputs['Vector']); h = M('MULTIPLY', v.outputs['Distance'], v.outputs['Distance'])
    big = noise(P, .5, 6, .65); scr = noise(mapping(P, (.6, .6, 9.)), 3., 4, .7); K_(mix_(rng(big, .45, .72, 0, 1, True), hex_, '#B9772A'), b.inputs['Base Color']); K_(M('ADD', rng(big, .35, .7, rough-.05, rough+.16), M('MULTIPLY', scr, .05)), b.inputs['Roughness']); K_(bump(M('ADD', M('MULTIPLY', h, 1.), M('MULTIPLY', scr, .03)), .9, depth), b.inputs['Normal']); return m
def jaggery_mat(name='u-jag'):
    """Raw cane sugar: dark honey inside, pressed out of grains; the sun stands in its thin edges and flashes on single crystals."""
    m, k = flesh(name, '#C9781C', .9, (1., .64, .13), .8, .4, .5, .6)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; big, mid = noise(P, .6, 5, .62), noise(P, 3.4, 6, .74)
    def cells(sc): v = N('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = sc; K_(P, v.inputs['Vector']); c = N('ShaderNodeSeparateColor'); K_(v.outputs['Color'], c.inputs[0]); return v.outputs['Distance'], c
    d1, c1 = cells(10.); d2, c2 = cells(22.); c = mix_(rng(M('ADD', M('MULTIPLY', big, .5), M('MULTIPLY', mid, .5)), .36, .62, 0, 1, True), '#B4690F', '#EBAE33'); c = mix_(M('MULTIPLY', rng(c1.outputs[0], .55, 1., 0, 1), .5), c, '#FFD27A'); c = mix_(M('MULTIPLY', rng(d1, .35, .75, 0, 1, True), .30), c, '#8E4A0C'); K_(c, b.inputs['Base Color'])
    K_(M('ADD', M('MULTIPLY', c2.outputs[0], .5), .08), b.inputs['Roughness']); b.inputs['Coat Roughness'].default_value = .12; h = M('ADD', M('ADD', M('MULTIPLY', d1, -1.), M('MULTIPLY', c1.outputs[1], .35)), M('ADD', M('MULTIPLY', d2, -.35), M('MULTIPLY', mid, .9))); K_(bump(h, .75, .06), b.inputs['Normal']); return m
def golden(k=.75, hex_='#FFD08A', low='#6A3A12', thru=True):
    """What brass and liquid mirror is not the blue room but a warm one: a large gold reflector, as on a food set. Only mirrors see it."""
    nt = bpy.context.scene.world.node_tree; N, K = nt.nodes.new, nt.links.new; o = next(n for n in nt.nodes if n.type == 'OUTPUT_WORLD'); old = o.inputs['Surface'].links[0].from_socket; bg, lp, mx, tc, sp, mr, c = N('ShaderNodeBackground'), N('ShaderNodeLightPath'), N('ShaderNodeMixShader'), N('ShaderNodeTexCoord'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeMapRange'), N('ShaderNodeMix'); c.data_type = 'RGBA'; K(tc.outputs['Generated'], sp.inputs[0]); K(sp.outputs[2], mr.inputs[0]); mr.inputs[1].default_value = .02; mr.inputs[2].default_value = .75; K(mr.outputs[0], c.inputs['Factor']); c.inputs[6].default_value = (*lin(hex_), 1); c.inputs[7].default_value = (*lin(low), 1); K(c.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = k; nm = N('ShaderNodeMath'); nm.operation = 'SUBTRACT'; nm.use_clamp = True; K(lp.outputs['Is Glossy Ray'], nm.inputs[0]); nm.inputs[1].default_value = 0.; thru or K(lp.outputs['Is Transmission Ray'], nm.inputs[1]); K(nm.outputs[0], mx.inputs[0]); K(old, mx.inputs[1]); K(bg.outputs[0], mx.inputs[2]); K(mx.outputs[0], o.inputs['Surface'])
# ------------------------------------------------------------------ the place: cloth, bowl, curtain, garland
def cloth(ext=300., near=26., n=230, seed=4, folds=1., flat=9.5, mat=None):
    """A cloth on a table, smoothed by hand: long soft folds, flat where the bowl stands."""
    q = np.linspace(-1, 1, n); s = np.sinh(q*3.1)/np.sinh(3.1)*ext*.35+q*near*1.6*(1-np.abs(q)); X, Y = np.meshgrid(s, s); g = np.random.default_rng(seed); Z = np.zeros_like(X)
    for i in range(11):
        a = g.uniform(0, math.pi); c = g.uniform(9, 42)*(1 if g.uniform() < .5 else -1); d = X*math.cos(a)+Y*math.sin(a)-c+1.6*np.sin((X*math.sin(a)-Y*math.cos(a))*g.uniform(.05, .13)+g.uniform(0, 6)); l = X*math.sin(a)-Y*math.cos(a)-g.uniform(-25, 25); w = g.uniform(.7, 1.9); Z += folds*g.uniform(.35, 1.1)*np.exp(-(d/w)**2)*np.exp(-(l/g.uniform(12, 34))**2)
    r = np.hypot(X, Y); Z *= np.clip((r-flat)/6, 0, 1)**2*(3-2*np.clip((r-flat)/6, 0, 1)); return fast('cloth', np.stack([X, Y, Z], -1).reshape(-1, 3), grid_faces(n, n), mat or linen())
BR, BH, LEV = 12., 6.6, 5.3                                                               # the bowl: radius inside at the rim, height, where the liquid stands
def inner(z): z = np.asarray(z, float); return 4.6+(BR-4.6)*np.clip((z-.45)/(BH-.45), 0, 1)**.42
def bowl(mat=None, parent=None):
    """A wide beaten brass bowl with a rolled rim."""
    zi = np.linspace(.45, BH, 40); I = [(0, .45), (2.5, .45)]+[(float(inner(z)), z) for z in zi]; a = np.linspace(-.6*math.pi*0, math.pi, 12); rim = [(BR+.32-.32*math.cos(t), BH+.32*math.sin(t)) for t in a]; O = [(float(inner(z))+.34+.25*(1-(z-.45)/(BH-.45)), z-.12) for z in zi[::-1]]+[(4.6, .02), (0, .02)]; return lathe('bowl', I+rim[1:-1]+[(BR+.64, BH-.1), (BR+.52, BH-.3)]+O[1:], mat or beaten(), 220, parent)
def pulp(hex_='#A5480F', low='#5A2006', lev=LEV, parent=None):
    """What lies under the clear top of the juice: a cloudy, sunlit body, so the liquid glows instead of going black."""
    m, k = flesh('u-pulp', hex_, .5, (1., .45, .12), .8, .6, 0.)
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; K_(mix_(rng(M('ADD', noise(P, .28, 5, .6, 1.2), M('MULTIPLY', noise(P, 2.2, 4, .6), .3)), .48, .85, 0, 1, True), low, hex_), b.inputs['Base Color'])
    z = np.linspace(.6, lev-.25, 20); return lathe('pulp', [(0, 1.7), (3., 1.75), (6.5, 2.3), (8.8, 3.2), (float(inner(lev-1.0))-.55, lev-1.1), (float(inner(lev-.35))-.05, lev-.40), (float(inner(lev-.35))+.1, lev-.42)], m, 160, parent)
def disc(R=None, nr=110, na=200, lev=LEV):
    """Points of the liquid's top: radii crowded towards the middle and the wall."""
    R = R or float(inner(lev))+.05; r = R*np.linspace(0, 1, nr)**.9; r[0] = 1e-3; a = 2*math.pi*np.arange(na)/na; A_, R_ = np.meshgrid(a, r); return R_, A_
class Pool:
    """The liquid in the bowl as a closed body. height(X, Y, t) -> waves on top."""
    def __init__(s, mat, F, height, T, lev=LEV, nr=110, na=200, closed=True):
        R_, A_ = disc(None, nr, na, lev); X, Y = R_*np.cos(A_), R_*np.sin(A_); Rm = R_.max(); men = .10*np.exp(-(Rm-R_)/.14); zs = np.linspace(lev, .40, 16)[1:]; W_ = [np.stack([(float(inner(z))+.05)*np.cos(A_[0]), (float(inner(z))+.05)*np.sin(A_[0]), np.full(na, z)], -1) for z in zs]+[np.stack([.01*np.cos(A_[0]), .01*np.sin(A_[0]), np.full(na, .40)], -1)]
        def shape(t): Z = lev+height(X, Y, t)+men; return np.concatenate([np.stack([X, Y, Z], -1).reshape(-1, 3)]+(W_ if closed else []))
        S = [shape(T(f)) for f in F]; s.o = fast('pool', S[0], grid_faces(nr+(len(W_) if closed else 0), na, True)[:, ::-1], mat); shape_anim(s.o, F, S) if len(S) > 1 else None
def curtain(y=70., mat=None, seed=2, w=260., amp=2.2):
    """Blue linen hung behind it all; the sun comes through it."""
    g = np.random.default_rng(seed); u = np.linspace(-w, w, 500); z = np.linspace(-60, 220, 30); U, Z = np.meshgrid(u, z); D = amp*(np.sin(U*.23+.8*np.sin(U*.05))+.45*np.sin(U*.51+1.3+Z*.004)); o = fast('curtain', np.stack([U, y+D, Z], -1).reshape(-1, 3), grid_faces(30, 500), mat or linen('u-curtain', '#1F5BEA', '#1646D2', .5, .75)); o.visible_shadow = False; o.visible_glossy = False; return o
LEAF_L = 13.
def mango_leaf(n=22, seed=0, L_=LEAF_L):
    """A long mango leaf hanging from its stalk at 0, tip at -z, its face towards -y; the halves stand in a shallow V and the rim waves."""
    g = np.random.default_rng(seed); s = np.linspace(0, 1, n); w = .155*L_*np.sin(math.pi*s**.80)**.75*(1-.25*s)+.02; v = np.linspace(-1, 1, 9); S_, V_ = np.meshgrid(s, v, indexing='ij'); W_ = w[:, None]; ph = g.uniform(0, 6); X = V_*W_*.96; Y = -.30*np.abs(V_)*W_*(1+.3*np.sin(S_*5+ph))+.13*np.sin(S_*15+ph+V_)*V_**2*W_-.09*L_*S_**2*g.uniform(.2, 1.2); Z = -S_*L_; return np.stack([X, Y, Z], -1).reshape(-1, 3), grid_faces(n, 9)
def leaf_mat(name='u-leaf', a='#2F7A2E', b_='#8FC63D', dark='#1F5A24'):
    """A fresh leaf: gloss on its face, veins, the sun yellow-green through it."""
    m, k = fresh(name, a, rough=.34, spec=.5, coat=.25, coat_rough=.15)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; sp = N('ShaderNodeSeparateXYZ'); K_(P, sp.inputs[0]); ax = M('ABSOLUTE', sp.outputs[0]); rib = rng(ax, .05, .12, 1, 0, True); vein = M('POWER', M('ABSOLUTE', M('SINE', M('MULTIPLY', M('ADD', sp.outputs[2], M('MULTIPLY', ax, .9)), 3.6))), 14.); q = M('MAXIMUM', rib, M('MULTIPLY', vein, .5)); c = mix_(q, mix_(rng(noise(P, .5, 4, .6), .35, .7, 0, 1), dark, a), '#A9CF63'); K_(c, b.inputs['Base Color']); K_(bump(q, -.35, .05), b.inputs['Normal'])
    o = out_of(m); tr, mx = N('ShaderNodeBsdfTranslucent'), N('ShaderNodeMixShader'); K_(mix_(M('MULTIPLY', q, .5), b_, '#D8EE8A'), tr.inputs[0]); mx.inputs[0].default_value = .45; K_(b.outputs[0], mx.inputs[1]); K_(tr.outputs[0], mx.inputs[2]); K_(mx.outputs[0], o.inputs['Surface']); return m
def garland(F, T, y=0., z=0., x0=-40., x1=40., step=5.2, L_=LEAF_L, sag=3., seed=3, drop=None, k=1.):
    """Mango leaves tied to a string over the door, marigolds between them. drop(t): how far it hangs higher than its place."""
    g = np.random.default_rng(seed); root = empty('garland'); M_ = [leaf_mat(), leaf_mat('u-leaf2', '#4A9334', '#B4DB4A', '#2F7A2E')]; me = [link_mesh(*mango_leaf(seed=i, L_=L_), M_[i % 2]) for i in range(4)]; fl = marigold(); xs = np.arange(x0, x1+.1, step); mid = (x0+x1)/2; hw = (x1-x0)/2; zz = lambda x: z-sag*(1-((x-mid)/hw)**2); tube('string', [(x, y, zz(x)) for x in np.linspace(x0, x1, 60)], .10, principled('u-string', '#F2E6C8', rough=.8), 8, 2, root)
    for i, x in enumerate(xs):
        for j in range(3): o = inst_of('leaf', me[int(g.integers(4))], root); a, b_, c = g.normal(0, 9)+(j-1)*13, g.normal(0, 26), g.normal(4, 7); p = g.uniform(0, 6); bake(o, F, [Matrix.Translation((x, y+(j-1)*.15, zz(x))) @ Matrix.Rotation(math.radians(a+3.*math.sin(T(f)*.13+p+x*.1)), 4, 'Y') @ Matrix.Rotation(math.radians(b_), 4, 'Z') @ Matrix.Rotation(math.radians(c+4*math.sin(T(f)*.17+p)), 4, 'X') @ Matrix.Scale(g_scale(i, j), 4) for f in F])
        o = inst_of('flower', fl, root); o.location = (x+step/2, y-.2, zz(x+step/2)-.4); o.rotation_euler = (g.uniform(-.5, .5)+1.4, g.uniform(-.5, .5), g.uniform(0, 6)); o.scale = (1.15,)*3
    if drop: bake(root, F, [Matrix.Translation((0, 0, drop(T(f)))) for f in F])
    return root
def g_scale(i, j): return .82+.3*hash1(i, j)
def link_mesh(V, Q, mat): me = bpy.data.meshes.new('m'); fill(me, np.asarray(V, np.float32), np.asarray(Q, np.int32)); me.materials.append(mat); return me
def marigold(R=1.55, seed=5):
    """A marigold head: rings of ruffled petals, tight in the middle."""
    g = np.random.default_rng(seed); parts = []; n_ = 9; Q = grid_faces(n_, n_)
    for ring in range(10):
        r = R*(1-ring/11.); n = max(6, int(19*(1-ring/12.))); el = .02+ring*.145
        for i in range(n): a = 2*math.pi*(i+g.uniform(-.3, .3))/n+ring*.4; L_ = r*g.uniform(.88, 1.08); w = .40*g.uniform(.85, 1.2); s, v = np.meshgrid(np.linspace(.08, 1, n_), np.linspace(-1, 1, n_), indexing='ij'); e = el+.55*s**2+.18*v*v; s2 = s*(1-.16*v*v); q = g.uniform(0, 6); X = L_*s2*np.cos(e); Z = L_*s2*np.sin(e)+.09*np.sin(v*5+q)*s**3; Y = v*w*np.sin(np.clip(s*1.25, 0, 1)*math.pi/2)**.8; parts.append((np.stack([X*math.cos(a)-Y*math.sin(a), X*math.sin(a)+Y*math.cos(a), Z], -1).reshape(-1, 3), Q))
    V = np.concatenate([p for p, _ in parts]); Q = np.concatenate([q+i*n_*n_ for i, (_, q) in enumerate(parts)]); m, k = flesh('u-marigold', '#E87A00', .05, (1., .6, .1), .12, .8, 0., .08); return link_mesh(V, Q, m)
def sheen(loc, to, w, h, k=5., hex_='#FFF0D0'):
    """A window that only shiny things see: a soft bright shape for the liquid and the brass to mirror."""
    m = bpy.data.materials.new('u-sheen'); m.use_nodes = True; nt, N, K = tree(m); nt.nodes.clear(); tc, sp, e, o = N('ShaderNodeTexCoord'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeEmission'), N('ShaderNodeOutputMaterial'); K(tc.outputs['Object'], sp.inputs[0]); E = []
    for ax, half in ((0, w/2), (1, h/2)): ab, mr = N('ShaderNodeMath'), N('ShaderNodeMapRange'); ab.operation = 'ABSOLUTE'; K(sp.outputs[ax], ab.inputs[0]); mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs[1].default_value = half; mr.inputs[2].default_value = half*.6; K(ab.outputs[0], mr.inputs[0]); E.append(mr.outputs[0])
    mu, tr, mx = N('ShaderNodeMath'), N('ShaderNodeBsdfTransparent'), N('ShaderNodeMixShader'); mu.operation = 'MULTIPLY'; K(E[0], mu.inputs[0]); K(E[1], mu.inputs[1]); e.inputs[0].default_value = (*lin(hex_), 1); e.inputs[1].default_value = k; K(mu.outputs[0], mx.inputs[0]); K(tr.outputs[0], mx.inputs[1]); K(e.outputs[0], mx.inputs[2]); K(mx.outputs[0], o.inputs[0])
    q = mesh_obj('sheen', [(-w/2, -h/2, 0), (w/2, -h/2, 0), (w/2, h/2, 0), (-w/2, h/2, 0)], [(0, 1, 2, 3)], m, False); q.location = loc; aim(q, to); q.visible_camera = q.visible_diffuse = q.visible_shadow = False; return q
def leaf_gobo(s, at_, dist=60., seed=8, rows=((14, 3.), (8, -2.)), L_=13., k=1., sway=None, F=None, T=None):
    """Shadows of the garland: leaves hanging in the way of the sun. rows: (height over the lit point, shift)."""
    d = Vector(s['dir']); g = np.random.default_rng(seed); m = principled('gobo', '#000000'); me = link_mesh(*mango_leaf(seed=1, L_=L_), m); c = Vector(at_)-d*dist; out = []; side = Vector((-d.y, d.x, 0)).normalized(); fwd = Matrix.Rotation(math.atan2(side.y, side.x), 4, 'Z')
    for h, sh in rows:
        for i in range(-9, 10):
            o = inst_of('shade', me); shade_only(o); a = g.normal(0, 14); p = g.uniform(0, 6); B0 = Matrix.Translation(c+side*(i*4.6*k+sh+g.normal(0, .6))+Vector((0, 0, h+g.normal(0, .8)))) @ fwd; sc = Matrix.Scale(k*g.uniform(.8, 1.2), 4); tw = Matrix.Rotation(g.uniform(-.7, .7), 4, 'Z'); fr = F or [0]; bake(o, fr, [B0 @ Matrix.Rotation(math.radians(a+(3.5*math.sin(T(f)*.11+p) if T else 0)), 4, 'Y') @ tw @ sc for f in fr]); out.append(o)
    return out

# ------------------------------------------------------------------ bodies cut out of a field of distances
def noise3(shape, res, scales, seed=1):
    """Soft noise on a grid: scales = ((size in cm, amplitude), ...)."""
    g = np.random.default_rng(seed); out = np.zeros(shape, np.float32)
    for s, a in scales: q = gaussian_filter(g.normal(0, 1, shape).astype(np.float32), s/res*.5, mode='wrap'); out += a*q/q.std()
    return out
def skin(D, org, res, level=0.):
    from skimage.measure import marching_cubes
    V, Q, *_ = marching_cubes(D, level, spacing=(res,)*3); return (V+np.asarray(org)).astype(np.float32), Q[:, ::-1].astype(np.int32)
def broken(size, n, res=.07, seed=3, r=.35, rough_=((1.3, .12), (.42, .075), (.16, .042)), centre=None, pull=0.):
    """A block of size (x, y, z) broken into n pieces: [(points round their own middle, faces, middle), ...]. The faces of a break are as rough as sugar."""
    def make():
        S = np.array(size, float); h = S/2; pad = .5; ax = [np.arange(-a-pad, a+pad, res) for a in h]; X = np.stack(np.meshgrid(*ax, indexing='ij'), -1).astype(np.float32); g = np.random.default_rng(seed); C = g.uniform(-h, h, (n, 3))*.92
        if centre is not None: C = C*(1-pull*g.uniform(0, 1, (n, 1)))+np.asarray(centre)*pull*0+C*0
        q = np.abs(X)-(h-r); box = np.linalg.norm(np.maximum(q, 0), axis=-1)+np.minimum(q.max(-1), 0)-r; nz = noise3(X.shape[:3], res, rough_, seed); box = box+.6*nz+.10; d2 = np.stack([((X-c)**2).sum(-1) for c in C]); d = dict(n=n)
        for i in range(n):
            f = box.copy()
            for j in range(n):
                if j != i: f = np.maximum(f, (d2[i]-d2[j])/(2*np.linalg.norm(C[i]-C[j]))+(1 if i < j else -1)*nz*.9+.012)
            if (f < 0).sum() < 30: d['V%d' % i] = np.zeros((0, 3)); d['Q%d' % i] = np.zeros((0, 3), int); d['c%d' % i] = C[i]; continue
            f[0], f[-1], f[:, 0], f[:, -1], f[:, :, 0], f[:, :, -1] = (1.,)*6; V, Q = skin(f, [a[0] for a in ax], res); c = V.mean(0); d['V%d' % i] = V-c; d['Q%d' % i] = Q; d['c%d' % i] = c
        return d
    d = cached('broken3_%s_%d_%g_%d' % ('_'.join('%g' % s for s in size), n, res, seed), make); return [(d['V%d' % i], d['Q%d' % i], d['c%d' % i]) for i in range(n) if len(d['V%d' % i])]

# ------------------------------------------------------------------ the ingredients
def juice(name='u-juice', hex_='#8A3408', trans=.35, sss=.9, scale=.5):
    """Tamarind water: cloudy, dark in the depth, amber where it is thin and the sun is behind it."""
    m, k = flesh(name, hex_, sss, (1., .36, .06), scale, .035, 1., .55)
    if k: k[0].inputs['Transmission Weight'].default_value = trans; k[0].inputs['IOR'].default_value = 1.36; k[0].inputs['Coat Roughness'].default_value = .01
    return m
def neem_flower(open_=1., seed=0, D=1.):
    """A neem flower: five narrow white petals that bend back, a short pale-yellow tube in the middle. Lies open towards +z, D across."""
    g = np.random.default_rng(seed); parts = []; n, m = 9, 7; Q = grid_faces(n, m); L_ = D*.56
    for i in range(5):
        a = 2*math.pi*i/5+g.normal(0, .07); s, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(-1, 1, m), indexing='ij'); w = L_*.27*np.clip(np.sin(math.pi*(.10+.84*s)), 0, 1)**.62*(1-.12*s); el = (1-open_)*1.1+g.normal(0, .10); r = .07*D+L_*(s*math.cos(el)); z = .10*D+L_*(s*math.sin(el)+.10*np.sin(s*2.6)-.34*s**2.6*open_*g.uniform(.6, 1.4))-.32*w*(v**2)*-1*.7; Y = v*w; parts.append((np.stack([r*math.cos(a)-Y*math.sin(a), r*math.sin(a)+Y*math.cos(a), z], -1).reshape(-1, 3), Q, 0))
    c = 12; prof = [(.055, -.10), (.075, .05), (.085, .17), (.095, .27), (.085, .29), (.05, .24), (.045, .12)]; a = 2*math.pi*np.arange(c)/c; V = np.array([(r*D*(1+.07*(k % 2)*(j > 2))*math.cos(t), r*D*(1+.07*(k % 2)*(j > 2))*math.sin(t), z*D) for j, (r, z) in enumerate(prof) for k, t in enumerate(a)]); parts.append((V, grid_faces(len(prof), c, True)[:, ::-1], 1)); st = [(.03, .22), (.034, .36), (.05, .40), (.03, .43), (.001, .435)]; V = np.array([(r*D*math.cos(t), r*D*math.sin(t), z*D) for r, z in st for t in a]); parts.append((V, grid_faces(len(st), c, True)[:, ::-1], 2)); gr = [(.02, -.45), (.022, -.2), (.06, -.12), (.07, -.04), (.02, -.02)]; V = np.array([(r*D*math.cos(t), r*D*math.sin(t), z*D) for r, z in gr for t in a]); parts.append((V, grid_faces(len(gr), c, True)[:, ::-1], 3))
    V = np.concatenate([p[0] for p in parts]); b = np.cumsum([0]+[len(p[0]) for p in parts]); Q = np.concatenate([p[1]+b[i] for i, p in enumerate(parts)]); me = bpy.data.meshes.new('neem'); fill(me, V.astype(np.float32), Q.astype(np.int32)); [me.materials.append(m) for m in petal_mats()]; me.polygons.foreach_set('material_index', np.concatenate([np.full(len(p[1]), p[2]) for p in parts]).astype(np.int32)); return me
def petal_mats():
    m, k = fresh('u-petal', '#FFFFFB', rough=.42, spec=.35)
    if k: nt, N, K = tree(m); o = out_of(m); tr, mx = N('ShaderNodeBsdfTranslucent'), N('ShaderNodeMixShader'); tr.inputs[0].default_value = (1., 1., .93, 1); mx.inputs[0].default_value = .38; K(k[0].outputs[0], mx.inputs[1]); K(tr.outputs[0], mx.inputs[2]); K(mx.outputs[0], o.inputs['Surface'])
    return [m, flesh('u-tube', '#F3E58A', .5, (1., .8, .3), .1, .45, 0.)[0], flesh('u-stigma', '#C9D45A', .5, (1., .9, .3), .1, .4, .3)[0], flesh('u-stalk', '#A4C060', .4, (.8, 1., .3), .1, .5, 0.)[0]]
def seed_mesh(R=.21, seed=0):
    """A chilli seed: a pale flat disc, thicker round its rim, with a little beak."""
    n, m = 9, 22; a = 2*math.pi*np.arange(m)/m; V = []
    for j, (r, z) in enumerate(((0.01, .20), (.45, .20), (.78, .28), (.95, .20), (1., 0.), (.95, -.20), (.78, -.28), (.45, -.20), (.01, -.20))): V += [(R*r*math.cos(t)*(1+.20*math.exp(-(min(t, 2*math.pi-t)/.35)**2)), R*r*math.sin(t)*.88, R*z*.62) for t in a]
    m_, _ = flesh('u-seed', '#EFD27E', .5, (1., .8, .4), .12, .35, .5); return link_mesh(np.array(V), grid_faces(n, m, True)[:, ::-1], m_)
def salt_mat():
    """Clear crystal with white clouds and cracks in it: the sun stays in them."""
    m = wet('u-salt', '#FFFFFF', 1.5, .02, bump_=(5., .14, .05), shadow='#DCE8FF'); nt, N, K = tree(m); o = out_of(m); g0 = o.inputs['Surface'].links[0].from_socket; tr, df, a, mx, tc, nz, mr = N('ShaderNodeBsdfTranslucent'), N('ShaderNodeBsdfDiffuse'), N('ShaderNodeAddShader'), N('ShaderNodeMixShader'), N('ShaderNodeTexCoord'), N('ShaderNodeTexNoise'), N('ShaderNodeMapRange'); tr.inputs[0].default_value = (.9, .95, 1, 1); df.inputs[0].default_value = (.5, .52, .55, 1); K(tr.outputs[0], a.inputs[0]); K(df.outputs[0], a.inputs[1]); nz.inputs['Scale'].default_value = 2.6; nz.inputs['Detail'].default_value = 5; K(tc.outputs['Object'], nz.inputs['Vector']); mr.inputs[1].default_value = .42; mr.inputs[2].default_value = .72; mr.inputs[3].default_value = .02; mr.inputs[4].default_value = .36; K(nz.outputs[0], mr.inputs[0]); K(mr.outputs[0], mx.inputs[0]); K(g0, mx.inputs[1]); K(a.outputs[0], mx.inputs[2]); K(mx.outputs[0], o.inputs['Surface']); return m
def salt_mesh(seed=0):
    """A coarse crystal: a few cubes grown into each other, their faces stepped like terraces, corners knocked off. About 1 across."""
    def make():
        g = np.random.default_rng(100+seed); res = .022; q = np.arange(-.72, .72, res); X = np.stack(np.meshgrid(q, q, q, indexing='ij'), -1).astype(np.float32); D = None
        for i in range(1+int(g.integers(1, 4))):
            h = g.uniform(.24, .44, 3) if i else g.uniform(.36, .50, 3); c = g.uniform(-.30, .30, 3)*(i > 0); p = np.abs(X-c)-h; e = p.max(-1)
            for ax in range(3):                                                           # terraces that go down into the faces
                o = [k for k in range(3) if k != ax]; inn = np.maximum(p[..., o[0]], p[..., o[1]])
                for st, dp in ((.10, .022), (.19, .05), (.28, .075)): e = np.maximum(e, np.minimum(p[..., ax]+dp, -(inn+st))*1.) if h.min() > .3 and g.uniform() < .55 else e
            D = e if D is None else np.minimum(D, e)
        for _ in range(5): d = g.normal(0, 1, 3); d /= np.linalg.norm(d); D = np.maximum(D, (X*d).sum(-1)-g.uniform(.50, .62))
        D = gaussian_filter(D, .7)+noise3(D.shape, res, ((.25, .004),), seed); V, Q = skin(D, (-.72,)*3, res); return dict(V=V, Q=Q)
    d = cached('salt2_%d' % seed, make); me = bpy.data.meshes.new('salt'); fill(me, d['V'], d['Q'], False); me.materials.append(salt_mat()); return me
def spin(g, k=1.): return Vector(g.normal(0, 1, 3)).normalized(), g.uniform(.5, 1.)*k
def rot(ax, a): return Matrix.Rotation(a, 4, ax)
def rings(X, Y, t, L):
    """Rings that run out from where something fell in: L = ((x, y, t0, strength), ...)."""
    Z = np.zeros_like(X)
    for x, y, t0, k in L:
        e = t-t0
        if e <= 0 or e > 60: continue
        R = np.hypot(X-x, Y-y); c = .34*e; Z = Z+k*math.exp(-e/16.)*np.sin((R-c)*3.4)*np.exp(-((R-c)/(1.0+.03*e))**2)-k*1.6*math.exp(-e/2.4)*np.exp(-(R/.9)**2)
    return Z
def tau(f, K): return float(spline(f, K))
def swirl_uv(r, k): return k*7.5*np.exp(-r/5.)                                              # how far the spiral is wound up at radius r; k: 1 wound, 0 still
def cream(F, T, wound, width=11.6, height=None, lev=LEV, rise=None, y0=0., there=None):
    """The mark, floating on the liquid like cream. Stirred, it is a spiral of streaks; as the liquid comes to rest it unwinds."""
    import cv2; n = 1400; R = 10.; img = np.zeros((n, n), np.uint8)
    for P, Q, _ in flat_mark(width, 0, y0):
        q = ((np.asarray(P)[:, :2]*[1, -1]+R)/(2*R)*n*16).astype(np.int32)
        for f in Q: cv2.fillPoly(img, [q[list(f)]], 255, cv2.LINE_AA, 4)
    a = img.astype(np.float32)/255; soft = cv2.GaussianBlur(a, (0, 0), 7); im = bpy.data.images.new('cream', n, n, float_buffer=True, is_data=True); px = np.ones((n, n, 4), np.float32); px[..., 0] = cv2.GaussianBlur(a, (0, 0), .8)[::-1]; px[..., 1] = soft[::-1]; px[..., 2] = 0; im.pixels.foreach_set(px.ravel()); im.update()
    m, k = flesh('u-cream', '#FFFDF6', .4, (1., .85, .7), .1, .18, .6); b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; t = N('ShaderNodeTexImage'); t.image = im; t.interpolation = 'Cubic'; K_(N('ShaderNodeUVMap').outputs[0], t.inputs[0]); s = N('ShaderNodeSeparateColor'); K_(t.outputs[0], s.inputs[0]); fd = N('ShaderNodeMath'); fd.operation = 'MULTIPLY'; fd.inputs[1].default_value = 1.; K_(s.outputs[0], fd.inputs[0]); K_(fd.outputs[0], b.inputs['Alpha']); there and bake_value(m.node_tree, fd.inputs[1].path_from_id('default_value'), F, [float(there(T(f))) for f in F]); K_(bump(s.outputs[1], .7, .10), b.inputs['Normal']); b.inputs['Emission Color'].default_value = (1, .97, .9, 1); b.inputs['Emission Strength'].default_value = .40
    nr, na = 130, 300; r = np.linspace(1e-3, 9.6, nr); A_, R_ = np.meshgrid(2*math.pi*np.arange(na)/na, r); U, W_ = R_*np.cos(A_), R_*np.sin(A_)
    def shape(t): w, turn = wound(t); A2 = A_+swirl_uv(R_, w)+turn; X, Y = R_*np.cos(A2), R_*np.sin(A2); return np.stack([X, Y, lev+.035+(rise(t) if rise else 0.)+(height(X, Y, t) if height else 0*X)], -1).reshape(-1, 3)
    S = [shape(T(f)) for f in F]; o = fast('cream', S[0], grid_faces(nr, na, True)[:, ::-1], m); u = o.data.uv_layers.new(name='u'); vi = np.empty(len(o.data.loops), np.int32); o.data.loops.foreach_get('vertex_index', vi); uv = np.stack([U, W_], -1).reshape(-1, 2)/(2*R)+.5; u.data.foreach_set('uv', uv[vi].astype(np.float32).ravel()); shape_anim(o, F, S) if len(S) > 1 else None; o.visible_shadow = False
    return o
def rope(P, r, seg=16):
    """A tube of varying radius along P with closed ends; the number of points never changes, so it can be animated."""
    P = np.asarray(P, float); n = len(P); r = np.full(n, float(r)) if np.isscalar(r) else np.asarray(r, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]+1e-9; up = np.array([0, 0, 1.]) if abs(T[:, 2]).mean() < .8 else np.array([1., 0, 0]); U = np.cross(T, up); U /= np.linalg.norm(U, axis=1)[:, None]+1e-9; W_ = np.cross(U, T); a = 2*math.pi*np.arange(seg)/seg; C, R = [P[0]-T[0]*r[0]*math.cos(t) for t in (.05, .5, 1.)]+list(P)+[P[-1]+T[-1]*r[-1]*math.cos(t) for t in (1., .5, .05)], [r[0]*math.sin(t) for t in (.05, .5, 1.)]+list(r)+[r[-1]*math.sin(t) for t in (1., .5, .05)]; I = [0]*3+list(range(n))+[n-1]*3
    return np.concatenate([c+q*(np.cos(a)[:, None]*U[i]+np.sin(a)[:, None]*W_[i]) for c, q, i in zip(C, R, I)]), grid_faces(n+6, seg, True)
def chilli_skin(): 
    m, k = flesh('u-chilli', '#2F8A1E', .25, (.5, 1., .15), .25, .16, .9, .5)
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; K_(mix_(rng(noise(mapping(P, (.15, 1., 1.)), 1.6, 4, .6), .38, .68, 0, 1, True), '#1F6E17', '#58A82A'), b.inputs['Base Color']); K_(bump(M('ADD', noise(mapping(P, (.18, 1., 1.)), 2.4, 3, .5), M('MULTIPLY', noise(P, 14., 2, .5), .05)), .22, .10), b.inputs['Normal'])
    return m
def chilli_in(): 
    m, k = flesh('u-chinner', '#CFE39A', .6, (.7, 1., .35), .25, .10, 1., .5)
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; K_(mix_(rng(noise(P, 3., 4, .6), .35, .7, 0, 1, True), '#B4D670', '#E6F0C4'), b.inputs['Base Color']); K_(bump(noise(P, 6., 3, .6), .35, .05), b.inputs['Normal'])
    return m
def chilli_half(tip, L_=6.2, R=.92, seed=1, seg=96):
    """Half a green chilli, broken open at x = 0, reaching to x = L_. tip: the pointed half; otherwise the one with the stalk. Pale wet wall, white rib with seeds on it."""
    root = empty('half'); g = np.random.default_rng(seed); a = 2*math.pi*np.arange(seg)/seg; jf = lambda q: .24*np.sin(2*q+1)+.15*np.sin(5*q+2)+.08*np.abs(np.sin(4.5*q+1))**3+.03*np.sin(13*q); jag = jf(a) if tip else -jf(math.pi-a); lob = 1+.045*np.cos(3*a+.5)
    x = np.linspace(0, 1, 60); R_ = R*(1-.92*x**2.3)*np.ones(60) if tip else R*(1+.10*np.sin(x*2.2)-.45*np.clip((x-.86)/.14, 0, 1)**2); bend = lambda s: (.35 if tip else .16)*s**2*1.4
    def ring(s, r, j=0.): X = s*L_+jag*j*(1-min(1, s*5)); return np.stack([X, r*lob*np.cos(a), r*lob*np.sin(a)+bend(s)], -1)
    O = [ring(s, r, 1.) for s, r in zip(x, R_)]; O[-1][:, 1:] = O[-1][:, 1:]*.02+[0, bend(1.)*.98]; th = .15; lip = [ring(0, R_[0]-.03, 1.)+[-.035, 0, 0], ring(0, R_[0]-th*.5, 1.)+[-.05+0, 0, 0], ring(0, R_[0]-th+.02, 1.)+[-.03, 0, 0]]; I = [ring(s, max(.02, r-th), 1.) for s, r in zip(x[:50], R_[:50])]; I[-1][:, 1:] *= .05
    fast('skin', np.concatenate(O), grid_faces(60, seg, True), chilli_skin(), True, root); fast('wall', np.concatenate([O[0]]+lip+I), grid_faces(1+len(lip)+len(I), seg, True)[:, ::-1], chilli_in(), True, root)
    core = np.array([(.42+u*L_*.75, .10*math.sin(u*9+seed), bend(u*.8)+.05*math.sin(u*13)) for u in np.linspace(0, 1, 40)]); rr = np.linspace(.27, .10, 40)*(1+.30*np.sin(np.linspace(0, 34, 40)+seed))*np.r_[[.30, .55, .8], np.ones(37)]; fast('rib', *rope(core, rr, 20), flesh('u-rib', '#F0F2CE', .7, (1., 1., .5), .25, .14, .9)[0], True, root)
    for q in (-1, 1): mesh = [(u*L_*.7, q*(.2+v*.62*R), bend(u*.7)+.10*q*math.sin(u*8)) for u in np.linspace(.13, 1, 14) for v in np.linspace(0, 1, 4)]; w = fast('web', np.array(mesh), grid_faces(14, 4), flesh('u-web', '#E4EDBE', .7, (1., 1., .5), .2, .16, .9)[0], True, root); sd = w.modifiers.new('s', 'SOLIDIFY'); sd.thickness = .07
    sm = seed_mesh()
    for i in range(34): u = .01+.55*(i/34)**1.1; t = g.uniform(0, 2*math.pi); r = .33+g.uniform(0, .08); o = inst_of('seed', sm, root); o.matrix_basis = Matrix.Translation((u*L_, r*math.cos(t), r*math.sin(t)+bend(u))) @ Matrix.Rotation(t, 4, 'X') @ Matrix.Rotation(g.uniform(.2, 1.2), 4, 'Z') @ Matrix.Rotation(math.pi/2+g.normal(0, .5), 4, 'Y')
    if not tip:
        gm, _ = flesh('u-calyx', '#6FA436', .3, (.6, 1., .2), .2, .45, .2); e = Vector((L_, 0, bend(1.))); c = turned_('calyx', [(0, -.12), (.62, -.22), (.74, -.05), (.55, .16), (.26, .30), (.17, .5)], gm, 40, root, tuple(e), 'x'); st = bez(tuple(e+Vector((.3, 0, 0))), tuple(e+Vector((1.4, .1, .15))), tuple(e+Vector((2.7, .2, .7))), n=14); tube('stalk', st, .17, gm, 16, 5, root)
    return root
def mango_out(n=140):
    """Outline of a raw mango seen from its side: broad shoulder with the stalk at the top, a hollow on one side, the beak below."""
    a = np.linspace(0, 2*math.pi, n, endpoint=False); c, y = np.cos(a), np.sin(a); x = .68*c*(1+.17*y-.05*y**2)+.17*(y**2-.4)-.05*y; b = np.exp(-((a-4.95)/.26)**2); return np.stack([x+.05*b, y*(1.-.03*np.exp(-((a-1.5)/.22)**2))-.03*b], 1)
def mango_mats():
    s, k = flesh('u-mskin', '#4E9A2A', .3, (.6, 1., .2), .3, .30, .5, .5)
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; sz = N('ShaderNodeSeparateXYZ'); K_(P, sz.inputs[0]); K_(mix_(rng(M('ADD', sz.outputs[2], M('MULTIPLY', noise(P, .35, 3, .5), 5.)), .5, 7., 0, 1, True), '#5FA32C', '#9CC23C'), b.inputs['Base Color']); v = N('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 3.2; K_(P, v.inputs['Vector']); d = rng(v.outputs['Distance'], .05, .09, 1, 0, True); K_(bump(M('ADD', noise(P, 7., 3, .6), M('MULTIPLY', d, .4)), .10, .05), b.inputs['Normal'])
    f, k = flesh('u-mflesh', '#EFF0B4', .8, (.9, 1., .35), .5, .12, 1., .55)
    if k:
        b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; e = attr('edge'); fib = noise(mapping(P, (5., 1., .5)), 1.6, 5, .65); c = mix_(rng(fib, .40, .68, 0, 1, True), '#E6E88E', '#BFD658'); c = mix_(rng(e, .035, .075, 1, 0, True), c, '#4F9420'); c = mix_(rng(e, .075, .20, .0, 0, True), c, '#D3E27C'); c = mix_(rng(M('ADD', e, M('MULTIPLY', noise(P, 1.1, 3, .5), .10)), .70, .73, 0, .9, True), c, '#F7F3D2'); c = mix_(M('MULTIPLY', rng(M('ABSOLUTE', M('SUBTRACT', M('ADD', e, M('MULTIPLY', noise(P, 1.1, 3, .5), .10)), .71)), .0, .022, 1, 0, True), .7), c, '#B9A94A'); K_(c, b.inputs['Base Color']); K_(rng(noise(P, 1.3, 5, .65), .35, .65, .07, .30), b.inputs['Roughness']); K_(bump(M('ADD', M('MULTIPLY', fib, .8), M('MULTIPLY', noise(P, 9., 3, .6), .3)), .30, .04), b.inputs['Normal'])
    return [f, s]
def mango_slices(H=5.4, D=3.5, n=9, gap=0.):
    """A green mango in n slices, cut lengthwise: [(object, its place y)]. Faces of moist pale flesh, a rim of skin that follows the fruit's round."""
    P = mango_out(); out = []; e = np.linspace(-D, D, n+1); m = len(P); prof = lambda y: math.sqrt(max(0., 1-(y/D)**2))**.62; mats = mango_mats()
    for i in range(n):
        y0, y1 = e[i], e[i+1]; ys = np.linspace(y0, y1, 9); rim = [np.stack([P[:, 0]*H*max(prof(y), .001), np.full(m, y), P[:, 1]*H*max(prof(y), .001)], -1) for y in ys]; K_ = 14; q = np.linspace(1, 0.002, K_)
        def face(R, y, sg): return [np.stack([R[:, 0]*k, np.full(m, y+sg*.02*(1-k)), R[:, 2]*k], -1) for k in q]
        c = Vector((0, (y0+y1)/2, 0)); V = np.concatenate(rim)-c[:]; o1 = fast('skin%d' % i, V, grid_faces(9, m, True), mats[1]); o1.location = c; root = empty('slice%d' % i); o1.parent = root; o1.location = (0, 0, 0)
        for R, y, sg in ((rim[0], y0, -1), (rim[-1], y1, 1)):
            if max(prof(y0), 0) < .02 and sg < 0 or max(prof(y1), 0) < .02 and sg > 0: continue
            Fc = face(R, y, 0); Q = grid_faces(K_, m, True); o = fast('flesh%d' % i, np.concatenate(Fc)-c[:], Q[:, ::-1] if sg < 0 else Q, mats[0], True, root); s = np.repeat((1-q)*1., m).astype(np.float32); at_ = o.data.attributes.new('edge', 'FLOAT', 'POINT'); at_.data.foreach_set('value', s)
        out.append((root, c.y))
    return out

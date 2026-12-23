"""Things of "On a break.": tea cup and saucer, steam, the urn, the bell, a hall with 300 folding chairs. 1 unit = 1 cm."""
from ten.kit import *
from remember.things import cast, chai_mat
from reels.kit import flat_mark, link_out
from ten.clicker.things import corner, shoulder, snap
BIG, SEMI, MED = 'AnekLatin-ExpandedExtraBold', 'AnekLatin-ExpandedSemiBold', 'AnekLatin-ExpandedMedium'
def brass_(rough=.20): return anodised('o-brass%d' % round(rough*100), '#DDAA5A', rough=rough, wear=.10, scale=.4, metal=1., streak=(1, 1, 1), bump=.01)
def china(): return principled('o-china', '#F8F8F6', rough=.14, coat=.85, coat_rough=.03, spec=.5)
def lat_(prof, seg=64, mi=0):
    """A lathe as a part for merged(): points, faces, material number."""
    a = np.linspace(0, 2*math.pi, seg, endpoint=False); m = len(prof); V = [(r*math.cos(t), r*math.sin(t), z) for t in a for r, z in prof]; return V, [(i*m+j, ((i+1) % seg)*m+j, ((i+1) % seg)*m+j+1, i*m+j+1) for i in range(seg) for j in range(m-1)], mi
CUP = [(0, .0), (1.95, 0), (2.15, .22), (2.95, 1.35), (3.55, 3.3), (3.92, 5.9), (3.90, 6.06), (3.76, 6.05), (3.42, 3.4), (2.8, 1.6), (1.9, .62), (0, .55)]; SAUCER = [(0, .42), (2.3, .42), (2.6, .62), (4.6, .95), (7.0, 1.72), (7.25, 1.74), (7.22, 1.60), (4.8, .62), (3.0, .22), (2.6, 0), (0, 0)]
def handle_(): return tube_mesh([tuple(p) for p in bez((3.45, 0, 5.05), (4.7, 0, 5.55), (5.85, 0, 4.7), (5.7, 0, 3.2), (4.5, 0, 2.2), (3.05, 0, 1.75), n=8)], .36, 14, 4)
def cup_mesh(level=5.0, seg=72, milk=False, saucer=False, ear=True):
    """Cup, handle, blue line and tea in one mesh. Origin: the table under its middle."""
    blue = principled('o-line', '#1C55EE', rough=.18, coat=.8, coat_rough=.03); tea = principled('o-milk', '#FFFFFF', rough=.2, spec=.4) if milk else chai_mat('o-chai'); z0 = .42 if saucer else 0; up = lambda p: [(r, z+z0) for r, z in p]; rt = float(np.interp(level, [z for r, z in CUP[7:][::-1]], [r for r, z in CUP[7:][::-1]])); V, F = handle_()
    P = [lat_(up(CUP), seg, 0), ([(x, y, z+z0) for x, y, z in V], F, 0) if ear else lat_(up([(0, .5), (1., .5)]), 8, 0), lat_(up([(3.70, 4.45), (3.775, 4.95), (3.80, 4.95), (3.725, 4.45)]), seg, 1), lat_(up([(0, level), (rt+.02, level), (rt+.03, level-.05)]), seg, 2)]+([lat_(SAUCER, seg, 0), lat_([(6.2, 1.50), (6.55, 1.62), (6.55, 1.64), (6.2, 1.52)], seg, 1)] if saucer else []); return link_out(merged('cup', P, [china(), blue, tea], True))
def cup(me=None, name='cup', **k): return link(bpy.data.objects.new(name, me or cup_mesh(**k)))
def steam(FR, at_, h=16., n=3, seed=0, k=1., on=None, w=5.):
    """Three thin veils that rise and curl; they only glow a little, and have no shadow."""
    m = bpy.data.materials.new('steam'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N, K_ = t.nodes.new, t.links.new; o = N('ShaderNodeOutputMaterial'); tr = N('ShaderNodeBsdfTransparent'); em = N('ShaderNodeEmission'); em.inputs[0].default_value = (.86, .92, 1., 1); em.inputs[1].default_value = 1.5; mx = N('ShaderNodeMixShader'); uv = N('ShaderNodeTexCoord'); sp = N('ShaderNodeSeparateXYZ'); K_(uv.outputs['UV'], sp.inputs[0]); v = N('ShaderNodeValue'); cb = N('ShaderNodeCombineXYZ')
    def M(op, a, b=None, c=None):
        q = N('ShaderNodeMath'); q.operation = op
        for i, x in enumerate((a, b, c)):
            if x is None: continue
            if isinstance(x, (int, float)): q.inputs[i].default_value = x
            else: K_(x, q.inputs[i])
        return q.outputs[0]
    U, V_ = sp.outputs[0], sp.outputs[1]; K_(M('MULTIPLY', U, 1.6), cb.inputs[0]); K_(M('SUBTRACT', M('MULTIPLY', V_, 1.5), v.outputs[0]), cb.inputs[1]); K_(M('MULTIPLY', v.outputs[0], .35), cb.inputs[2]); ns = N('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 1.7; ns.inputs['Detail'].default_value = 3.; ns.inputs['Distortion'].default_value = 1.1; K_(cb.outputs[0], ns.inputs['Vector']); a = M('MULTIPLY', M('SUBTRACT', ns.outputs[0], .46), 5.); a = M('MINIMUM', M('MAXIMUM', a, 0.), 1.); ed = M('MULTIPLY', M('MULTIPLY', U, M('SUBTRACT', 1., U)), 4.); fa = M('MULTIPLY', M('MINIMUM', M('MULTIPLY', V_, 5.), 1.), M('POWER', M('SUBTRACT', 1., V_), 1.2)); st = N('ShaderNodeValue'); K_(M('MULTIPLY', M('MULTIPLY', M('MULTIPLY', a, ed), fa), st.outputs[0]), mx.inputs[0]); K_(tr.outputs[0], mx.inputs[1]); K_(em.outputs[0], mx.inputs[2]); K_(mx.outputs[0], o.inputs[0]); FR = list(FR); bake_value(t, v.outputs[0].path_from_id('default_value'), FR, [f*.030+seed*3.7 for f in FR]); bake_value(t, st.outputs[0].path_from_id('default_value'), FR, [.55*k*(on(f) if on else 1.) for f in FR]); R = empty('steam', at_)
    for i in range(n):
        g = np.random.default_rng(seed*10+i); a = i*math.pi/n+g.uniform(-.3, .3); Q = []; UV = []; I, J = 26, 9; ph = g.uniform(0, 6)
        for q in range(I):
            z = h*q/(I-1); u = q/(I-1); ox = 1.1*u*math.sin(3.2*u+ph)*w/5; oy = .8*u*math.cos(2.6*u+ph)*w/5; wd = w*(.55+.75*u)
            for j in range(J): x = (j/(J-1)-.5)*wd; Q.append((x*math.cos(a)+ox, x*math.sin(a)+oy, z)); UV.append((j/(J-1), u))
        ob = mesh_obj('veil', Q, [(q*J+j, q*J+j+1, (q+1)*J+j+1, (q+1)*J+j) for q in range(I-1) for j in range(J-1)], m, True, R); uvs(ob, np.array(UV)); ob.visible_shadow = ob.visible_glossy = ob.visible_diffuse = False
    return R
def urn(FR, tap=None):
    """The tea urn: polished brass on a white foot, a blue tap, two handles. Origin: the table; it looks towards -y."""
    r = empty('urn'); br = brass_(.13); wh = principled('o-foot', '#F4F6FB', rough=.32, coat=.5, coat_rough=.1); bl = principled('o-blue', '#1C55EE', rough=.26, coat=.6, coat_rough=.08); lathe('foot', [(0, 0), (9.4, 0), (9.8, .5), (9.6, 1.6), (8.2, 2.4), (0, 2.4)], wh, 112, r); lathe('belly', [(0, 2.3), (6.0, 2.4), (6.4, 3.2), (6.0, 4.2), (7.2, 5.6), (9.8, 9.4), (11.0, 14.), (11.2, 19.), (10.6, 23.6), (9.8, 25.4), (9.9, 25.9), (10.3, 26.2), (10.3, 26.9), (0, 26.9)], br, 144, r); lathe('ringb', [(11.0, 15.6), (11.32, 15.8), (11.36, 16.6), (11.1, 16.8)], bl, 144, r); L_ = empty('lid', (0, 0, 26.9), r); lathe('lid', [(10.1, 0), (10.0, .5), (8.6, 2.0), (5.4, 3.5), (2.4, 4.2), (1.2, 4.5), (1.1, 5.0), (0, 5.0)], br, 112, L_); lathe('knob', [(0, 4.9), (1.2, 5.1), (1.9, 6.0), (1.9, 6.9), (1.2, 7.7), (0, 7.9)], bl, 64, L_)
    for s in (-1, 1): tube('ear', [tuple(p) for p in bez((s*10.6, 0, 21.6), (s*13.8, 0, 22.6), (s*15.2, 0, 19.6), (s*14.2, 0, 16.4), (s*11.0, 0, 15.2), n=10)], .75, wh, 20, 6, r)
    turned_('pipe', [(0, 0), (1.05, 0), (1.05, 5.4), (0, 5.4)], br, 40, r, (0, -10.4, 7.6), 'y').rotation_euler = (math.pi/2, 0, 0); lathe('spout', [(0, 0), (.95, 0), (1.1, 2.4), (1.25, 3.6), (0, 3.6)], br, 40, r, (0, -14.9, 5.4)); rbox('key', 4.4, .9, .9, .3, bl, loc=(0, -14.9, 9.9), parent=r); lathe('pin', [(.45, 8.4), (.45, 9.8)], br, 24, r, (0, -14.9, 0)); return r, L_
def bell():
    """The bell on the front desk. Returns root, dome, button."""
    r = empty('bell'); br = brass_(.10); bl = principled('o-blue', '#1C55EE', rough=.26, coat=.6, coat_rough=.08); lathe('base', [(0, 0), (6.6, 0), (7.0, .4), (6.9, 1.3), (6.0, 1.7), (0, 1.7)], bl, 128, r); d = empty('dome', (0, 0, 2.2), r); lathe('dome', [(6.1, 0), (6.25, .25), (6.1, .8), (5.6, 2.6), (4.4, 4.2), (2.6, 5.2), (1.0, 5.5), (.9, 5.55), (.9, 5.35), (2.5, 5.0), (4.2, 4.0), (5.4, 2.5), (5.9, .7), (6.0, .1)], br, 160, d); b = empty('button', (0, 0, 7.75), r); lathe('button', [(0, 1.5), (.55, 1.42), (.95, 1.1), (1.0, .6), (.6, .35), (.32, .3), (.32, -.9)], br, 64, b); return r, d, b
def chair_mesh():
    """The folding chair of the first film, open, as one mesh: 300 of them are easy."""
    from remember.hero import parts, pose
    C = cast('blue'); P = []; A, B, S = parts()
    for (V, F, mi), M in zip((A, B, S), pose(0.)): V = np.asarray(V); Q = V @ np.array(M.to_3x3()).T+np.array(M.translation); mi = np.asarray(mi); [P.append((Q, [f for f, k in zip(F, mi) if k == j], int(j))) for j in np.unique(mi)]
    return link_out(merged('chair', P, [C['white'], principled('o-seat', '#1C55EE', rough=.42, spec=.35), principled('o-rubber', '#10183A', rough=.6), C['white']], True))
ROWS, COLS, DX, DY = 20, 15, 64., 92.                                                           # 300
def place(r, c): return (c-(COLS-1)/2)*DX, r*DY
def hall(FR, seats=True):
    """The hall seen from the stage: blue carpet, white walls, tall windows on the left with the sun in them."""
    s_ = daylight(az=172, el=33, power=8.5, hex_='#FFE9C8', sky_hex='#C4D4FF', sky=.95, angle=.6); cp = principled('o-carpet', '#1F5CF2', rough=.95, spec=.05, sheen=.3); mesh_obj('floor', [(-900, -700, 0), (900, -700, 0), (900, 2300, 0), (-900, 2300, 0)], [(0, 1, 2, 3)], cp, False); wh = principled('o-wall', '#EEF1F8', rough=.8, spec=.2); W, H = 640., 620.; rbox('right', 20, 3000, H, 2, wh, loc=(W+10, 800, H/2)); rbox('backw', 2*W, 20, H, 2, wh, loc=(0, 2210, H/2)); rbox('ceil', 2*W, 3000, 14, 2, wh, loc=(0, 800, H+7)); [rbox('beam', 2*W, 34, 40, 2, wh, loc=(0, y, H-20)) for y in range(-200, 2200, 300)]
    for i in range(8): y = -250+320*i; rbox('pier', 20, 90, H, 2, wh, loc=(-W-10, y, H/2)); rbox('sill', 20, 320, 60, 2, wh, loc=(-W-10, y+160, 30)); rbox('top', 20, 320, 60, 2, wh, loc=(-W-10, y+160, H-30)); [rbox('bar', 6, 230, 5, .5, wh, loc=(-W-6, y+160, z)) for z in (190, 330, 470)]; rbox('mull', 6, 5, H-120, .5, wh, loc=(-W-6, y+160, H/2))
    for x in (-520, 520): rbox('door', 110, 4, 230, 1, principled('o-door', '#1C55EE', rough=.4), loc=(x*.0+(x*.55), 2198, 115))
    area('sky', (-W+30, 700, 320), (0, 700, 60), 500, 6.5e6, '#E3ECFF', 1600).visible_camera = False; area('stage', (0, -500, 420), (0, 300, 0), 400, 3.6e6, '#FFF3E0').visible_camera = False
    if seats:
        me = chair_mesh(); g = np.random.default_rng(7)
        for r in range(ROWS):
            for c in range(COLS): x, y = place(r, c); o = link(bpy.data.objects.new('chair', me)); o.matrix_world = Matrix.Translation((x+g.normal(0, 1.1), y+g.normal(0, 1.4), 0)) @ Matrix.Rotation(math.pi+g.normal(0, .035), 4, 'Z')
    return s_

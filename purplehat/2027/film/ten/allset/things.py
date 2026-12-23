"""What the sets of "All set." share: the hall and its light, truss, lamps, cases, chairs, tiles. 1 unit = 1 cm.
The hall is 18 m wide (x -900..900), 40 m long (from the lens on; it goes on behind it) and 10 m high. The sun comes through tall windows on the left. The lens looks along +y."""
from ten.kit import *
from room.hallight import polished
from remember.hall import plaster, quiet
from phe3d.stage import nolight
HX, Y0, Y1, HZ = 900., -1700., 3400., 1000.
WY = tuple(-1370.+560.*i for i in range(9)); WW, WZ0, WZ1 = 400., 50., 850.                  # the windows: middles, width, sill, head

def boxes(B, mat, name='boxes', parent=None):
    """Many plain boxes (x0, x1, y0, y1, z0, z1[, material]) as one mesh."""
    V, F, MI = [], [], []
    for q in B: x0, x1, y0, y1, z0, z1 = q[:6]; b = len(V); V += [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]; F += [tuple(b+i for i in q_) for q_ in ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]; MI += [q[6] if len(q) > 6 else 0]*6
    o = mesh_obj(name, V, F, mat, False, parent); o.data.polygons.foreach_set('material_index', MI); return o
def ghost(o):
    """Seen by the lens and by mirrors, but it holds back no light."""
    o.visible_shadow = False; return o
def add_mat(name, hex_, k=1., soft=(.12, .10), smoke=.6, scale=.004):
    """Light hanging in the air: a sheet that only adds. Soft at its edges (uv), with a little drifting smoke. Returns material and the strength socket."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K = nt.nodes.new, nt.links.new
    def M(op, *a): q = N('ShaderNodeMath'); q.operation = op; [K(v, q.inputs[i]) if hasattr(v, 'links') else setattr(q.inputs[i], 'default_value', v) for i, v in enumerate(a)]; return q.outputs[0]
    uv = N('ShaderNodeTexCoord'); sp = N('ShaderNodeSeparateXYZ'); K(uv.outputs['UV'], sp.inputs[0]); u, v = sp.outputs[0], sp.outputs[1]
    def edge(x, s): r = N('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHSTEP'; r.inputs[2].default_value = s; K(M('PINGPONG', x, .5), r.inputs[0]); return r.outputs[0]
    fall = M('POWER', M('SUBTRACT', 1., v), .8); nz = N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 4; K(N('ShaderNodeNewGeometry').outputs['Position'], nz.inputs['Vector']); sm = M('ADD', 1.-smoke, M('MULTIPLY', nz.outputs[0], 2*smoke)); st = N('ShaderNodeValue'); st.name = 'k'; st.outputs[0].default_value = k
    e = N('ShaderNodeEmission'); e.name = 'e'; e.inputs[0].default_value = (*lin(hex_), 1); K(M('MULTIPLY', M('MULTIPLY', M('MULTIPLY', edge(u, soft[0]), fall), sm), st.outputs[0]), e.inputs[1]); t, a, o = N('ShaderNodeBsdfTransparent'), N('ShaderNodeAddShader'), N('ShaderNodeOutputMaterial'); K(t.outputs[0], a.inputs[0]); K(e.outputs[0], a.inputs[1]); K(a.outputs[0], o.inputs[0]); return nolight(m), st.outputs[0]

# ------------------------------------------------------------------ the hall
MORN = dict(az=212., el=22., sun=8.5, sunhex='#FFDDB0', sky=.40, skyhex='#8FB4FF', win=2.6, winhex='#DCE9FF', air=.05)
DUSK = dict(az=205., el=14., sun=.0, sunhex='#FFB468', sky=.085, skyhex='#3F74FF', win=.85, winhex='#1F5BEE', air=.0)
GOLD = dict(az=211., el=24., sun=9., sunhex='#FFC88A', sky=.38, skyhex='#7FA9FF', win=2.2, winhex='#F2F1F6', air=.05)
def sun_dir(az, el): a, e = math.radians(az), math.radians(el); return Vector((-math.cos(a)*math.cos(e), -math.sin(a)*math.cos(e), -math.sin(e)))
def blend(a, b, u):
    o = {}
    for k in a: o[k] = mix(a[k], b[k], u) if not isinstance(a[k], str) else np.array(lin(a[k]) if isinstance(a[k], str) else a[k])*(1-u)+np.array(lin(b[k]))*u
    return o
_c = lambda h: np.array(lin(h)) if isinstance(h, str) else np.asarray(h)
def hall(F, mood, back=False, shafts=True):
    """mood(f) -> the light of the hour (MORN, DUSK, GOLD or a blend). Returns a dict with the parts. The walls hold back no light: only a stencil in the plane of the left windows shapes the sun."""
    FR = list(F); Q = [mood(f) for f in FR]; q0 = Q[len(Q)//2]; bpy.context.scene.cycles.transparent_max_bounces = 48; H = {}
    w = world('#FFFFFF', None, 1.); bg = w.node_tree.nodes['Background']; [bake_value(w.node_tree, bg.inputs[0].path_from_id('default_value'), FR, [_c(q['skyhex'])[i] for q in Q], i) for i in range(3)]; bake_value(w.node_tree, bg.inputs[1].path_from_id('default_value'), FR, [q['sky'] for q in Q])
    s = sun('key', sun_dir(q0['az'], q0['el']), 1., '#FFFFFF', .55); s.visible_glossy = False; H['sun'] = s; bake(s, FR, [sun_dir(q['az'], q['el']).to_track_quat('-Z', 'Y').to_matrix().to_4x4() for q in Q]); bake_value(s.data, 'energy', FR, [q['sun'] for q in Q]); [bake_value(s.data, 'color', FR, [_c(q['sunhex'])[i] for q in Q], i) for i in range(3)]
    H['floor'] = mesh_obj('floor', [(-HX, Y0, 0), (HX, Y0, 0), (HX, Y1, 0), (-HX, Y1, 0)], [(0, 1, 2, 3)], polished(), False)
    wl = plaster('a-wall', '#EEF2FA', '#E3E9F5'); st = principled('a-steel', '#F3F6FC', rough=.45, spec=.3); ind = principled('a-frame', '#20308A', rough=.45, spec=.35)
    # side walls: piers between the windows, a sill and a head
    B = []
    for sx in (-1, 1):
        xo, xi = sorted((sx*HX, sx*(HX+55))); ed = [Y0]+[e for y in WY for e in (y-WW/2, y+WW/2)]+[Y1]
        for a, b in zip(ed[::2], ed[1::2]): B.append((xo, xi, a, b, WZ0, WZ1))
        B += [(xo, xi, Y0, Y1, 0, WZ0), (xo, xi, Y0, Y1, WZ1, HZ)]
        B += [(sx*HX-(4 if sx > 0 else 0), sx*HX+(0 if sx > 0 else 4), Y0, Y1, 0, 16)]                                   # skirting
    WB = 170.; xs = (-560., 0., 560.) if back else ()                                                                     # the end wall, with three windows too
    e2 = [-HX]+[e for x in xs for e in (x-WB, x+WB)]+[HX]
    if not back: ghost(boxes([(-HX, HX, Y1, Y1+55, 0, HZ)], plaster('a-end', '#1F5BEA', '#1A50D6'), 'end')); e2 = []
    for a, b in zip(e2[::2], e2[1::2]): B.append((a, b, Y1, Y1+55, WZ0 if back else 0, WZ1 if back else HZ))
    if back: B += [(-HX, HX, Y1, Y1+55, 0, WZ0), (-HX, HX, Y1, Y1+55, WZ1, HZ)]
    ghost(boxes(B, wl, 'walls')); ghost(boxes([(-HX, HX, Y0-40, Y0, 0, HZ)], wl, 'rear'))
    # window bars
    B = []; bw = 3.
    def bars_(u0, u1, put):
        for i in range(4): u = u0+(u1-u0)*i/3; w_ = 5 if i in (0, 3) else bw; B.append(put(u-w_, u+w_, WZ0, WZ1))
        for j in range(8): z = WZ0+(WZ1-WZ0)*j/7; w_ = 5 if j in (0, 7) else bw; B.append(put(u0, u1, z-w_, z+w_))
    for sx in (-1, 1):
        for y in WY: bars_(y-WW/2, y+WW/2, lambda a, b, c, d: (sx*(HX+24)-4, sx*(HX+24)+4, a, b, c, d))
    for x in xs: bars_(x-WB, x+WB, lambda a, b, c, d: (a, b, Y1+20, Y1+28, c, d))
    ghost(boxes(B, st, 'bars'))
    # the sky behind the glass
    m = bpy.data.materials.new('a-sky'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K = nt.nodes.new, nt.links.new; e, o_ = N('ShaderNodeEmission'), N('ShaderNodeOutputMaterial'); K(e.outputs[0], o_.inputs[0]); [bake_value(nt, e.inputs[0].path_from_id('default_value'), FR, [_c(q['winhex'])[i] for q in Q], i) for i in range(3)]; bake_value(nt, e.inputs[1].path_from_id('default_value'), FR, [q['win'] for q in Q]); nolight(m)
    for sx in (-1, 1): ghost(mesh_obj('sky', [(sx*(HX+56), Y0, 0), (sx*(HX+56), Y1, 0), (sx*(HX+56), Y1, HZ), (sx*(HX+56), Y0, HZ)], [(0, 1, 2, 3)], m, False))
    if back: ghost(mesh_obj('sky', [(-HX, Y1+56, 0), (HX, Y1+56, 0), (HX, Y1+56, HZ), (-HX, Y1+56, HZ)], [(0, 1, 2, 3)], m, False))
    # roof: white deck, deep girders, purlins, a ridge of ducts
    B = [(-HX, HX, Y0, Y1, HZ, HZ+10)]
    for y in np.arange(Y0+70, Y1, 280.): B += [(-HX, HX, y-14, y+14, HZ-58, HZ-52), (-HX, HX, y-14, y+14, HZ-6, HZ), (-HX, HX, y-1.5, y+1.5, HZ-58, HZ)]
    for x in np.arange(-800, 801, 200.): B += [(x-5, x+5, Y0, Y1, HZ-14, HZ-1)]
    ghost(boxes(B, st, 'roof')); H['steel'] = st
    # what shapes the sun: a black sheet with the windows cut out, and their bars
    B = []; X_ = -HX-24; big = 6000.; ed = [-big]+[e_ for y in WY for e_ in (y-WW/2, y+WW/2)]+[big]
    for a, b in zip(ed[::2], ed[1::2]): B.append((X_-1, X_+1, a, b, -100, big))
    B += [(X_-1, X_+1, -big, big, -100, WZ0), (X_-1, X_+1, -big, big, WZ1, big)]
    for y in WY:
        for i in range(1, 3): u = y-WW/2+WW*i/3; B.append((X_-1, X_+1, u-5.5, u+5.5, WZ0, WZ1))
        for j in range(1, 7): z = WZ0+(WZ1-WZ0)*j/7; B.append((X_-1, X_+1, y-WW/2, y+WW/2, z-5, z+5))
    sh = shade_only(boxes(B, principled('gobo', '#000000'), 'stencil')); H['stencil'] = sh
    # light standing in the air behind the windows
    if shafts and max(q['air'] for q in Q) > 0:
        d = sun_dir(q0['az'], q0['el']); m, k = add_mat('a-air', '#FFFFFF', 1., (.30, .1), .45, .0035); en = m.node_tree.nodes['e']; [bake_value(m.node_tree, en.inputs[0].path_from_id('default_value'), FR, [_c(q['sunhex'])[i]*(1 if i == 0 else 1.0) for q in Q], i) for i in range(3)]; bake_value(m.node_tree, m.node_tree.nodes['k'].outputs[0].path_from_id('default_value'), FR, [q['air'] for q in Q]); V, Fc, U = [], [], []
        for y in WY:
            for i in range(1):                                                                                            # one sheet to each window; it faces the lens
                y_ = y; z0, z1 = WZ0+6, WZ1-6; L0, L1 = z0/-d.z, z1/-d.z; b = len(V); a0, a1 = Vector((X_, y_, z0)), Vector((X_, y_, z1)); n = 8
                for r in range(n+1): u = r/n; V += [tuple(a0+d*L0*u), tuple(a1+d*L1*u)]; U += [(0, u*z0/z1), (1, u)]
                Fc += [(b+2*r, b+2*r+1, b+2*r+3, b+2*r+2) for r in range(n)]
        o = mesh_obj('air', V, Fc, m, False); uvs(o, np.array(U)); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; H['air'] = o
    # soft light from the windows of both sides
    for sx, pw in ((-1, 1.), (1, .35)): a = area('win', (sx*(HX-20), 700, 460), (0, 700, 200), 2600, 1., '#DCE8FF', 780); a.visible_glossy = a.visible_camera = False; bake_value(a.data, 'energy', FR, [pw*1.1e7*q['sky'] for q in Q])
    return H

# ------------------------------------------------------------------ road cases
def case_parts(w, d, h, lid=26.):
    """A flight case: blue laminate, aluminium edges, chrome ball corners, latches, handles, castors. Returns (body, lid) as merged meshes, the middle of the base at 0; the lid turns about its rear edge."""
    M = [ink_blue('a-lam', '#1230A8', .30, .5), alu('a-edge', '#D3D8E2', .28, 0, .4), chrome(), principled('a-tyre', '#1B2A8C', rough=.5), principled('a-inside', '#0E1F6E', rough=.9)]; z0 = 15.; e = 3.0
    def box(x0, x1, y0, y1, z0_, z1, m): V = [(x, y, z) for z in (z0_, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]; return (V, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m)
    W, D = w/2, d/2
    def shell(z0_, z1, open_top):
        P = [box(-W, W, -D, -D+1.2, z0_, z1, 0), box(-W, W, D-1.2, D, z0_, z1, 0), box(-W, -W+1.2, -D, D, z0_, z1, 0), box(W-1.2, W, -D, D, z0_, z1, 0)]; P.append(box(-W, W, -D, D, z0_, z0_+1.2, 4) if open_top else box(-W, W, -D, D, z1-1.2, z1, 0))
        for sx in (-1, 1):
            for sy in (-1, 1): x, y = sx*(W-e/2+.4), sy*(D-e/2+.4); P.append(box(x-e/2, x+e/2, y-e/2, y+e/2, z0_, z1, 1))
        for z in (z0_, z1-e):
            P += [box(-W-.3, W+.3, sy*(D-e/2+.4)-e/2, sy*(D-e/2+.4)+e/2, z, z+e, 1) for sy in (-1, 1)]+[box(sx*(W-e/2+.4)-e/2, sx*(W-e/2+.4)+e/2, -D, D, z, z+e, 1) for sx in (-1, 1)]
        zc = z0_ if open_top else z1; P += [(*ball_part((sx*W, sy*D, zc+(1.5 if open_top else -1.5)), 3.4, (1, 1, 1), 10, 16), 2) for sx in (-1, 1) for sy in (-1, 1)]; return P
    b = shell(z0, h, True)
    for sx in (-1, 1):
        b.append(box(sx*w*.27-6, sx*w*.27+6, -D-.9, -D, h-9, h+0, 2)); b.append(box(sx*w*.27-3, sx*w*.27+3, -D-1.6, -D-.6, h-6.5, h+4, 1))
        for sy in (-1, 1): x, y = sx*(W-13), sy*(D-11); b += [(*tube_part((x-2.2, y, 6.2), (x+2.2, y, 6.2), 6.1, 28), 3), (*tube_part((x-2.3, y, 6.2), (x-2.21, y, 6.2), 6.1, 28, .1), 3), (*tube_part((x+2.21, y, 6.2), (x+2.3, y, 6.2), 6.1, 28, .1), 3), box(x-3.1, x-2.6, y-3, y+3, 5, z0, 2), box(x+2.6, x+3.1, y-3, y+3, 5, z0, 2), box(x-5, x+5, y-5, y+5, z0-.8, z0, 2)]
    if w > 9999: b.append(box(-8, 8, -D-.8, -D, h*.62-5, h*.62+5, 2)); b.append(box(-6, 6, -D-2.4, -D-1.2, h*.62-1.2, h*.62+1.2, 3))
    l = [(np.asarray(v, float)-[0, D, h], f, m) for v, f, m in shell(h, h+lid, False)]; bo = merged('case', b, M, False); li = merged('lid', l, M, False); return bo, li
class Case:
    def __init__(s, w, d, h, stencil=True):
        s.w, s.d, s.h = w, d, h; s.root = empty('case'); s.body, s.lid = case_parts(w, d, h); s.body.parent = s.lid.parent = s.root; ink = principled('i-white', '#FFFFFF', rough=.5, spec=.3)
        if stencil:
            W = min(w*.5, 74.); zc = (h+15)*.40
            for V, F, kind in flat_mark(W, 0, 0): mesh_obj('mark', [(x, -d/2-.12, zc+y) for x, y in V], [tuple(q) for q in F], ink, False, s.root)
    def bake(s, FR, base, lid):
        """base(f) -> matrix, lid(f) -> how far open, in degrees."""
        bake(s.root, FR, [base(f) for f in FR]); bake(s.lid, FR, [Matrix.Translation((0, s.d/2, s.h)) @ Matrix.Rotation(math.radians(-lid(f)), 4, 'X') for f in FR])
def ring(t, t0, a=1., w=1.5, d=3.): return a*math.exp(-(t-t0)/d)*math.cos((t-t0)*w) if t >= t0 else 0.

# ------------------------------------------------------------------ truss: 30 cm square, chords of 5 cm, conical couplers with two pins
from room.night import chords
from phe3d.stage import Lamp, kit_mats, inst as inst_
TL = 290.
def truss_mesh(L_=TL, ends=True):
    """One length of truss from x = 0 to L_, its middle on the axis. An object that is only a pattern for instances."""
    al = alu('a-truss', '#DDE2EA', .24, 0, .5); st = principled('a-cast', '#B9C1D0', rough=.30, metal=1.); P = [(v, f, 0) for v, f, m in chords((5, 0, 0), (L_-5, 0, 0), 25., 2.5, 1.0, 35.)]
    for y in (-12.5, 12.5):
        for z in (-12.5, 12.5):
            for x0, x1 in ((0, 9), (L_-9, L_)): P.append((*tube_part((x0+.15, y, z), (x1-.15, y, z), 3.0, 24), 1)); P.append((*tube_part((x0+.15 if x0 == 0 else x1-.15, y, z), (x0+.16 if x0 == 0 else x1-.16, y, z), 3.0, 24, .1), 1))
    for x in (4.5, L_-4.5):                                                                      # end frames
        for a, b in (((x, -12.5, -12.5), (x, 12.5, -12.5)), ((x, -12.5, 12.5), (x, 12.5, 12.5)), ((x, -12.5, -12.5), (x, -12.5, 12.5)), ((x, 12.5, -12.5), (x, 12.5, 12.5))): P.append((*tube_part(a, b, 1.2, 14), 0))
    o = merged('truss', P, [al, st]); return link_out(o)
def link_out(o):
    me = o.data; bpy.data.objects.remove(o); return me
def put(me, parent=None, M=None, name='i'):
    o = link(bpy.data.objects.new(name, me), parent)
    if M is not None: o.matrix_basis = M
    return o
def chain_mesh(L_, r=.55, pitch=4.2):
    """A steel chain of real links hanging from z = 0 down to -L_."""
    a = np.linspace(0, 2*math.pi, 15)[:-1]; path_ = np.stack([1.45*np.cos(a), 0*a, (pitch*.5+.35)*np.sin(a)], 1); s = 7; V, F, m = [], [], len(a)
    T = np.gradient(np.vstack([path_[-1:], path_, path_[:1]]), axis=0)[1:-1]; T /= np.linalg.norm(T, axis=1)[:, None]; n1 = np.array([0, 1., 0]); n2 = np.cross(T, n1); b = np.linspace(0, 2*math.pi, s+1)[:-1]; R = np.concatenate([path_[i]+r*(np.cos(b)[:, None]*n1+np.sin(b)[:, None]*n2[i]) for i in range(m)]); f0 = [(i*s+j, i*s+(j+1) % s, ((i+1) % m)*s+(j+1) % s, ((i+1) % m)*s+j) for i in range(m) for j in range(s)]; k = int(L_/pitch); R2 = R[:, [1, 0, 2]]
    for i in range(k): V.append((R if i % 2 else R2)-[0, 0, i*pitch]); F += [tuple(q+i*len(R) for q in f) for f in f0]
    return link_out(mesh_obj('chain', np.vstack(V), F, chrome('a-chain', '#C9D0DC', .2)))
def hoist(parent, loc):
    """An electric chain hoist: it climbs its own chain. Blue body, chrome hooks, a white band."""
    bl = ink_blue('a-hoist', '#1C55EE', .3, .6); h = empty('hoist', loc, parent); rbox('body', 46, 24, 26, 5., bl, 6, (4, 0, 0), h); rbox('cap', 14, 22, 24, 4., principled('a-ink', '#1A2FA0', rough=.4), 5, (30, 0, 0), h); rbox('band', 7, 24.5, 26.5, 5., principled('a-whiteband', '#F4F6FB', rough=.4), 6, (12, 0, 0), h); tube('hook', [(0, 0, -12), (0, 0, -21), (3, 0, -25), (0, 0, -29), (-4, 0, -26)], 1.3, chrome(), 14, 4, h); tube('sling', [(-15, 0, -47), (0, 0, -25), (15, 0, -47)], 1.0, principled('a-ink', '#1A2FA0', rough=.4), 12, 3, h); return h
class Heads:
    """Moving heads: one pattern, many instances. Head radius r cm. Each gets a root (clamp point), and pan and tilt per frame."""
    def __init__(s, r=13.): s.r = r; anodised('k-black', '#0D1640', .36, .12, scale=1.4, streak=(1, 1, 6)); s.M = kit_mats(); s.L = []
    def add(s, parent=None, loc=(0, 0, 0)): l = Lamp(s.M, parent, loc, s.r); s.L.append(l); return l
def pose_lamp(l, FR, pan, tilt):
    """pan(f), tilt(f) in radians; tilt 0 hangs straight down."""
    bake(l.pan, FR, [Matrix.Rotation(pan(f), 4, 'Z') for f in FR]); bake(l.head, FR, [Matrix.Translation((0, 0, -3.45)) @ Matrix.Rotation(math.pi-tilt(f), 4, 'X') for f in FR])

"""The badges of "Who should you meet?": thick white card with a blue core, a chrome snap hook, a braided cord, a brass peg. And the threads of light. 1 unit = 1 cm.
A badge hangs from its own origin (the strip above the slot lies in the hook) down to z = -13.5, its face looks towards -y."""
from ten.kit import *
BW, BH, BT, TOP = 10.4, 14.4, .30, .98                                                      # the card; how far it reaches above the point it hangs from
GOLD, FIRE = '#FFBE55', '#FFBC55'
def link_out(o): me = o.data; bpy.data.objects.remove(o); return me
def lit(m, hex_=GOLD, k=1.):
    """Lets the colour of the object (its red) add warm light to a material."""
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); oi = nt.nodes.new('ShaderNodeObjectInfo'); s = nt.nodes.new('ShaderNodeSeparateColor'); mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = k; nt.links.new(oi.outputs['Color'], s.inputs[0]); nt.links.new(s.outputs[0], mu.inputs[0]); b.inputs['Emission Color'].default_value = (*lin(hex_), 1); nt.links.new(mu.outputs[0], b.inputs['Emission Strength']); return m
def amber_like():
    """The line that says what somebody likes: blue print; amber when it is a match. A card that is only asked (its light below .35) keeps its blue. Blue and amber together would be pink, so the blue steps back."""
    m = lit(principled('q-like', '#1448E0', rough=.5, spec=.3), '#F08000', 1.0); nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); s = next(n for n in nt.nodes if n.type == 'SEPARATE_COLOR'); x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; g = [i for i in x.inputs if i.type == 'RGBA']; g[0].default_value = (*lin('#1448E0'), 1); g[1].default_value = (.02, .004, 0, 1); q = nt.nodes.new('ShaderNodeMath'); q.operation = 'MULTIPLY'; q.use_clamp = True; q.inputs[1].default_value = 6.; w = nt.nodes.new('ShaderNodeMath'); w.operation = 'SUBTRACT'; w.inputs[1].default_value = .35; nt.links.new(s.outputs[0], w.inputs[0]); nt.links.new(w.outputs[0], q.inputs[0]); nt.links.new(q.outputs[0], b.inputs['Emission Strength']); nt.links.new(q.outputs[0], x.inputs[0]); nt.links.new(next(o for o in x.outputs if o.type == 'RGBA'), b.inputs['Base Color']); return m
def stock():
    if 'q-card' in bpy.data.materials: return [bpy.data.materials[n] for n in ('q-card', 'q-core', 'q-blue', 'q-ink', 'q-like', 'q-white')]
    return [lit(paper('q-card', '#FCFBF8', '#F1EFEA', scale=1.3, rough=.72), '#FFDFA8', .38), principled('q-core', '#1C55EE', rough=.6, spec=.3), paper('q-blue', '#150B66', '#110857', scale=1.3, rough=.5), principled('q-ink', '#1B0850', rough=.55, spec=.3), amber_like(), principled('q-white', '#FFFFFF', rough=.5, spec=.3)]
def pts(P, y): P = np.asarray(P, float); return np.stack([P[:, 0], np.full(len(P), y), P[:, 1]], 1)
def fitted(s, size, wide, face='AnekLatin-ExpandedSemiBold'):
    v, f = flat_text(s, size, face, wide); v = np.asarray(v, float); return v, [tuple(q) for q in f]
def badge_mesh(name, like='', no=1, fine=True):
    """One mesh: the board with its slot, the blue head, the print on both sides."""
    M = stock(); n = 14 if fine else 5; z1 = TOP; up = lambda P: [(x, y+z1-BH) for x, y in P]; P = np.array(up(rounded(BW, BH, 1.0, n))); slot = np.array([(x, y-.42) for x, y in rounded(2.7, .74, .36, 12 if fine else 4)]); slot[:, 1] += .42-.37-.37-.04; slot = slot[::-1]; parts = []
    def sheet(outer, y, th, mi, rim, flip=False):
        o = cut_sheet('x', outer, [slot], th, [M[0], M[1]]); V = np.array([v.co[:] for v in o.data.vertices]); V[:, 1] += y
        for want in (0, 1): parts.append((V, [tuple(p.vertices) for p in o.data.polygons if p.material_index == want], mi if want == 0 else rim))
        bpy.data.objects.remove(o)
    sheet(P, -BT/2, BT, 0, 1); y0 = z1-3.0; H = np.array([(-BW/2+.004, y0), (BW/2-.004, y0)]+[(x*.9995, z) for x, z in up(rounded(BW, BH, 1.0, n)) if z >= y0]); sheet(H, -BT/2-.012, .010, 2, 2); B = P*[.9995, 1]; sheet(B, BT/2+.002, .010, 2, 2); f_ = -BT/2-.016
    for s, sz, y, mi, wide, face in ((name, 2.75, -5.35, 3, 8.6, 'AnekLatin-ExpandedSemiBold'), ('likes', .92, -7.75, 3, 9., 'AnekLatin-ExpandedMedium'), (like, 1.62, -9.75, 4, 8.6, 'AnekLatin-ExpandedSemiBold')):
        if s: v, f = fitted(s, sz, wide, face); x0 = 0. if mi == 99 else -v[:, 0].min()-BW/2+.85; parts.append((pts(v+[x0, y], f_), f, mi))
    r = lambda x0, x1, z0, z1_: ([(x0, f_, z0), (x1, f_, z0), (x1, f_, z1_), (x0, f_, z1_)], [(0, 1, 2, 3)]); v, f = r(-BW/2+.85, BW/2-.85, -10.62, -10.57); parts.append((np.array(v), f, 3))
    v, f = fitted('Guest %03d' % no, .66, 6., 'AnekLatin-ExpandedMedium'); parts.append((pts(v+[-v[:, 0].min()-BW/2+.85, -12.45], f_), f, 3))
    for v, f, kind in flat_mark(2.0, BW/2-.85-1.0, -12.05): parts.append((pts(v, f_), [tuple(q) for q in f], 3 if kind == 'stroke' else 1))
    for v, f, kind in flat_mark(6.0, 0, -6.6): v = np.asarray(v, float)*[-1, 1]; parts.append((pts(v, BT/2+.016), [tuple(q)[::-1] for q in f], 5))
    return link_out(merged('badge', parts, M, False))
def where_like():
    """Left end and baseline of the line that says what somebody likes, on the front of the card."""
    return -BW/2+.85, -9.75, -BT/2-.02
def cord_mat(name='q-cord', a='#1C55EE', b_='#0F36B8', fleck='#F4F7FF'):
    """A round braid of eight strands with a white one in it. uv: turns round the cord, cm along it."""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m, k = fresh(name, a, rough=.62, spec=.3, sheen=.4, sheen_tint='#BBD0FF'); b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; sp = N('ShaderNodeSeparateXYZ'); K_(N('ShaderNodeTexCoord').outputs['UV'], sp.inputs[0]); u, v = sp.outputs[0], sp.outputs[1]; w = M('MULTIPLY', v, 2.1); p, q = M('ADD', M('MULTIPLY', u, 4.), w), M('SUBTRACT', M('MULTIPLY', u, 4.), w); A = M('ABSOLUTE', M('SINE', M('MULTIPLY', p, math.pi))); B = M('ABSOLUTE', M('SINE', M('MULTIPLY', q, math.pi))); over = M('GREATER_THAN', M('SINE', M('MULTIPLY', M('SUBTRACT', M('FLOOR', p), M('FLOOR', q)), math.pi/2+.0)), .0); chk = M('MODULO', M('ABSOLUTE', M('ADD', M('FLOOR', p), M('FLOOR', q))), 2.); h = M('ADD', M('MULTIPLY', chk, A), M('MULTIPLY', M('SUBTRACT', 1., chk), B))
    c = mix_(rng(h, .1, .75, 0, 1, True), b_, a); wh = M('MULTIPLY', chk, M('LESS_THAN', M('MODULO', M('ABSOLUTE', M('FLOOR', p)), 4.), .5)); c = mix_(M('MULTIPLY', wh, .92), c, fleck); K_(c, b.inputs['Base Color']); K_(bump(h, .8, .03), b.inputs['Normal']); return m
def tube_uv(P, r, seg=16):
    """A round cord along P (n, 3): points, faces, uv (turns, cm)."""
    V, F = tube_mesh(P, r, seg, 1); return V, F
def cord(name, Ps, r, mat, seg=18, parent=None):
    """Cords as one mesh, with the braid running along them. Ps: a list of lines (n, 3)."""
    V, F, U, b = [], [], [], 0; a = np.linspace(0, 2*math.pi, seg+1)
    for P in Ps:
        P = np.asarray(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; s0 = np.cross(T, [0, 1, 0]); bad = np.linalg.norm(s0, axis=1) < .1; s0[bad] = np.cross(T[bad], [0, 0, 1]); s0 /= np.linalg.norm(s0, axis=1)[:, None]; n0 = np.cross(s0, T); L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = len(P); V.append((P[:, None]+r*(np.cos(a)[None, :, None]*s0[:, None]+np.sin(a)[None, :, None]*n0[:, None])).reshape(-1, 3)); U.append(np.stack([np.broadcast_to(a/2/math.pi, (n, seg+1)), np.broadcast_to(L_[:, None], (n, seg+1))], -1).reshape(-1, 2)); i = np.arange(n*(seg+1)).reshape(n, seg+1)+b; F += np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4).tolist(); b += n*(seg+1)
    o = mesh_obj(name, np.vstack(V), F, mat, True, parent); uvs(o, np.vstack(U)); return o
HK = 4.9                                                                                     # from the point the badge hangs on to the top of the ferrule
def hook_mesh(fine=True):
    """Snap hook, gate, swivel and ferrule as one mesh, z up from the point the badge hangs on. The hook lies in the y-z plane and goes through the slot."""
    ch = chrome('q-chrome', '#E3E6EC', .07); s = .82; sg = (26, 20, 40) if fine else (8, 6, 12); C = bez((0, 0, 2.75), (0, .10, 2.3), (0, .62, 1.75), (0, .78, .95), (0, .62, .15), (0, .16, -.22), (0, -.34, -.10), (0, -.60, .28), (0, -.64, .52), n=12 if fine else 3); obs = [tube('jaw', C, .20, ch, sg[0], 6 if fine else 2), tube('gate', [(0, -.12, 2.06), (0, -.36, 1.56), (0, -.58, 1.04), (0, -.62, .56)], .125, ch, sg[1], 4 if fine else 2), turned_('swivel', [(0, 2.6), (.36, 2.6), (.46, 2.72), (.46, 3.1), (.30, 3.2), (.30, 3.42), (.42, 3.5), (.42, 3.62), (0, 3.62)], ch, sg[2]), turned_('ferrule', [(0, 3.6), (.40, 3.6), (.52, 3.72), (.52, 4.0), (.46, 4.06), (.46, 4.16), (.52, 4.22), (.52, 5.7), (.46, 5.82), (.40, 5.98), (0, 5.98)], ch, sg[2])]; parts = []
    for o in obs: parts.append((np.array([v.co[:] for v in o.data.vertices])*s, [tuple(p.vertices) for p in o.data.polygons], 0)); bpy.data.objects.remove(o)
    return link_out(merged('hook', parts, [ch], True))
def peg(x, z):
    """A solid brass peg in the wall (y = 0), a knob in front, a groove for the cord at y = -3.6."""
    b = brass('q-brass', '#E6B55F', .16); o = turned_('peg', [(0, 0), (1.25, 0), (1.25, .22), (1.15, .34), (.62, .42), (.55, .7), (.55, 2.9), (.72, 3.1), (.60, 3.32), (.60, 3.88), (.74, 4.1), (.98, 4.35), (1.06, 4.7), (.98, 5.05), (.70, 5.25), (0, 5.3)], b, 72, None, (x, 0, z), 'y'); o.rotation_euler = (math.pi/2, 0, 0); return o
def wall(y=0., x=(-900, 1500), z=(-400, 500)): return mesh_obj('wall', [(x[0], y, z[0]), (x[1], y, z[0]), (x[1], y, z[1]), (x[0], y, z[1])], [(0, 1, 2, 3)], paper('l-bluecard', '#1F5BEA', '#1A50D6', scale=.35), False)

def put_(name, me):
    """A new object that carries no light yet (lit() reads the red of its colour)."""
    o = link(bpy.data.objects.new(name, me)); o.color = (0, 0, 0, 1); return o
# ------------------------------------------------------------------ light
def moving(name, F, fn, r, mat, n=90, seg=10, eye=None, rig=None, bead=0., tail=0.):
    """A thread that changes its way in every frame. fn(f) -> points (k, 3) or None (not there). eye(f): where the lens is; a thread stays fine however close it comes.
    rig: (camera, {frame: its matrix}): the thread rides with the camera, so it stays a sharp line while the hall rushes past. bead: a drop of light at its tip. tail: so many cm at the tip get half of all points (for tight turns)."""
    S, vis = [], []
    for f in F:
        P = fn(f); ok = P is not None and len(P) > 1; vis.append(ok)
        if ok: Q, u = along(np.asarray(P, float), .12 if tail else .4); q = np.concatenate([np.linspace(0, max(u[-1]-tail, 0), n-n//2, endpoint=False), np.linspace(max(u[-1]-tail, 0), u[-1], n//2)]) if tail else np.linspace(0, u[-1], n) if not bead else np.concatenate([np.linspace(0, max(u[-1]-2.2*bead, 0), n-12, endpoint=False), np.linspace(max(u[-1]-2.2*bead, 0), u[-1], 12)]); S.append(np.stack([np.interp(q, u, Q[:, i]) for i in range(3)], 1))
        else: S.append(None)
    good = next((s for s in S if s is not None), None)
    if good is None: return None
    last = good; out = []
    for s in S: last = s if s is not None else last; out.append(last)
    a = np.linspace(0, 2*math.pi, seg, endpoint=False); R_ = np.full(n, r); e = np.minimum(np.arange(n), np.arange(n)[::-1]); R_ = R_*np.clip(.25+e/3., 0, 1); lo = None if rig is None else {f: np.array(m.inverted()) for f, m in rig[1].items()}
    def skin(P, f):
        rr = R_ if eye is None else np.clip(.0021*np.linalg.norm(P-np.array(eye(f)), axis=1), .02, r)*R_/r; e_ = np.linalg.norm(P-P[-1], axis=1); rr = np.maximum(rr, np.sqrt(np.clip(bead**2-(e_-bead)**2, 0, None))) if bead else rr; P = P if lo is None else P @ lo[f][:3, :3].T+lo[f][:3, 3]; T = np.gradient(P, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1), 1e-9)[:, None]; s = np.cross(T, [.13, .95, .28]); s /= np.maximum(np.linalg.norm(s, axis=1), 1e-9)[:, None]; w = np.cross(s, T); return (P[:, None]+rr[:, None, None]*(np.cos(a)[None, :, None]*s[:, None]+np.sin(a)[None, :, None]*w[:, None])).reshape(-1, 3)
    V = [skin(p, f) for p, f in zip(out, F)]; Q = [(i*seg+j, i*seg+(j+1) % seg, (i+1)*seg+(j+1) % seg, (i+1)*seg+j) for i in range(n-1) for j in range(seg)]; o = mesh_obj(name, V[0], Q, mat, True); shape_anim(o, list(F), V) if len(F) > 1 else None; bake_vis(o, F, vis) if not all(vis) else None; o.visible_shadow = False
    if rig: o.parent = rig[0]; o.cycles.use_deform_motion = False
    return o
def point(name, F, pos, power, hex_=FIRE, r=.8):
    """A small lamp that rides along. pos(f), power(f)."""
    d = bpy.data.lights.new(name, 'POINT'); d.color = lin(hex_); d.shadow_soft_size = r; o = link(bpy.data.objects.new(name, d)); bake(o, F, [Matrix.Translation(tuple(pos(f))) for f in F]); bake_value(d, 'energy', F, [float(power(f)) for f in F]); return o

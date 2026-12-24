"""A wall of blue plaster in hard sun, a window's bars and a branch travel over it. The mark jumps out of it, stroke by stroke, dot by dot."""
from ten.kit import *
from reels.kit import flat_mark
from ten.wall.things import plaster_
from ten.card.edit import POP
MW, DEPTH, MZ, D = 70., 4.2, 19.5, 300.
def solid_(P, F, mat, name, d=DEPTH, bevel=.42):
    """A flat shape in the wall's plane, grown out of it by d. Its origin lies in the wall, so scaling y lets it rise."""
    P = np.asarray(P, float); n = len(P); E = {}
    for f in F:
        for a, b in zip(f, f[1:]+f[:1]): E[(a, b)] = 1
    rim = [(a, b) for a, b in E if (b, a) not in E]; V = [(x, -d, z) for x, z in P]+[(x, .6, z) for x, z in P]; G = [tuple(f) for f in F]+[(b, a, a+n, b+n) for a, b in rim]
    o = mesh_obj(name, V, G, mat, False); import bmesh; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bmesh.ops.dissolve_limit(bm, angle_limit=.01, verts=bm.verts[:], edges=bm.edges[:]); bm.to_mesh(o.data); bm.free()
    m = o.modifiers.new('b', 'BEVEL'); m.width = bevel; m.segments = 4; m.limit_method = 'ANGLE'; m.angle_limit = math.radians(50); m.harden_normals = False; [setattr(p, 'use_smooth', True) for p in o.data.polygons]; s = o.modifiers.new('n', 'WEIGHTED_NORMAL'); s.keep_sharp = True; return o
def islands(P, F):
    """The strokes come as one sheet: apart again, from left to right."""
    p = list(range(len(P)))
    def r(i):
        while p[i] != i: p[i] = p[p[i]]; i = p[i]
        return i
    for f in F:
        for a in f[1:]: p[r(a)] = r(f[0])
    S = {}
    for f in F: S.setdefault(r(f[0]), []).append(f)
    out = []
    for g in S.values(): ids = sorted({i for f in g for i in f}); q = {i: k for k, i in enumerate(ids)}; out.append((np.asarray(P)[ids], [tuple(q[i] for i in f) for f in g]))
    return sorted(out, key=lambda x: x[0][:, 0].min())
def branches(path='/opt/phe/work/ten/card/branches.png', S=300., PX=9.):
    """Olive branches as a picture, 3 x 3 m, clear in the middle where the words stand."""
    if os.path.exists(path): return path
    import cv2; n = int(S*PX); g = np.random.default_rng(5); A = np.zeros((n, n), np.uint8); q = lambda P: np.round((np.asarray(P)+S/2)*PX*16).astype(np.int32)
    def leaf(c, r, th): a = np.linspace(0, 2*math.pi, 29)[:-1]; e = np.stack([np.cos(a)*r, np.sin(a)*r*.30*(1-.42*np.cos(a))], 1); k, z = math.cos(th), math.sin(th); return e @ np.array([[k, z], [-z, k]])+c
    def twig(u, v, th, L, m, size):
        p = np.array([u, v], float); P = [p.copy()]
        for j in range(m):
            th += g.normal(0, .085); p = p+L/m*np.array([math.cos(th), math.sin(th)]); P.append(p.copy()); r = size*g.uniform(.78, 1.15)*(1-.45*j/m)
            for sd in (-1, 1):
                if g.random() < .9: a = th+sd*g.uniform(.45, .95); c = p+r*.98*np.array([math.cos(a), math.sin(a)]); cv2.fillPoly(A, [q(leaf(c, r, a))], 255, cv2.LINE_AA, 4)
        cv2.polylines(A, [q(P)], False, 255, max(2, int(PX*.5)), cv2.LINE_AA, 4)
    for u, v, th, L, m, z in ((-92, -96, .62, 74, 9, 8.4), (-98, -52, .22, 52, 7, 7.6), (-60, -118, 1.05, 58, 8, 7.8), (104, 66, 3.5, 78, 9, 8.6), (100, 104, 3.95, 74, 9, 8.8), (60, 122, 4.35, 52, 7, 7.6)): twig(u, v, th, L, m, z)
    os.makedirs(os.path.dirname(path), exist_ok=True); t = path[:-4]+'.%d.png' % os.getpid(); cv2.imwrite(t, 255-A); os.replace(t, path); return path
def pane(path):
    m = bpy.data.materials.new('pane'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial'); t = nt.nodes.new('ShaderNodeBsdfTransparent'); i = nt.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(path); i.image.colorspace_settings.name = 'Non-Color'; i.extension = 'EXTEND'; nt.links.new(i.outputs[0], t.inputs[0]); nt.links.new(t.outputs[0], o.inputs[0]); return m
def rise(f, t0): u = f-t0; return .0005 if u <= 0 else float(max(.0005, 1-math.exp(-u*.62)*math.cos(u*.78)))
def build(F):
    FR = list(F); cam = begin(50); sn = daylight(az=-138., el=40., power=6.3, hex_='#FFF0DA', sky_hex='#4C84FF', sky=.34, angle=.42); wl = plaster_('c-plaster', '#2A68F8', '#1C55E2', .30, up=.55, spec=.30); K = 5.2
    plane = mesh_obj('wall', [(-900*K, 0, -900*K), (900*K, 0, -900*K), (900*K, 0, 900*K), (-900*K, 0, 900*K)], [(0, 1, 2, 3)], wl, False); plane.scale = (1/K,)*3; wh = principled('c-mark', '#FFFFFF', rough=.34, coat=.35, coat_rough=.12, spec=.5)
    st = [(P, f_) for P, f_, k in flat_mark(MW, 0, MZ) if k == 'stroke']; dt = [(P, f_) for P, f_, k in flat_mark(MW, 0, MZ) if k == 'dot']; I = islands(*st[0]); edge = [-MW/2, -MW/2+MW*.40, -MW/2+MW*.67]
    for P, f_ in I:
        x = P[:, 0].min(); t0 = POP['P'] if x < edge[1]-4 else POP['h'] if x < edge[2]-4 else POP['E']; o = solid_(P, f_, wh, 'stroke'); bake(o, FR, [Matrix.Diagonal((1, rise(f, t0), 1, 1)) for f in FR])
    for (P, f_), t0 in zip(sorted(dt, key=lambda x: np.mean([p[0] for p in x[0]])), POP['dots']):
        c = np.mean(P, 0); o = solid_(np.asarray(P)-c, f_, wh, 'dot', DEPTH*1.15, .6); bake(o, FR, [Matrix.Translation((c[0], 0, c[1])) @ Matrix.Diagonal((max(.02, min(1.25, rise(f, t0)))**.5, rise(f, t0), max(.02, min(1.25, rise(f, t0)))**.5, 1)) for f in FR])
    w, l = gobo(sn, (6, 0, 4), dist=170., bars=(2, 3), pitch=(56., 62.), bar=4.2, leaves=0, frame_=700.)
    W0 = w.matrix_world.copy(); bake(w, FR, [W0 @ Matrix.Translation((.10*f, -.05*f, 0)) for f in FR])
    l = mesh_obj('branches', [(-150, -150, 0), (150, -150, 0), (150, 150, 0), (-150, 150, 0)], [(0, 1, 2, 3)], pane(branches()), False); uvs(l, [(0, 1), (1, 1), (1, 0), (0, 0)]); shade_only(l); L0 = W0 @ Matrix.Translation((0, 0, -26.)); bake(l, FR, [L0 @ Matrix.Rotation(math.radians(1.3*math.sin(f/15.)+.5*math.sin(f/6.1+1)), 4, 'Z') @ Matrix.Translation((2.*math.sin(f/19.), .9*math.sin(f/11.+.6), 0)) for f in FR])
    def ps(f): k = out5(ramp(f, -2, 26)); d = D+26*(1-k)-.10*f; return dict(loc=(1.2*math.sin(f/40.)+10*(1-k), -d, 6*(1-k)), at=(3*(1-k), 0, 0), up=(.05*(1-k), 0, 1), lens=50., fstop=8., focus=d-DEPTH)
    Cam(cam, ps, FR); return None, lambda f: dict(bloom=.10, vig=.12, contrast=1.08, sat=1.03)

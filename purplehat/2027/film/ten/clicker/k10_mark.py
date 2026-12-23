"""576-672. Our mark, as jelly, on white: indigo strokes, three electric dots. It wobbles when the button is pressed."""
from ten.clicker.things import *
from ten.card.c01_card import islands
A = START['k10_mark']; BOUNCES = (10, 2); MW, DEPTH, MZ, D = 76., 4.6, 19.8, 300.; HITS_ = ((2, .55, 90), (38, .30, 0))
def drop(P, F, mat, name, FR, wob, d=DEPTH, bevel=.95):
    """A stroke of jelly lying on the table (the table is the x-z plane, its up is -y): soft edges, and its top swings."""
    import bmesh; P = np.asarray(P, float); n = len(P); E = {}
    for f in F:
        for a, b in zip(f, f[1:]+f[:1]): E[(a, b)] = 1
    rim = [(a, b) for a, b in E if (b, a) not in E]; V = [(x, -d, z) for x, z in P]+[(x, 0, z) for x, z in P]; G = [tuple(f) for f in F]+[tuple(i+n for i in f[::-1]) for f in F]+[(b, a, a+n, b+n) for a, b in rim]; o = mesh_obj(name, V, G, mat, False); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bmesh.ops.dissolve_limit(bm, angle_limit=.01, verts=bm.verts[:], edges=bm.edges[:]); bm.to_mesh(o.data); bm.free(); m = o.modifiers.new('b', 'BEVEL'); m.width = bevel; m.segments = 6; m.limit_method = 'ANGLE'; m.angle_limit = math.radians(50); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); o = link(bpy.data.objects.new(name, me)); W = np.array([v.co[:] for v in me.vertices]); c = W.mean(0); h = np.clip(-W[:, 1]/d, 0, 1.2)**1.3
    def at(f):
        dx = dz = q = 0.
        for k, (h0, a, dg) in enumerate(wob):
            u = f-A-h0+.02*c[0]
            if u > 0: e = a*math.exp(-u/9.); w = 1.12; dx += e*math.cos(math.radians(dg))*math.sin(w*u); dz += e*math.sin(math.radians(dg))*math.sin(w*u); q += .10*e*math.sin(1.7*w*u)
        X = W.copy(); X[:, 0] += dx*h; X[:, 2] += dz*h; X[:, 1] *= 1+q; return X
    S = [at(f) for f in FR]; shape_anim(o, FR, S) if len(FR) > 1 and max(np.abs(s-S[0]).max() for s in S) > 1e-5 else None; return o
def build(F):
    FR = list(F); cam = begin(50); clear_bounces(); sn = daylight(az=-28., el=33., power=6.2, hex_='#FFF1DC', sky_hex='#9DBBFF', sky=.62, angle=.45); K = 5.; o = mesh_obj('table', [(-900*K, 0, -900*K), (900*K, 0, -900*K), (900*K, 0, 900*K), (-900*K, 0, 900*K)], [(0, 1, 2, 3)], principled('k-white', '#F6F7FB', rough=.5, spec=.3), False); o.scale = (1/K,)*3
    d = Vector((-math.cos(math.radians(142))*.80, .55, -math.sin(math.radians(142))*.80)).normalized(); sn.matrix_world = d.to_track_quat('-Z', 'Y').to_matrix().to_4x4(); sn['dir'] = tuple(d); ind = jelly_mat('k-jind', (.10, .02, .46), .40, .03, (.62, .55, .92), .10, '#3A1C9E'); blu = jelly_mat('k-jblu', (.05, .34, 1.), .36, .03, (.55, .74, 1.), .08, '#3E7DFF'); fm = flat_mark(MW, 0, MZ); st = [(P, f_) for P, f_, k in fm if k == 'stroke']; [drop(P, f_, ind, 'stroke', FR, HITS_) for P, f_ in islands(*st[0])]; [drop(P, f_, blu, 'dot', FR, HITS_, DEPTH*1.05) for P, f_, k in fm if k == 'dot']
    pl = plate(57.); pl.matrix_world = Matrix.Translation((0, .9, MZ-1.5)) @ Matrix.Rotation(math.radians(90), 4, 'X'); sp = spoon(); sp.matrix_world = Matrix.Translation((55.5, -.4, -33.)) @ Matrix.Rotation(math.radians(90), 4, 'X') @ Matrix.Rotation(math.radians(97), 4, 'Z') @ Matrix.Scale(3.1, 4); area('fill', (60, -160, 90), (0, 0, 10), 90, 60000., '#EAF1FF')
    Cam(cam, lambda f: dict(loc=(0, -(D+16*(1-out5(ramp(f-A, -2, 24)))-.08*(f-A)), 0), at=(0, 0, 0), up=(0, 0, 1), lens=50., fstop=11., focus=D-DEPTH), FR); return None, lambda f: dict(bloom=.06, vig=.10, contrast=1.06, sat=1.03)

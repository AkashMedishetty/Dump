"""The chair. One folding chair, life size: white steel tube, a round electric-blue seat with a white rim. From above, the seat is the last dot of the mark."""
import math, numpy as np, bpy
from mathutils import Matrix, Vector
from phe3d.core import *
from remember.floor import RD
H = 45.                                                                                     # seat height
A0, A1, A2 = np.array([19., 0.]), np.array([-15.5, 56.]), np.array([-21.5, 81.])           # front feet, bend, top of the back (y, z)
B0, B1 = np.array([-24., 0.]), np.array([15., 41.5]); TR, WA, WB = 1.15, 26.6, 23.6
_da = (A1-A0)/np.linalg.norm(A1-A0); _db = (B1-B0)/np.linalg.norm(B1-B0); _t = np.linalg.solve(np.array([_da, -_db]).T, B0-A0); P0 = A0+_da*_t[0]; RB = np.linalg.norm(B1-P0); SA = A0+(A1-A0)*(42.2/56)
ANG_A, ANG_B = math.atan2(_da[1], _da[0]), math.atan2(_db[1], _db[0]); CLOSE = ANG_A-ANG_B
from the_chair.chair import _corner, _merge
def _disc(R, prof, seg=128):
    """Lathe about z from (radius, height) pairs, closed at the axis."""
    V, F, m = [], [], len(prof)
    for k in range(seg): a = 2*math.pi*k/seg; V += [(r*math.cos(a), r*math.sin(a), z) for r, z in prof]
    for k in range(seg): k2 = (k+1) % seg; F += [(k*m+i, k2*m+i, k2*m+i+1, k*m+i+1) for i in range(m-1)]
    return np.array(V), F
def _tube(p, r=TR, seg=28, cap=6): return tube_mesh(p, r, seg, cap)

def parts():
    yz = lambda x, p: (x, p[0], p[1]); on = lambda P, D, z: P+D*(z/D[1]); bar = lambda x, p: [(-x, *p), (x, *p)]; feet = lambda x, p, d: _tube([(x, *(p+d*.1)), (x, *(p+d*4.6))], TR*1.42)
    up = _corner([yz(-WA, A0), yz(-WA, A1), yz(-WA*.86, A2), yz(WA*.86, A2), yz(WA, A1), yz(WA, A0)], 11, 14); u = (A2-A1)/np.linalg.norm(A2-A1); mid = A1+(A2-A1)*.62; R = Matrix(((1, 0, 0), (0, u[0], u[1]), (0, u[1], -u[0])))
    V, F = _disc(1, [(0, 1.0), (13, 1.0), (15.6, 1.05), (16.6, .8), (17.0, 0), (16.6, -.8), (15.6, -1.05), (13, -1.0), (0, -1.0)]); V = V*np.array([1.36, .62, 1]); V[:, 2] -= 2.2*(1-(V[:, 0]/23)**2); bk = np.array([R @ Vector(q)+Vector((0, mid[0], mid[1])) for q in V])
    A = _merge([(*_tube(up), 0), (*_tube(bar(WA, on(A0, _da, 11)), TR*.8), 0), (bk, F, 0), (*feet(-WA, A0, _da), 2), (*feet(WA, A0, _da), 2)])
    ub = _corner([yz(-WB, B0), yz(-WB, B1), yz(WB, B1), yz(WB, B0)], 6, 12); B = _merge([(*_tube(ub), 0), (*_tube(bar(WB, on(B0, _db, 11)), TR*.8), 0), (*feet(-WB, B0, _db), 2), (*feet(WB, B0, _db), 2)])
    r = 22.1; rim = _disc(1, [(r-2.0, .95), (r-1.6, 1.25), (r-.6, 1.35), (r-.05, 1.0), (r, .1), (r-.2, -1.1), (r-1.0, -1.5), (r-1.9, -1.2), (r-2.0, -.6)]); pan = _disc(1, [(0, .35), (8, .42), (14, .62), (r-3.2, .95), (r-1.8, 1.0), (r-1.7, -.8), (r-3.2, -.75), (14, -.95), (8, -1.15), (0, -1.2)]); br = [(*tube_mesh([(sx*13, -15, -1.9), (sx*13, 13, -1.9)], .75, 16, 4), 0) for sx in (-1, 1)]+[(*tube_mesh([(-19, y, -1.9), (19, y, -1.9)], .75, 16, 4), 0) for y in (-9, 9)]
    S = _merge([(*rim, 3), (*pan, 1)]+br); V = S[0]+np.array([0, -1.0, 44.6]); return A, B, (V, S[1], S[2])

def _rot(p, a): return Matrix.Translation((0, p[0], p[1])) @ Matrix.Rotation(a, 4, 'X') @ Matrix.Translation((0, -p[0], -p[1]))
def pose(q, tip=0., hop=0., lean=0.):
    """q: 0 open, 1 shut. tip: 1 lies on its back. lean: radians, tipping forward over the front feet. hop: height off the floor."""
    a = CLOSE*q; T = P0+RB*np.array([math.cos(ANG_B+a), math.sin(ANG_B+a)]); s0 = math.atan2(B1[1]-SA[1], B1[0]-SA[0]); s = math.atan2(T[1]-SA[1], T[0]-SA[0])-s0; body = Matrix.Translation((0, 0, hop+tip*1.6)) @ _rot(A0, (math.pi-ANG_A)*tip-lean); return body, body @ _rot(P0, a), body @ _rot(SA, s)

class Hero:
    def __init__(s, M):
        mats = (M['white'], M['seat'], M['foot'], M['white']); s.ob = []
        for n, (V, F, mi) in zip('ABS', parts()):
            o = mesh_obj('hero-'+n, V, F, mats); o.data.polygons.foreach_set('material_index', mi); s.ob.append(o)
        s.word, s.fs = s.words(M['word'])
        for o in s.ob: o.rotation_mode = 'QUATERNION'
    def words(s, mat, wide=30.5, turn=150.):
        """'We didn't.' printed on the seat: the letters follow its dish. turn: which way is up, for a chair that faces -60 degrees."""
        import bmesh
        t = text('We didn\u2019t.', 8., mat, (0, 0, 0), align='CENTER'); bpy.context.view_layer.update(); t.data.size *= wide/t.dimensions.x; bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(t)
        bm = bmesh.new(); bm.from_mesh(me)
        for _ in range(6): bmesh.ops.triangulate(bm, faces=bm.faces[:]); bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > .9], cuts=1)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        for v in bm.verts: v.co.z = 44.6+float(np.interp(math.hypot(v.co.x, v.co.y), (0, 8, 14, 18.9, 20.3), (.35, .42, .62, .95, 1.)))+.03; a = math.radians(turn); v.co.x, v.co.y = v.co.x*math.cos(a)-v.co.y*math.sin(a), v.co.x*math.sin(a)+v.co.y*math.cos(a)-1.
        bm.to_mesh(me); bm.free(); me.materials.clear(); me.materials.append(mat); o = bpy.data.objects.new('word', me); bpy.context.scene.collection.objects.link(o); o.parent = s.ob[2]; o.hide_render = True; return o, None
    def put(s, base, **k):
        for o, m in zip(s.ob, pose(**k)): o.matrix_basis = base @ m
def base(x, y, face, z=0.): return Matrix.Translation((x, y, z)) @ Matrix.Rotation(face-math.pi/2, 4, 'Z')
SEAT_C = np.array([0., -1.0])                                                               # the seat's middle, in the chair's own floor plan
def on_dot(c, face):
    """Base that puts the seat's middle exactly over a dot."""
    a = face-math.pi/2; o = np.array([-math.sin(a)*SEAT_C[1], math.cos(a)*SEAT_C[1]]); return base(c[0]-o[0], c[1]-o[1], face)

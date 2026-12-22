"""A steel folding chair that really folds. Side view: +y is where the sitter looks, z is up, seat height is 1 unit; scale it at the object.
Frame A is the long bent tube (front feet, up past the seat, round over the back). Frame B is the short tube (rear feet to the front of the seat).
They cross at P0. The seat hangs on A at SA and rides on the top of B, so its angle follows from where B is: no key poses to fake."""
import math, numpy as np, bpy
from mathutils import Matrix, Vector
from phe3d.core import *

A0, A1, A2 = np.array([.50, 0.]), np.array([-.30, 1.25]), np.array([-.47, 1.84])            # A: foot, bend, top (y, z)
B0, B1 = np.array([-.55, 0.]), np.array([.38, .915])                                        # B: rear foot, front of the seat
_da = (A1-A0)/np.linalg.norm(A1-A0); _db = (B1-B0)/np.linalg.norm(B1-B0)
_t = np.linalg.solve(np.array([_da, -_db]).T, B0-A0); P0 = A0+_da*_t[0]; RB = np.linalg.norm(B1-P0); SA = A0+(A1-A0)*(.935/1.25)
ANG_A, ANG_B = math.atan2(_da[1], _da[0]), math.atan2(_db[1], _db[0]); CLOSE = ANG_A-ANG_B
TR = .036

def _corner(pts, r, n=9):
    """Polyline with its corners rounded to radius r."""
    P = [np.array(p, float) for p in pts]; out = [P[0]]
    for a, b, c in zip(P[:-2], P[1:-1], P[2:]):
        u = (a-b)/np.linalg.norm(a-b); v = (c-b)/np.linalg.norm(c-b); th = math.acos(np.clip(u@v, -1, 1)); d = min(r/math.tan(th/2), .49*np.linalg.norm(a-b), .49*np.linalg.norm(c-b)); p, q = b+u*d, b+v*d
        for i in range(n+1): t = i/n; out.append((1-t)**2*p+2*t*(1-t)*b+t*t*q)
    out.append(P[-1]); return np.array(out)

def _pan(w, d, t, r, dish=0., roll=0., bow=0., seg=84, rings=10, n=3.6):
    """Pressed panel: rounded outline, dished, front edge rolled down, optionally bowed; its rim is a true half round."""
    a = np.linspace(0, 2*math.pi, seg, endpoint=False); c, s = np.cos(a), np.sin(a); k = 2/n; ox = np.sign(c)*np.abs(c)**k*w/2; oy = np.sign(s)*np.abs(s)**k*d/2; V = []; h = t/2; prof = []
    for i in range(rings+1): prof.append((1-(1-i/rings)**1.0*1.0 if False else i/rings, 1))
    lay = [(i/rings, h) for i in range(1, rings+1)]+[(1+h/(w/2)*math.sin(q), h*math.cos(q)) for q in np.linspace(.4, math.pi-.4, 5)]+[(i/rings, -h) for i in range(rings, 0, -1)]
    def zf(x, y): return -dish*(1-(2*x/w)**2)*(1-.55*(2*y/d)**2)-roll*np.clip((2*y/d-.62)/.38, 0, 1.2)**2-bow*(1-(2*x/w)**2)
    V.append((0, 0, h+zf(0, 0)))
    for f, z in lay:
        x, y = ox*f, oy*f
        for i in range(seg): V.append((x[i], y[i], z+zf(x[i], y[i])))
    V.append((0, 0, -h+zf(0, 0))); m = len(lay); F = [(0, 1+i, 1+(i+1) % seg) for i in range(seg)]
    for j in range(m-1):
        for i in range(seg): i2 = (i+1) % seg; F.append((1+j*seg+i, 1+(j+1)*seg+i, 1+(j+1)*seg+i2, 1+j*seg+i2))
    e = len(V)-1; F += [(e, 1+(m-1)*seg+(i+1) % seg, 1+(m-1)*seg+i) for i in range(seg)]; return np.array(V), F

def _merge(parts):
    V, F, n = [], [], 0; mats = []
    for v, f, mi in parts: v = np.asarray(v, float); V.append(v); F += [tuple(i+n for i in q) for q in f]; mats += [mi]*len(f); n += len(v)
    return np.concatenate(V), F, mats

def _tube(p, r=TR, seg=14, cap=4): return tube_mesh(p, r, seg, cap)

def parts():
    """Vertices of the three rigid parts, each in the chair's open pose."""
    W, w = .50, .425; yz = lambda x, p: (x, p[0], p[1])
    up = _corner([yz(-W, A0), yz(-W, A1), yz(-W, A2), yz(W, A2), yz(W, A1), yz(W, A0)], .20); bar = lambda x, p: [(-x, *p), (x, *p)]
    at = lambda P, D, z: P+D*(z/D[1]); v, f = _pan(.93, .40, .045, .1, bow=.085, n=4.2); u = (A2-A1)/np.linalg.norm(A2-A1); R = Matrix(((1, 0, 0), (0, u[0], u[1]), (0, u[1], -u[0]))); mid = A1+(A2-A1)*.60; bk = [Vector(q) for q in v]; bk = [R @ q+Vector((0, mid[0], mid[1])) for q in bk]
    feet = lambda x, p, d: _tube([(x, *(p-d*.005)), (x, *(p+d*.09))], TR*1.42)
    A = _merge([(*_tube(up), 0), (*_tube(bar(W, at(A0, _da, .27)), TR*.78), 0), (np.array(bk), f, 1), (*feet(-W, A0, _da), 2), (*feet(W, A0, _da), 2)])
    ub = _corner([yz(-w, B0), yz(-w, B1), yz(w, B1), yz(w, B0)], .12); B = _merge([(*_tube(ub), 0), (*_tube(bar(w, at(B0, _db, .27)), TR*.78), 0), (*feet(-w, B0, _db), 2), (*feet(w, B0, _db), 2)])
    v, f = _pan(.80, .90, .05, .1, dish=.035, roll=.05); v = v+np.array([0, .03, .955]); return A, B, _merge([(v, f, 1)])

_ME = {}
def meshes(key, mats):
    """Three meshes shared by every chair of one colour. mats: (tube, panel, feet)."""
    if key not in _ME:
        out = []
        for n, (V, F, mi) in zip('ABS', parts()):
            me = bpy.data.meshes.new(f'chair-{key}-{n}'); me.from_pydata(V.tolist(), [], F); me.update(); me.polygons.foreach_set('use_smooth', [True]*len(me.polygons))
            for m in mats: me.materials.append(m)
            me.polygons.foreach_set('material_index', mi); out.append(me)
        _ME[key] = out
    return _ME[key]

def _rot(p, a):
    """Turn by a about the axis x through the side-view point p (counter-clockwise when +y points right)."""
    return Matrix.Translation((0, p[0], p[1])) @ Matrix.Rotation(a, 4, 'X') @ Matrix.Translation((0, -p[0], -p[1]))

def pose(q, tip=0., hop=0.):
    """Matrices of A, B and seat for fold q (0 open, 1 shut), tip (0 standing, 1 lying on its back) and hop (height off the floor)."""
    a = CLOSE*q; T = P0+RB*np.array([math.cos(ANG_B+a), math.sin(ANG_B+a)]); s0 = math.atan2(B1[1]-SA[1], B1[0]-SA[0]); s = math.atan2(T[1]-SA[1], T[0]-SA[0])-s0; body = Matrix.Identity(4)
    if tip or hop: body = Matrix.Translation((0, 0, hop+tip*.05)) @ _rot(A0, (math.pi-ANG_A)*tip)
    return body, body @ _rot(P0, a), body @ _rot(SA, s)

class Chairs:
    """Many chairs, one memory: every chair is three linked objects moved by matrices."""
    def __init__(s, key, mats, n):
        me = meshes(key, mats); s.obs = [[link(bpy.data.objects.new(f'c{i}{p}', m)) for p, m in zip('abs', me)] for i in range(n)]
        for row in s.obs:
            for o in row: o.rotation_mode = 'QUATERNION'
    def put(s, i, base, q=0., tip=0., hop=0.):
        for o, m in zip(s.obs[i], pose(q, tip, hop)): o.matrix_basis = base @ m

def base(x, y, face, size, z=0.):
    """Where a chair stands: position, the direction it faces (radians, 0 = +x) and its seat height."""
    return Matrix.Translation((x, y, z)) @ Matrix.Rotation(face-math.pi/2, 4, 'Z') @ Matrix.Scale(size, 4)

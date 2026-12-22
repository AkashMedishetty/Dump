"""Timing and baking. Everything is worked out per frame in Python, then written once as linear keys, so Cycles can blur it between frames."""
import bpy, math, numpy as np
from mathutils import Matrix, Vector, Quaternion
from phe3d.core import aim

FPS, BEAT, BAR = 24, 12, 48
def clamp(x, a=0., b=1.): return max(a, min(b, x))
def ramp(f, a, b): return clamp((f-a)/(b-a)) if b > a else float(f >= a)
def smooth(t): t = clamp(t); return t*t*(3-2*t)
def quint(t): t = clamp(t); return t*t*t*(t*(6*t-15)+10)
def out3(t): t = clamp(t); return 1-(1-t)**3
def out5(t): t = clamp(t); return 1-(1-t)**5
def in3(t): t = clamp(t); return t**3
def in2(t): t = clamp(t); return t*t
def expo(t): t = clamp(t); return 1-2**(-10*t) if t < 1 else 1.
def back(t, s=1.7): t = clamp(t)-1; return t*t*((s+1)*t+s)+1
def settle(f, f0, freq=1.6, decay=5., amp=1.):
    """A small ring after a hit at f0: starts at amp, dies away."""
    x = f-f0; return 0. if x < 0 else amp*math.exp(-x/decay)*math.cos(x*freq)
def mix(a, b, t): return a+(b-a)*t
def hash1(i, k=0): x = math.sin(i*127.1+k*311.7)*43758.5453; return x-math.floor(x)
def drift(f, k, amp=1., rate=.045): return amp*(math.sin(f*rate+k*2.1)*.6+math.sin(f*rate*1.9+k*5.3)*.3+math.sin(f*rate*3.7+k*1.7)*.1)

def _bag(idb):
    act = bpy.data.actions.new(idb.name[:40]); ad = idb.animation_data_create(); ad.action = act; return act
def curve(act, idb, path, idx, frames, vals, const=False):
    fc = act.fcurve_ensure_for_datablock(idb, path, index=idx); n = len(frames); fc.keyframe_points.add(n); co = np.empty(2*n, np.float32); co[0::2] = frames; co[1::2] = vals; fc.keyframe_points.foreach_set('co', co); fc.keyframe_points.foreach_set('interpolation', np.full(n, 0 if const else 1, np.int32)); fc.update(); return fc

def bake(ob, frames, mats, vis=None):
    """mats: one matrix per frame, in the object's own (parent) space. Still objects get no keys at all."""
    A = np.array([np.array(m) for m in mats]); ob.rotation_mode = 'QUATERNION'
    if len(mats) and np.abs(A-A[0]).max() < 1e-6 and vis is None: ob.matrix_basis = mats[0]; return
    act = _bag(ob); L, Q, S = [], [], []; q0 = None
    for m in mats:
        l, q, s = m.decompose()
        if q0 is not None and q.dot(q0) < 0: q = -q
        q0 = q; L.append(l); Q.append(q); S.append(s)
    for path, V, k in (('location', L, 3), ('rotation_quaternion', Q, 4), ('scale', S, 3)):
        V = np.array([list(v) for v in V])
        for i in range(k): curve(act, ob, path, i, frames, V[:, i])
    if vis is not None: curve(act, ob, 'hide_render', 0, frames, [0. if v else 1. for v in vis], True)

def bake_value(idb, path, frames, vals, idx=0): act = idb.animation_data.action if idb.animation_data and idb.animation_data.action else _bag(idb); curve(act, idb, path, idx, frames, vals)

def facing(d, up):
    """Camera turn that looks along d with 'up' upwards on the screen. Safe when looking straight down."""
    z = -Vector(d).normalized(); x = Vector(up).cross(z).normalized(); y = z.cross(x); return Matrix((x, y, z)).transposed().to_quaternion()
class Cam:
    """Camera from a function f -> dict(loc, at, roll, lens, fstop, focus). Give 'up' as well when it looks (nearly) straight down."""
    def __init__(s, cam, fn, frames):
        M, L, FD, FS = [], [], [], []
        for f in frames:
            k = fn(f); loc, tgt = Vector(k['loc']), Vector(k['at']); q = (facing(tgt-loc, k['up']) if 'up' in k else (tgt-loc).to_track_quat('-Z', 'Y')) @ Quaternion((0, 0, 1), math.radians(k.get('roll', 0))); M.append(Matrix.LocRotScale(loc, q, Vector((1, 1, 1)))); L.append(k['lens']); FS.append(k.get('fstop', .1)); fo = k.get('focus', k['at']); FD.append(fo if isinstance(fo, (int, float)) else (q.inverted() @ (Vector(fo)-loc)).z*-1)
        bake(cam, frames, M); cam.data.dof.use_dof = True; cam.data.dof.aperture_blades = 0; d = cam.data; bake_value(d, 'lens', frames, L); bake_value(d.dof, 'aperture_fstop', frames, FS) if False else None
        act = d.animation_data.action; curve(act, d, 'dof.focus_distance', 0, frames, FD); curve(act, d, 'dof.aperture_fstop', 0, frames, FS)

def keys(f, K, ease=quint):
    """Piecewise pose: K = [(frame, value or tuple, ease), ...]; the ease belongs to the piece that arrives at the key."""
    if f <= K[0][0]: return np.array(K[0][1], float)
    for a, b in zip(K[:-1], K[1:]):
        if f <= b[0]: e = b[2] if len(b) > 2 else ease; return np.array(a[1], float)+(np.array(b[1], float)-np.array(a[1], float))*e(ramp(f, a[0], b[0]))
    return np.array(K[-1][1], float)

def spline(f, K):
    """Smooth path through keys with monotone speed (no overshoot): for cameras that never stop."""
    from scipy.interpolate import PchipInterpolator
    x = np.array([k[0] for k in K], float); y = np.array([k[1] for k in K], float); return PchipInterpolator(x, y, axis=0, extrapolate=True)(clamp(f, x[0], x[-1]))

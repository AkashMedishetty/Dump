"""A white kurta on a line, worked out as cloth once and kept. python ten/holi/kurta.py. Pattern: x across, z up, 0 0 = the chest. Three handfuls hit it."""
import os, sys, math, numpy as np; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(os.path.dirname(H))]
OUT = os.environ.get('PHE', '/opt/phe')+'/cache/holi/kurta-4.npz'; N, PRE = 96, 44; HITS = ((11, 0., 0., 11.), (44, -7., -9., 9.), (55, 9., 5., 10.))          # frame of the scene, where, how hard
def outline():
    half = [(9.5, 25.5), (15, 24.2), (23.5, 21.0), (38, 1.), (51, -21.), (56, -31.), (43, -36.5), (38, -26.), (27.5, -5.), (27., -30), (28.5, -58)]; neck = [(9.5*math.sin(a), 25.5-7.5*math.cos(a)) for a in np.linspace(-1.35, 1.35, 13)]; hem = [(x, -58.) for x in np.linspace(28.5, -28.5, 3)]
    return [(x, z) for x, z in half]+hem[1:-1]+[(-x, z) for x, z in half[::-1]]+neck[1:-1]
def dense(P, step):
    out = []
    for a, b in zip(P, P[1:]+P[:1]): a, b = np.array(a), np.array(b); n = max(1, int(round(np.linalg.norm(b-a)/step))); out += [a+(b-a)*i/n for i in range(n)]
    return np.array(out)
def inside(p, P):
    x, y = p[:, 0], p[:, 1]; c = np.zeros(len(p), bool)
    for (x0, y0), (x1, y1) in zip(P, np.roll(P, -1, 0)): m = (y0 > y) != (y1 > y); c ^= m & (x < (x1-x0)*(y-y0)/((y1-y0) if y1 != y0 else 1e-9)+x0)
    return c
def mesh2d(step=1.2):
    from mathutils.geometry import delaunay_2d_cdt as cdt
    from mathutils import Vector
    B = dense(outline(), step); h = step*math.sqrt(3)/2; r = np.random.default_rng(2); G = np.array([(x+(j % 2)*step/2, z) for j, z in enumerate(np.arange(-58, 26, h)) for x in np.arange(-57, 57, step)])+r.normal(0, .06, (int(len(np.arange(-58, 26, h))*len(np.arange(-57, 57, step))), 2)); G = G[inside(G, B)]; d = np.sqrt(((G[:, None]-B[None])**2).sum(2)).min(1); G = G[d > step*.62]; V = np.vstack([B, G]); v, _, f, *_ = cdt([Vector(p) for p in V], [], [tuple(range(len(B)))], 3, 1e-5); return np.array([p[:] for p in v]), [tuple(t) for t in f], len(B)
def bake_():
    import bpy
    from phe3d.core import reset, mesh_obj, principled
    sc = reset(); V, F, nb = mesh2d(); n = len(V); top = lambda p: (abs(p[0]) < 9.6 and p[1] > 17.); hem = lambda p: p[1] < -57.9; cuff = lambda p: abs(p[0]) > 42.9 and p[1] < -30.9
    open_ = np.array([top(p) or hem(p) or cuff(p) for p in V[:nb]]); idx = np.arange(n); new = np.full(n, -1); W = [(x, -1.2, z) for x, z in V]; m = n
    for i in range(n):
        if i < nb and not open_[i]: new[i] = i; W[i] = (V[i][0], 0., V[i][1])
        else: new[i] = m; m += 1; W.append((V[i][0], 1.2, V[i][1]))
    T = [f if (V[f[1]][0]-V[f[0]][0])*(V[f[2]][1]-V[f[0]][1])-(V[f[2]][0]-V[f[0]][0])*(V[f[1]][1]-V[f[0]][1]) > 0 else f[::-1] for f in F]; FF = T+[tuple(int(new[i]) for i in f[::-1]) for f in T]
    o = mesh_obj('kurta', W, FF, principled('x', '#FFFFFF')); g = o.vertex_groups.new(name='pin'); peg = [i for i, p in enumerate(W) if min(abs(abs(p[0])-17.5), 9) < 1.6 and p[2] > 21.6]; g.add(peg, 1., 'REPLACE'); c = o.modifiers.new('cloth', 'CLOTH'); s = c.settings; s.quality = 9; s.mass = .12; s.air_damping = 1.2; s.tension_stiffness = s.compression_stiffness = 22; s.shear_stiffness = 8; s.bending_stiffness = .25; s.vertex_group_mass = 'pin'; s.pin_stiffness = 1.; s.use_pressure = True; s.uniform_pressure_force = .35; s.time_scale = .55; c.collision_settings.use_self_collision = False; c.collision_settings.distance_min = .6; c.point_cache.frame_start = 1; c.point_cache.frame_end = N+PRE; s.effector_weights.gravity = 26.
    def field(kind, loc, rot, st, **k):
        e = bpy.data.objects.new('f', None); sc.collection.objects.link(e); e.location = loc; e.rotation_euler = rot; bpy.context.view_layer.objects.active = e; bpy.ops.object.forcefield_toggle(); e.field.type = kind; e.field.strength = st; [setattr(e.field, a, b) for a, b in k.items()]; return e
    w = field('WIND', (-60, -60, 0), (math.radians(90), 0, math.radians(-28)), 0., noise=1.5); tu = field('TURBULENCE', (0, 0, 0), (0, 0, 0), 18., size=22., flow=0.)
    for f in range(1, N+PRE+1): w.field.strength = 11*(1+.6*math.sin(f*.19)); w.keyframe_insert('field.strength', frame=f)
    from phe3d.core import ball
    for k, (t, x, z, r) in enumerate(HITS):
        b = ball('fist%d' % k, r*.62, None, seg=32); b.modifiers.new('c', 'COLLISION'); b.collision.thickness_outer = .8
        for f, y in ((1, -160), (PRE+t-4, -60-r), (PRE+t+3, 5.), (PRE+t+5, 3.), (PRE+t+9, -60), (PRE+t+12, -160)): b.location = (x, y, z); b.keyframe_insert('location', frame=f)
        for fc in b.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
            for q in fc.keyframe_points: q.interpolation = 'LINEAR'
    S = []; sc.frame_end = N+PRE
    for f in range(1, N+PRE+1):
        sc.frame_set(f); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); a = np.empty(3*len(W), np.float32); e.data.vertices.foreach_get('co', a)
        if f > PRE: S.append(a.reshape(-1, 3).copy())
    S = np.array(S); np.savez(OUT, S=S, F=np.array(FF), V=np.array(V), n=n, nb=nb, W=np.array(W), new=new); print('kurta', S.shape, 'y', S[..., 1].min(), S[..., 1].max(), 'z', S[..., 2].min(), S[..., 2].max(), np.isnan(S).sum(), flush=True)
def load():
    if not os.path.exists(OUT): os.makedirs(os.path.dirname(OUT), exist_ok=True); import subprocess; subprocess.run([sys.executable, os.path.abspath(__file__)], check=True)
    return np.load(OUT)
if __name__ == '__main__': bake_()

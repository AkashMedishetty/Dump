"""264-284. In the hub of the cable reel, an old tumbler switch: brass, porcelain. On 270, by itself: khat. The sun goes out. Black until 284."""
from remember.world import *
OFF = 270
def build(F):
    w = World('blue', ('reel', 'cable', 'carpet'), ring=False, lit=(100, -122), fill=1.2); r = w.reel; x, y = DOT['h']; z = r.z
    r.bake(F, lambda f: -1.+2.*in2(ramp(f, OFF-1.4, OFF))+.10*settle(f, OFF, 2.2, 1.3)*(f >= OFF)*-1)
    K = [(264, (10.5, -27, z+10.5, -.2, 0, z+3.0, 60)), (270, (8.2, -21.5, z+8.6, 0, 0, z+3.2, 62)), (284, (7.4, -19.5, z+8.0, 0, 0, z+3.2, 62))]
    def cam(f):
        v = spline(f, K); l = np.array([x+v[0], y+v[1], v[2]]); a = np.array([x+v[3], y+v[4], v[5]]); s = settle(f, OFF, 2.3, 2., .12)*(f >= OFF); return dict(loc=l+np.array([0, 0, s]), at=a, lens=v[6], roll=float(keys(f, [(264, 7), (284, -2)], smooth)), fstop=.12, focus=float(np.linalg.norm(l-np.array([x, y+1.0, z+4.2]))))
    w.camera(cam, F); wn = bpy.context.scene.world.node_tree.nodes; bg = [n for n in wn if n.type == 'BACKGROUND']; b0 = [n.inputs['Strength'].default_value for n in bg]; b1 = [n.inputs['Strength'].is_linked for n in bg]; key, fill = w.H.key.data, w.H.fill.data; e0, e1 = key.energy, fill.energy; em = [n for m in bpy.data.materials if m.name.startswith(('out', 'lamp')) and m.use_nodes for n in m.node_tree.nodes if n.type == 'EMISSION']; g0 = [n.inputs['Strength'].default_value for n in em]
    def lit(f): return 1. if f < OFF+.5 else (.30 if f < OFF+1.5 else (.045 if f < OFF+2.5 else 0.))
    def each(f):
        k = lit(f); key.energy, fill.energy = e0*k, e1*k
        for n, v in zip(bg, b0): n.inputs['Strength'].default_value = v*k
        for n, v in zip(em, g0): n.inputs['Strength'].default_value = v*k
    g = grade(w)
    def fin(f): q = g(f); q['haze'] = .10*lit(f); return q
    return each, fin

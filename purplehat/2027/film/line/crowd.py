"""Spectators seen from behind, in several materials: hair, skin, collar, cloth. The bodies come from phe3d/stage.py; the zones are found again from the same random numbers that made the body."""
from line.kit import *
from phe3d.stage import person
def zones(seed, V):
    r = np.random.default_rng(seed); J = lambda s=.03: r.uniform(-s, s); H = r.uniform(.90, 1.05); r.uniform(.86, 1.08); lean = J(.05); sway = J(.05); hd = np.array([sway+J(.03), lean+.025+J(.02), 1.645])
    for sx in (-1, 1): J(.02), J(.03), J(.03)
    hood = r.random() < .22; hair = int(r.integers(0, 6)); P = V/np.array([1, 1, H])-hd; x, y, z = P.T; near = (np.abs(x) < .125) & (np.abs(y) < .19); ear = (np.abs(x) > .070) & (np.abs(z+.012) < .034) & (np.abs(y-.004) < .026)
    k = np.zeros(len(V), int); k[near & (z > -.176)] = 3; k[near & (z > -.152)] = 2; top = near & (z > -.062) & (y < .040) & ~ear; k[top] = 1
    if hair == 1: k[(z > -.40) & (z < .02) & (y < -.040) & (np.abs(x) < .115)] = 1
    if hair == 2: k[(z > -.31) & (z < .05) & (y < -.096) & (np.abs(x) < .08)] = 1
    if hood: k[(k == 2) | (k == 3)] = 0
    return k, hood
def cloth(name, cols, rough=.8):
    """One cloth, a different colour on every body."""
    m = principled(name, cols[0], rough=rough, sheen=.5, sheen_tint='#8FB2FF'); nt = m.node_tree; o = nt.nodes.new('ShaderNodeObjectInfo'); c = nt.nodes.new('ShaderNodeValToRGB'); c.color_ramp.interpolation = 'CONSTANT'; e = c.color_ramp.elements; n = len(cols)
    while len(e) < n: e.new(.5)
    for i, h in enumerate(cols): e[i].position = i/n; e[i].color = (*lin(h), 1)
    nt.links.new(o.outputs['Random'], c.inputs[0]); nt.links.new(c.outputs[0], nodes(m).inputs['Base Color']); return m
def bodies(kinds, cols, vox=.012, hair=('#0A0810', '#120C10', '#1A100C', '#0B0A14'), skin=('#7A4A30', '#5C3622', '#8E5C40')):
    """Meshes to scatter: [(seed, pose), ...] -> [mesh]."""
    cl = cloth('l-body', cols); hm = [principled('l-hair%d' % i, h, rough=.42, spec=.45, sheen=.2) for i, h in enumerate(hair)]; sm = [principled('l-neck%d' % i, h, rough=.5, sss=.4, sss_radius=(1, .35, .2)) for i, h in enumerate(skin)]; co = principled('l-collar', '#E9EEFA', rough=.8); out = []
    for i, (s, p) in enumerate(kinds):
        o = person(s, p, cl, vox); me = o.data; V = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3)
        if np.ptp(V[:, 2]) > 10: V = V/100.
        k, hood = zones(s, V); me.materials.clear(); [me.materials.append(m) for m in (cl, hm[i % len(hm)], sm[i % len(sm)], co if i % 3 != 1 else cl)]; L = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', L); s0 = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('loop_start', s0); me.polygons.foreach_set('material_index', k[L[s0]].astype(np.int32)); me.update(); out.append(link_out(o))
    return out

"""Depth for the words. A word stands somewhere in the scene, so what is nearer than the word passes in front of it.
python depth.py scan <out.npz folder> <first-last> [step]      how far away everything is, small and without blur: to choose where each word stands
python depth.py matte <folder> <first-last> <pct> <spp>        a picture per frame, white where something is nearer than the word, with the same lens blur and motion blur as the film
python depth.py pop <folder> <first-last> <pct> <spp>          the same for the things that reach over the bars. PART=k/n: every n-th block"""
import sys, os, importlib, numpy as np; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(H)]
import bpy
from remember.film import start
from phe3d import grade as G
from phe3d.core import shoot
from line.edit import CUTS
from line.stand import AT, ONLY, HIDE, POP
def plain(name, near=None):
    """Emission: the distance to the lens, or white nearer than the value node 'near' and black behind it."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K = nt.nodes.new, nt.links.new; c, e, o = N('ShaderNodeCameraData'), N('ShaderNodeEmission'), N('ShaderNodeOutputMaterial'); K(e.outputs[0], o.inputs[0]); v = None
    if near is None: K(c.outputs['View Distance'], e.inputs[1])
    else: l = N('ShaderNodeMath'); l.operation = 'LESS_THAN'; v = N('ShaderNodeValue'); K(c.outputs['View Distance'], l.inputs[0]); K(v.outputs[0], l.inputs[1]); K(l.outputs[0], e.inputs[1])
    return m, v
def black(): m = bpy.data.materials.new('none'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); e = nt.nodes.new('ShaderNodeEmission'); e.inputs[1].default_value = 0; o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs[0]); return m
def family(o):
    while o: yield o.name.split('.')[0]; o = o.parent
def scene(s, F, pct, spp, mat, only=None):
    sc = start(pct, spp); c = sc.cycles; c.max_bounces = c.diffuse_bounces = c.glossy_bounces = c.transmission_bounces = 0; c.transparent_max_bounces = 0; each, _ = importlib.import_module('line.'+s).build(range(min(F)-2, max(F)+3)); sc.world = None; m, v = plain('d', mat); no = black(); only = only or ONLY.get(s)
    for o in list(bpy.data.objects):
        if o.type == 'LIGHT': o.hide_render = True
        elif o.type == 'MESH':
            if o.name.split('.')[0] in HIDE.get(s, ()): o.hide_render = True; continue
            k = m if only is None or mat is None or set(only) & set(family(o)) else no
            if not o.data.materials: o.data.materials.append(k)
            for q in range(len(o.material_slots)): o.material_slots[q].material = k
    return sc, each, v
def frames(rng, step=1):
    a, b = map(int, rng.split('-'))
    for s, c0, c1 in CUTS:
        F = [f for f in range(a, b, step) if c0 <= f < c1]
        if F and s != 'l13_drop': yield s, c0, F
if __name__ == '__main__':
    what, out, rng = sys.argv[1:4]; os.makedirs(out, exist_ok=True)
    if what == 'scan':
        for s, c0, F in frames(rng, int(sys.argv[4]) if len(sys.argv) > 4 else 2):
            if os.path.exists('%s/%s.npz' % (out, s)): continue
            sc, each, _ = scene(s, F, 10, 1, None); sc.render.use_motion_blur = False; sc.camera.data.dof.use_dof = False; Z = []
            for f in F: sc.frame_set(f); each and each(f); p = '%s/.%s_%d.exr' % (out, s, os.getpid()); shoot(p); z = G.load(p)[..., 0]; Z.append(np.where(z <= 0, 1e6, z).astype(np.float32))
            os.remove(p); np.savez_compressed('%s/%s.npz' % (out, s), f=np.array(F), z=np.stack(Z)); print(s, len(F), flush=True)
    else:
        pct, spp = int(sys.argv[4]), int(sys.argv[5]); k, n = map(int, os.environ.get('PART', '0/1').split('/')); J = []
        for s, c0, F in frames(rng):
            D = (lambda t, q=POP.get(s): 1e7 if q and q[1] <= t <= q[2] else 0) if what == 'pop' else AT.get(s, lambda t: 0); F = [f for f in F if D(f-c0)]; J += [(s, c0, D, F[i:i+10]) for i in range(0, len(F), 10)]
        for j, (s, c0, D, F) in enumerate(J):
            F = [f for f in F if not os.path.exists('%s/%04d.png' % (out, f))]
            if j % n != k or not F: continue
            import cv2; sc, each, v = scene(s, F, pct, spp, 1., POP[s][0] if what == 'pop' else None)
            for f in F: sc.frame_set(f); each and each(f); v.outputs[0].default_value = D(f-c0); p = '%s/.%04d.exr' % (out, f); shoot(p); cv2.imwrite('%s/%04d.png' % (out, f), np.uint8(np.clip(G.load(p)[..., 0], 0, 1)*255+.5)); os.remove(p)
            print(s, F[0], F[-1], flush=True)

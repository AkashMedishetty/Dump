"""The tools of the job. 1 unit = 1 cm. Every tool is built with its working point at the origin."""
import math, numpy as np, bpy
from mathutils import Vector, Matrix, Quaternion
from phe3d.core import *
from .plate import node_kit

def hardened(name, hex_='#8F97A8', rough=.30, scale=(3, 3, 90), strength=.18, metal=1.):
    m = principled(name, hex_, rough=rough, metal=metal); b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    if m.get('done'): return m
    N, Kk, M, rng, noise, mix, mapping, attr, bump, flakes = node_kit(m); tc = N('ShaderNodeTexCoord'); g = noise(mapping(tc.outputs['Object'], scale), 1.4, 6, .65); big = noise(tc.outputs['Object'], 1.3, 6, .6)
    Kk(bump(g, strength, .004), b.inputs['Normal']); Kk(M('ADD', rng(g, .3, .7, rough*.7, rough*1.35), rng(big, .35, .7, -.05, .10)), b.inputs['Roughness']); m['done'] = 1; return m

def burin(side=.60, length=16., lift=46., face=62., mats=None):
    """Engraver's graver: a square bar on its corner, its nose ground off to a mirror. The lowest corner is the point.
    +Y is the way it travels, so the mirror looks forward. lift = angle of the bar to the plate, face = angle of the nose."""
    root = empty('burin'); ax = Vector((0, -math.cos(math.radians(lift)), math.sin(math.radians(lift)))); x = Vector((1, 0, 0)); dn = ax.cross(x).normalized(); dn = -dn if dn.z > 0 else dn; h = side/math.sqrt(2)
    fn = Vector((0, math.sin(math.radians(face)), math.cos(math.radians(face)))); cs = [Vector((0, 0, 0)), x*h-dn*h, -dn*2*h, -x*h-dn*h]               # corners measured from the cutting corner
    nose = [c-ax*(c.dot(fn)/ax.dot(fn)) for c in cs]; back = [c+ax*length for c in cs]; V = nose+back; F = [(0, 1, 2, 3), (7, 6, 5, 4)]+[(i, 4+i, 4+(i+1) % 4, (i+1) % 4) for i in range(4)]
    me = bpy.data.meshes.new('burin'); me.from_pydata([tuple(v) for v in V], [], F); me.update(); me.materials.append(mats['shaft']); me.materials.append(mats['mirror']); me.polygons[0].material_index = 1
    import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new('bar', me), root); b = o.modifiers.new('b', 'BEVEL'); b.width = .010; b.segments = 3; b.limit_method = 'ANGLE'; b.material = 0; return root, ax

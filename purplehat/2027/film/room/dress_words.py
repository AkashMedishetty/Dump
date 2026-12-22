"""The solid letters of r08_dress, used by the film and by the cloth simulation. scale 1 = centimetres."""
from phe3d.core import *
import bpy, numpy as np
LINES, SIZE, LEAD, DEPTH = ('We', 'dress', 'it.'), 15.2, .93, 1.5
def words(scale=1., mat=None, bev=.42, face='AnekLatin-ExpandedExtraBold'):
    """Rounded slabs lying on the floor, three lines, the block centred on the origin. DEPTH is half their height."""
    out = []
    for i, s in enumerate(LINES):
        t = text(s, SIZE*scale, mat, (0, (SIZE*LEAD-i*SIZE*LEAD-SIZE*.30)*scale, DEPTH*scale), (0, 0, 0), face, DEPTH*scale, 'CENTER', None, bev*scale); bpy.context.view_layer.update(); e = t.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = bpy.data.meshes.new_from_object(e); me.transform(t.matrix_world); o = bpy.data.objects.new('word', me); bpy.context.scene.collection.objects.link(o); bpy.data.objects.remove(t); out.append(o)
    return out

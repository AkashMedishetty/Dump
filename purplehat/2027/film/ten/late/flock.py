"""27 ducks for 2027. One of them comes up out of the sea, the others hide in the year; at the end all of them stand at the door. little() puts a duck anywhere into a set; 1 unit = 1 m."""
from ten.small.world import *
KIT = {}
def toy():
    """The scanned rubber duck, standing on 0, 0, 0, looking along -y, exactly 1 high; all ducks share it."""
    if KIT.get('me') and KIT['me'].name in bpy.data.meshes: return KIT['me']
    o = list(model('rubber_duck_toy').values())[0]; me = o.data; n = len(me.vertices); V = np.zeros(n*3, np.float32); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3); lo, hi = V.min(0), V.max(0); V = (V-np.array([(lo[0]+hi[0])/2, (lo[1]+hi[1])/2, lo[2]]))/(hi[2]-lo[2]); me = me.copy(); me.name = 'duck-1'; me.vertices.foreach_set('co', V.ravel()); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); me.update(); KIT['me'] = me; KIT['top'] = Vector(V[V[:, 2].argmax()]); return me
def dye(hex_):
    """The same rubber in another colour: the picture keeps its shadows, the beak and the eyes stay."""
    k = 'dye'+hex_
    if KIT.get(k) and KIT[k].name in bpy.data.materials: return KIT[k]
    m = toy().materials[0].copy(); m.name = k; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); s = b.inputs['Base Color'].links[0].from_socket; h = nt.nodes.new('ShaderNodeSeparateColor'); h.mode = 'HSV'; nt.links.new(s, h.inputs[0]); g = nt.nodes.new('ShaderNodeMapRange'); nt.links.new(h.outputs[0], g.inputs[0]); g.inputs[1].default_value, g.inputs[2].default_value = .022, .040; v = nt.nodes.new('ShaderNodeMix'); v.data_type = 'RGBA'; v.blend_type = 'MULTIPLY'; v.inputs['Factor'].default_value = 1.; nt.links.new(h.outputs[2], v.inputs[6]); v.inputs[7].default_value = (*lin(hex_)[:3], 1); x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; nt.links.new(g.outputs[0], x.inputs['Factor']); nt.links.new(s, x.inputs[6]); nt.links.new(v.outputs[2], x.inputs[7]); nt.links.new(x.outputs[2], b.inputs['Base Color']); KIT[k] = m; return m
def little(name='duck', at=(0, 0, 0), turn=0., h=.10, lean=(0., 0.), hex_='#FFC20A', coat=.35, parent=None):
    """turn: degrees, 0 looks along -y (towards a lens that looks along +y). lean: forward, sideways."""
    me = toy(); o = bpy.data.objects.new(name, me); link(o, parent)
    for m in me.materials: b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None); b and setattr(b.inputs['Coat Weight'], 'default_value', coat); b and setattr(b.inputs['Coat Roughness'], 'default_value', .14)
    if hex_: o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = dye(hex_)
    o.location = at; o.rotation_mode = 'XYZ'; o.rotation_euler = (math.radians(lean[0]), math.radians(lean[1]), math.radians(turn)); o.scale = (h,)*3; return o
def hat(o): return Vector((KIT['top'].x, KIT['top'].y, KIT['top'].z))                       # where a hat sits, in the duck's own measure (1 = its height)

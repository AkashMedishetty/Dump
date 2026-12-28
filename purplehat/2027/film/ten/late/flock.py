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
def visor(thin=False):
    """A glass helmet one can see: a thin bright rim, a soft patch of light. thin: only its outside reflects, so that it stays clear against something bright behind it."""
    m = principled('visor', '#FFFFFF', rough=.01); nt = m.node_tree; nt.nodes.clear(); N, K = nt.nodes.new, nt.links.new; o, a, b, x, f, w, e, p, s, z, g, k, r = (N('ShaderNode'+q) for q in ('OutputMaterial', 'BsdfTransparent', 'BsdfGlossy', 'MixShader', 'Fresnel', 'LayerWeight', 'Emission', 'Math', 'Math', 'AddShader', 'NewGeometry', 'Math', 'Math')); a.inputs[0].default_value = (.95, .98, 1., 1); b.inputs['Roughness'].default_value = .16; f.inputs[0].default_value = 1.5; w.inputs[0].default_value = .5; p.operation = 'POWER'; s.operation = k.operation = 'MULTIPLY'; r.operation = 'SUBTRACT'; r.inputs[0].default_value = 1.; K(g.outputs['Backfacing'], r.inputs[1])
    K(w.outputs['Facing'], p.inputs[0]); p.inputs[1].default_value = 3.6 if thin else 5.; K(p.outputs[0], s.inputs[0]); s.inputs[1].default_value = .42 if thin else .55; e.inputs[0].default_value = (*lin('#DCE9FF' if thin else '#A9CCFF'), 1); K(s.outputs[0], e.inputs[1]); K(f.outputs[0], k.inputs[0]); k.inputs[1].default_value = 1.; thin and K(r.outputs[0], k.inputs[1]); K(k.outputs[0], x.inputs[0]); K(a.outputs[0], x.inputs[1]); K(b.outputs[0], x.inputs[2]); K(x.outputs[0], z.inputs[0]); K(e.outputs[0], z.inputs[1]); K(z.outputs[0], o.inputs[0]); return m
def rig(o, light=2.4, fat=.11):
    """Masts and yards of a small ship: a little thicker and of lighter wood, or its sails seem to hang in the air."""
    d = o.modifiers.new('fat', 'DISPLACE'); d.direction = 'NORMAL'; d.mid_level = 0.; d.strength = fat
    for s in o.material_slots:
        if not s.material: continue
        m = s.material.copy(); s.link = 'OBJECT'; s.material = m; nt = m.node_tree
        for b in [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED']:
            c = b.inputs['Base Color']; v = nt.nodes.new('ShaderNodeVectorMath'); v.operation = 'SCALE'; v.inputs['Scale'].default_value = light; (nt.links.new(c.links[0].from_socket, v.inputs[0]) if c.links else setattr(v.inputs[0], 'default_value', tuple(c.default_value)[:3])); w = nt.nodes.new('ShaderNodeVectorMath'); w.operation = 'ADD'; nt.links.new(v.outputs[0], w.inputs[0]); w.inputs[1].default_value = (.035, .026, .016); nt.links.new(w.outputs[0], c)

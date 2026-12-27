"""People for the street: Microsoft Rocketbox avatars (MIT licence, (c) 2020 Microsoft), fetched when needed, put into one of the recorded movements and frozen there.
person('Construction_Male_07', 'm_run_fast_01', 12) -> object; the frozen skin is kept as numbers in the cache, so that a second use costs nothing."""
from ten.small.world import *
import subprocess, urllib.parse
from concurrent.futures import ThreadPoolExecutor
PEOPLE = '/opt/phe/cache/people/'; RAW = 'https://raw.githubusercontent.com/microsoft/Microsoft-Rocketbox/master/'
def _get(p, o):
    if not os.path.exists(o): os.makedirs(os.path.dirname(o), exist_ok=True); subprocess.run(['curl', '-s', '-f', '-m', '90', '-o', o+'.part', RAW+urllib.parse.quote(p)], check=True); os.rename(o+'.part', o)
    return o
def files(): p = PEOPLE+'list.txt'; return [l.strip() for l in open(p)]
def avatar(name):
    """The model and its pictures; big TGA files become JPG/PNG."""
    d = PEOPLE+'a/'+name+'/'; L = [l for l in files() if l.startswith('Assets/Avatars/') and '/%s/' % name in l]; T = [l for l in L if l.endswith('.tga')]; fb = next(l for l in L if l.endswith('/Export/%s.fbx' % name)); fbx = _get(fb, d+name+'.fbx')
    def tex(l):
        b = os.path.basename(l)[:-4]; o = d+b+('.png' if 'opacity' in b else '.jpg')
        if not os.path.exists(o): t = _get(l, d+b+'.tga'); im = PI.open(t); (im.save(o) if 'opacity' in b else im.convert('RGB').save(o, quality=93)); os.remove(t)
        return b, o
    with ThreadPoolExecutor(6) as e: return fbx, dict(e.map(tex, T))
def _import(p):
    n = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=p, use_anim=True, ignore_leaf_bones=False, automatic_bone_orientation=False); return [o for o in bpy.data.objects if o not in n]
def freeze(name, anim, frame):
    """The skin of a person at one moment of a movement: points, faces, uv, material per face, names of the materials."""
    c = PEOPLE+'frozen/%s-%s-%d.npz' % (name, anim.replace(' ', '_'), frame)
    if os.path.exists(c): return np.load(c, allow_pickle=True)
    fbx, T = avatar(name); O = _import(fbx); arm = next(o for o in O if o.type == 'ARMATURE'); M = [o for o in O if o.type == 'MESH']; la = next(l for l in files() if l.endswith('/%s.max.fbx' % anim)); A = _import(_get(la, PEOPLE+'m/'+anim.replace(' ', '_')+'.fbx')); src = next(o for o in A if o.type == 'ARMATURE'); sc = bpy.context.scene; sc.frame_set(int(frame)); bpy.context.view_layer.update()
    W = {b.name: (src.matrix_world @ b.matrix).to_quaternion() for b in src.pose.bones}; inv = arm.matrix_world.inverted(); arm.animation_data_clear()
    for b in arm.pose.bones:                                                                 # parents first; both files turn their bones the same way, so the turn in the room can be taken over as it is
        if b.name in W and 'Eye' not in b.name: w = arm.matrix_world @ b.matrix; b.matrix = inv @ Matrix.LocRotScale(w.to_translation(), W[b.name], w.to_scale()); bpy.context.view_layer.update()
    V, F, U, K, N, off = [], [], [], [], [], 0; dg = bpy.context.evaluated_depsgraph_get()
    for o in M:
        e = o.evaluated_get(dg); m = e.to_mesh(); m.calc_loop_triangles(); n = len(m.vertices); v = np.zeros(n*3, np.float32); m.vertices.foreach_get('co', v); mw = np.array(o.matrix_world); v = v.reshape(-1, 3) @ mw[:3, :3].T+mw[:3, 3]; t = len(m.loop_triangles); f = np.zeros(t*3, np.int32); m.loop_triangles.foreach_get('vertices', f); lo = np.zeros(t*3, np.int32); m.loop_triangles.foreach_get('loops', lo); u = np.zeros(len(m.loops)*2, np.float32); m.uv_layers[0].data.foreach_get('uv', u); k = np.zeros(t, np.int32); m.loop_triangles.foreach_get('material_index', k); names = [q.name if q else '' for q in o.data.materials]
        for q in names: N.append(q)
        V.append(v); F.append(f.reshape(-1, 3)+off); U.append(u.reshape(-1, 2)[lo]); K.append(k+len(N)-len(names)); off += n; e.to_mesh_clear()
    V = np.concatenate(V); P = {k: np.array((arm.matrix_world @ b.matrix).to_translation()) for k, b in arm.pose.bones.items()}; D = {k: np.array((arm.matrix_world @ b.matrix).to_3x3()) for k, b in arm.pose.bones.items()}; os.makedirs(os.path.dirname(c), exist_ok=True); np.savez(c, V=V, F=np.concatenate(F), U=np.concatenate(U), K=np.concatenate(K), N=np.array(N, object), P=np.array([P], object), D=np.array([D], object)); [bpy.data.objects.remove(o, do_unlink=True) for o in O+A]; return np.load(c, allow_pickle=True)
def skin(name, part, T, wet=.12, tint=None):
    """Cloth and skin from the painted maps; wet: a film of rain on it."""
    key = '%s-%s' % (name, part); m = bpy.data.materials.get(key)
    if m: return m
    m = bpy.data.materials.new(key); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); N, K = nt.nodes.new, nt.links.new; f = lambda s: next((p for k, p in T.items() if part in k and s in k), None)
    def t(p, data=False): n = N('ShaderNodeTexImage'); n.image = img(p, data); return n
    if part == 'opacity':
        a = t(f('color')); K(a.outputs[0], b.inputs['Base Color']); K(a.outputs[1], b.inputs['Alpha']); b.inputs['Roughness'].default_value = .5; return m
    c = t(f('color')); s = f('specular'); n = f('normal'); K(c.outputs[0], b.inputs['Base Color']); rough = N('ShaderNodeMapRange'); g = N('ShaderNodeRGBToBW'); (K(t(s, True).outputs[0], g.inputs[0]) if s else None); K(g.outputs[0], rough.inputs[0]); [setattr(rough.inputs[i+1], 'default_value', v) for i, v in enumerate((0., .6, .72, .34))]; K(rough.outputs[0], b.inputs['Roughness'])
    if n: nm = N('ShaderNodeNormalMap'); nm.inputs[0].default_value = 1.; K(t(n, True).outputs[0], nm.inputs[1]); K(nm.outputs[0], b.inputs['Normal'])
    if part == 'head': b.inputs['Subsurface Weight'].default_value = .16; b.inputs['Subsurface Radius'].default_value = (.010, .0045, .0025); b.inputs['Subsurface Scale'].default_value = .6
    b.inputs['Coat Weight'].default_value = wet; b.inputs['Coat Roughness'].default_value = .3; return m
def person(name, anim, frame, at=(0, 0, 0), turn=0., wet=.12, sub=1, scale=1.):
    z = freeze(name, anim, frame); fbx, T = avatar(name); part = lambda n: 'opacity' if 'opac' in n.lower() else 'head' if 'head' in n.lower() else 'body'; V = z['V']; lo = V[:, 2].min(); o = np_mesh(name, V-np.array([0, 0, lo]), z['F'], [skin(name, part(n), T, wet) for n in z['N']], uv=z['U'], smooth=True, mi=z['K'])
    if sub: s = o.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = sub
    o.location = at; o.rotation_euler = (0, 0, math.radians(turn)); o.scale = (scale,)*3; o['lo'] = float(lo); return o
def joint(o, name, anim, frame, bone):
    """Where a joint of a frozen person is in the scene, and how it is turned."""
    z = freeze(name, anim, frame); p, d = z['P'][0][bone]-np.array([0, 0, o['lo']]), z['D'][0][bone]; M = Matrix.LocRotScale(o.location, o.rotation_euler.to_quaternion(), o.scale); return M @ Vector(p), M.to_3x3() @ Matrix(d.tolist())

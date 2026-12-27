"""People for the street: Microsoft Rocketbox avatars (MIT licence, (c) 2020 Microsoft), fetched when needed, put into one of the recorded movements and frozen there.
person('Construction_Male_07', 'm_run_fast_01', 12) -> object; the frozen skin is kept as numbers in the cache, so that a second use costs nothing."""
from ten.small.world import *
import subprocess, urllib.parse
from concurrent.futures import ThreadPoolExecutor
PEOPLE = '/opt/phe/cache/people/'; RAW = 'https://raw.githubusercontent.com/microsoft/Microsoft-Rocketbox/master/'
def _get(p, o):
    if not os.path.exists(o): os.makedirs(os.path.dirname(o), exist_ok=True); q = o+'.%d' % os.getpid(); subprocess.run(['curl', '-s', '-f', '-m', '90', '-o', q, RAW+urllib.parse.quote(p)], check=True); os.replace(q, o)
    return o
def files(): return [l.strip() for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'people-list.txt'))]
def avatar(name):
    """The model and its pictures; big TGA files become JPG/PNG."""
    d = PEOPLE+'a/'+name+'/'; L = [l for l in files() if l.startswith('Assets/Avatars/') and '/%s/' % name in l]; T = [l for l in L if l.endswith('.tga')]; fb = next(l for l in L if l.endswith('/Export/%s.fbx' % name)); fbx = _get(fb, d+name+'.fbx')
    def tex(l):
        b = os.path.basename(l)[:-4]; o = d+b+('.png' if 'opacity' in b else '.jpg')
        if not os.path.exists(o): t = _get(l, d+b+'.tga'); im = PI.open(t); (im.save(o) if 'opacity' in b else im.convert('RGB').save(o, quality=93)); os.remove(t)
        return b, o
    with ThreadPoolExecutor(6) as e: return fbx, dict(e.map(tex, T))
def sized(p, px):
    """The same picture, smaller (far people do not need 2048 points)."""
    if px >= 2048: return p
    o = p.rsplit('.', 1)[0]+'_%d.%s' % (px, p.rsplit('.', 1)[1])
    if not os.path.exists(o): im = PI.open(p); im = im.resize((px, px), PI.LANCZOS); (im.save(o) if o.endswith('png') else im.save(o, quality=93))
    return o
def _import(p):
    n = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=p, use_anim=True, ignore_leaf_bones=False, automatic_bone_orientation=False); return [o for o in bpy.data.objects if o not in n]
def freeze(name, anim, frame, key='', fn=None, post=None):
    """The skin of a person at one moment of a movement: points, faces, uv, material per face, names of the materials."""
    c = PEOPLE+'frozen/%s-%s-%d%s.npz' % (name, anim.replace(' ', '_'), frame, key)
    if os.path.exists(c): return np.load(c, allow_pickle=True)
    fbx, T = avatar(name); O = _import(fbx); arm = next(o for o in O if o.type == 'ARMATURE'); M = [o for o in O if o.type == 'MESH']; la = next(l for l in files() if l.endswith('/%s.max.fbx' % anim)); A = _import(_get(la, PEOPLE+'m/'+anim.replace(' ', '_')+'.fbx')); src = next(o for o in A if o.type == 'ARMATURE'); sc = bpy.context.scene; sc.frame_set(int(frame)); bpy.context.view_layer.update()
    W = {b.name: (src.matrix_world @ b.matrix).to_quaternion() for b in src.pose.bones}; inv = arm.matrix_world.inverted(); arm.animation_data_clear()
    for b in arm.pose.bones:                                                                 # parents first; both files turn their bones the same way, so the turn in the room can be taken over as it is
        if b.name in W and 'Eye' not in b.name: w = arm.matrix_world @ b.matrix; b.matrix = inv @ Matrix.LocRotScale(w.to_translation(), W[b.name], w.to_scale()); bpy.context.view_layer.update()
    fn and fn(arm)
    V, F, U, K, N, off = [], [], [], [], [], 0; dg = bpy.context.evaluated_depsgraph_get()
    for o in M:
        e = o.evaluated_get(dg); m = e.to_mesh(); m.calc_loop_triangles(); n = len(m.vertices); v = np.zeros(n*3, np.float32); m.vertices.foreach_get('co', v); mw = np.array(o.matrix_world); v = v.reshape(-1, 3) @ mw[:3, :3].T+mw[:3, 3]; t = len(m.loop_triangles); f = np.zeros(t*3, np.int32); m.loop_triangles.foreach_get('vertices', f); lo = np.zeros(t*3, np.int32); m.loop_triangles.foreach_get('loops', lo); u = np.zeros(len(m.loops)*2, np.float32); m.uv_layers[0].data.foreach_get('uv', u); k = np.zeros(t, np.int32); m.loop_triangles.foreach_get('material_index', k); names = [q.name if q else '' for q in o.data.materials]
        for q in names: N.append(q)
        V.append(v); F.append(f.reshape(-1, 3)+off); U.append(u.reshape(-1, 2)[lo]); K.append(k+len(N)-len(names)); off += n; e.to_mesh_clear()
    V = np.concatenate(V); V = post(V, arm) if post else V; P = {k: np.array((arm.matrix_world @ b.matrix).to_translation()) for k, b in arm.pose.bones.items()}; D = {k: np.array((arm.matrix_world @ b.matrix).to_3x3()) for k, b in arm.pose.bones.items()}; os.makedirs(os.path.dirname(c), exist_ok=True); np.savez(c, V=V, F=np.concatenate(F), U=np.concatenate(U), K=np.concatenate(K), N=np.array(N, object), P=np.array([P], object), D=np.array([D], object)); [bpy.data.objects.remove(o, do_unlink=True) for o in O+A]; return np.load(c, allow_pickle=True)
# ------------------------------------------------ bending someone into another pose
def boneat(arm, b): return arm.matrix_world @ arm.pose.bones[b].matrix
def turn_bone(arm, b, q): w = boneat(arm, b); arm.pose.bones[b].matrix = arm.matrix_world.inverted() @ Matrix.LocRotScale(w.to_translation(), q @ w.to_quaternion(), w.to_scale()); bpy.context.view_layer.update()
def bend(arm, b, axis, deg): turn_bone(arm, b, Matrix.Rotation(math.radians(deg), 3, Vector(axis)).to_quaternion())
def reach(arm, up, lo, end, target, pole):
    """Two bones reach for a point; the joint between them points towards 'pole'."""
    S, E, H = (boneat(arm, b).to_translation() for b in (up, lo, end)); a, b = (E-S).length, (H-E).length; T = Vector(target); d = min((T-S).length, (a+b)*.998); u = (T-S).normalized(); w = Vector(pole)-u*Vector(pole).dot(u); w.normalize(); x = (a*a-b*b+d*d)/(2*d); K = S+u*x+w*math.sqrt(max(a*a-x*x, 0)); turn_bone(arm, up, (E-S).rotation_difference(K-S)); E, H = (boneat(arm, q).to_translation() for q in (lo, end)); turn_bone(arm, lo, (H-E).rotation_difference(S+u*d-E))
def aim_bone(arm, b, child, d): S, E = boneat(arm, b).to_translation(), boneat(arm, child).to_translation(); turn_bone(arm, b, (E-S).rotation_difference(Vector(d)))
def fist(arm, side, deg=62):
    """Fingers round a handle: every joint bends towards the palm."""
    w = boneat(arm, 'Bip01 %s Hand' % side)
    for f in '1234':
        for k in ('', '1', '2'):
            b = 'Bip01 %s Finger%s%s' % (side, f, k)
            if b in arm.pose.bones: p = arm.pose.bones[b]; p.rotation_mode = 'QUATERNION'; q = boneat(arm, b); ax = q.to_3x3() @ Vector((0, 0, 1)); bend(arm, b, ax, deg if side == 'L' else deg)
def skin(name, part, T, wet=.12, tint=None, px=2048):
    """Cloth and skin from the painted maps; wet: a film of rain on it."""
    key = '%s-%s' % (name, part)+('' if px == 2048 else '-s'); m = bpy.data.materials.get(key)
    if m: return m
    m = bpy.data.materials.new(key); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); N, K = nt.nodes.new, nt.links.new; f = lambda s: next((sized(p, px if s == 'color' else px//2 if s == 'normal' else px//4) for k, p in T.items() if part in k and s in k), None)
    def t(p, data=False): n = N('ShaderNodeTexImage'); n.image = img(p, data); return n
    if part == 'opacity':
        a = t(f('color')); K(a.outputs[0], b.inputs['Base Color']); K(a.outputs[1], b.inputs['Alpha']); b.inputs['Roughness'].default_value = .5; return m
    c = t(f('color')); s = f('specular'); n = f('normal'); K(c.outputs[0], b.inputs['Base Color']); rough = N('ShaderNodeMapRange'); g = N('ShaderNodeRGBToBW'); (K(t(s, True).outputs[0], g.inputs[0]) if s else None); K(g.outputs[0], rough.inputs[0]); [setattr(rough.inputs[i+1], 'default_value', v) for i, v in enumerate((0., .6, .72, .34))]; K(rough.outputs[0], b.inputs['Roughness'])
    if n: nm = N('ShaderNodeNormalMap'); nm.inputs[0].default_value = 1.; K(t(n, True).outputs[0], nm.inputs[1]); K(nm.outputs[0], b.inputs['Normal'])
    if part == 'head': b.inputs['Subsurface Weight'].default_value = .16; b.inputs['Subsurface Radius'].default_value = (.010, .0045, .0025); b.inputs['Subsurface Scale'].default_value = .6
    b.inputs['Coat Weight'].default_value = wet; b.inputs['Coat Roughness'].default_value = .3; return m
def rounder(c, z):
    """The frozen skin once subdivided, worked out one time and kept (as a live modifier this costs gigabytes for every picture)."""
    f = c[:-4]+'-s1.npz'
    if not os.path.exists(f):
        o = np_mesh('tmp', z['V'], z['F'], None, uv=z['U'], smooth=True, mi=z['K']); m = o.modifiers.new('s', 'SUBSURF'); m.levels = m.render_levels = 1; bpy.context.view_layer.update(); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh(); n, k = len(me.vertices), len(me.polygons); V, L, U, K = np.zeros(n*3, np.float32), np.zeros(len(me.loops), np.int32), np.zeros(len(me.loops)*2, np.float32), np.zeros(k, np.int32); me.vertices.foreach_get('co', V); me.loops.foreach_get('vertex_index', L); me.uv_layers[0].data.foreach_get('uv', U); me.polygons.foreach_get('material_index', K); np.savez(f+'.%d.npz' % os.getpid(), V=V.reshape(-1, 3), F=L.reshape(-1, 4), U=U.reshape(-1, 2), K=K); os.replace(f+'.%d.npz' % os.getpid(), f); e.to_mesh_clear(); bpy.data.objects.remove(o)
    return np.load(f)
def movie(name, anim, a, n, step=2):
    """A person in movement: the skin at n moments of a recorded movement (30 a second), every step-th one, from moment a. -> points (n, m, 3), feet on the ground."""
    c = PEOPLE+'movie/%s-%s-%d-%d-%d.npy' % (name, anim.replace(' ', '_'), a, n, step)
    if os.path.exists(c): return np.load(c)
    fbx, T = avatar(name); O = _import(fbx); arm = next(o for o in O if o.type == 'ARMATURE'); M = [o for o in O if o.type == 'MESH']; la = next(l for l in files() if l.endswith('/%s.max.fbx' % anim)); A = _import(_get(la, PEOPLE+'m/'+anim.replace(' ', '_')+'.fbx')); src = next(o for o in A if o.type == 'ARMATURE'); sc = bpy.context.scene; keep = sc.frame_current; arm.animation_data_clear(); inv = arm.matrix_world.inverted(); out = []; end = int(src.animation_data.action.frame_range[1]) if src.animation_data and src.animation_data.action else 10**6
    for k in range(n):
        q = a+k*step; q = q if q <= end else end-(q-end) % max(1, end-1); sc.frame_set(int(max(1, q)))
        for o in M: o.hide_viewport = True
        bpy.context.view_layer.update(); W = {b.name: (src.matrix_world @ b.matrix).to_quaternion() for b in src.pose.bones}
        for b in arm.pose.bones:
            if b.name in W and 'Eye' not in b.name: w = arm.matrix_world @ b.matrix; b.matrix = inv @ Matrix.LocRotScale(w.to_translation(), W[b.name], w.to_scale()); bpy.context.view_layer.update()
        for o in M: o.hide_viewport = False
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); V = []
        for o in M: e = o.evaluated_get(dg); m = e.to_mesh(); v = np.zeros(len(m.vertices)*3, np.float32); m.vertices.foreach_get('co', v); mw = np.array(o.matrix_world); V.append(v.reshape(-1, 3) @ mw[:3, :3].T+mw[:3, 3]); e.to_mesh_clear()
        V = np.concatenate(V); V[:, 2] -= V[:, 2].min(); out.append(V.astype(np.float32))
    [bpy.data.objects.remove(o, do_unlink=True) for o in O+A]; sc.frame_set(keep); os.makedirs(os.path.dirname(c), exist_ok=True); np.save(c+'.%d.npy' % os.getpid(), np.stack(out)); os.replace(c+'.%d.npy' % os.getpid(), c); return np.load(c)
class Alive:
    """People who move while the film runs. add(...) gives an object, others may share its skin; lay(t) sets them all to film frame t of the shot."""
    def __init__(s): s.L = []
    def add(s, name, anim, a, n, wet=.1, px=1024, speed=1.25): z = freeze(name, anim, max(1, a)); fbx, T = avatar(name); part = lambda q: 'opacity' if 'opac' in q.lower() else 'head' if 'head' in q.lower() else 'body'; V = movie(name, anim, a, n); o = np_mesh(name, V[0], z['F'], [skin(name, part(q), T, wet, None, px) for q in z['N']], uv=z['U'], smooth=True, mi=z['K']); s.L.append((o, V, speed)); return o
    def lay(s, t):
        for o, V, sp in s.L: k = min(max(t, 0)*sp/2., len(V)-1.001); i = int(k); u = k-i; o.data.vertices.foreach_set('co', (V[i]*(1-u)+V[i+1]*u).ravel()); o.data.update()
def person(name, anim, frame, at=(0, 0, 0), turn=0., wet=.12, sub=1, scale=1., key='', fn=None, post=None, ground=True, px=2048):
    z = freeze(name, anim, frame, key, fn, post); fbx, T = avatar(name); part = lambda n: 'opacity' if 'opac' in n.lower() else 'head' if 'head' in n.lower() else 'body'; q = rounder(PEOPLE+'frozen/%s-%s-%d%s.npz' % (name, anim.replace(' ', '_'), frame, key), z) if sub else z; V = q['V']; lo = z['V'][:, 2].min() if ground else 0.; o = np_mesh(name, V-np.array([0, 0, lo]), q['F'], [skin(name, part(n), T, wet, None, px) for n in z['N']], uv=q['U'], smooth=True, mi=q['K'])
    o.location = at; o.rotation_euler = (0, 0, math.radians(turn)); o.scale = (scale,)*3; o['lo'] = float(lo); return o
def joint(o, name, anim, frame, bone):
    """Where a joint of a frozen person is in the scene, and how it is turned."""
    z = freeze(name, anim, frame); p, d = z['P'][0][bone]-np.array([0, 0, o['lo']]), z['D'][0][bone]; M = Matrix.LocRotScale(o.location, o.rotation_euler.to_quaternion(), o.scale); return M @ Vector(p), M.to_3x3() @ Matrix(d.tolist())

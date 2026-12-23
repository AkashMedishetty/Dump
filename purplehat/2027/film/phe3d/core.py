"""PhE 2027 film kit: colour, materials, the real mark as geometry, lights, camera, render."""
import bpy, json, math, os
import numpy as np
from mathutils import Vector, Matrix, Quaternion

LOGO = json.load(open(os.path.join(os.path.dirname(__file__), '..', '..', '..', 'brand', 'logo.json')))
LW, LH = LOGO['width'], LOGO['height']

# ------------------------------------------------------------------ colour
def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return tuple(x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4 for x in c)

INDIGO, BLUE, WHITE = '#2A0D6E', '#2563EB', '#FFFFFF'

# ------------------------------------------------------------------ scene
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = 'NONE'
    return sc

def link(o, parent=None):
    bpy.context.scene.collection.objects.link(o)
    if parent: o.parent = parent
    return o

def empty(name='e', loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None); o.location = loc
    return link(o, parent)

# ------------------------------------------------------------------ materials
_M = {}
def principled(name, hex_, rough=.45, coat=0., coat_rough=.05, metal=0., sheen=0., sheen_tint=None,
               sss=0., sss_radius=(1, .4, .5), emit=0., emit_hex=None, spec=.5, alpha=1., trans=0., ior=1.5, bump=None):
    key = name
    if key in _M:
        try:
            _M[key].name; return _M[key]
        except ReferenceError: pass
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    I = b.inputs
    I['Base Color'].default_value = (*lin(hex_), 1)
    I['Roughness'].default_value = rough
    I['Metallic'].default_value = metal
    I['IOR'].default_value = ior
    if 'Specular IOR Level' in I: I['Specular IOR Level'].default_value = spec
    if coat: I['Coat Weight'].default_value = coat; I['Coat Roughness'].default_value = coat_rough
    if sheen:
        I['Sheen Weight'].default_value = sheen; I['Sheen Roughness'].default_value = .35
        I['Sheen Tint'].default_value = (*lin(sheen_tint or hex_), 1)
    if sss:
        I['Subsurface Weight'].default_value = sss; I['Subsurface Radius'].default_value = sss_radius
        I['Subsurface Scale'].default_value = .05
    if emit:
        I['Emission Color'].default_value = (*lin(emit_hex or hex_), 1); I['Emission Strength'].default_value = emit
    if trans: I['Transmission Weight'].default_value = trans
    if alpha < 1: I['Alpha'].default_value = alpha
    if bump:  # (scale, strength, distance)
        tc = nt.nodes.new('ShaderNodeTexCoord'); nz = nt.nodes.new('ShaderNodeTexNoise'); bp = nt.nodes.new('ShaderNodeBump')
        nz.inputs['Scale'].default_value = bump[0]; nz.inputs['Detail'].default_value = 6
        bp.inputs['Strength'].default_value = bump[1]; bp.inputs['Distance'].default_value = bump[2]
        nt.links.new(tc.outputs['Object'], nz.inputs['Vector']); nt.links.new(nz.outputs['Fac' if 'Fac' in nz.outputs else 0], bp.inputs['Height'])
        nt.links.new(bp.outputs['Normal'], I['Normal'])
    _M[key] = m
    return m

def emission(name, hex_, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission'); o = nt.nodes.new('ShaderNodeOutputMaterial')
    e.inputs[0].default_value = (*lin(hex_), 1); e.inputs[1].default_value = strength
    nt.links.new(e.outputs[0], o.inputs[0]); return m

# ------------------------------------------------------------------ mesh helpers
def mesh_obj(name, verts, faces, mat=None, smooth=True, parent=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in verts], [], [tuple(int(i) for i in f) for f in faces]); me.update()
    if smooth: me.polygons.foreach_set('use_smooth', [True]*len(me.polygons))
    if mat:
        for m in (mat if isinstance(mat, (list, tuple)) else [mat]): me.materials.append(m)
    return link(bpy.data.objects.new(name, me), parent)

def tube_mesh(pts, r, seg=40, cap=10, closed=False):
    """Swept tube with true hemispherical ends (round line caps, like the mark)."""
    P = np.asarray(pts, float)
    keep = [0]
    for i in range(1, len(P)):
        if np.linalg.norm(P[i]-P[keep[-1]]) > r*.02: keep.append(i)
    P = P[keep]; n = len(P)
    T = np.zeros_like(P); T[1:-1] = P[2:]-P[:-2]; T[0] = P[1]-P[0]; T[-1] = P[-1]-P[-2]
    T /= np.linalg.norm(T, axis=1)[:, None]
    up = np.array([0, 0, 1.]) if abs(T[0][2]) < .9 else np.array([1., 0, 0])
    N = np.cross(up, T[0]); N /= np.linalg.norm(N); frames = []
    for i in range(n):
        if i:
            v = np.cross(T[i-1], T[i]); s = np.linalg.norm(v); c = np.dot(T[i-1], T[i])
            if s > 1e-9:
                k = v/s; a = math.atan2(s, c); N = N*math.cos(a)+np.cross(k, N)*math.sin(a)+k*np.dot(k, N)*(1-math.cos(a))
        N = N-T[i]*np.dot(N, T[i]); N /= np.linalg.norm(N); frames.append((N.copy(), np.cross(T[i], N)))
    rad = np.full(n, float(r)) if np.isscalar(r) else np.asarray(r, float)[keep]
    ang = np.linspace(0, 2*np.pi, seg, endpoint=False); V = []; F = []
    def ring(c, fr, rr): return [c+rr*(math.cos(a)*fr[0]+math.sin(a)*fr[1]) for a in ang]
    rings = []
    for j in range(cap):                                   # start cap
        th = (j+1)/(cap+1)*math.pi/2; rings.append(ring(P[0]-T[0]*rad[0]*math.cos(th), frames[0], rad[0]*math.sin(th)))
    for i in range(n): rings.append(ring(P[i], frames[i], rad[i]))
    for j in reversed(range(cap)):
        th = (j+1)/(cap+1)*math.pi/2; rings.append(ring(P[-1]+T[-1]*rad[-1]*math.cos(th), frames[-1], rad[-1]*math.sin(th)))
    for rg in rings: V += rg
    for i in range(len(rings)-1):
        a, b = i*seg, (i+1)*seg
        for k in range(seg): k2 = (k+1) % seg; F.append((a+k, a+k2, b+k2, b+k))
    s0 = len(V); V.append(P[0]-T[0]*rad[0]); V.append(P[-1]+T[-1]*rad[-1]); last = (len(rings)-1)*seg
    for k in range(seg): k2 = (k+1) % seg; F.append((s0, k2, k)); F.append((s0+1, last+k, last+k2))
    return V, F

def tube(name, pts, r, mat, seg=40, cap=10, parent=None):
    return mesh_obj(name, *tube_mesh(pts, r, seg, cap), mat, parent=parent)

def ball(name, r, mat, loc=(0, 0, 0), seg=96, parent=None):
    V = []; F = []; rings = seg//2
    for i in range(1, rings):
        th = math.pi*i/rings
        for k in range(seg): a = 2*math.pi*k/seg; V.append((r*math.sin(th)*math.cos(a), r*math.sin(th)*math.sin(a), r*math.cos(th)))
    for i in range(rings-2):
        for k in range(seg): k2 = (k+1) % seg; F.append((i*seg+k, (i+1)*seg+k, (i+1)*seg+k2, i*seg+k2))
    t = len(V); V.append((0, 0, r)); V.append((0, 0, -r)); l = (rings-2)*seg
    for k in range(seg): k2 = (k+1) % seg; F.append((t, k, k2)); F.append((t+1, l+k2, l+k))
    o = mesh_obj(name, V, F, mat, parent=parent); o.location = loc; return o

def rbox(name, sx, sy, sz, r, mat, seg=5, loc=(0, 0, 0), parent=None):
    """Box with rounded edges: superellipsoid-free, exact fillets via rounded cube mapping."""
    n = seg; V = []; F = []; idx = {}
    r = min(r, sx/2*.999, sy/2*.999, sz/2*.999)
    hx, hy, hz = sx/2-r, sy/2-r, sz/2-r
    # sphere octants pushed apart, stitched through a lat/long grid split at the equator and meridians
    ths = [math.pi/2*i/n for i in range(n+1)]; ths = ths+[math.pi/2+math.pi/2*i/n for i in range(n+1)]
    phs = []
    for q in range(4): phs += [q*math.pi/2+math.pi/2*i/n for i in range(n+1)]
    for i, th in enumerate(ths):
        zc = hz if i <= n else -hz
        for j, ph in enumerate(phs):
            q = j//(n+1); xc = hx if q in (0, 3) else -hx; yc = hy if q in (0, 1) else -hy
            V.append((xc+r*math.sin(th)*math.cos(ph), yc+r*math.sin(th)*math.sin(ph), zc+r*math.cos(th)))
    M = len(phs)
    for i in range(len(ths)-1):
        for j in range(M): j2 = (j+1) % M; F.append((i*M+j, (i+1)*M+j, (i+1)*M+j2, i*M+j2))
    F.append(tuple(j for j in range(M))); F.append(tuple((len(ths)-1)*M+j for j in reversed(range(M))))
    o = mesh_obj(name, V, F, mat, parent=parent); o.location = loc
    return o

def lathe(name, prof, mat, seg=72, parent=None, loc=(0, 0, 0)):
    V = []; F = []; m = len(prof)
    for k in range(seg):
        a = 2*math.pi*k/seg
        for (r, z) in prof: V.append((r*math.cos(a), r*math.sin(a), z))
    for k in range(seg):
        k2 = (k+1) % seg
        for i in range(m-1): F.append((k*m+i, k2*m+i, k2*m+i+1, k*m+i+1))
    o = mesh_obj(name, V, F, mat, parent=parent); o.location = loc; return o

# ------------------------------------------------------------------ the mark
S = .01
def L(x, y, z=0): return ((x-LW/2)*S, -(y-LH/2)*S, z)
def stroke(id_): return next(s for s in LOGO['strokes'] if s['id'] == id_)
def stroke_pts(id_, z=0, step=1.5):
    p = np.array(stroke(id_)['pts'], float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    u = np.linspace(0, d[-1], max(2, int(d[-1]/step))); return [L(np.interp(a, d, p[:, 0]), np.interp(a, d, p[:, 1]), z) for a in u]

def mark(mat_line, mat_dot, z=0, parent=None, step=1.5):
    root = parent or empty('mark'); R = LOGO['w']/2*S; out = {'root': root, 'lines': {}, 'dots': {}}
    for s in LOGO['strokes']: out['lines'][s['id']] = tube('L-'+s['id'], stroke_pts(s['id'], z+R, step), R, mat_line, parent=root)
    for d in LOGO['dots']: out['dots'][d['id']] = ball('D-'+d['id'], LOGO['rd']*S, mat_dot, L(d['x'], d['y'], z+LOGO['rd']*S), parent=root)
    return out

# ------------------------------------------------------------------ light, camera
def area(name, loc, target, size, power, hex_='#FFFFFF', size_y=None, spread=None):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = power; l.size = size; l.color = lin(hex_)
    if size_y: l.shape = 'RECTANGLE'; l.size_y = size_y
    if spread: l.spread = math.radians(spread)
    o = bpy.data.objects.new(name, l); o.location = loc; aim(o, target); return link(o)

def sun(name, direction, power, hex_='#FFFFFF', angle=1.):
    l = bpy.data.lights.new(name, 'SUN'); l.energy = power; l.angle = math.radians(angle); l.color = lin(hex_)
    o = bpy.data.objects.new(name, l); o.rotation_euler = Vector(direction).to_track_quat('-Z', 'Y').to_euler(); return link(o)

def aim(o, target, roll=0.):
    d = Vector(target)-Vector(o.location); q = d.to_track_quat('-Z', 'Y')
    if roll: q = q @ Quaternion((0, 0, 1), math.radians(roll))
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = q

def world(hex_top, hex_bottom=None, strength=1.):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']
    bg.inputs[1].default_value = strength
    if not hex_bottom: bg.inputs[0].default_value = (*lin(hex_top), 1); return w
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); mr = nt.nodes.new('ShaderNodeMapRange'); mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    mr.inputs[1].default_value = -.4; mr.inputs[2].default_value = .8
    nt.links.new(tc.outputs['Generated'], sep.inputs[0]); nt.links.new(sep.outputs[2], mr.inputs[0]); nt.links.new(mr.outputs[0], mx.inputs['Factor'])
    mx.inputs[6].default_value = (*lin(hex_bottom), 1); mx.inputs[7].default_value = (*lin(hex_top), 1); nt.links.new(mx.outputs[2], bg.inputs[0]); return w

def camera(lens=50, sensor=36):
    c = bpy.data.cameras.new('cam'); o = link(bpy.data.objects.new('cam', c)); c.lens = lens; c.sensor_width = sensor; c.sensor_fit = 'VERTICAL' if False else 'AUTO'
    c.clip_start = .001; c.clip_end = 500; bpy.context.scene.camera = o; return o

def look(cam, loc, target, roll=0., lens=None, fstop=None, focus=None):
    cam.location = loc; aim(cam, target, roll)
    if lens: cam.data.lens = lens
    if fstop:
        cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = fstop; cam.data.dof.aperture_blades = 0
        cam.data.dof.focus_distance = (Vector(focus if focus is not None else target)-Vector(loc)).length

# ------------------------------------------------------------------ render
def setup(w=1080, h=1920, samples=24, pct=100, blur=True, fps=30, view='Standard', look_=None, exposure=0., bounces=5):
    sc = bpy.context.scene; r = sc.render; r.engine = 'CYCLES'; c = sc.cycles
    c.device = 'CPU'; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.adaptive_min_samples = min(8, samples)
    c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.denoising_prefilter = 'FAST'
    c.max_bounces = bounces; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transmission_bounces = 5; c.transparent_max_bounces = 8
    c.caustics_reflective = False; c.caustics_refractive = False; c.sample_clamp_indirect = 6; c.blur_glossy = .6; c.use_light_tree = True
    r.resolution_x = w; r.resolution_y = h; r.resolution_percentage = pct; r.fps = fps; r.use_persistent_data = True
    r.use_motion_blur = blur; r.motion_blur_shutter = .5
    sc.view_settings.view_transform = view; sc.view_settings.look = look_ or 'None'; sc.view_settings.exposure = exposure
    r.image_settings.file_format = 'PNG'; r.film_transparent = False
    return sc

def gpu(sc):
    """GPU=1: Cycles on the graphics card (NVIDIA through OptiX first, then the others). Stops if there is none, instead of quietly using the processor."""
    P = bpy.context.preferences.addons['cycles'].preferences
    for kind in ('OPTIX', 'CUDA', 'HIP', 'METAL', 'ONEAPI'):
        try: P.compute_device_type = kind; P.get_devices_for_type(kind) if hasattr(P, 'get_devices_for_type') else P.get_devices()
        except (TypeError, ValueError): continue
        D = [d for d in P.devices if d.type == kind]
        if D:
            for d in P.devices: d.use = d.type == kind
            c = sc.cycles; c.device = 'GPU'; c.denoiser = 'OPENIMAGEDENOISE'
            if hasattr(c, 'denoising_use_gpu'): c.denoising_use_gpu = True
            if not getattr(gpu, 'said', 0): print('graphics card:', kind, [d.name for d in D], flush=True); gpu.said = 1
            return
    raise SystemExit('GPU=1, but Blender finds no graphics card it can use')

def shoot(path, z=False):
    sc = bpy.context.scene; r = sc.render; im = r.image_settings
    if path.endswith('.exr'):
        if z:
            bpy.context.view_layer.use_pass_z = True
            if hasattr(im, 'media_type'): im.media_type = 'MULTI_LAYER_IMAGE'
            im.file_format = 'OPEN_EXR_MULTILAYER'
        else: im.file_format = 'OPEN_EXR'
        im.color_depth = '16'; im.exr_codec = 'DWAA'
    r.filepath = path; bpy.ops.render.render(write_still=True)

# ------------------------------------------------------------------ grown-up materials (1 unit = 1 cm unless a scene says otherwise)
FONT = {}
def font(name='AnekLatin-ExpandedSemiBold'):
    if name not in FONT or name not in bpy.data.fonts: FONT[name] = bpy.data.fonts.load(f'/opt/phe/ttf/{name}.ttf')
    return FONT[name]

def text(s, size, mat, loc=(0, 0, 0), rot=(0, 0, 0), face='AnekLatin-ExpandedSemiBold', depth=0., align='CENTER', parent=None, bevel=0.):
    c = bpy.data.curves.new('t', 'FONT'); c.body = s; c.size = size; c.font = font(face); c.align_x = align; c.align_y = 'CENTER'; c.extrude = depth; c.bevel_depth = bevel
    c.resolution_u = 6; o = link(bpy.data.objects.new('t', c), parent); o.location = loc; o.rotation_euler = rot; c.materials.append(mat); return o

def anodised(name='anodised', hex_='#0A0A0F', rough=.36, wear=.16, scale=1., metal=0., streak=(1, 14, 1), bump=.05):
    """Black anodised aluminium: smudges and hairline wear live in the roughness, not the colour."""
    m = principled(name, hex_, rough=rough, metal=metal, spec=.55); nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    if m.get('done'): return m
    N, K = nt.nodes.new, nt.links.new
    tc = N('ShaderNodeTexCoord'); mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = tuple(scale*s*2.2 for s in streak)
    big = N('ShaderNodeTexNoise'); big.inputs['Scale'].default_value = .35*scale; big.inputs['Detail'].default_value = 9; big.inputs['Roughness'].default_value = .62
    hair = N('ShaderNodeTexNoise'); hair.inputs['Scale'].default_value = 1.6; hair.inputs['Detail'].default_value = 5
    K(tc.outputs['Object'], big.inputs['Vector']); K(tc.outputs['Object'], mp.inputs[0]); K(mp.outputs[0], hair.inputs['Vector'])
    add = N('ShaderNodeMath'); add.operation = 'MULTIPLY_ADD'; add.inputs[1].default_value = .55; K(hair.outputs[0], add.inputs[0]); K(big.outputs[0], add.inputs[2])
    mr = N('ShaderNodeMapRange'); mr.inputs[1].default_value = .55; mr.inputs[2].default_value = 1.05; mr.inputs[3].default_value = max(.05, rough-wear); mr.inputs[4].default_value = rough+wear
    K(add.outputs[0], mr.inputs[0]); K(mr.outputs[0], b.inputs['Roughness'])
    g = N('ShaderNodeTexNoise'); g.inputs['Scale'].default_value = 60*scale; g.inputs['Detail'].default_value = 2; K(tc.outputs['Object'], g.inputs['Vector'])
    bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .01; K(g.outputs[0], bp.inputs['Height']); K(bp.outputs[0], b.inputs['Normal'])
    m['done'] = 1; return m

def lit_cap(name, hex_, power, core=.35, radius=1.5, rough=.22):
    """Back-lit translucent switch cap: hottest over the lamp, falling off to the rim, under a satin lens."""
    m = principled(name, hex_, rough=rough, coat=.7, coat_rough=.12, spec=.5); nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    N, K = nt.nodes.new, nt.links.new; tc = N('ShaderNodeTexCoord'); ln = N('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; K(tc.outputs['Object'], ln.inputs[0])
    mr = N('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs[1].default_value = radius*1.02; mr.inputs[2].default_value = 0; mr.inputs[3].default_value = core; mr.inputs[4].default_value = 1
    K(ln.outputs['Value'], mr.inputs[0]); mu = N('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.name = 'POWER'; mu.inputs[1].default_value = power; K(mr.outputs[0], mu.inputs[0])
    b.inputs['Emission Color'].default_value = (*lin(hex_), 1); K(mu.outputs[0], b.inputs['Emission Strength'])
    sm = N('ShaderNodeTexNoise'); sm.inputs['Scale'].default_value = 1.1; sm.inputs['Detail'].default_value = 10; K(tc.outputs['Object'], sm.inputs['Vector'])
    r2 = N('ShaderNodeMapRange'); r2.inputs[1].default_value = .42; r2.inputs[2].default_value = .7; r2.inputs[3].default_value = .1; r2.inputs[4].default_value = .46; K(sm.outputs[0], r2.inputs[0]); K(r2.outputs[0], b.inputs['Coat Roughness'])
    return m

def knurl(name, r, h, mat, n=64, rows=26, depth=.035, chamfer=.08, parent=None, loc=(0, 0, 0)):
    V = []; F = []; seg = n*4; zs = [0]+list(np.linspace(chamfer, h-chamfer, rows*4))+[h]; m = len(zs)
    tri = lambda x: abs((x % 1)*2-1)
    for i, z in enumerate(zs):
        edge = i in (0, m-1); pit = 2*math.pi*r/n
        for k in range(seg):
            a = 2*math.pi*k/seg; u = a*r/pit; v = z/pit
            d = 0 if edge else depth*min(1, tri(u+v*.9)+0)*min(1, tri(u-v*.9)); R = (r-chamfer if edge else r-depth+d); V.append((R*math.cos(a), R*math.sin(a), z))
    for i in range(m-1):
        for k in range(seg): k2 = (k+1) % seg; F.append((i*seg+k, i*seg+k2, (i+1)*seg+k2, (i+1)*seg+k))
    o = mesh_obj(name, V, F, mat, smooth=False, parent=parent); o.location = loc
    cap = lathe(name+'c', [(0, h+.02), (r-chamfer*2.2, h+.02), (r-chamfer, h)], mat, parent=o); return o

def dust(n, box, mat, size=(.006, .02), seed=1, z=None):
    """Macro dust: one low-poly speck mesh, many flakes merged into a single object."""
    r = np.random.default_rng(seed); V = []; F = []
    for _ in range(n):
        x, y = r.uniform(box[0], box[1]), r.uniform(box[2], box[3]); zz = z(x, y) if callable(z) else (z or 0)
        if zz is None: continue
        s = r.uniform(*size)*(1 if r.random() < .93 else 2.2); a = r.uniform(0, 6.28); st = r.uniform(.4, 1); b = len(V)
        for dx, dy, dz in ((1, 0, 0), (0, st, 0), (-1, 0, 0), (0, -st, 0), (0, 0, .6)): V.append((x+s*(dx*math.cos(a)-dy*math.sin(a)), y+s*(dx*math.sin(a)+dy*math.cos(a)), zz+s*dz+.001))
        F += [(b, b+1, b+4), (b+1, b+2, b+4), (b+2, b+3, b+4), (b+3, b, b+4)]
    return mesh_obj('dust', V, F, mat, smooth=False)

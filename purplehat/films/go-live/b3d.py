"""3D shots for GO LIVE (Blender 5.3 / Cycles, run as a module: pip install bpy).
  python b3d.py <shot> <outdir> [f0 f1] [--spp N] [--scale PCT] [--step K]
Frames are absolute film frames (30 fps). Linear half-float EXR out; bloom, tone and grain happen in comp.py."""
import bpy, sys, os, math, json, time
import numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geom as G

PRE = []                                            # per-frame hooks
FPS = 30; U = .01                                   # 1 logo unit = 1 cm
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.environ.get('PHE_FONT', '')               # static DM Sans Bold instance
hexlin = lambda h: tuple(((c / 255 + .055) / 1.055) ** 2.4 if c / 255 > .04045 else c / 255 / 12.92 for c in bytes.fromhex(h))
VIOLET, BLUE, CREAM, INK = map(hexlin, ('2A0D6E', '2563EB', 'F4F1EB', '1A1033'))
clamp = lambda x, a=0., b=1.: max(a, min(b, x))
seg = lambda t, a, b: clamp((t - a) / (b - a))
smooth = lambda x: x * x * (3 - 2 * x)
expo = lambda x: 1 if x >= 1 else 1 - 2 ** (-10 * x)
quint = lambda x: 16 * x ** 5 if x < .5 else 1 - (-2 * x + 2) ** 5 / 2
lerp = lambda a, b, k: a + (b - a) * k
def spring(t, f=2.6, z=.42):
    if t <= 0: return 0.
    w = 2 * math.pi * f; wd = w * math.sqrt(1 - z * z); return 1 - math.exp(-z * w * t) * (math.cos(wd * t) + z * w / wd * math.sin(wd * t))


def reset(spp, scale, exposure_film=1.0, transparent=False):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'
    c = s.cycles; c.device = 'CPU'; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .04; c.adaptive_min_samples = 12; c.use_denoising = True
    c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    c.max_bounces = 16; c.transmission_bounces = 14; c.glossy_bounces = 6; c.diffuse_bounces = 3; c.transparent_max_bounces = 24
    c.caustics_reflective = False; c.caustics_refractive = False; c.sample_clamp_indirect = 8; c.blur_glossy = .3
    r = s.render; r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, scale; r.fps = FPS; r.film_transparent = transparent
    r.use_persistent_data = True; r.use_motion_blur = True; r.motion_blur_shutter = .2
    s.view_settings.view_transform = 'Standard'; im = r.image_settings
    im.file_format = 'OPEN_EXR'; im.color_mode = 'RGBA'; im.color_depth = '16'; im.exr_codec = 'DWAA'
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[1].default_value = 0
    return s


def link(o): bpy.context.scene.collection.objects.link(o); return o
def mat(name, **kw):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    for k, v in kw.items():
        i = b.inputs[k.replace('_', ' ')]; i.default_value = (*v, 1) if isinstance(v, tuple) and len(v) == 3 and i.type == 'RGBA' else v
    return m
def emit(name, col, power):
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree; n.nodes.clear(); e = n.nodes.new('ShaderNodeEmission'); o = n.nodes.new('ShaderNodeOutputMaterial')
    e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = power; n.links.new(e.outputs[0], o.inputs[0]); m['e'] = e.name; return m
def glass(name, col=(1, 1, 1), ior=1.46, rough=0., shadow=.92):
    """glass whose shadow rays pass through, so a filament inside lights the room without caustic noise"""
    m = mat(name, Base_Color=col, Transmission_Weight=1., Roughness=rough, IOR=ior); n = m.node_tree; b = n.nodes['Principled BSDF']; o = n.nodes['Material Output']
    lp, tr, mx = n.nodes.new('ShaderNodeLightPath'), n.nodes.new('ShaderNodeBsdfTransparent'), n.nodes.new('ShaderNodeMixShader')
    tr.inputs[0].default_value = (*[c * shadow for c in col], 1); n.links.new(lp.outputs['Is Shadow Ray'], mx.inputs[0]); n.links.new(b.outputs[0], mx.inputs[1]); n.links.new(tr.outputs[0], mx.inputs[2]); n.links.new(mx.outputs[0], o.inputs[0]); return m


def mesh(name, v, f, m=None, smooth_=True, normals=None):
    me = bpy.data.meshes.new(name); me.from_pydata(np.asarray(v).tolist(), [], np.asarray(f).tolist()); me.update()
    if smooth_: me.shade_smooth()
    if normals is not None: me.normals_split_custom_set_from_vertices(np.asarray(normals).tolist())
    o = link(bpy.data.objects.new(name, me))
    if m: me.materials.append(m)
    return o
def P3(x, y, z=0.): return ((x - G.W / 2) * U, z * U, (G.H - y) * U)            # logo (y down) -> world, facing -Y
def slab(name, poly, depth, m, bevel=.35, res=3):
    """flat-faced extrusion of a logo outline with a hairline bevel; front face at y = -depth/2 (logo units)"""
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = (depth / 2 - bevel) * U; c.bevel_depth = bevel * U; c.bevel_resolution = res; c.offset = -bevel * U
    for ring in [poly.exterior, *poly.interiors]:
        p = np.array(ring.coords)[:-1]; s = c.splines.new('POLY'); s.points.add(len(p) - 1); s.use_cyclic_u = True
        s.points.foreach_set('co', np.stack([(p[:, 0] - G.W / 2) * U, (G.H / 2 - p[:, 1]) * U, 0 * p[:, 0], 0 * p[:, 0] + 1], 1).ravel())
    c.materials.append(m); o = link(bpy.data.objects.new(name, c)); o.rotation_euler = (math.pi / 2, 0, 0); return o
def ball(name, c, r, m, seg_=96):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg_, ring_count=seg_ // 2, radius=r, location=c); o = bpy.context.object; o.name = name; o.data.shade_smooth(); o.data.materials.append(m); return o
def wire(name, pts, r, m, res=6):
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = res; c.use_fill_caps = True
    s = c.splines.new('POLY'); s.points.add(len(pts) - 1)
    for i, p in enumerate(pts): s.points[i].co = (*p, 1)
    c.materials.append(m); return link(bpy.data.objects.new(name, c))
def area(name, loc, look, size, power, col=(1, 1, 1), sy=None, cam=False):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = power; l.color = col; l.size = size
    if sy: l.shape = 'RECTANGLE'; l.size_y = sy
    o = link(bpy.data.objects.new(name, l)); o.location = loc; o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = cam; return o
def camera(lens=50, sensor=36):
    c = bpy.data.cameras.new('cam'); c.lens = lens; c.sensor_width = sensor; c.sensor_fit = 'VERTICAL'; c.sensor_height = sensor; c.clip_end = 500
    o = link(bpy.data.objects.new('cam', c)); bpy.context.scene.camera = o; o.rotation_mode = 'QUATERNION'; return o
def aim(cam, loc, look, roll=0.):
    q = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y'); cam.location = loc; cam.rotation_quaternion = q @ Matrix.Rotation(roll, 4, 'Z').to_quaternion()
def key(o, path, f): o.keyframe_insert(path, frame=f)
def bake(fn, f0, f1):
    """evaluate fn(t) every frame (plus one either side, so motion blur has neighbours) and key what it returns"""
    for f in range(f0 - 1, f1 + 2):
        for o, path in fn(f / FPS): key(o, path, f)
    for a in bpy.data.actions:
        for layer in a.layers:
            for st in layer.strips:
                for bag in st.channelbags:
                    for fc in bag.fcurves:
                        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
def world_softboxes(boxes, base=(0, 0, 0)):
    """environment made of rectangular softboxes: [(azimuth, elevation, half-w, half-h, colour, power, softness)], degrees; azimuth 0 = behind camera"""
    h, w = 512, 1024; az = (np.arange(w) + .5) / w * 360 - 180; el = 90 - (np.arange(h) + .5) / h * 180; A, E = np.meshgrid(az, el); im = np.zeros((h, w, 3)) + base
    for a, e, hw, hh, col, p, sft in boxes:
        d = np.maximum(np.abs((A - a + 180) % 360 - 180) - hw, np.abs(E - e) - hh); im += np.clip(.5 - d / sft, 0, 1)[..., None] * np.array(col) * p
    return world_image(im)
def world_image(im, rot=0.):
    h, w = im.shape[:2]; px = np.ones((h, w, 4), np.float32); px[..., :3] = im[::-1]
    i = bpy.data.images.new('env', w, h, float_buffer=True); i.colorspace_settings.name = 'Non-Color'; i.pixels.foreach_set(px.ravel()); i.pack()
    n = bpy.context.scene.world.node_tree; t = n.nodes.new('ShaderNodeTexEnvironment'); t.image = i; mp = n.nodes.new('ShaderNodeMapping'); tc = n.nodes.new('ShaderNodeTexCoord')
    n.links.new(tc.outputs['Generated'], mp.inputs[0]); n.links.new(mp.outputs[0], t.inputs[0]); n.links.new(t.outputs[0], n.nodes['Background'].inputs[0]); n.nodes['Background'].inputs[1].default_value = 1
    mp.inputs['Rotation'].default_value = (0, 0, math.radians(90 + rot)); return mp


# ---------------------------------------------------------------- LENS  9.5 - 10.5 s : giant extruded wordmark sliding behind the mark in clear glass
def text(body, size, extrude, bevel, m, font=None):
    c = bpy.data.curves.new('txt', 'FONT'); c.body = body; c.size = size; c.extrude = extrude; c.bevel_depth = bevel; c.bevel_resolution = 3; c.resolution_u = 24; c.align_x = 'LEFT'; c.space_character = .97
    c.font = bpy.data.fonts.load(font or FONT); c.materials.append(m); o = link(bpy.data.objects.new('txt', c)); o.rotation_euler = (math.pi / 2, 0, 0); return o
# ---------------------------------------------------------------- STAGE 14 - 16 s : a set, a crowd, and STRIKE
def capsule_poly(r, half, n=48):
    a = np.linspace(-math.pi / 2, math.pi / 2, n); R_ = np.stack([half + r * np.cos(a), r * np.sin(a)], 1); return np.concatenate([R_, -R_])
def extrude(name, pts, z0, z1, m, bevel=.03, axis='z'):
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = (z1 - z0) / 2 - bevel; c.bevel_depth = bevel; c.bevel_resolution = 4; c.offset = -bevel
    s = c.splines.new('POLY'); s.points.add(len(pts) - 1); s.use_cyclic_u = True; s.points.foreach_set('co', np.stack([pts[:, 0], pts[:, 1], 0 * pts[:, 0], 0 * pts[:, 0] + 1], 1).ravel()); c.materials.append(m)
    o = link(bpy.data.objects.new(name, c)); o.location.z = (z0 + z1) / 2; return o
def box(name, size, m, bevel=.03):
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.name = name; o.scale = size; bpy.ops.object.transform_apply(scale=True); md = o.modifiers.new('b', 'BEVEL'); md.width = bevel; md.segments = 4; o.data.shade_smooth(); o.data.materials.append(m); return o
def join(objs, name):
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in objs]; bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.convert(target='MESH'); bpy.ops.object.join() if len(objs) > 1 else None; o = bpy.context.object; o.name = name; return o
def truss(name, p, q, w, m, r=.026, bays=8):
    p, q = np.array(p, float), np.array(q, float); d = (q - p) / np.linalg.norm(q - p); u = np.array([0, 1, 0.]); v = np.cross(d, u); cs = [(a * u + b * v) * w / 2 for a, b in ((1, 1), (1, -1), (-1, -1), (-1, 1))]; o = [wire(name, [p + c, q + c], r, m, 4) for c in cs]
    for i in range(bays):
        a, b = p + (q - p) * i / bays, p + (q - p) * (i + 1) / bays
        for j in range(4): x, y = (cs[j], cs[(j + 1) % 4]) if i % 2 else (cs[(j + 1) % 4], cs[j]); o.append(wire(name, [a + x, b + y], r * .55, m, 3))
    return join(o, name)


def stage(f0, f1):
    s = bpy.context.scene; s.cycles.max_bounces = 6; rg = np.random.default_rng(4)
    sat = lambda n, c, r=.42, **k: mat(n, Base_Color=c, Roughness=r, Specular_IOR_Level=.45, **k)
    vio, cre, blu, ink, lil = mat('violet', Base_Color=tuple(c * 1.1 for c in VIOLET), Roughness=.55, Specular_IOR_Level=.12), sat('cream', tuple(c * .95 for c in CREAM)), sat('blue', BLUE, .34), sat('ink', (.012, .009, .02), .4), sat('lilac', hexlin('B7A5F5'))
    glow = emit('strip', BLUE, 1.15); scr = emit('screen', VIOLET, 1.0); ldot = emit('ldot', BLUE, 1.25); logo = emit('logo', CREAM, 1.0); lens_ = emit('lens', (1, .97, .9), 1.6)
    parts = []                                                     # (object, rest location, pop time, kind)
    def part(o, t0, kind='drop'): o.rotation_mode = 'XYZ'; parts.append([o, o.location.copy(), t0, kind, o.rotation_euler.copy()]); return o
    ry_ = lambda p: np.stack([p[:, 1], p[:, 0]], 1)
    base = join([extrude('b0', ry_(capsule_poly(2.02, 1.35)), -.52, -.12, vio, .06), extrude('b1', ry_(capsule_poly(1.93, 1.35)), -.12, -.05, glow, .01), extrude('b2', ry_(capsule_poly(1.98, 1.35)), -.05, 0, vio, .02)], 'base'); part(base, 14.0, 'base')
    deck = join([extrude('d0', capsule_poly(.62, 1.02), 0, .30, cre, .035), extrude('d1', capsule_poly(.63, 1.02), .05, .085, glow, .004)], 'deck'); deck.location += Vector((0, 1.62, 0)); part(deck, 14.05)
    # LED wall: ink frame, flat Electric Blue picture, the mark in cream
    fr = box('frame', (2.86, .13, 1.62), ink, .05); fr.location = (0, 1.98, 1.42); sc = box('pic', (2.70, .02, 1.46), scr, .004); sc.location = (0, 1.905, 1.42); L = []
    kk = 2.02 / G.W
    for rings in [G.outline(v) for v in G.PARTS.values()] + [G.dot(i) for i in range(3)]:
        p = np.array(rings.exterior.coords)[:-1]; q = np.stack([(p[:, 0] - G.W / 2) * kk, (G.H / 2 - p[:, 1]) * kk], 1); o = extrude('l', q, -.004, .004, ldot if len(L) > 3 else logo, .0005); o.rotation_euler = (math.pi / 2, 0, 0); o.location = (0, 1.888, 1.42); L.append(o)
    wall_ = join([fr, sc] + L, 'led'); wall_.location; part(wall_, 14.12)
    tl = truss('legL', (-1.72, 1.98, 0), (-1.72, 1.98, 2.92), .2, cre, bays=11); part(tl, 14.10); tr = truss('legR', (1.72, 1.98, 0), (1.72, 1.98, 2.92), .2, cre, bays=11); part(tr, 14.14); tt = truss('top', (-1.86, 1.98, 2.92), (1.86, 1.98, 2.92), .2, cre, bays=14); part(tt, 14.06)
    heads = []
    for i in range(6):
        x = -1.42 + i * .568; c0 = extrude('hb', capsule_poly(.105, .10), -.07, .07, ink, .02); c0.rotation_euler = (0, math.pi / 2, math.pi / 2); c0.location = (x, 1.86, 2.60); y = box('yoke', (.20, .12, .09), ink, .02); y.location = (x, 1.90, 2.77)
        le = extrude('le', capsule_poly(.085, 0.0001), -.01, .01, lens_, .002); le.rotation_euler = (math.radians(68), 0, 0); le.location = (x, 1.775, 2.52); h_ = ball('hd', (x, 1.86, 2.585), .125, ink, 32); bpy.data.objects.remove(c0); o = join([h_, y, le], f'head{i}'); heads.append(part(o, 14.24 + i * .02))
    for sx in (-1, 1):
        b = []
        for j in range(6): o = box('la', (.34, .26, .135), ink, .018); o.location = (sx * 2.02, 1.72 - .012 * j * j, 2.62 - j * .150); o.rotation_euler = (math.radians(-2.4 * j), 0, 0); b.append(o)
        b += [wire('rig', [(sx * 2.02, 1.80, 2.92), (sx * 2.02, 1.72, 2.68)], .02, cre, 3), wire('arm', [(sx * 1.8, 1.98, 2.92), (sx * 2.06, 1.80, 2.92)], .035, cre, 3)]; part(join(b, f'pa{sx}'), 14.2)
        sb = [box('sub', (.40, .34, .30), ink, .03) for _ in range(2)]; [setattr(o, 'location', (sx * 1.66, 1.18, .15 + .31 * j)) for j, o in enumerate(sb)]; part(join(sb, f'sub{sx}'), 14.16)
    who = extrude('body', capsule_poly(.115, .11), -.10, .10, cre, .05); who.rotation_euler = (math.pi / 2, math.pi / 2, 0); who.location = (.62, 1.45, .55); hd = ball('head', (.62, 1.45, .93), .115, blu, 48); spk = part(join([who, hd], 'speaker'), 14.3)
    # the crowd: brand dots, packed in rows that face the stage
    crowd = []; r = .148
    for iy in range(14):
        for ix in range(-7, 8):
            x, y = (ix + .5 * (iy % 2)) * r * 2.16, .62 - iy * r * 1.95; yc = max(0, -(y + 1.35)); 
            if x * x + yc * yc > 1.70 ** 2 or abs(x) > 1.72 or y < -2.95: continue
            k = rg.choice(5, p=[.34, .26, .22, .12, .06]); o = ball('c', (x + rg.normal(0, .010), y + rg.normal(0, .010), r), r * rg.uniform(.94, 1.03), [blu, blu, cre, lil, lil][k], 40); crowd.append(part(o, 14.10 + .24 * rg.random() + .012 * iy, 'ball'))
    root = link(bpy.data.objects.new('root', None)); root.rotation_mode = 'XYZ'
    for p in parts: p[0].parent = root
    v = [(rg.normal(0, 1.5), rg.normal(0, .8), rg.uniform(7, 13.5), rg.normal(0, 5, 3)) for _ in parts]
    for i, p in enumerate(parts):
        if p[3] == 'base': v[i] = (.3, 0, 1.2, np.array([.55, .35, .2]))
        elif p[3] == 'drop': v[i] = (rg.normal(0, .9) + p[1][0] * .5, rg.normal(0, .5), rg.uniform(3.2, 6.0), rg.normal(0, 2.6, 3))
    world_softboxes([(-55, 38, 26, 24, (1, 1, 1), 2.0, 8), (68, 24, 9, 44, (1, 1, 1), 1.8, 5), (175, 45, 60, 10, (1, 1, 1), 1.0, 8)], base=(.25, .26, .30))
    n = s.world.node_tree; bgc = n.nodes.new('ShaderNodeBackground'); lp = n.nodes.new('ShaderNodeLightPath'); mx = n.nodes.new('ShaderNodeMixShader'); w_o = next(q for q in n.nodes if q.type == 'OUTPUT_WORLD')     # the camera sees flat brand colour, the set sees the softboxes
    n.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); n.links.new(n.nodes['Background'].outputs[0], mx.inputs[1]); n.links.new(bgc.outputs[0], mx.inputs[2]); n.links.new(mx.outputs[0], w_o.inputs[0])
    PRE.append(lambda f: setattr(bgc.inputs[0], 'default_value', (*(CREAM if f < 450 else BLUE), 1)))
    area('key', (-5.5, -5.0, 9.5), (0, 0, .4), 2.4, 660); area('rim', (6, 6, 5), (0, 1, 1), 3, 200); cam = camera(62); inv = [(-1.01, 1.88, 1.42 - kk * G.H / 2), (1.01, 1.88, 1.42 - kk * G.H / 2), (1.01, 1.88, 1.42 + kk * G.H / 2), (-1.01, 1.88, 1.42 + kk * G.H / 2)]
    beat = lambda t: max(0, math.sin(((t * 2) % 1) * math.pi)) * math.exp(-((t * 2) % 1) * 1.2)
    LG, SG, LN, GL, LD = [m.node_tree.nodes[m['e']] for m in (logo, scr, lens_, glow, ldot)]
    def fn(t):
        out = []; K = t - 15.5; cut = t >= 15.0
        az = lerp(58, 20, 1 - (1 - seg(t, 14, 14.72)) ** 3) if not cut else lerp(17, 12, outq_(seg(t, 15, 15.5))) + 16 * max(0, K); el = 27 if not cut else 22
        d = lerp(19.2, 17.6, smooth(seg(t, 14, 15))) if not cut else lerp(16.6, 15.6, outq_(seg(t, 15, 15.4))); look = Vector((0, .0, .62)) if not cut else Vector((.12, .35, .80)); a, e = 0., math.radians(el)
        aim(cam, look + Vector((0, -d * math.cos(e), d * math.sin(e))), look); root.rotation_euler = (0, 0, -math.radians(az)); out += [(cam, 'location'), (cam, 'rotation_quaternion'), (root, 'rotation_euler')]
        for i, (o, p0, t0, kind, r0) in enumerate(parts):
            if K <= 0:
                u = t - t0; o.rotation_euler = r0
                if kind == 'base': g = spring(u + .03, 2.3, .5); o.scale = (max(.001, g),) * 3; o.location = p0
                elif kind == 'drop': g = spring(u, 2.7, .5); h = 1 - min(1, max(0, u) / .2) ** 2; o.location = p0 if o.name != 'top' else p0 + Vector((0, 0, 7 * h)); o.scale = (max(.001, g),) * 3 if o.name != 'top' else (1, 1, 1)
                else:
                    T = .30; hh = 8.6 * (1 - (max(0, u) / T) ** 2) if u < T else .34 * max(0, 4 * ((u - T) / .2) * (1 - (u - T) / .2)) if u < T + .2 else 0.; hop = .20 * beat(t + .02 * math.sin(i)) * (t > 14.75) * (.6 + .4 * math.sin(i * 7)); o.location = p0 + Vector((0, 0, max(0, hh) + max(0, hop))); o.scale = (1, 1, 1)
                if cut and t > 15.40: q = .012 * seg(t, 15.40, 15.5); o.location = o.location + Vector((q * math.sin(i * 9 + t * 260), 0, q * math.cos(i * 5 + t * 300)))
            else:
                vx, vy, vz, w = v[i]; o.scale = (1, 1, 1); o.location = p0 + Vector((vx * K, vy * K, vz * K - 27 * K * K)); o.rotation_euler = [r0[j] + w[j] * K for j in range(3)]
            out += [(o, 'location'), (o, 'scale'), (o, 'rotation_euler')]
        dead = seg(t, 15.38, 15.42); LG.inputs[0].default_value = (*[lerp(a_, .30, dead) for a_ in CREAM], 1); SG.inputs[0].default_value = (*[lerp(a_, .035, dead) for a_ in VIOLET], 1); LN.inputs[1].default_value = lerp(1.6, .04, dead); GL.inputs[1].default_value = lerp(1.15, .05, dead)
        LD.inputs[0].default_value = (*[lerp(a_, .22, dead) for a_ in BLUE], 1); out += [(LD.inputs[0], 'default_value'), (LG.inputs[0], 'default_value'), (SG.inputs[0], 'default_value'), (LN.inputs[1], 'default_value'), (GL.inputs[1], 'default_value')]; return out
    bake(fn, f0, f1)
    from bpy_extras.object_utils import world_to_camera_view as w2c
    tr = {}
    for f in range(f0, f1 + 1):
        s.frame_set(f); q = [w2c(s, cam, root.matrix_world @ Vector(p)) for p in inv]; xs, ys = [a.x * 1080 for a in q], [(1 - a.y) * 1920 for a in q]; tr[f] = [min(xs), min(ys), max(xs), max(ys)]
    TRACK.update(tr)
outq_ = lambda x: 1 - (1 - x) ** 4
TRACK = {}


SHOTS = {'stage': (stage, 420, 479, 48)}
CLEAR = ()
if __name__ == '__main__':
    a = sys.argv[1:]; opt = {k: int(a[a.index(k) + 1]) for k in ('--spp', '--scale', '--step') if k in a}
    pos = [x for i, x in enumerate(a) if not x.startswith('--') and (i == 0 or not a[i - 1].startswith('--'))]; shot, out = pos[:2]; fn, f0, f1, spp = SHOTS[shot]
    if len(pos) > 2: f0, f1 = int(pos[2]), int(pos[3])
    os.makedirs(out, exist_ok=True); s = reset(opt.get('--spp', spp), opt.get('--scale', 100), transparent=shot in CLEAR); fn(f0, f1); print('built', flush=True)
    if TRACK and f1 - f0 > 40: json.dump(TRACK, open(os.path.join(out, 'track.json'), 'w'))
    for f in range(f0, f1 + 1, opt.get('--step', 1)):
        p = os.path.join(out, f'{f:04d}.exr')
        if os.path.exists(p): continue
        t = time.time(); s.frame_set(f); [p_(f) for p_ in PRE]; s.render.filepath = p + '.tmp.exr'; bpy.ops.render.render(write_still=True); os.replace(p + '.tmp.exr', p); print(shot, f, f'{time.time() - t:.1f}s', flush=True)

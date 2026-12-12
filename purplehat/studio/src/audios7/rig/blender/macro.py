"""REEL-RIG macro product shots for "The Rig" (Blender 5.2, EEVEE, HDRI, PBR, haze, real motion blur).

One shot per chapter, each a pure function of the frame (keys written every frame), 25 fps,
100 BPM -> one beat = 15 frames, so the woofer pumps on the score's kicks.

  blender -b -P macro.py -- --shots sound,light,led,stage --out DIR [--still 45] [--res 1920]
                            [--samples 32] [--frames 90]

Square frames (RES x RES) so one render serves both the 16:9 and the 9:16 cut (centre crops).
Writes JPEG only (disk discipline). Never run outside tools/run-locked.mjs --lock=render.
"""
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

ARGV = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def arg(k, d=None):
    return ARGV[ARGV.index(k) + 1] if k in ARGV else d


SHOTS = arg("--shots", "light").split(",")
OUT = arg("--out", "/tmp/reel-rig")
STILL = arg("--still")
RES = int(arg("--res", 1920))
SAMPLES = int(arg("--samples", 32))
FRAMES = int(arg("--frames", 90))
FPS, BEAT = 25, 15
HDRI = "/Users/akash/CTX/Websites/Audios7/render/assets/hdri/studio_small_08_4k.hdr"
FILM = "/Users/akash/CTX/Websites/Audios7/site/public/one-night/film/stills/"
GREEN = (0.242, 0.515, 0.06)  # #87BE45 in linear


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def ease_io(t):  # quintic, for slow luxury camera moves
    t = min(1.0, max(0.0, t))
    return t * t * t * (t * (6 * t - 15) + 10)


def lerp(a, b, t):
    return a + (b - a) * t


def vlerp(a, b, t):
    return Vector(a).lerp(Vector(b), t)


# ── scene ───────────────────────────────────────────────────────────────────

def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x = sc.render.resolution_y = RES
    sc.render.resolution_percentage = 100
    sc.render.fps = FPS
    e = sc.eevee
    for k, v in (("taa_render_samples", SAMPLES), ("use_raytracing", True), ("use_shadows", True),
                 ("volumetric_tile_size", "4"), ("volumetric_samples", 96), ("volumetric_start", 0.02),
                 ("volumetric_end", 40.0), ("volumetric_sample_distribution", 0.85),
                 ("use_volumetric_shadows", False), ("shadow_ray_count", 1), ("shadow_step_count", 6),
                 ("shadow_resolution_scale", 0.5), ("motion_blur_steps", 2), ("ray_tracing_method", "SCREEN")):
        if hasattr(e, k):
            try:
                setattr(e, k, v)
            except Exception as ex:
                print("eevee skip", k, ex)
    r = sc.render
    for k, v in (("use_motion_blur", True), ("motion_blur_shutter", 0.5), ("use_lock_interface", True)):
        if hasattr(r, k):
            setattr(r, k, v)
    if hasattr(e, "use_motion_blur"):
        e.use_motion_blur = True
        e.motion_blur_shutter = 0.5
    sc.view_settings.view_transform = "AgX"
    for look in ("AgX - Medium High Contrast", "Medium High Contrast"):
        try:
            sc.view_settings.look = look
            break
        except Exception:
            pass
    try:
        r.image_settings.media_type = "IMAGE"
    except Exception:
        pass
    r.image_settings.file_format = "JPEG"
    r.image_settings.quality = 93
    # World: HDRI only in reflections; the camera sees a near-black void (product-film limbo).
    w = bpy.data.worlds.new("limbo")
    sc.world = w
    w.use_nodes = True
    n, l = w.node_tree.nodes, w.node_tree.links
    bg = n["Background"]
    env = n.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(HDRI)
    tc = n.new("ShaderNodeTexCoord")
    mp = n.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0, 0, math.radians(120))
    l.new(tc.outputs["Generated"], mp.inputs["Vector"])
    l.new(mp.outputs["Vector"], env.inputs["Vector"])
    lp = n.new("ShaderNodeLightPath")
    mix = n.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs[7].default_value = (0.0016, 0.0017, 0.0019, 1)
    l.new(lp.outputs["Is Camera Ray"], mix.inputs[0])
    l.new(env.outputs["Color"], mix.inputs[6])
    l.new(mix.outputs[2], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 0.22
    return sc


def mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, m.node_tree.nodes, m.node_tree.links


def bump_noise(n, l, b, scale, strength, dist=0.002, stretch=None):
    tc = n.new("ShaderNodeTexCoord")
    nz = n.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = 8
    if stretch:
        mp = n.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = stretch
        l.new(tc.outputs["Object"], mp.inputs["Vector"])
        l.new(mp.outputs["Vector"], nz.inputs["Vector"])
    else:
        l.new(tc.outputs["Object"], nz.inputs["Vector"])
    bp = n.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = strength
    bp.inputs["Distance"].default_value = dist
    l.new(nz.outputs["Fac"], bp.inputs["Height"])
    l.new(bp.outputs["Normal"], b.inputs["Normal"])
    return nz


def paint(name, col=(0.016, 0.016, 0.018), rough=0.46, coat=0.3):
    """Textured black powder coat with a thin clear coat: reads as a premium road case / fixture shell."""
    m, n, l = mat(name)
    b = n["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = 0.22
    bump_noise(n, l, b, 900.0, 0.12)
    return m


def alu(name, rough=0.24, brushed=True):
    m, n, l = mat(name)
    b = n["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.86, 0.87, 0.88, 1)
    b.inputs["Metallic"].default_value = 1.0
    nz = bump_noise(n, l, b, 60.0, 0.06, 0.001, stretch=(1.0, 40.0, 40.0) if brushed else None)
    mr = n.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = rough * 0.7
    mr.inputs["To Max"].default_value = rough * 1.35
    l.new(nz.outputs["Fac"], mr.inputs["Value"])
    l.new(mr.outputs["Result"], b.inputs["Roughness"])
    return m


def simple(name, col, rough=0.5, metal=0.0, emit=None, strength=0.0):
    m, n, l = mat(name)
    b = n["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = strength
    return m


def lens_mat(name, strength):
    """Fresnel lens: emissive disc with concentric rings and a hot centre. Strength keyed per frame."""
    m, n, l = mat(name)
    b = n["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.02, 0.02, 0.022, 1)
    b.inputs["Roughness"].default_value = 0.06
    b.inputs["Coat Weight"].default_value = 1.0
    tc = n.new("ShaderNodeTexCoord")
    ln = n.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"
    l.new(tc.outputs["Object"], ln.inputs[0])
    wave = n.new("ShaderNodeTexWave"); wave.wave_type = "RINGS"
    wave.inputs["Scale"].default_value = 9.0
    wave.inputs["Distortion"].default_value = 0.0
    l.new(tc.outputs["Object"], wave.inputs["Vector"])
    hot = n.new("ShaderNodeMapRange")  # bright centre falling to the rim
    hot.inputs["From Min"].default_value = 0.0
    hot.inputs["From Max"].default_value = 0.13
    hot.inputs["To Min"].default_value = 1.6
    hot.inputs["To Max"].default_value = 0.25
    l.new(ln.outputs["Value"], hot.inputs["Value"])
    rings = n.new("ShaderNodeMapRange")
    rings.inputs["To Min"].default_value = 0.55
    rings.inputs["To Max"].default_value = 1.0
    l.new(wave.outputs["Fac"], rings.inputs["Value"])
    mul = n.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
    l.new(hot.outputs["Result"], mul.inputs[0]); l.new(rings.outputs["Result"], mul.inputs[1])
    st = n.new("ShaderNodeMath"); st.operation = "MULTIPLY"; st.name = "strength"
    st.inputs[1].default_value = strength
    l.new(mul.outputs[0], st.inputs[0])
    l.new(st.outputs[0], b.inputs["Emission Strength"])
    b.inputs["Emission Color"].default_value = (1.0, 0.97, 0.93, 1)
    return m


def led_pixel_mat(name, image, n_px, strength=4.0):
    """SMD LED face: each pixel a dark package with R, G, B dies lit from the image sampled at the
    pixel centre, separated by a black louvred mask. Macro reads as real diodes; distance reads as the picture."""
    m, n, l = mat(name)
    b = n["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.35
    tc = n.new("ShaderNodeTexCoord")
    sc_ = n.new("ShaderNodeVectorMath"); sc_.operation = "MULTIPLY"
    sc_.inputs[1].default_value = (n_px[0], n_px[1], 1)
    l.new(tc.outputs["UV"], sc_.inputs[0])
    fl = n.new("ShaderNodeVectorMath"); fl.operation = "FLOOR"
    l.new(sc_.outputs[0], fl.inputs[0])
    fr = n.new("ShaderNodeVectorMath"); fr.operation = "FRACTION"
    l.new(sc_.outputs[0], fr.inputs[0])
    ctr = n.new("ShaderNodeVectorMath"); ctr.operation = "MULTIPLY_ADD"
    ctr.inputs[1].default_value = (1.0 / n_px[0], 1.0 / n_px[1], 1)
    ctr.inputs[2].default_value = (0.5 / n_px[0], 0.5 / n_px[1], 0)
    l.new(fl.outputs[0], ctr.inputs[0])
    img = n.new("ShaderNodeTexImage")
    img.image = bpy.data.images.load(image)
    img.interpolation = "Closest"
    l.new(ctr.outputs[0], img.inputs["Vector"])
    sepc = n.new("ShaderNodeSeparateColor")
    l.new(img.outputs["Color"], sepc.inputs[0])

    def dot(cx, cy, r0, r1):
        d = n.new("ShaderNodeVectorMath"); d.operation = "DISTANCE"
        d.inputs[1].default_value = (cx, cy, 0)
        l.new(fr.outputs[0], d.inputs[0])
        mr = n.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value = r0
        mr.inputs["From Max"].default_value = r1
        mr.inputs["To Min"].default_value = 1.0
        mr.inputs["To Max"].default_value = 0.0
        l.new(d.outputs["Value"], mr.inputs["Value"])
        return mr

    comb = n.new("ShaderNodeCombineColor")
    for i, (cx, cy) in enumerate(((0.40, 0.56), (0.60, 0.56), (0.50, 0.40))):
        mk = dot(cx, cy, 0.05, 0.12)
        mu = n.new("ShaderNodeMath"); mu.operation = "MULTIPLY"
        l.new(sepc.outputs[i], mu.inputs[0]); l.new(mk.outputs["Result"], mu.inputs[1])
        l.new(mu.outputs[0], comb.inputs[i])
    pk = dot(0.5, 0.5, 0.20, 0.23)  # the package: grey epoxy square-ish, black mask around it
    glow = n.new("ShaderNodeVectorMath"); glow.operation = "SCALE"
    l.new(img.outputs["Color"], glow.inputs[0]); l.new(pk.outputs["Result"], glow.inputs["Scale"])
    g2 = n.new("ShaderNodeVectorMath"); g2.operation = "MULTIPLY_ADD"
    g2.inputs[1].default_value = (0.14, 0.14, 0.14)
    l.new(glow.outputs[0], g2.inputs[0]); l.new(comb.outputs[0], g2.inputs[2])
    l.new(g2.outputs[0], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = strength * 7.0
    mixc = n.new("ShaderNodeMix"); mixc.data_type = "RGBA"
    mixc.inputs[6].default_value = (0.003, 0.003, 0.0035, 1)
    mixc.inputs[7].default_value = (0.07, 0.07, 0.075, 1)
    l.new(pk.outputs["Result"], mixc.inputs[0])
    l.new(mixc.outputs[2], b.inputs["Base Color"])
    bp = n.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.6
    bp.inputs["Distance"].default_value = 0.0004
    l.new(pk.outputs["Result"], bp.inputs["Height"])
    l.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def haze(center, size, density=0.03):
    m, n, l = mat("haze")
    n.remove(n["Principled BSDF"])
    vol = n.new("ShaderNodeVolumePrincipled")
    vol.inputs["Anisotropy"].default_value = 0.6
    vol.inputs["Color"].default_value = (0.9, 0.92, 0.95, 1)
    tc = n.new("ShaderNodeTexCoord")
    nz = n.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.35; nz.inputs["Detail"].default_value = 3
    l.new(tc.outputs["Object"], nz.inputs["Vector"])
    mr = n.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = density * 0.35
    mr.inputs["To Max"].default_value = density * 1.6
    l.new(nz.outputs["Fac"], mr.inputs["Value"])
    l.new(mr.outputs["Result"], vol.inputs["Density"])
    l.new(vol.outputs[0], n["Material Output"].inputs["Volume"])
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(center) @ Matrix.Diagonal((*size, 1)))
    return obj_from("haze", bm, m, smooth=False)


# ── geometry helpers ────────────────────────────────────────────────────────

def obj_from(name, bm, material=None, smooth=True, bevel=0.0, seg=3):
    me = bpy.data.meshes.new(name)
    for f in bm.faces:
        f.smooth = smooth
    bm.to_mesh(me)
    bm.free()
    if material:
        me.materials.append(material)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    if bevel:
        bv = o.modifiers.new("bevel", "BEVEL")
        bv.width = bevel
        bv.segments = seg
        bv.limit_method = "ANGLE"
        bv.harden_normals = True
    return o


def lathe(bm, prof, seg=96, mtx=Matrix.Identity(4), cap=False):
    """Revolve a (radius, z) profile about local Z into bm, transformed by mtx."""
    rings = []
    for r, z in prof:
        ring = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            ring.append(bm.verts.new(mtx @ Vector((r * math.cos(a), r * math.sin(a), z))))
        rings.append(ring)
    for a_, b_ in zip(rings, rings[1:]):
        for i in range(seg):
            j = (i + 1) % seg
            bm.faces.new((a_[i], a_[j], b_[j], b_[i]))
    if cap:
        bm.faces.new(rings[-1][::-1])
    return bm


def rounded_profile(r, z0, z1, rr, steps=6):
    """Cylinder side profile with rounded front/back edges, from centre (r=0) to centre."""
    p = [(0.0, z0)]
    for i in range(steps + 1):
        a = math.pi / 2 * i / steps
        p.append((r - rr + rr * math.sin(a), z0 + rr - rr * math.cos(a)))
    for i in range(steps + 1):
        a = math.pi / 2 * i / steps
        p.append((r - rr + rr * math.cos(a), z1 - rr + rr * math.sin(a)))
    p.append((0.0, z1))
    return p


def tube(bm, p0, p1, r, sides=16):
    p0, p1 = Vector(p0), Vector(p1)
    d = (p1 - p0)
    L = d.length
    q = d.normalized().to_track_quat("Z", "Y").to_matrix().to_4x4()
    lathe(bm, [(r, 0.0), (r, L)], sides, Matrix.Translation(p0) @ q)


def rbox(name, size, loc, material, bevel=0.012, rot=(0, 0, 0), parent=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Diagonal((*size, 1)))
    o = obj_from(name, bm, material, smooth=False, bevel=bevel, seg=3)
    o.location = loc
    o.rotation_euler = rot
    if parent:
        o.parent = parent
    return o


def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    if parent:
        o.parent = parent
    return o


def truss_bm(length, w=0.4, bay=0.5, chord=0.025, diag=0.0095, segment=3.0, sides=16):
    """Box truss along +X with conical couplers, spigot pins and R-clips at every segment joint."""
    bm = bmesh.new()
    h = w / 2 - chord
    cs = [(-h, -h), (h, -h), (h, h), (-h, h)]
    for y, z in cs:
        tube(bm, (0, y, z), (length, y, z), chord, sides)
    nb = max(1, round(length / bay))
    st = length / nb
    for f in range(4):
        c0, c1 = cs[f], cs[(f + 1) % 4]
        for k in range(nb):
            a, b = (c0, c1) if k % 2 == 0 else (c1, c0)
            tube(bm, (k * st, *a), ((k + 1) * st, *b), diag, 10)
    segs = max(1, round(length / segment))
    rot_x = Matrix.Rotation(math.pi / 2, 4, "Y")
    for s in range(1, segs):
        x = s * length / segs
        for f in range(4):
            c0, c1 = cs[f], cs[(f + 1) % 4]
            tube(bm, (x - 0.07, *c0), (x - 0.07, *c1), diag * 1.2, 10)
            tube(bm, (x + 0.07, *c0), (x + 0.07, *c1), diag * 1.2, 10)
        for y, z in cs:  # male/female cones, pin across, R-clip ring
            prof = [(chord * 1.02, -0.07), (chord * 1.55, -0.035), (chord * 1.62, -0.004),
                    (chord * 1.62, 0.004), (chord * 1.55, 0.035), (chord * 1.02, 0.07)]
            lathe(bm, prof, 32, Matrix.Translation((x, y, z)) @ rot_x)
            out = 1 if y > 0 else -1
            tube(bm, (x, y - 0.06 * out * 0 - 0.05, z), (x, y + 0.05, z), 0.0065, 12)
            lathe(bm, [(0.0085, -0.003), (0.0085, 0.003)], 16,
                  Matrix.Translation((x, y + 0.05, z)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
            ring = [(0.012, -0.0015), (0.016, -0.0015), (0.016, 0.0015), (0.012, 0.0015), (0.012, -0.0015)]
            lathe(bm, ring, 24, Matrix.Translation((x + 0.012, y - 0.055, z)) @ Matrix.Rotation(math.pi / 2, 4, "Y"))
    return bm


def truss(name, p0, length, material):
    o = obj_from(name, truss_bm(length), material)
    o.location = p0
    return o


# ── the hero moving head ────────────────────────────────────────────────────

class Fixture:
    def __init__(self, name, mount, shell, trim, lens_strength=40.0, beam_energy=4000.0, deg=4.5,
                 detail=True, color=(1.0, 0.97, 0.94)):
        self.root = empty(name, mount)
        rbox(name + "_clamp", (0.06, 0.06, 0.07), (0, 0, 0.035), trim, 0.006, parent=self.root)
        rbox(name + "_base", (0.46, 0.36, 0.19), (0, 0, -0.095), shell, 0.03, parent=self.root)
        if detail:
            for i in range(9):  # vent slots on both long sides
                for sy in (-1, 1):
                    rbox(name + f"_vent{i}{sy}", (0.022, 0.004, 0.11), (-0.16 + i * 0.04, sy * 0.181, -0.095),
                         simple("vent", (0.002, 0.002, 0.002), 0.7), 0.0015, parent=self.root)
            rbox(name + "_lcd", (0.07, 0.004, 0.035), (0.13, -0.182, -0.07),
                 simple("lcd", (0.01, 0.01, 0.01), 0.1, emit=(0.55, 0.85, 0.35), strength=2.0), 0.002, parent=self.root)
        self.yoke = empty(name + "_yoke", (0, 0, -0.19), self.root)
        rbox(name + "_ytop", (0.44, 0.15, 0.045), (0, 0, -0.0225), shell, 0.015, parent=self.yoke)
        for sx in (-1, 1):
            rbox(name + f"_arm{sx}", (0.055, 0.15, 0.47), (sx * 0.2175, 0, -0.235), shell, 0.02, parent=self.yoke)
            hub = bmesh.new()
            lathe(hub, rounded_profile(0.045, -0.012, 0.012, 0.006), 48,
                  Matrix.Rotation(math.pi / 2, 4, "Y"), cap=False)
            o = obj_from(name + f"_hub{sx}", hub, trim)
            o.parent = self.yoke
            o.location = (sx * 0.248, 0, -0.42)
        self.head = empty(name + "_head", (0, 0, -0.42), self.yoke)
        bm = bmesh.new()
        lathe(bm, rounded_profile(0.165, -0.24, 0.20, 0.04, 8 if detail else 4), 96 if detail else 40)
        o = obj_from(name + "_body", bm, shell)
        o.parent = self.head  # front (z=-0.24) faces the beam direction (-Z of head)
        bz = bmesh.new()  # chrome-dark bezel ring
        lathe(bz, [(0.128, 0.0), (0.150, 0.0), (0.158, 0.008), (0.150, 0.016), (0.128, 0.012)], 96)
        o = obj_from(name + "_bezel", bz, trim)
        o.parent = self.head
        o.location = (0, 0, -0.255)
        o.rotation_euler = (math.pi, 0, 0)
        if detail:
            for i in range(7):  # cooling fins on the back cap
                fin = bmesh.new()
                lathe(fin, [(0.06, 0.0), (0.145, 0.0), (0.145, 0.004), (0.06, 0.004)], 64)
                o = obj_from(name + f"_fin{i}", fin, trim)
                o.parent = self.head
                o.location = (0, 0, 0.2 + i * 0.012)
        self.lens_m = lens_mat(name + "_lens", lens_strength)
        ld = bmesh.new()
        bmesh.ops.create_circle(ld, cap_ends=True, segments=96, radius=0.128)
        for f in ld.faces:
            f.normal_flip()
        o = obj_from(name + "_lensdisc", ld, self.lens_m)
        o.parent = self.head
        o.location = (0, 0, -0.247)
        L = bpy.data.lights.new(name + "_beam", "SPOT")
        L.energy = beam_energy
        L.spot_size = math.radians(deg)
        L.spot_blend = 0.18
        L.shadow_soft_size = 0.06
        L.color = color
        L.use_shadow = False
        L.volume_factor = 1.0
        self.light = bpy.data.objects.new(name + "_beam", L)
        bpy.context.scene.collection.objects.link(self.light)
        self.light.parent = self.head
        self.light.location = (0, 0, -0.26)

    def pose(self, f, pan, tilt, level):
        self.yoke.rotation_euler = (0, 0, pan)
        self.yoke.keyframe_insert("rotation_euler", frame=f)
        self.head.rotation_euler = (-tilt, 0, 0)
        self.head.keyframe_insert("rotation_euler", frame=f)
        e0 = self.light.data.get("e0", None) or self.light.data.energy
        self.light.data["e0"] = e0
        self.light.data.energy = e0 * level
        self.light.data.keyframe_insert("energy", frame=f)
        s = self.lens_m.node_tree.nodes["strength"].inputs[1]
        s0 = self.lens_m.get("s0", None) or s.default_value
        self.lens_m["s0"] = s0
        s.default_value = s0 * max(0.04, level)
        s.keyframe_insert("default_value", frame=f)


# ── cameras and lights ──────────────────────────────────────────────────────

def camera(lens=50.0, fstop=2.0):
    cd = bpy.data.cameras.new("cam")
    cd.lens = lens
    cd.sensor_width = 36
    cd.clip_start = 0.005
    cd.clip_end = 200
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = fstop
    cd.dof.aperture_blades = 9
    cd.dof.aperture_rotation = math.radians(10)
    o = bpy.data.objects.new("cam", cd)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.scene.camera = o
    return o


def key_cam(cam, f, loc, target, focus=None, roll=0.0, prev=[None]):
    cam.location = loc
    d = Vector(target) - Vector(loc)
    q = d.to_track_quat("-Z", "Y")
    eu = q.to_euler("XYZ", prev[0]) if prev[0] is not None else q.to_euler("XYZ")
    if roll:
        eu = (q @ Matrix.Rotation(roll, 3, "Z").to_quaternion()).to_euler("XYZ", eu)
    cam.rotation_euler = eu
    prev[0] = eu.copy()
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_euler", frame=f)
    cam.data.dof.focus_distance = focus if focus else d.length
    cam.data.dof.keyframe_insert("focus_distance", frame=f)


def area(name, loc, target, size, energy, color=(1, 1, 1), size_y=None, spread=180):
    L = bpy.data.lights.new(name, "AREA")
    L.shape = "RECTANGLE"
    L.size = size
    L.size_y = size_y or size
    L.energy = energy
    L.color = color
    if hasattr(L, "spread"):
        L.spread = math.radians(spread)
    o = bpy.data.objects.new(name, L)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    L.volume_factor = 0.0  # fill/rim lights must not light the haze: keeps the void black
    return o


def kicks_env(f, A=1.0, rise=1.2, fall=5.5):
    """Woofer push: sum over beats of a fast push and a slower return (frames)."""
    x = 0.0
    k = 0
    while k * BEAT <= f:
        t = f - k * BEAT
        x += A * (1 - math.exp(-t / rise)) * math.exp(-t / fall)
        k += 1
    return x


# ── shots ───────────────────────────────────────────────────────────────────

def shot_sound():
    """18-inch woofer, grille off: the cone pumps on every kick, dust in the raking light."""
    sh = paint("cab", rough=0.55, coat=0.15)
    trim = alu("bolt", 0.2, brushed=False)
    rbox("cabinet", (1.6, 0.7, 1.4), (0, 0.5, 0), sh, 0.02)
    face = paint("baffle", (0.012, 0.012, 0.013), rough=0.62, coat=0.0)
    R = 0.228
    up = Matrix.Rotation(math.pi / 2, 4, "X")  # lathe Z -> world -Y (towards camera)
    bf = bmesh.new()
    lathe(bf, [(R - 0.02, -0.004), (1.4, -0.004)], 128, up)
    obj_from("baffle", bf, face)
    bk = bmesh.new()
    lathe(bk, [(R - 0.02, -0.004), (R - 0.02, -0.15)], 128, up)
    obj_from("throat", bk, face)
    bm = bmesh.new()
    lathe(bm, [(R - 0.004, 0.0), (R + 0.004, 0.004), (R + 0.004, 0.012), (R - 0.03, 0.012), (R - 0.03, 0.004)], 128, up)
    obj_from("flange", bm, paint("flange", (0.02, 0.02, 0.022), 0.35, 0.5))
    for i in range(8):
        a = 2 * math.pi * (i + 0.5) / 8
        b2 = bmesh.new()
        lathe(b2, rounded_profile(0.0085, 0.0, 0.006, 0.002, 3), 32, up)
        o = obj_from(f"bolt{i}", b2, trim)
        o.location = ((R - 0.012) * math.cos(a), -0.012, (R - 0.012) * math.sin(a))
    rig = empty("cone_rig")
    sur = bmesh.new()
    prof = [(0.192 + 0.017 + 0.017 * math.cos(math.pi * i / 16), 0.006 + 0.016 * math.sin(math.pi * i / 16)) for i in range(17)]
    lathe(sur, prof[::-1], 128, up)
    s = obj_from("surround", sur, simple("rubber", (0.012, 0.012, 0.013), 0.58))
    s.parent = rig
    cone = bmesh.new()
    prof = [(0.192 - (0.192 - 0.07) * (i / 24), -0.095 * (1 - (1 - i / 24) ** 1.6)) for i in range(25)]
    lathe(cone, prof, 128, up)
    cm, n, l = mat("cone")
    b = n["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.007, 0.007, 0.008, 1)
    b.inputs["Roughness"].default_value = 0.7
    b.inputs["Sheen Weight"].default_value = 0.4
    tc = n.new("ShaderNodeTexCoord")
    wv = n.new("ShaderNodeTexWave"); wv.wave_type = "RINGS"; wv.inputs["Scale"].default_value = 60
    l.new(tc.outputs["Object"], wv.inputs["Vector"])
    nz = n.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 300
    l.new(tc.outputs["Object"], nz.inputs["Vector"])
    ad = n.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = 0.25
    l.new(wv.outputs["Fac"], ad.inputs[0]); l.new(nz.outputs["Fac"], ad.inputs[2])
    bp = n.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.25
    l.new(ad.outputs[0], bp.inputs["Height"]); l.new(bp.outputs["Normal"], b.inputs["Normal"])
    c = obj_from("cone", cone, cm)
    c.parent = rig
    cap = bmesh.new()
    prof = [(0.075 * math.cos(math.pi / 2 * i / 12), -0.095 + 0.03 * math.sin(math.pi / 2 * i / 12)) for i in range(13)]
    lathe(cap, prof, 96, up)
    d = obj_from("dustcap", cap, simple("cap", (0.01, 0.01, 0.011), 0.12))
    d.parent = rig
    rng = random.Random(7)
    motes = []
    dm = simple("mote", (0.35, 0.35, 0.34), 0.5)
    for i in range(14):
        mb = bmesh.new()
        bmesh.ops.create_icosphere(mb, subdivisions=1, radius=rng.uniform(0.0003, 0.0007))
        o = obj_from(f"mote{i}", mb, dm)
        base = Vector((rng.uniform(-0.2, 0.2), rng.uniform(-0.2, -0.02), rng.uniform(-0.18, 0.2)))
        motes.append((o, base, rng.uniform(0.5, 1.0), rng.uniform(0, 6.28)))
    area("key", (-0.75, -0.32, 0.62), (0, 0.02, 0), 0.22, 55, (1.0, 0.9, 0.8), size_y=0.6, spread=45)
    area("rim", (0.62, -0.08, -0.4), (0, 0.02, 0), 0.08, 7, GREEN, size_y=0.5, spread=30)
    area("top", (0.0, -0.5, 1.0), (0, 0.0, 0), 1.0, 4, (0.85, 0.9, 1.0), size_y=0.08, spread=40)
    haze((0, -0.6, 0), (3, 1.2, 2.2), 0.004)
    cam = camera(55, 2.0)
    for f in range(1, FRAMES + 1):
        t = ease_io((f - 1) / (FRAMES - 1))
        x = kicks_env(f - 1)
        rig.location = (0, -0.009 * x, 0)
        rig.keyframe_insert("location", frame=f)
        for o, base, sp, ph in motes:
            push = 0.0
            k = 0
            while k * BEAT <= f - 1:
                push += sp * 0.010 * (1 - math.exp(-(f - 1 - k * BEAT) / 3.0))
                k += 1
            o.location = base + Vector((0.004 * math.sin(f * 0.05 + ph), -push, 0.002 * math.cos(f * 0.04 + ph) + 0.0004 * f))
            o.keyframe_insert("location", frame=f)
        a = math.radians(lerp(-34, -18, t))
        dist = lerp(0.82, 0.58, t)
        loc = (dist * math.sin(a), -dist * math.cos(a), lerp(0.16, 0.08, t))
        key_cam(cam, f, loc, (0.02, -0.02, lerp(0.02, 0.0, t)), focus=(Vector(loc) - Vector((0.0, -0.07, 0.0))).length)


def build_rig(n_heads=7, hero_x=0.75, z=5.0, deck=False):
    tr = alu("truss", 0.22)
    shell = paint("shell")
    trim = simple("trim", (0.035, 0.035, 0.038), 0.25, 0.85)
    truss("truss_main", (-7.5, 0, z), 15.0, tr)
    heads = []
    xs = [hero_x] + [x for x in (-4.5, -3.0, -1.5, 2.25, 3.75, 5.25) if True][: n_heads - 1]
    for i, x in enumerate(xs):
        fx = Fixture(f"mh{i}", (x, 0, z - 0.2 - 0.035), shell, trim, detail=(i == 0),
                     beam_energy=24000.0 if i == 0 else 15000.0, deg=4.0 if i == 0 else 5.0)
        heads.append(fx)
    if deck:
        dk = paint("deck", (0.02, 0.02, 0.021), 0.5, 0.0)
        skirt = simple("skirt", (0.012, 0.012, 0.013), 0.95)
        edge = alu("deckedge", 0.3, brushed=False)
        for i in range(-3, 3):
            for j in range(2):
                rbox(f"deck{i}{j}", (1.98, 0.98, 0.04), (i * 2 + 1, -2.0 + j * 1.0 + 0.5, 1.18), dk, 0.004)
                rbox(f"frame{i}{j}", (2.0, 1.0, 0.06), (i * 2 + 1, -2.0 + j * 1.0 + 0.5, 1.13), edge, 0.003)
        rbox("skirt", (12.0, 0.01, 1.1), (0, -2.02, 0.55), skirt, 0.0)
        rbox("floor", (40, 40, 0.01), (0, 0, -0.005), paint("floor", (0.01, 0.01, 0.011), 0.3, 0.0), 0.0)
    haze((0, -2.4, 3.0), (22, 12, 7), 0.011)
    area("rimtruss", (3.0, 2.5, z + 2.0), (0, 0, z), 3.0, 900, (0.9, 0.95, 1.0), size_y=0.4, spread=70)
    return heads


def fan(i, x, t):
    pan = math.radians((-1) ** i * (8 + 4 * math.sin(t * 2.0 + i)))
    tilt = math.radians(28 + 10 * math.sin(t * 1.4 + i * 0.7))
    return pan, tilt


def shot_light():
    """The hero head ignites; the camera eases from the lens to the beam fanning through haze."""
    heads = build_rig()
    hero = heads[0]
    cam = camera(40, 2.2)
    for f in range(1, FRAMES + 1):
        t = ease_io((f - 1) / (FRAMES - 1))
        ig = ease((f - 9) / 4.0)
        flick = 1.0 + 0.25 * math.exp(-max(0.0, f - 12) / 2.0) * (f >= 12)
        hero.pose(f, math.radians(lerp(-16, 9, t)), math.radians(lerp(34, 46, t)), ig * flick)
        for i, fx in enumerate(heads[1:], 1):
            p, tl = fan(i, 0, f / FPS)
            fx.pose(f, p, tl, ease((f - 9 - 2 * i) / 5.0))
        hx = hero.root.location.x
        a = math.radians(lerp(-62, -24, t))
        dist = lerp(0.95, 2.6, t)
        loc = (hx + dist * math.sin(a), -dist * math.cos(a), lerp(3.92, 3.7, t))
        target = (hx + lerp(0.0, 0.25, t), lerp(-0.14, -0.7, t), lerp(4.02, 3.72, t))
        key_cam(cam, f, loc, target, focus=(Vector(loc) - Vector((hx, -0.16, 3.97))).length)


def shot_led():
    """Macro across the SMD diodes, then a long ease back until the diodes become the client's own show."""
    img = FILM + "stage-lit.webp"
    W, H = 3.0, 1.6875  # 6 x ~3.4 cabinets of 0.5 m at 2.6 mm pitch
    pitch = 0.0026
    npx = (round(W / pitch), round(H / pitch))
    m = led_pixel_mat("ledface", img, npx, 6.0)
    bm = bmesh.new()
    bm.loops.layers.uv.new("UVMap")
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5, calc_uvs=True)
    me = bpy.data.meshes.new("led")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    wall = bpy.data.objects.new("led", me)
    bpy.context.scene.collection.objects.link(wall)
    wall.scale = (W, H, 1)
    wall.rotation_euler = (math.pi / 2, 0, 0)  # faces -Y
    wall.location = (0, 0, 2.0)
    seam = simple("seam", (0.002, 0.002, 0.002), 0.4)
    for i in range(1, 6):
        rbox(f"vseam{i}", (0.0012, 0.002, H), (-W / 2 + i * 0.5, -0.0006, 2.0), seam, 0.0)
    for j in range(1, 3):
        rbox(f"hseam{j}", (W, 0.002, 0.0012), (0, -0.0006, 2.0 - H / 2 + j * 0.5625), seam, 0.0)
    area("graze", (-2.0, -0.6, 3.2), (0, 0, 2.0), 1.0, 25, (0.9, 0.95, 1.0), spread=40)
    haze((0, -2, 2.0), (8, 4, 4), 0.006)
    cam = camera(60, 2.8)
    for f in range(1, FRAMES + 1):
        t = ease_io((f - 1) / (FRAMES - 1))
        d = 0.055 * math.exp(math.log(2.3 / 0.055) * t ** 1.35)
        x = lerp(-0.46, -0.05, t)
        z = lerp(1.40, 1.86, ease(t))
        loc = (x, -d, z)
        key_cam(cam, f, loc, (x + lerp(0.02, 0.06, t), 0.0, z - lerp(0.0, 0.02, t)), focus=d * 1.0)


def shot_stage():
    """Glide along the top chord past a coupler (pins, R-clips), racking to the rig and deck beyond."""
    heads = build_rig(deck=True)
    cam = camera(45, 2.4)
    z = 5.0
    for f in range(1, FRAMES + 1):
        t = ease_io((f - 1) / (FRAMES - 1))
        for i, fx in enumerate(heads):
            p, tl = fan(i, 0, f / FPS + 3.0)
            fx.pose(f, p, tl, 1.0)
        x = lerp(-2.05, -1.62, t)
        loc = (x, lerp(-0.36, -0.55, t), lerp(5.34, 5.28, t))
        coupler = Vector((-1.5, -0.175, 5.175))
        target = coupler.lerp(Vector((0.75, -0.35, 4.2)), ease((t - 0.25) / 0.7))
        fd = lerp((Vector(loc) - coupler).length, (Vector(loc) - Vector((0.75, -0.2, 4.2))).length, ease((t - 0.3) / 0.55))
        key_cam(cam, f, loc, target, focus=fd)


SHOT_FN = {"sound": shot_sound, "light": shot_light, "led": shot_led, "stage": shot_stage}

os.makedirs(OUT, exist_ok=True)
for name in SHOTS:
    sc = setup()
    SHOT_FN[name]()
    sc.frame_start, sc.frame_end = 1, FRAMES
    if STILL:
        for fs in STILL.split("+"):
            sc.frame_set(int(fs))
            sc.render.filepath = os.path.join(OUT, f"still_{name}_{int(fs):03d}.jpg")
            bpy.ops.render.render(write_still=True)
    else:
        sc.render.filepath = os.path.join(OUT, name, f"{name}_")
        bpy.ops.render.render(animation=True)
    print("DONE", name)

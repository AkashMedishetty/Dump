"""One quarter turn: the shot every question in the film is built on. 24 fps, 12 frames to the beat."""
import math, numpy as np, bpy
from mathutils import Vector
from phe3d.core import *
from . import props as P
from .set import drape, velvet, panel, rope, wings
from .words import Swap

def quint(u): u = min(max(u, 0.), 1.); return u*u*u*(u*(u*6-15)+10)
def ramp(f, a, b): return quint((f-a)/(b-a))

def materials(wet=False):
    return dict(lacquer=principled('lacquer', '#F4F5F9', rough=.22, coat=1., coat_rough=.03), steel=P.mat_steel(rough=.14), cloth=P.mat_cloth('cloth', '#EEF0F6', wet=0), cloth_in=principled('cin', '#4A4F6B', rough=.8), thread=principled('thr', '#C9CDDB', rough=.7),
                strap=principled('strap', '#E6E9F2', rough=.5, sheen=.3), blue=principled('bl', BLUE, rough=.2, coat=1.), bead=P.mat_bead(), water=P.mat_water('w', '#B8D8FF', emit=.03, emit_hex='#1E5CFF'),
                rain=P.mat_water('rainw', '#F4F8FF'), rope=principled('rope', '#C9C2B2', rough=.85, bump=(900, .5, .0006)), alu=principled('alu', '#B9BECB', rough=.34, metal=1.), alu2=principled('alu2', '#7D8496', rough=.42, metal=1.), case=principled('case', '#0E0F1A', rough=.42, bump=(260, .25, .0004)), braid=P.mat_braid('braid', '#F2F4F9', '#8F98B8'), rubber=principled('rubber', '#0B0B12', rough=.55), body=anodised('micbody', '#0C0C13', rough=.34, wear=.10, scale=40, streak=(1, 1, 8)), mesh=P.mat_mesh('grille'))

class Lights:
    """Two lighting states. The board operator goes from one to the other inside the whip."""
    def __init__(s): s.q, s.a = [], []
    def add(s, state, *k, **kw): o = area(*k, **kw); (s.q if state == 'q' else s.a).append((o, o.data.energy)); return o
    def key(s, f, x):
        for L, w in ((s.q, 1-x), (s.a, x)):
            for o, e in L: o.data.energy = e*w; o.data.keyframe_insert('energy', frame=f); o.hide_render = w <= .001; o.keyframe_insert('hide_render', frame=f)

def card(zc, axis, power, ramp_=('#0A1F8A', '#1E66F0', '#8FBCFF'), h=.085, dist=.16):
    """Only water can see this: what the ball bends into a bright blue belly with a dark rim."""
    m = bpy.data.materials.new('card'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K = nt.nodes.new, nt.links.new
    tc = N('ShaderNodeTexCoord'); sx = N('ShaderNodeSeparateXYZ'); K(tc.outputs['Generated'], sx.inputs[0]); rp = N('ShaderNodeValToRGB'); K(sx.outputs[2], rp.inputs[0]); e = N('ShaderNodeEmission'); K(rp.outputs[0], e.inputs[0]); o = N('ShaderNodeOutputMaterial'); K(e.outputs[0], o.inputs[0]); e.inputs[1].default_value = power
    el = rp.color_ramp.elements; el[0].position = .02; el[0].color = (*lin(ramp_[0]), 1); el[1].position = .98; el[1].color = (*lin(ramp_[2]), 1); k = el.new(.5); k.color = (*lin(ramp_[1]), 1)
    ax = Vector(axis); ct = Vector((0, 0, zc+.012))+ax*dist; sd = Vector((-ax.y, ax.x, 0)); up = Vector((0, 0, h))
    c = mesh_obj('card', [tuple(ct-sd*h-up), tuple(ct+sd*h-up), tuple(ct+sd*h+up), tuple(ct-sd*h+up)], [(0, 1, 2, 3)], m)
    c.visible_camera = c.visible_diffuse = c.visible_glossy = c.visible_shadow = False; return c

class Turn:
    def __init__(s, q, a, n=48, whip=(20, 31), d=1.18, lens=60, top=.0732, bottom=-.409, y_top=235, x_axis=750, fstop=3.4, size=82):
        s.n, s.whip, s.d, s.lens, s.fstop = n, whip, d, lens, fstop; s.fpx = lens/36*1920; s.zc = top-(960-y_top)/(s.fpx/d); s.zd = bottom; s.L = Lights(); s.cam = camera(lens=lens); s.cam.data.shift_x = -(x_axis-540)/1920
        s.W = Swap(q, a, d, s.fpx, bottom, size=size, right=-76); s.on_frame = []
    def stage(s, M):
        s.dq = drape('q', velvet('indigo', '#0F0A36', '#2C3AA8', sheen=.5), 'y+', 3.0, seed=2); s.da = drape('a', velvet('eblue', '#1C66EA', '#4C93FF', sheen=.5), 'x-', 3.0, seed=5)
        drape('back', velvet('indigo2', '#0B0828', '#1D2A7A', sheen=.35), 'y-', 7, seed=8, nx=600); drape('back2', velvet('indigo2', '#0B0828', '#1D2A7A'), 'x+', 7, seed=9, nx=600)
        mesh_obj('floor', [(-20, -20, -3.2), (20, -20, -3.2), (20, 20, -3.2), (-20, 20, -3.2)], [(0, 1, 2, 3)], principled('fl', '#E8EBF5', rough=.4)); world('#0B1230', '#16245C', .22); c = (0, 0, -.12); A = s.L.add
        wings(M); rope('wipe1', .88*math.sin(math.radians(41)), -.88*math.cos(math.radians(41)), -3, 3, .011, M['rope']); rope('wipe2', .80*math.sin(math.radians(60)), -.80*math.cos(math.radians(60)), -3, 3, .007, M['rubber'])
        for sy in (-1, 1): panel(f'strip{sy}', (-1.6, sy*1.75, .1), .30, 1.7, (1, -sy*.75, 0), '#FFFFFF', 3.2)      # draws the bright edge of every drop
        A('q', 'q-door', (-3.6, .4, 1.9), (-.4, 2.4, -.5), .10, 230, '#FFFFFF')                                     # the loading door, low and hard from the left
        A('q', 'q-key', (1.35, .30, .75), c, .16, 68, '#FFFFFF'); A('q', 'q-edge', (-1.1, .8, .5), c, .5, 11, '#4F8BFF'); A('q', 'q-soft', (1.1, -1.5, .9), c, .7, 9.5, '#FFFFFF'); A('q', 'q-wash', (2.4, 1.0, 2.6), (-.5, 3.0, -.5), .5, 120, '#6F8CFF')
        A('a', 'a-key', (1.15, -1.45, .9), c, .22, 50, '#FFFFFF'); A('a', 'a-edge', (-.95, 1.1, .8), c, .3, 26, '#FFFFFF'); A('a', 'a-soft', (1.5, 1.2, .6), c, .9, 4, '#CFE0FF'); A('a', 'a-wash', (-.4, -2.4, 2.6), (-3.0, .5, -.4), .7, 185, '#FFFFFF'); A('a', 'a-wash2', (-.6, 2.4, -1.8), (-3.0, -.4, .2), 1., 60, '#FFFFFF')
    def angle(s, f):
        a, b = s.whip
        if f <= a: return -7.5+6.5*f/a
        if f < b: u = (f-a)/(b-a); return -1+92.6*quint(u)
        t = f-b; return 91.6-1.9*(1-math.exp(-t/3.2))+.10*t                         # lands past the line, settles back on it, keeps breathing
    def bake(s, handles=0):
        cam = s.cam; sc = bpy.context.scene; sc.frame_start = 1; sc.frame_end = s.n; a, b = s.whip
        for f in range(-handles, s.n+handles+1):
            an = s.angle(f); r = math.radians(an); w = ramp(f, a, b); push = 1-.035*f/s.n-.05*math.sin(math.pi*w); d = s.d*push; z = s.zc+.020*math.sin(math.pi*w); roll = 1.6*(1-f/max(1, a))*(f < a)+7.*math.sin(math.pi*w)**2
            loc = Vector((d*math.sin(r), -d*math.cos(r), z)); look(cam, loc, (0, 0, s.zc), roll=roll, fstop=s.fstop, focus=(0, 0, s.zc)); 
            for c in ('location', 'rotation_quaternion'): cam.keyframe_insert(c, frame=f)
            cam.data.dof.keyframe_insert('focus_distance', frame=f); s.L.key(f, ramp(f, a+2, b-1)); s.W.update(cam, an, key=f, turn=90*w)
            for fn in s.on_frame: fn(f, an)
        for ob in list(bpy.data.objects)+list(bpy.data.lights)+list(bpy.data.cameras):
            ad = ob.animation_data
            if ad and ad.action:
                for lay in ad.action.layers:
                    for st in lay.strips:
                        for bag in st.channelbags:
                            for fc in bag.fcurves:
                                for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT' if 'hide' in fc.data_path else 'LINEAR'

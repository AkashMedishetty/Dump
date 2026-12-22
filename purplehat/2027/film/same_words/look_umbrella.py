"""Styleframe: python look_umbrella.py <angle 0|90> <pct> <samples> <out>"""
import sys, math, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from phe3d.core import *
from phe3d import finish as FN
from same_words.props import *
from same_words.set import *
from same_words.words import Swap
ang, pct, spp, out = float(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
sc = reset(); setup(1080, 1920, spp, pct, blur=False, fps=24, view='Raw', bounces=8); sc.cycles.transmission_bounces = 8
M = dict(lacquer=principled('lacquer', '#F1F2F7', rough=.24, coat=1., coat_rough=.03), steel=mat_steel(rough=.14), cloth=mat_cloth('cloth', '#ECEEF5', wet=0. if ang < 45 else .7), cloth_in=principled('cin', '#4A4F6B', rough=.8), thread=principled('thr', '#C9CDDB', rough=.7),
         strap=principled('strap', '#E3E6F0', rough=.5, sheen=.3), blue=principled('bl', BLUE, rough=.2, coat=1.), bead=mat_bead(), water=mat_water('w', '#B8D8FF', emit=.03, emit_hex='#1E5CFF'))
root, zt = umbrella(M, drops=0 if ang < 45 else 420); drop, _ = water_ball(M, loc=(0, 0, zt-.0335), phase=1.1)
line(M, 6, .062+.0112)
Q = ang < 45
drape('q', velvet('indigo', '#0F0A36', '#2C3AA8', sheen=.5), 'y+', 3.0, seed=2); drape('a', velvet('eblue', '#1C66EA', '#4C93FF', sheen=.5), 'x-', 3.0, seed=5)
drape('back', velvet('indigo2', '#0B0828', '#1D2A7A', sheen=.35), 'y-', 7, seed=8); drape('back2', velvet('indigo2', '#0B0828', '#1D2A7A'), 'x+', 7, seed=9)
if Q:   # the question: one hard side source, the other side only what the blue cloth gives back
    area('key', (1.35, .30, .75), (0, 0, -.12), .16, 62, '#FFFFFF'); area('edge', (-1.1, .8, .5), (0, 0, -.12), .5, 11, '#4F8BFF'); area('soft', (1.1, -1.5, .9), (0, 0, -.12), .7, 8.5, '#FFFFFF')
    area('wash', (2.4, 1.0, 2.6), (-.5, 3.0, -.5), .5, 120, '#6F8CFF')
else:   # the answer: everything on
    area('key', (1.15, -1.45, .9), (0, 0, -.12), .22, 46, '#FFFFFF'); area('edge', (-.95, 1.1, .8), (0, 0, -.12), .3, 26, '#FFFFFF'); area('soft', (1.5, 1.2, .6), (0, 0, -.12), .9, 4.0, '#CFE0FF')
    area('wash', (-.4, -2.4, 2.6), (-3.0, .5, -.4), .7, 185, '#FFFFFF'); area('wash2', (-.6, 2.4, -1.8), (-3.0, -.4, .2), 1.0, 60, '#FFFFFF')
# a card only the water can see: the ball bends it into a bright blue lens with a dark rim
gm = bpy.data.materials.new('card'); gm.use_nodes = True; nt = gm.node_tree; nt.nodes.clear(); N, K = nt.nodes.new, nt.links.new
tc = N('ShaderNodeTexCoord'); sx = N('ShaderNodeSeparateXYZ'); K(tc.outputs['Generated'], sx.inputs[0]); rp = N('ShaderNodeValToRGB'); K(sx.outputs[1], rp.inputs[0]); e = N('ShaderNodeEmission'); K(rp.outputs[0], e.inputs[0]); o = N('ShaderNodeOutputMaterial'); K(e.outputs[0], o.inputs[0])
el = rp.color_ramp.elements; el[0].position = .02; el[0].color = (*lin('#0A1F8A'), 1); el[1].position = .98; el[1].color = (*lin('#8FBCFF'), 1); m_ = el.new(.5); m_.color = (*lin('#1E66F0'), 1); e.inputs[1].default_value = 1.5 if Q else 1.6
ax = Vector((0, 1, 0)) if Q else Vector((-1, 0, 0)); ct = Vector((0, 0, zt-.0335))+ax*.16+Vector((0, 0, .012)); sd = Vector((1, 0, 0)) if Q else Vector((0, 1, 0)); h = .085
cd = mesh_obj('card', [tuple(ct-sd*h-Vector((0, 0, h))), tuple(ct+sd*h-Vector((0, 0, h))), tuple(ct+sd*h+Vector((0, 0, h))), tuple(ct-sd*h+Vector((0, 0, h)))], [(0, 1, 2, 3)], gm)
e2 = sx.outputs[2]; nt.links.remove(rp.inputs[0].links[0]); K(e2, rp.inputs[0])
cd.visible_camera = cd.visible_diffuse = cd.visible_glossy = cd.visible_shadow = False; cd.visible_transmission = True
world('#0B1230', '#16245C', .22)
a = math.radians(ang); d = 1.18; LENS = 60; ZC = .0732-(960-235)/(LENS/36*1920/d); cam = camera(lens=LENS); c = (0, 0, ZC); loc = (d*math.sin(a), -d*math.cos(a), ZC); look(cam, loc, c, roll=0, fstop=3.4, focus=c); cam.data.shift_x = -.110
zd = zt-.0335; fpx = LENS/36*1920; W = Swap(['Will', 'it', 'rain'], ['It', 'will', 'rain'], d, fpx, zd-.0205, size=82, right=-76)
bpy.context.view_layer.update(); W.update(cam, ang)
if not Q:
    fw = (cam.rotation_quaternion @ Vector((0, 0, -1))).normalized(); rt = (cam.rotation_quaternion @ Vector((1, 0, 0))).normalized(); rain(mat_rain(), 1500, (loc, fw, rt), seed=11, half=(.19, .31), size=(.0008, .0019))
if len(sys.argv) > 5:   # crop: x0,y0,x1,y1 in 0..1 from the bottom left
    b = [float(v) for v in sys.argv[5].split(',')]; r = sc.render; r.use_border = True; r.use_crop_to_border = True; r.border_min_x, r.border_min_y, r.border_max_x, r.border_max_y = b
shoot(out+'.exr'); im = FN.load(out+'.exr'); FN.save(out+'.jpg', FN.finish2(im, 0, bloom=.045, thr=1.5, halo=.012, grain_amt=.012, vig=.22, ca=.45))

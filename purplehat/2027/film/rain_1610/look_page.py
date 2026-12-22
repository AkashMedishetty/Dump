"""python look_page.py <pct> <spp> <out>    one unit is 0.38 cm here: a 12 point line fills the frame"""
import sys, math, os, time; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from phe3d import finish as FN
from phe3d.core import *
from rain_1610.page import *
pct, spp, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]; sc = reset(); setup(1080, 1920, spp, pct, blur=False, fps=24, view='Raw', bounces=8); sc.cycles.transmission_bounces = 8; t0 = time.time()
F, FM = 'AnekLatin-ExpandedSemiBold', 'AnekLatin-ExpandedMedium'; ink = mat_ink('ink', '#1D0A52'); blue = mat_ink('inkblue', BLUE); PITCH = 2.55
rows_ = [('15:30', 'Doors'), ('16:00', 'House lights'), ('16:10', 'Rain'), ('16:12', 'More rain'), ('16:20', 'Sun'), ('16:30', 'Keynote'), ('17:45', 'Applause')]; DOT = None
for i, (a, b_) in enumerate(rows_):
    y = (2-i)*PITCH; text(a, 1.15, ink, (-3.35, y, .004), face=FM, align='LEFT'); t2 = text(b_, 1.15, ink, (.75, y, .004), face=F, align='LEFT'); bpy.context.view_layer.update(); x = .75+t2.dimensions.x+.24; ball('fs', .128, blue, (x, y-.355, -.075), 48)
    if b_ == 'Rain': DOT = (x, y-.355)
    rbox('rule', 60, .022, .006, .002, principled('rule', '#A9A3C6', rough=.8), loc=(6, y-PITCH/2, .002))
pap = mat_paper(bleed=DOT); pap.node_tree.nodes['BLEED'].outputs[0].default_value = 1.25; sh = rbox('sheet', 60, 90, .05, .01, pap, loc=(3, 0, -.025)); sh.location = (0, 0, -.025)
wat = mat_drop(); dr = [dome('drop', .82, .50, wat, (DOT[0]-.16, DOT[1]+.10, 0))]; r = np.random.default_rng(3)
for _ in range(34): a, d = r.uniform(0, 6.28), 1.0+2.6*r.random()**1.4; s = r.uniform(.03, .10); dr.append(dome('sp', s, s*.62, wat, (DOT[0]+d*math.cos(a), DOT[1]+d*math.sin(a), 0), 28, 10, seed=int(r.integers(99))))
c0 = (.35, PITCH*1.42, 0); case = anodised('clk', '#07070C', rough=.26); rbox('clock', 9.4, 2.9, .95, .20, case, loc=(c0[0], c0[1], .48)); rbox('glass', 8.7, 2.25, .04, .02, principled('glass', '#05050A', rough=.05, coat=1.), loc=(c0[0], c0[1], .955)); text('16:10:00', 1.62, emission('dig', '#FFFFFF', 1.3), (c0[0], c0[1]-.02, .985), face=F)
# what lives on a show caller's table
lan = principled('lan', BLUE, rough=.75, sheen=.4, sheen_tint='#7FA6FF', bump=(16, .5, .02))
def strap(pts, w, mat, th=.05):
    P = np.array(pts, float); u = np.linspace(0, 1, 160); from scipy.interpolate import CubicSpline; Q = np.stack([CubicSpline(np.linspace(0, 1, len(P)), P[:, i])(u) for i in range(3)], 1); T = np.gradient(Q, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; S = np.cross(T, [0, 0, 1.]); S /= np.linalg.norm(S, axis=1)[:, None]; V = np.concatenate([np.concatenate([Q-S*w/2, Q+S*w/2, Q+S*w/2+[0, 0, th], Q-S*w/2+[0, 0, th]])]); n = len(Q); F_ = [(a*n+i, ((a+1) % 4)*n+i, ((a+1) % 4)*n+i+1, a*n+i+1) for a in range(4) for i in range(n-1)]; return mesh_obj('strap', V, F_, mat)
strap([(-14, 9.5, .05), (-6, 8.3, .10), (2, 9.4, .5), (9, 8.2, .10), (15, 11, .05)], 2.2, lan); strap([(9.6, 14, .05), (7.1, 6, .15), (8.2, -1, .55), (6.4, -8, .1), (8.5, -16, .05)], 2.2, lan)
pen = empty('pen', (-5.9, -6.4, .42)); pen.rotation_euler = (0, 0, math.radians(68)); ind = principled('pencil', '#170C3A', rough=.28, coat=.8)
o = lathe('body', [(.42, -9), (.42, 5.0)], ind, 6, parent=pen); o.rotation_euler = (0, math.radians(90), 0); o.data.polygons.foreach_set('use_smooth', [False]*len(o.data.polygons)); o = lathe('wood', [(.42, 5.0), (.12, 6.5)], principled('wood', '#E3D3B8', rough=.7), 48, parent=pen); o.rotation_euler = (0, math.radians(90), 0); o = lathe('lead', [(.12, 6.5), (.03, 6.9), (0, 6.93)], principled('lead', BLUE, rough=.4), 32, parent=pen); o.rotation_euler = (0, math.radians(90), 0)
el, az = math.radians(19), math.radians(152); d = Vector((-math.cos(el)*math.cos(az), -math.cos(el)*math.sin(az), -math.sin(el))); sn = sun('sun', d, 4.9, '#FFFFFF', .55); world('#CFDDFB', '#6E7DAA', .30)
sn.data.cycles.is_caustics_light = True; sh.cycles.is_caustics_receiver = True
for o in dr[:1]: o.cycles.is_caustics_caster = True
b1 = d*-60; sd = d.cross(Vector((0, 0, 1))).normalized(); up = sd.cross(d).normalized(); blk = principled('blk', '#0B0B10', rough=.9)
for a, w in ((-13.5, 3.2), (12.4, 2.2)): q = b1+sd*a; mesh_obj('bar', [tuple(q-sd*w/2-up*40), tuple(q+sd*w/2-up*40), tuple(q+sd*w/2+up*40), tuple(q-sd*w/2+up*40)], [(0, 1, 2, 3)], blk)
wn = mesh_obj('win', [(-60, 50, 12), (-22, 62, 12), (-22, 62, 46), (-60, 50, 46)], [(0, 1, 2, 3)], emission('win', '#FFFFFF', 2.2)); wn.visible_camera = wn.visible_diffuse = False
e2 = math.radians(56); D = 56; tg = Vector((.55, .35, 0)); cam = camera(lens=100); look(cam, tg+Vector((D*math.cos(e2)*.16, -D*math.cos(e2), D*math.sin(e2))), tg, roll=7, fstop=.075, focus=(DOT[0]-.6, DOT[1], .1))
print('built %.1f s' % (time.time()-t0)); shoot(out+'.exr'); im = FN.load(out+'.exr'); print('peak', [round(float(x), 2) for x in np.percentile(im.max(2), (5, 50, 90, 99))]); FN.save(out+'.jpg', FN.finish2(im, 0, bloom=.05, thr=1.4, halo=.015, grain_amt=.012, vig=.22, ca=.5)); print('total %.1f s' % (time.time()-t0))

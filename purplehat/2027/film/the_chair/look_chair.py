"""python look_chair.py <white|blue|ink> <pct> <spp> <out>   shot 1, frame 1: which world?"""
import sys, os, math, time; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from phe3d import finish as FN
from phe3d.core import *
from the_chair.chair import *
from the_chair.table import *
from rain_1610.page import mat_paper, mat_ink
g, pct, spp, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; sc = reset(); setup(1080, 1920, spp, pct, blur=False, fps=24, view='Raw', bounces=6); t0 = time.time()
GR, TX, TU, PA, FT = dict(white=('#F6F5FB', INDIGO, '#2A0D6E', '#2A0D6E', BLUE), blue=(BLUE, '#FFFFFF', '#E8EAF2', '#FFFFFF', '#FFFFFF'), ink=('#1B0E45', '#FFFFFF', '#E8EAF2', '#FFFFFF', '#2F6BFF'))[g]
tube_ = principled('tube', TU, rough=.22, metal=.0 if g == 'white' else 1, coat=.6); pan = principled('pan', PA, rough=.38, coat=.35); foot = principled('foot', FT, rough=.5)
S0 = 1.5; seat = seats(S0); C_ = Chairs('c', (tube_, pan, foot), len(seat)); r = np.random.default_rng(4)
for i, (x, y, f, s, k) in enumerate(seat): C_.put(i, base(x+r.normal(0, .02), y+r.normal(0, .02), f+r.normal(0, .025), S0))
pap = mat_paper('ground', GR, k=.38, low=dict(white='#EEECF3', blue='#1E57DA', ink='#130932')[g], tooth=.6); rbox('ground', 230, 130, .4, .05, pap, loc=(0, 0, -.2)); wood = principled('wood', '#B98455', rough=.45, coat=.2); rbox('table', 260, 150, 4, .4, wood, loc=(0, 0, -2.45))
ink = mat_ink('ink', TX); dot = mat_ink('dot', '#8FB4FF' if g == 'blue' else BLUE); p0 = np.array(DOT['P']); x0 = p0[0]
def words(s, x, y, size, rot=0.):
    t = text(s, size, ink, (x, y, .012), rot=(0, 0, rot), align='LEFT', face='AnekLatin-ExpandedSemiBold'); bpy.context.view_layer.update(); return t.dimensions.x
tx, ty = x0+5.4, p0[1]+12.6
words('Nobody', tx, ty+3.5, 1.5); words('remembers', tx, ty+1.75, 1.5); w = words('the chair', tx, ty-.35, 1.5); d = lathe('dot', [(0, .016), (.17, .016), (.17, .0)], dot, 48); d.location = (tx+w+.30, ty-.35-.40, 0)
el, az = math.radians(24), math.radians(205); d = Vector((-math.cos(el)*math.cos(az), -math.cos(el)*math.sin(az), -math.sin(el))); sun('sun', d, dict(white=9.2, blue=9.5, ink=9.5)[g], '#FFEBD2', .45); world('#BFD2FB', '#5B6FB0', .30)
b1 = d*-80; sd = d.cross(Vector((0, 0, 1))).normalized(); up = sd.cross(d).normalized(); blk = principled('blk', '#0B0B10', rough=.9)
for a, w_ in ((-30, 2.4), (-17, 2.4), (9.5, 2.4), (23, 2.4)): q = b1+sd*a+Vector((x0, p0[1]+20, 0)); o = mesh_obj('bar', [tuple(q-sd*w_/2-up*60), tuple(q+sd*w_/2-up*60), tuple(q+sd*w_/2+up*60), tuple(q-sd*w_/2+up*60)], [(0, 1, 2, 3)], blk); o.visible_camera = False
wn = mesh_obj('win', [(-90, 80, 10), (40, 110, 10), (40, 110, 70), (-90, 80, 70)], [(0, 1, 2, 3)], emission('win', '#FFFFFF', 2.0)); wn.visible_camera = wn.visible_diffuse = False
petal = principled('petal', '#1E50E0', rough=.6, sheen=.3, sheen_tint='#9DB8FF'); 
for (px, py, pz, s, a) in ((x0-4.2, p0[1]-3.5, 5.0, 1.3, .4), (x0-5.4, p0[1]-1.5, 6.6, 1.5, 1.7), (x0+9.5, p0[1]-4.0, 1.2, 1.2, 2.6)):
    v, f = [], []; n = 18
    for i in range(n+1):
        for j in range(n+1): u, t = i/n, (j/n-.5)*2; ww = math.sin(math.pi*min(1, u*.93+.07))**.62; v.append((s*u*2.1-s, s*ww*t, s*(.35*u*u+.28*t*t*ww+.05*math.sin(9*t+4*u))))
    for i in range(n):
        for j in range(n): f.append((i*(n+1)+j, (i+1)*(n+1)+j, (i+1)*(n+1)+j+1, i*(n+1)+j+1))
    o = mesh_obj('petal', v, f, petal); o.location = (px, py, pz); o.rotation_euler = (.5, .3, a)
i0 = min(range(len(seat)), key=lambda i: (abs(seat[i][3]-9.5)+abs(seat[i][4]-3)*3)); hx, hy = seat[i0][0], seat[i0][1]; cam = camera(lens=70)
look(cam, (x0+9.5, p0[1]-14.5, 19.5), (x0+6.2, p0[1]+12.2, 0.6), roll=-9, fstop=.07, focus=(x0+6, p0[1]+12.0, .3)); print('built %.1f s, %d chairs' % (time.time()-t0, len(seat)))
shoot(out+'.exr'); im = FN.load(out+'.exr'); print('peak', [round(float(x), 2) for x in np.percentile(im.max(2), (5, 50, 90, 99))]); FN.save(out+'.jpg', FN.finish2(im, 0, bloom=.06, thr=1.3, halo=.02, grain_amt=.012, vig=.25, ca=.5)); print('total %.1f s' % (time.time()-t0))

"""python look_top.py <pct> <spp> <out>    the whole table from straight above: do eight things read as the mark?"""
import sys, os, math, time; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from phe3d import finish as FN
from phe3d.core import *
from the_chair.chair import *
from the_chair.table import *
from the_chair.things import *
from the_chair import plan as PL
pct, spp, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]; sc = reset(); setup(1080, 1920, spp, pct, blur=False, fps=24, view='Raw', bounces=5); t0 = time.time(); M = mats(); PL.ground(); PL.draw()
seat = seats(1.5); r = np.random.default_rng(4); CH = Chairs('w', (M['steel'], M['gloss'], M['gloss']), len(seat))
for i, (x, y, f, s, k) in enumerate(seat): CH.put(i, base(x, y, f+r.normal(0, .03), 1.5))
badges(M); cable(M); carpet('E-bowl', M['card']); queue(M); sign(M); tape(M, loc=(*DOT['P'], 0)); cup(M, loc=(*DOT['h'], 0)); switch(M, loc=(*DOT['E'], 0))
el, az = math.radians(38), math.radians(205); d = Vector((-math.cos(el)*math.cos(az), -math.cos(el)*math.sin(az), -math.sin(el))); sun('sun', d, 5.4, '#FFEBD2', .5); world('#BFD2FB', '#5B6FB0', .32)
b1 = d*-300; sd = d.cross(Vector((0, 0, 1))).normalized(); up = sd.cross(d).normalized(); blk = principled('blk', '#0B0B10', rough=.9)
for a, w_ in ((-128, 9), (-92, 9), (92, 9), (128, 9)): q = b1+sd*a; o = mesh_obj('bar', [tuple(q-sd*w_/2-up*300), tuple(q+sd*w_/2-up*300), tuple(q+sd*w_/2+up*300), tuple(q-sd*w_/2+up*300)], [(0, 1, 2, 3)], blk); o.visible_camera = False
cam = camera(lens=85); cam.data.clip_end = 5000; cam.data.clip_start = 1; D = 165*1920/1080/36*85; look(cam, (0, -.01, D), (0, 0, 0)); print('built %.1f s' % (time.time()-t0)); shoot(out+'.exr'); im = FN.load(out+'.exr'); print('peak', [round(float(x), 2) for x in np.percentile(im.max(2), (5, 50, 90, 99))]); FN.save(out+'.jpg', FN.finish2(im, 0, bloom=.05, thr=1.3, halo=.015, grain_amt=.010, vig=.22, ca=.4)); print('total %.1f s' % (time.time()-t0))

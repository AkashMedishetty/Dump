"""python look_skin.py <0..1 how far the wave has come> <pct> <spp> <out>"""
import sys, os, math, time; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from phe3d import finish as FN
from phe3d.core import *
from the_chair.skin import *
g, pct, spp, out = float(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; sc = reset(); setup(1080, 1920, spp, pct, blur=False, fps=24, view='Raw', bounces=6); t0 = time.time()
sk = Skin(w=9.6, l0=-8, l1=10, per=7.5, mat=mat_skin(), hair=mat_hair(hex_='#8A5E44')); front = 12-24*g; sk.set(lambda y, x: 1/(1+np.exp(-(y-front+.5*np.sin(x*1.4))*1.7))); print('built %.1f s, %d hairs' % (time.time()-t0, len(sk.f)))
world('#04050A', '#010104', .4); area('back', (13, 5.0, 3.1), (0, .8, .1), 5.5, 2600, '#FFF4E8', size_y=1.6); area('blue', (6, -12, 3.2), (0, -.5, 0), 3.5, 1500, '#2F6BFF', size_y=1.6); area('fill', (-13, -5, 9), (0, 0, -1), 7, 150, '#FFDCC2')
cam = camera(lens=85); look(cam, (-13.5, -3.2, 2.15), (0, .35, .62), roll=4, fstop=.16, focus=(-.35, .35, .35)); shoot(out+'.exr'); im = FN.load(out+'.exr'); print('peak', [round(float(x), 2) for x in np.percentile(im.max(2), (5, 50, 90, 99))]); FN.save(out+'.jpg', FN.finish2(im, 0, bloom=.10, thr=1.0, halo=.03, grain_amt=.014, vig=.25, ca=.6)); print('total %.1f s' % (time.time()-t0))

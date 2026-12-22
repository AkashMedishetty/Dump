"""python look_fold.py <out.jpg>   the fold, seven stages, plain light: does the hinge work?"""
import sys, os, math, time; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from phe3d import finish as FN
from phe3d.core import *
from the_chair.chair import *
sc = reset(); setup(1800, 620, 24, 60, blur=False, view='Raw'); t0 = time.time()
steel, pan, foot = principled('tube', '#C9CCD6', rough=.25, metal=1), principled('pan', '#F4F4F8', rough=.42, coat=.25), principled('foot', BLUE, rough=.5); C = Chairs('w', (steel, pan, foot), 8)
for i, (q, tip, hop) in enumerate([(0, 0, 0), (.25, 0, .10), (.5, 0, .2), (.75, 0, .2), (1, 0, .14), (1, .5, .04), (1, 1, 0)]): C.put(i, base(i*1.75, 0, math.radians(-28), 1), q, tip, hop)
C.put(7, base(12.6, -.2, math.radians(-150), 1)); rbox('floor', 60, 60, .1, .01, principled('floor', '#E9EAF2', rough=.7), loc=(6, 0, -.05)); sun('sun', (-.6, .55, -.62), 4, angle=1.2); world('#DDE6FA', '#8890B0', .5); cam = camera(lens=60); look(cam, (6, -17, 7.5), (6, 0, .55))
shoot('/tmp/fold.exr'); FN.save(sys.argv[1], FN.finish2(FN.load('/tmp/fold.exr'), 0, bloom=.03, vig=.1)); print('%.1f s, faces per chair %d' % (time.time()-t0, sum(len(m.polygons) for m in meshes('w', None))))

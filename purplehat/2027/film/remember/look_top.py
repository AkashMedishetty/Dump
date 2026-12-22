"""python look_top.py <white|blue> <chair 0|1> <roll 0|90> <pct> <spp> <out.jpg> [sun el]     the mark, made of real things, from straight above"""
import sys, os, time; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from phe3d import grade as G
from remember.hall import *
from remember.hero import Hero, on_dot
from remember.things import *
c, ch, roll, pct, spp, out = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]; el = float(sys.argv[7]) if len(sys.argv) > 7 else 58
reset(); setup(1080, 1920, spp, pct, blur=False, fps=24, view='Raw', bounces=5); H = Hall(c, az=128, el=el, power=4.4, walls=False, fill=0., sky=.55); C_ = cast(c); t0 = time.time()
b = Badges(C_); Carpet(C_); Cable(C_); Sign(C_); Queue(C_); Tray(C_); Reel(C_); print('badges', b.n, 'built %.1f' % (time.time()-t0))
if ch: h = Hero(H.M); h.put(on_dot(DOT['E'], math.radians(-90)), q=0.)
d = 1560 if not roll else 900; at_ = (0, 0 if roll else -10, 0); H.cam.data.lens = 36*d/ (880*1920/1080) if not roll else 36*d/ (900*1.0) ; look(H.cam, (at_[0], at_[1]-.01, d), at_, roll)
e = '/tmp/lt_%s.exr' % os.path.basename(out); t0 = time.time(); shoot(e); G.save(out, G.finish3(G.load(e), 1)); print('ok %.1f s' % (time.time()-t0), out)

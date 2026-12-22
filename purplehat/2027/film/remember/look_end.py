"""python look_end.py <chair 0|1> <roll 0|90> <words 0|1> <pct> <spp> <out.jpg> [sun el]     the closing frame, from high above"""
import sys, os, time; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from phe3d import grade as G
from remember.hall import *
from remember.hero import Hero, on_dot
from remember.things import *
ch, roll, words, pct, spp, out = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]; el = float(sys.argv[7]) if len(sys.argv) > 7 else 60
reset(); setup(1080, 1920, spp, pct, blur=False, fps=24, view='Raw', bounces=5); H = Hall('white', az=128, el=el, power=5.2, walls=False, fill=0., sky=.42); C_ = cast('white'); t0 = time.time(); blk = principled('blk', '#05060A', rough=.9)
sd = H.dir.cross(Vector((0, 0, 1))).normalized(); up = sd.cross(H.dir).normalized(); c0 = -H.dir*1500
for o, w in ((-900, 70), (-680, 30), (760, 70), (980, 30)): q = c0+sd*o; b = mesh_obj('bar', [tuple(q-sd*w/2-up*3000), tuple(q+sd*w/2-up*3000), tuple(q+sd*w/2+up*3000), tuple(q-sd*w/2+up*3000)], [(0, 1, 2, 3)], blk); b.visible_camera = b.visible_diffuse = b.visible_glossy = False
b = Badges(C_); Carpet(C_); Cable(C_); Sign(C_); Queue(C_); Tray(C_); Reel(C_)
if ch: h = Hero(H.M); h.put(on_dot(DOT['E'], math.radians(90)), q=0.)
y0 = 0
if words == 1: text('PurpleHat Events', 66, H.M['ink'], (C(0, 0)[0]-20, -316, .06), align='LEFT'); text('We compose experiences.', 45, H.M['ink'], (C(0, 0)[0]-20, -396, .06), align='LEFT', face='AnekLatin-ExpandedMedium'); y0 = -92
if words == 2: text('You forgot the chair.', 47, H.M['ink'], (C(0, 0)[0], -290, .06), align='LEFT'); y0 = -40
d = 4200; fw = 1070 if not roll else 600; H.cam.data.lens = 36*d/(fw*1920/1080) if not roll else 36*d/(960); look(H.cam, (0, y0-.01, d), (0, y0, 0), roll); e = '/tmp/le_%s.exr' % os.path.basename(out); t0 = time.time(); shoot(e); G.save(out, G.finish3(G.load(e), 1)); print('ok %.1f s' % (time.time()-t0), out)

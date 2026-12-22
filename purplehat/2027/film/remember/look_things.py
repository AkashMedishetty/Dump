"""python look_things.py <name> <pct> <spp> <out.jpg>     one close look at one object, in the blue hall"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from phe3d import grade as G
from remember.world import *
n, pct, spp, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; reset(); setup(1080, 1920, spp, pct, blur=False, fps=24, view='Raw', bounces=6); sc_ = bpy.context.scene; sc_.render.threads_mode = 'FIXED'; sc_.render.threads = int(os.environ.get('THREADS', '4'))
lit = dict(badges=(-395, 20), carpet=(-61, 0), cable=(40, 10), queue=(260, -20), sign=(298, 128), tray=(-395, -111), reel=(108, -128), room=(0, -100))[n]; w = World('blue', (n,), lit=lit); c = w.cam
if n == 'badges': w.badges.set(w.badges.fall(150)); look(c, (-405, -38, 34), (-392, 95, 6), 6, 32, .30, (-396, 60, 8))
if n == 'carpet': x = 120; V = w.carpet.verts(x); w.carpet.ob.data.vertices.foreach_set('co', V.reshape(-1).astype(np.float32)); w.carpet.ob.data.update(); h = w.carpet.head(x); k = w.carpet.core(); k.location = h; look(c, (h.x+74, h.y-74, 21), (h.x+4, h.y+22, 12), 5, 30, .30, (h.x+16, h.y-4, 10))
if n == 'cable':
    r = np.array([hash1(i, 3) for i in range(12)]); x = w.cable.len*(.50+.16*r); w.cable.set(x, True); p, a = w.cable.pt(6, x[6]); look(c, (p[0]-46, p[1]+8, 9), (p[0], p[1], 2), -5, 34, .14, (p[0]-4, p[1], 2))
if n == 'queue': p = w.queue.p[4]; look(c, (p[0]-120, p[1]-52, 98), (p[0]+45, p[1]+8, 84), 4, 34, .5, (p[0], p[1], 92))
if n == 'sign': w.sign.set(Matrix.Translation((298, 120, 130)) @ Matrix.Rotation(math.radians(84), 4, 'X') @ Matrix.Rotation(math.radians(-14), 4, 'Z')); look(c, (262, -190, 104), (298, 120, 128), 0, 34, .8, (298, 120, 130))
if n == 'tray': look(c, (-395-20, -111-46, 32), (-395, -111, 4), 5, 48, .14, (-396, -122, 6))
if n == 'reel': look(c, (108-9, -128-22, 25), (108, -128, 11.5), 6, 55, .11, (108, -130, 12.6))
if n == 'room': look(c, (-120, 420, 150), (420, -900, 190), 3, 22, 4., (0, 0, 60))
e = '/tmp/lk_%s.exr' % n; shoot(e); G.save(out, G.finish3(G.load(e), 1, sun=w.sun_at())); print('ok', n)

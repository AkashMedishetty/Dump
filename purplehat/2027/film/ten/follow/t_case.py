import sys, os; sys.path[:0] = ['/home/user/Dump/purplehat/2027/film']
os.environ['FILM'] = 'follow'; os.environ.setdefault('THREADS', '4')
from remember.film import start
from ten.kit import *; from ten.follow import case as C
from phe3d import grade as G; from phe3d.core import shoot
sc = start(45, 12); cam = begin(50); daylight(az=205, el=33, power=5.2, sky=.5); S = C.shells()
c = C.Case(S['white'], hero=True); c.grip.location.z = 26; d = C.Case(S['blue']); d.root.location = (52, 40, 0); e = C.Case(S['alu']); e.root.location = (-50, 60, 0)
c.root.rotation_euler = (0, 0, -.35); mesh_obj('f', [(-900, -900, 0), (900, -900, 0), (900, 900, 0), (-900, 900, 0)], [(0, 1, 2, 3)], principled('fl', '#DDE3EC', rough=.12), False); mesh_obj('w', [(-900, 300, 0), (900, 300, 0), (900, 300, 900), (-900, 300, 900)], [(0, 1, 2, 3)], principled('wl', '#1F5BEA', rough=.6), False)
from remember import hall; hall.thrift()
for i, (l, a, L) in enumerate((((-50, -190, 45), (0, 10, 34), 42), ((40, -70, 22), (6, 0, 12), 42), ((10, 150, 75), (0, 0, 36), 45))):
    look(cam, l, a, 0, L, 11.); shoot('/tmp/x.exr'); G.save(sys.argv[1]+'%d.jpg' % i, G.finish3(G.load('/tmp/x.exr'), i, clean=1.))

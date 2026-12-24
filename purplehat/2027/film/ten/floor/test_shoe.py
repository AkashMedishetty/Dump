"""One shoe in hard sun, close up: python ten/floor/test_shoe.py <kind> <out folder> [q] [bend] [views]"""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
from remember.film import start; from phe3d import grade as G; from phe3d.core import shoot
os.environ.setdefault('THREADS', '4')
kind, out = sys.argv[1:3]; q = float(sys.argv[3]) if len(sys.argv) > 3 else 1.; a = float(sys.argv[4]) if len(sys.argv) > 4 else 0.; views = sys.argv[5].split(',') if len(sys.argv) > 5 else ['side', 'front', 'top', 'back']; os.makedirs(out, exist_ok=True)
sc = start(int(os.environ.get('PCT', 45)), int(os.environ.get('SPP', 16))); sc.cycles.max_bounces, sc.cycles.diffuse_bounces = 4, 2
from ten.floor.made import *
D = data(kind, q); print(kind, len(D['V']), 'points', D['V'].min(0), D['V'].max(0)); V = bend(D['V']+D['C']*min(1, abs(a)/35.), math.radians(a), D['xb']); L = LOOKS[kind](); o = fast(kind, V, D['F'], [L[m] for m in D['mats']], D['M'], D['UV'], D['V'], D['A'])
cam = begin(50); s_ = daylight(az=float(os.environ.get('AZ', 235)), el=36, power=5.2, hex_='#FFF0DC', sky=.5, angle=.6); fl = principled('fl', '#1F5BEA', rough=.3, coat=.4); mesh_obj('f', [(-300, -300, 0), (300, -300, 0), (300, 300, 0), (-300, 300, 0)], [(0, 1, 2, 3)], fl, False)
area('fill', (40, -60, 60), (14, 0, 5), 50, 9000, '#DCE8FF')
P = dict(side=((15, -78, 12), (14.6, 0, 5.6), 85), front=((62, -40, 26), (15.5, 0, 5.2), 75), top=((26, -26, 62), (14.5, 0, 5), 70), back=((-42, -40, 20), (12, 0, 5.4), 75), inner=((8, 78, 14), (14.6, 0, 5.6), 85), toe=((52, -22, 16), (22, -1, 4.5), 110), lace=((34, -30, 34), (14, 0, 9.), 110), sole=((74, -10, 9), (12, 0, 7.), 80), heel=((-40, -18, 14), (3, 0, 6), 100))
for v in views:
    l, t, f = P[v]; look(cam, l, t, 0, f, 11, t); sc.render.resolution_x, sc.render.resolution_y = 1500, 1200; p = '%s/%s-%s' % (out, kind, v); shoot(p+'.exr'); G.save(p+'.jpg', G.finish3(G.load(p+'.exr'), 0, clean=1., bloom=.05, vig=.1, contrast=1.08)); os.remove(p+'.exr')

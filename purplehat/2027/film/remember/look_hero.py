"""python look_hero.py <blue|white> <variant> <pct> <spp> <out.jpg>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from phe3d import grade as G
from remember.hall import *
from remember.hero import Hero, base
c, v, pct, spp, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
reset(); setup(1080, 1920, spp, pct, blur=False, fps=24, view='Raw', bounces=5); az, el = ((66, 27), (118, 25), (52, 32), (80, 22))[v]
H = Hall(c, az=az, el=el, power=8.4 if c == 'blue' else 8.6, lit=(0, -60)); h = Hero(H.M); h.put(base(0, 0, math.radians((-60, -122, -60, -72)[v])), q=0.); ink = H.M['ink'] if c == 'white' else H.M['word']; dot = H.M['blue'] if c == 'white' else ink
road(['Remember', 'this chair'], 17.2, ink, (-40, -46, -46, -46)[v], -92, 1.75, dot=dot); H.view(*(((-2, -330, 104), (5, -20, 16), 40, .30, (0, -10, 40)), ((6, -330, 96), (0, -20, 24), 40, .30, (0, -10, 40)), ((-6, -300, 128), (2, -28, 16), 36, .30, (0, -10, 40)), ((0, -340, 70), (0, -20, 34), 42, .30, (0, -10, 40)))[v])
e = f'/tmp/lh_{c}_{v}.exr'; shoot(e); G.save(out, G.finish3(G.load(e), 1)); a = G.load(e); print('ok', c, v, 'floor', a[-60, a.shape[1]//2].round(2), 'top', a[20, 40].round(2))

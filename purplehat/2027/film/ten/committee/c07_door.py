"""504-552: the double door flies open. White light, silence. The four of them stop as they are, knotted, turned to the door."""
from ten.committee.things import *
from ten.committee.c06_all import papers
BOUNCES = (4, 2)
def opened(f): return back(ramp(f, 503.5, 511), 1.0) if f < 511 else 1.+.03*math.exp(-(f-511)/5.)*math.sin((f-511)*.8)
def dawn(FR, k=1., shine=1.):
    """The light behind the door, for everything that comes after it."""
    m = glow('c-dawn', '#F1F6FF', FR, lambda f: 2.3*shine); o = mesh_obj('beyond', [(-700, WY1+420, -300), (700, WY1+420, -300), (700, WY1+420, 700), (-700, WY1+420, 700)], [(0, 1, 2, 3)], m, False); o.visible_diffuse = o.visible_shadow = False
    mesh_obj('hall', [(-300, WY1, FLOOR), (300, WY1, FLOOR), (300, WY1+420, FLOOR), (-300, WY1+420, FLOOR)], [(0, 1, 2, 3)], principled('c-hall', '#DCE6FA', rough=.25), False)
    a = area('dawn', (0, WY1+30, 70), (0, 0, 10), 150, 1., '#F2F6FF', 190, 95); a.visible_glossy = False; bake_value(a.data, 'energy', FR, [1.+k*2.2e6*min(max(opened(f), 0), 1) for f in FR])
def build(F):
    FR = list(F); cam = begin(30); room(FR, door=opened, fill=lambda f: mix(.8, .30, ramp(f, 504, 512)), warm=.55); stand_(FR); papers(FR); dawn(FR)
    pc = shots([(501, (-12., -74., 14.), (0, 6, 22.), 4., 29, 6.3, (0, 0, 28), None), (512, (-6., -66., 5.5), (0, 20, 18.), -1., 26, 7., (0, 0, 28), out3), (556, (-2., -74., 5.), (0, 20, 18.), 0., 26, 7., (0, 0, 28), None)])
    Cam(cam, pc, FR); b = lambda f: ramp(f, 504, 509)*(1-.35*smooth(ramp(f, 516, 545))); return None, lambda f: dict(bloom=.11+.16*b(f), thr=1.1, vig=.17*(1-.5*b(f)), contrast=1.08, sat=1.02, ev=-.12+.10*b(f))

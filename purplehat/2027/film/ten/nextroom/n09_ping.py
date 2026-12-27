"""528-576. Silence, only the flame. A telephone on the counter lights up, buzzes on the stone, and the lens goes down to it: Ma's letters, one word a line."""
from ten.nextroom.flat import *
import ten.nextroom.moves as mv, ten.nextroom.ui as ui
from ten.nextroom.edit import START_ as S9
BOUNCES = (5, 3)
def counter(FR, mark=None):
    cam = begin(LENS8); world('#0B1020', '#1A120C', .10); stone(-60, 110); burner(FIRE); kitchen_things(); roti(FR, lambda f: 1.); flame_light(FR, lambda f: 1.+.15*math.sin((f-456)*2.3)+.10*math.sin((f-456)*5.1+1)); pendant(FR); crisp(); root, mt = telephone(MA, 90, 'hers-dark', 1.); return cam, root, mt
def lens(t): D, c = mv.reading_(t); return over(c[0], c[1], D)
def screens(FR, mt, k):
    """The picture on her telephone, frame by frame, and how bright it is."""
    im = {n: bpy.data.images.load(CACHE+n+'.png') for n in {ui.hers_name(f) for f in FR}}; tx = mt.node_tree.nodes[mt['tex']]; return lambda f: setattr(tx, 'image', im[ui.hers_name(f)])
def buzz(f):
    """It walks a little on the stone when it rings, twice."""
    t = f-ui.PING; k = (0 <= t < 7) or (10 <= t < 17); return (.05*(-1)**int(t)*k, .035*(-1)**int(t//2)*k, .004*(-1)**int(t)*k)
def build(F):
    FR = list(F); cam, root, mt = counter(FR); bake(root, FR, [Matrix.Translation(MA+Vector((*buzz(f)[:2], 0))) @ Matrix.Rotation(math.radians(90)+buzz(f)[2], 4, 'Z') for f in FR]); each = screens(FR, mt, 1.); g = area('herlight', (MA.x, MA.y, ZC+2.), (MA.x, MA.y, ZC+20), 7., 1., '#DCE6FF', 15.); bake_value(g.data, 'energy', FR, [0. if f < ui.PING else 2600. for f in FR]); g.visible_camera = False; g.visible_glossy = False
    Cam(cam, lambda f: lens(f-S9), FR); return each, lambda f: dict(bloom=.015, vig=.12, contrast=1.10, sat=1.04, ink=.010)

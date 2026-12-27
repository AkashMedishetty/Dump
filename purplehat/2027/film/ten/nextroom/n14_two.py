"""816-912. Straight down on the counter once more. Two telephones side by side: nought kilometres. "Say it in person.": one screen goes dark, then the other. The lens glides on over the black stone, and the words glide with it (words.js: the same numbers), as far as two cups of tea."""
from ten.nextroom.flat import *
import ten.nextroom.moves as mv
A14 = 816; BOUNCES = (5, 3); OFF = (840, 846); GLIDE = (846, 868); D14 = 1920*LENS8/36/40.                 # when your screen and hers go dark; so high that a cm is 40 pixels at 1080 x 1920
HERS_AT, YOURS_AT = (27.0, 287.0), (27.6, 297.9)                                              # where the two lie
def goes_dark(mt, FR, off):
    """A screen that is switched off: within two pictures."""
    e = next(q for q in mt.node_tree.nodes if q.type in ('EMISSION', 'BSDF_PRINCIPLED')); s = e.inputs['Strength' if e.type == 'EMISSION' else 'Emission Strength']; v = float(s.default_value); [mt.node_tree.links.remove(l) for l in list(s.links)]; bake_value(mt.node_tree, s.path_from_id('default_value'), FR, [v*(1-ramp(f, off, off+2)) for f in FR])
def build(F):
    FR = list(F); cam = begin(LENS8); world('#0B1020', '#1A120C', .10); stone(-70, 130); burner(FIRE); roti(FR, lambda f: 1.+.04*math.sin(f*.9)); flame_light(FR, lambda f: 1.+.15*math.sin(f*2.3)+.10*math.sin(f*5.1+1)); pendant(FR); crisp(); cup(72.2, 285.9, -128, 1, 2); cup(71.6, 299.3, -52, 4, 1)
    for at, turn, pic, k, cover, off in ((HERS_AT, 92, 'hers-reply', 1.4, True, OFF[1]), (YOURS_AT, 87.5, 'heard', 2.0, False, OFF[0])): r, m = telephone(Vector((*at, ZC)), turn, pic, k, cover); goes_dark(m, FR, off)
    Cam(cam, lambda f: over(38.5+15.25*smooth(ramp(f, *GLIDE)), 292.6, D14), FR); return None, lambda f: dict(bloom=.015, vig=.12, contrast=1.10, sat=1.04, ink=.010)

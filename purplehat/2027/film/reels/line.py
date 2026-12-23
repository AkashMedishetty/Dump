"""The brand film "Drop us a line." for quick.py (finals). Its sets are in ../line. Frames 620 to 759 are drawn by line/end.py."""
import importlib
from line.edit import CUTS as SHOTS
def shot(s):
    def build(F):
        import bpy; S = importlib.import_module('line.'+s); c = bpy.context.scene.cycles; c.max_bounces, c.diffuse_bounces, c.use_light_tree = getattr(S, 'BOUNCES', (4, 2))+(getattr(S, 'TREE', False),); return S.build(F)
    return build
CUTS = [(shot(s), a, b) for s, a, b in SHOTS if s != 'l13_drop']; N = 620
STILL = [(0, 19), (122, 133), (290, 303), (500, 509), (510, 519), (585, 619)]          # the holds: here the final may compute frames (see quick.py)
LOOK = dict(clean=1.)                                                                   # no violet and no pink where warm light meets blue (phe3d/grade.py: unmix)

"""276-372. The largest firework ever. All of it is drawn by fx.py; Blender only delivers a black picture of the right size."""
from ten.kit import *
BOUNCES = (0, 0)
def build(F): begin(50); world('#000000', None, 0.); bpy.context.scene.cycles.samples = 1; return None, lambda f: dict(bloom=0., vig=0., contrast=1., sat=1., ink=0.)

"""The services film "Give us an empty room." in the shape of a reel, for reel.py (previews) and quick.py (finals). Its sets are in ../room."""
import importlib
from room.edit import CUTS as SHOTS, END as N
def shot(s):
    def build(F): return importlib.import_module('room.'+s).build(F)
    return build
CUTS = [(shot(s), a, b) for s, a, b in SHOTS]; STILL = [(14, 50), (96, 113), (152, 161), (199, 209), (274, 285), (306, 317), (357, 377), (378, 388), (408, 425), (446, 473), (500, 521), (630, 665), (684, 712)]          # the holds: here the final may compute frames (see quick.py)
N = 720

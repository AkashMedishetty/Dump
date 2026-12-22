"""The services film "Give us an empty room." in the shape of a reel, for reel.py (previews) and quick.py (finals). Its sets are in ../room."""
import importlib
from room.edit import CUTS as SHOTS, END as N
def shot(s):
    def build(F): return importlib.import_module('room.'+s).build(F)
    return build
CUTS = [(shot(s), a, b) for s, a, b in SHOTS]; STILL = []

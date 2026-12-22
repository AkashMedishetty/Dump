"""The brand film "Remember this chair." in the shape of a reel, so that quick.py can finish it too. Its shots stay where they are, in ../remember/shots."""
import importlib
from remember.edit import CUTS as SHOTS, END as N
def shot(s):
    def build(F): return importlib.import_module('remember.shots.'+s).build(F)
    build.tree = s == 's09_arm'; return build                                                  # the skin is the one shot that needs the light tree
CUTS = [(shot(s), a, b) for s, a, b in SHOTS]; STILL = [(8, 44), (458, 479), (516, 539), (565, 610)]

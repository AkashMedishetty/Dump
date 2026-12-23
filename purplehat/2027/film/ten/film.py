"""Ten films, one per service. Each has its own folder with edit.py (cuts, words, hits), sets, words.js and sound.py. The rest is shared.
The film is chosen with FILM=<folder>, for example FILM=inn python ten/run.py all 0 720 33 6 <out>"""
import os, importlib
NAME = os.environ.get('FILM', 'inn'); E = importlib.import_module('ten.%s.edit' % NAME)
CUTS, BEAT, BAR, END = E.CUTS, E.BEAT, E.BAR, E.END; START = {s: a for s, a, b in CUTS}; LAST = getattr(E, 'LAST', END)          # LAST: the first frame that is drawn, not built
def shot(f):
    for s, a, b in CUTS:
        if a <= f < b: return s, f-a
def sets(s): return importlib.import_module('ten.%s.%s' % (NAME, getattr(E, 'SET', {}).get(s, s)))          # several words can share a set
def build(s):
    def go(F):
        import bpy; S = sets(s); c = bpy.context.scene.cycles; c.max_bounces, c.diffuse_bounces, c.use_light_tree = getattr(S, 'BOUNCES', (4, 2))+(getattr(S, 'TREE', False),); return S.build(F)
    return go

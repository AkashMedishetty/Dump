"""python stills.py <name|list> <percent> <samples> <out.png>      stills for the brand book, out of the film's own hall. Runs in Blender's own Python.
Every still is 2400 x 1350 at 100 percent unless it says otherwise. The film's shots are built as they are; only the camera is new."""
import sys, os, math; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'film'))
import numpy as np, bpy, importlib
from mathutils import Matrix, Vector, Quaternion
import remember.film as FM
from remember import hall
from remember.world import *
from phe3d import core, grade as G
from phe3d.core import *
def cam(loc, at, lens, fstop=8., focus=None, roll=0., up=None):
    """A still camera instead of the film's moving one. 24 mm across the short side of a 36 mm frame, like the film."""
    c = bpy.context.scene.camera; c.animation_data_clear(); c.data.animation_data_clear(); loc, at = Vector(loc), Vector(at); q = (facing(at-loc, up) if up else (at-loc).to_track_quat('-Z', 'Y')) @ Quaternion((0, 0, 1), math.radians(roll)); c.matrix_world = Matrix.LocRotScale(loc, q, Vector((1, 1, 1))); d = c.data; d.lens = lens; d.clip_end = 14000; d.dof.use_dof = True; d.dof.aperture_fstop = fstop; fo = Vector(focus) if focus is not None else at; d.dof.focus_distance = -(q.inverted() @ (fo-loc)).z
def shot(name, f): S = importlib.import_module('remember.shots.'+name); each, g = S.build(range(f-2, f+3)); return f, g
def quiet_words():
    """No lettering on the floor: hide everything that hangs under a 'road'."""
    for o in bpy.data.objects:
        q = o
        while q is not None and not q.name.startswith('road'): q = q.parent
        if q is not None or o.type == 'FONT': o.animation_data_clear(); o.hide_render = True
def mark(width=1500., dy=-10., f=606):
    """The finished mark from straight above."""
    f, g = shot('s10_mark', f); quiet_words(); lens = 200.; D = width*lens/36.; cam((0, dy, D), (0, dy, 0), lens, 8., up=(0, 1, 0)); return f, g
def cover(): return mark(1560., -14.)
def chair():
    """The opening picture, wide, without its line."""
    f, g = shot('s01_chair', 24); quiet_words(); cam((-34, -330, 150), (-74, 40, 40), 40, .5, (0, -8, 45)); return f, g
def chairhalf():
    """The film's own opening frame without its line, for one half of a page (960 x 1080)."""
    r = bpy.context.scene.render; r.resolution_x, r.resolution_y = 1920, 2160; f, g = shot('s01_chair', 30); quiet_words(); return f, g
def hallwide():
    """The chair back in its ring, in the white hall."""
    f, g = shot('s10_mark', 506); quiet_words(); x, y = DOT['E']; cam((x-60, y-350, 120), (x-118, y+60, 52), 38, .6, (x, y, 45)); return f, g
STILLS = dict(cover=cover, chairhalf=chairhalf, chair=chair, hallwide=hallwide)
if __name__ == '__main__':
    n, pct, spp, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    if n == 'list': print(' '.join(STILLS)); sys.exit()
    sc = FM.start(pct, spp); r = sc.render; r.resolution_x, r.resolution_y = 2400, 1350; f, g = STILLS[n](); hall.thrift(); sc.frame_set(f); t = out+'.exr'; shoot(t); q = g(f); q['sun'] = None if q.get('haze') == 0. else q.get('sun'); G.save(out, G.finish3(G.load(t), f, **q)); os.remove(t); print(n, out)

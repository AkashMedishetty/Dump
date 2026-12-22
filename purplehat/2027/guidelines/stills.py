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
def mark(width=1500., dy=-10., f=606):
    """The finished mark from straight above."""
    f, g = shot('s10_mark', f); [setattr(o, 'hide_render', True) for o in bpy.data.objects if o.type == 'FONT' or o.name.startswith('text')]; lens = 200.; D = width*lens/36.; cam((0, dy, D), (0, dy, 0), lens, 8., up=(0, 1, 0)); return f, g
def cover(): return mark(1560., -14.)
def chair():
    f, g = shot('s01_chair', 24); [o.animation_data_clear() or setattr(o, 'hide_render', True) for o in bpy.data.objects if o.name.startswith(('text', 'road')) or o.type == 'FONT']; cam((-30, -372, 74), (-62, 40, 62), 38, .5, (0, -8, 45)); return f, g
def names(): f, g = shot('s02_badges', 74); cam((-322, -58, 20), (-238, -14, 9), 30, .55, (-262, -36, 8), roll=0); return f, g
def sign(): f, g = shot('s06_sign', 209); cam((302, 566, 150), (262, 170, 190), 40, 1.2, (298, 175, 178)); return f, g
def cables(): f, g = shot('s04_cable', 146); return f, g
def cups(): f, g = shot('s07_chai', 244); return f, g
STILLS = dict(cover=cover, chair=chair, names=names, sign=sign, cables=cables, cups=cups)
if __name__ == '__main__':
    n, pct, spp, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    if n == 'list': print(' '.join(STILLS)); sys.exit()
    sc = FM.start(pct, spp); r = sc.render; r.resolution_x, r.resolution_y = 2400, 1350; f, g = STILLS[n](); hall.thrift(); sc.frame_set(f); t = out+'.exr'; shoot(t); q = g(f); q['sun'] = None if q.get('haze') == 0. else q.get('sun'); G.save(out, G.finish3(G.load(t), f, **q)); os.remove(t); print(n, out)

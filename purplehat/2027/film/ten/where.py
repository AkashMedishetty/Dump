"""Where things are in the picture, in pixels of 1080 x 1920, for the drawn layer.
FILM=inn python ten/where.py <scene> <frame,frame,...>          prints every point that the set names in WHERE = {name: (object, (x, y, z))}"""
import sys, os, json; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(H)]
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as W
from remember.film import start
from ten import film
s, F = sys.argv[1], [int(x) for x in sys.argv[2].split(',')]; sc = start(10, 1); film.build(s)(range(min(F)-2, max(F)+3)); P = film.sets(s).WHERE
def px(o, p): q = W(sc, sc.camera, o.matrix_world @ Vector(p)); return [round(v, 1) for v in (q.x*1080, (1-q.y)*1920, q.z)]
for f in F: sc.frame_set(f); print(json.dumps({'f': f, 't': f-film.START[s], **{k: px(o, p) for k, (o, p) in P.items()}}))

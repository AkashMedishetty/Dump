"""Type that hangs in the room. Two words sit at different depths, solved so that each camera reads a perfectly set line."""
import math
from functools import lru_cache
from mathutils import Vector
from phe3d.core import *
FACE = 'AnekLatin-ExpandedSemiBold'

@lru_cache(None)
def _font(face):
    from fontTools.ttLib import TTFont
    f = TTFont(f'/opt/phe/ttf/{face}.ttf'); return f.getBestCmap(), f['hmtx'].metrics, f['head'].unitsPerEm
def width(s, size, face=FACE): cm, hm, u = _font(face); return sum(hm[cm[ord(c)]][0] for c in s)/u*size

def set_line(words, size, right, gap=.25):
    """Centres of each word for a line that ends at `right` px from the axis."""
    x = right; out = {}
    for w in reversed(words): ww = width(w, size); out[w.lower()] = x-ww/2; x -= ww+gap*size
    return out

class Swap:
    """q and a: the same words in two orders. cam distance d, fpx = focal length in pixels at 1920 px height."""
    def __init__(s, q, a, d, fpx, z, size=80, right=-72, mat=None, z_cam=0.):
        s.d, s.fpx, s.size, s.z = d, fpx, size, z; s.mat = mat or emission('type', '#FFFFFF', 1.); Q = set_line(q, size, right); A = set_line(a, size, right); s.items = []
        for wq in q:
            k = wq.lower(); wa = next(w for w in a if w.lower() == k); X1, X2 = Q[k]/fpx, A[k]/fpx; x = X1*d*(1+X2)/(1+X1*X2); y = X2*(d-x); s.items.append((k, wq, wa, x, y))
        s.obj = {}
        for k, wq, wa, x, y in s.items:
            s.obj[k] = [text(wq, 1, s.mat, face=FACE, align='CENTER'), text(wa, 1, s.mat, face=FACE, align='CENTER') if wa != wq else None]
            for o in s.obj[k]:
                if o: o.data.align_y = 'BOTTOM_BASELINE'; o.visible_shadow = False; o.visible_glossy = False; o.visible_diffuse = False; o.visible_transmission = False
    def update(s, cam, ang, key=False, turn=None):
        """turn: 0..90, where the words are on their own quarter turn. They stay perfectly set while the camera only drifts,
        and really change places in depth while it whips. Always on the focal plane, always one size, always one baseline."""
        turn = ang if turn is None else turn; r = math.radians(turn); C = Vector((s.d*math.sin(r), -s.d*math.cos(r), 0)); fw = Vector((-math.sin(r), math.cos(r), 0)); rt = Vector((math.cos(r), math.sin(r), 0))
        q = cam.rotation_quaternion; loc = Vector(cam.location); f = q @ Vector((0, 0, -1)); right = q @ Vector((1, 0, 0)); up = q @ Vector((0, 1, 0)); base = Vector((0, 0, s.z))-loc; d0 = base.dot(f); u0 = base.dot(right)/d0; v0 = base.dot(up)/d0
        for k, wq, wa, x, y in s.items:
            P = Vector((x, y, 0))-C; sx = P.dot(rt)/P.dot(fw); p = loc+(f+right*(u0+sx)+up*v0)*d0; sc = s.size/s.fpx*d0
            for i, o in enumerate(s.obj[k]):
                if not o: continue
                o.rotation_mode = 'QUATERNION'; o.location = p; o.rotation_quaternion = q; o.scale = (sc,)*3; o.hide_render = (i == 0 and turn > 45 and s.obj[k][1] is not None) or (i == 1 and turn <= 45)
                if key is not False:
                    for c in ('location', 'rotation_quaternion', 'scale', 'hide_render'): o.keyframe_insert(c, frame=key)

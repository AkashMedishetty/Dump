"""One world for the whole film. Every thing has a clock of its own; a shot only says what each thing does on frame f, and where the camera is."""
import bpy, math, numpy as np
from mathutils import Matrix, Vector, Quaternion
from phe3d.core import *
from the_chair.chair import Chairs, base
from the_chair.table import *
from the_chair.things import *
from the_chair.rig import *
from the_chair import plan as PL
from rain_1610.page import mat_ink

SEAT = 1.5
def fold_pose(t):
    """One chair shutting itself, t in frames from the start of its move: crouch, hop, snap, fall flat, one bounce. Returns q, tip, hop."""
    if t <= 0: return 0., 0., 0.
    q = clamp(in2(ramp(t, 1.0, 4.6))*1.02); hop = .42*math.sin(math.pi*ramp(t, .6, 6.2))**.9 if t < 6.2 else 0.; tip = in2(ramp(t, 3.4, 8.2)); b = .05*abs(math.sin((t-8.2)*1.15))*math.exp(-(t-8.2)/1.8) if t > 8.2 else 0.; return q, tip-b, hop
def open_pose(t):
    """The same chair standing up and snapping open: kicks off its back, opens in the air, lands. Clack at t = 6."""
    if t <= 0: return 1., 1., 0.
    tip = 1-out3(ramp(t, 0, 3.6)); q = 1-back(ramp(t, 2.0, 6.0), 1.1); hop = .55*math.sin(math.pi*ramp(t, .2, 6.0)); r = -.05*math.sin((t-6)*1.5)*math.exp(-(t-6)/2.2) if t > 6 else 0.; return clamp(q+r, -.06, 1), tip, hop

class World:
    def __init__(s, labels=True):
        s.M = mats(); s.ground = PL.ground(); s.wi, s.so = PL.draw(labels); s.cam = camera(lens=70); s.cam.data.clip_end = 6000; s.cam.data.clip_start = .3; s.seat = seats(SEAT); r = np.random.default_rng(4); s.jit = r.normal(0, 1, (len(s.seat), 3)); s.anim = []
    # ---- light
    def day(s, el=26, az=205, power=9.0, bars=((-30, 3), (-16.5, 3), (14, 3), (27.5, 3)), at_=(0, 0, 0), warm='#FFE9CF', sky=.30, drift_=0.):
        el, az = math.radians(el), math.radians(az); d = Vector((-math.cos(el)*math.cos(az), -math.cos(el)*math.sin(az), -math.sin(el))); s.sun = sun('sun', d, power, warm, .45); world('#BFD2FB', '#5B6FB0', sky); b1 = d*-160; sd = d.cross(Vector((0, 0, 1))).normalized(); up = sd.cross(d).normalized(); blk = principled('blk', '#07070B', rough=.9); s.bars = []
        for a, w in bars: q = b1+sd*a+Vector(at_); o = mesh_obj('bar', [tuple(q-sd*w/2-up*220), tuple(q+sd*w/2-up*220), tuple(q+sd*w/2+up*220), tuple(q-sd*w/2+up*220)], [(0, 1, 2, 3)], blk); o.visible_camera = o.visible_glossy = False; s.bars.append(o)
        s.sd = sd; w = mesh_obj('win', [(-190, 150, 20), (60, 210, 20), (60, 210, 140), (-190, 150, 140)], [(0, 1, 2, 3)], emission('win', '#FFFFFF', 1.8)); w.visible_camera = w.visible_diffuse = False
    # ---- the things
    def chairs(s, fn, frames, only=None):
        """fn(i, column, row, s_along, f) -> (q, tip, hop)"""
        S = s.seat; s.C = Chairs('w', (s.M['steel'], s.M['gloss'], s.M['gloss']), len(S)); from the_chair.chair import pose
        for i, (x, y, face, l, k) in enumerate(S):
            B = base(x+.02*s.jit[i, 0], y+.02*s.jit[i, 1], face+.022*s.jit[i, 2], SEAT); P = [pose(*fn(i, i//4, k, l, f)) for f in frames]
            for j, o in enumerate(s.C.obs[i]): bake(o, frames, [B @ p[j] for p in P])
    def words(s, L, x, y, size, lead=1.12, mat=None, dot=True, rot=0.):
        out = []; m = mat or s.wi; z = .0125
        for i, w in enumerate(L):
            yy = y-i*size*lead; t = text(w, size, m, (x, yy, z), rot=(0, 0, rot), align='LEFT'); bpy.context.view_layer.update(); out.append(t)
            if dot and i == len(L)-1: r = size*.115; d = lathe('dot', [(0, .014), (r, .014), (r, 0)], m, 40); d.location = (x+t.dimensions.x+r*2.1, yy-size*.262+r*.2, 0); out.append(d)
        return out
    def camera(s, fn, frames): Cam(s.cam, fn, frames)

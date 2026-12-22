"""One world for the whole film. World(colour) builds the hall and the things a shot asks for, each at rest in its place on the mark.
A shot then says what each thing does on every frame, and where the camera is. Global frame numbers run through the whole film."""
import bpy, math, numpy as np
from mathutils import Matrix, Vector, Quaternion
from phe3d.core import *
from remember.floor import *
from remember.hall import *
from remember.hero import Hero, base, on_dot, pose
from remember.things import *
from remember.rig import *
T0 = 6                                                                                       # hits fall on frames 6, 18, 30 ... (120 bpm at 24 fps, 12 frames a beat)
def beat(k): return T0+12*k
SUN = dict(blue=dict(az=66, el=27, power=8.4), white=dict(az=66, el=34, power=6.6, sky=.60, glass=2.2, sun_hex='#FFEFD6', sky_hex=('#7FB2FF', '#4C8CFF')))
KIND = dict(badges=Badges, carpet=Carpet, cable=Cable, sign=Sign, queue=Queue, tray=Tray, reel=Reel)

class World:
    def __init__(s, colour='blue', things=(), chair=False, ring=True, lit=(395.6, -190.), **hall):
        k = dict(SUN[colour]); k.update(hall); s.colour = colour; s.H = Hall(colour, lit=lit, **k); s.M, s.C, s.cam = s.H.M, cast(colour), s.H.cam
        for n in KIND: setattr(s, n, KIND[n](s.C) if n in things else None)
        s.chair = Hero(s.M) if chair else None; s.paint = s.M['word'] if colour == 'blue' else s.M['ink']
        if ring: m = mat_paint('ring-'+colour, '#FFFFFF' if colour == 'blue' else BLUE, .3); s.ring = Ink(.05).ring(DOT['E'], RD+7, 3.2, (10., 6.4)).done(m, 'ring')
    def camera(s, fn, frames): Cam(s.cam, fn, frames)
    def words(s, lines, size, x, y, stretch=1., rot=0., al='LEFT', dot=None, mat=None, face='AnekLatin-ExpandedSemiBold', lead=1.12): return road(lines, size, mat or s.paint, x, y, stretch, lead, face, al, rot, .06, dot or (s.M['blue'] if s.colour == 'white' else s.paint))
    def sun_at(s):
        """Where the sun's own direction meets the picture now (0..1, 0..1), or None when it is behind the lens. For the light shafts."""
        sc = bpy.context.scene; c = s.cam; mw = c.matrix_world; d = mw.to_3x3().inverted() @ (-s.H.dir)
        if d.z > -.05: return None
        f = c.data.lens/36.; w, h = sc.render.resolution_x, sc.render.resolution_y; return (.5+f*(d.x/-d.z)*h/w, .5-f*(d.y/-d.z))
DUST = False                                                                                # at full size the grains read as scratches and snow: the air stays clean
def motes(n, box, r=(.05, .16), seed=2, strength=1.5, drift_=None, frames=None):
    """Dust in the light: little bright grains that only the lens sees. box = x0, x1, y0, y1, z0, z1."""
    if not DUST: return
    g = rng_(seed); P = g.uniform((box[0], box[2], box[4]), (box[1], box[3], box[5]), (n, 3)); R = g.uniform(*r, n)*np.where(g.random(n) < .08, 1.8, 1); O = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]); F0 = np.array([(4, 0, 2), (4, 2, 1), (4, 1, 3), (4, 3, 0), (5, 2, 0), (5, 1, 2), (5, 3, 1), (5, 0, 3)]); V = (P[:, None]+R[:, None, None]*O[None]).reshape(-1, 3); F = (F0[None]+6*np.arange(n)[:, None, None]).reshape(-1, 3); o = mesh_obj('motes', V, [tuple(f) for f in F], emission('mote', '#FFF6E6', strength)); o.visible_diffuse = o.visible_glossy = o.visible_shadow = False
    if frames is not None: v = np.array(drift_ or (.10, -.05, .04)); bake(o, frames, [Matrix.Translation(Vector(v*(f-frames[0]))) for f in frames])
    return o
def grade(w, **k):
    """Standard finish for a shot in the hall: pass extra finish3 options as keywords, haze is the light in the air."""
    base = dict(air=(.70, .87, 1.), fade=.12, contrast=1.16, sat=1.06, desat=.06, sky=1.) if w.colour == 'blue' else {}          # the blue hall: light in the air is blue, and blue keeps its strength up to the highlights
    def g(f): q = dict(sun=w.sun_at() if w.colour == 'blue' or k.get('haze') else None, **base); q.update(k); return q
    return g

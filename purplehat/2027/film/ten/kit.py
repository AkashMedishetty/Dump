"""Shared by the sets of all ten films. Everything of "Drop us a line." is here too (line/kit.py, line/props.py), but cuts and knocks come from the film that is being made. 1 unit = 1 cm."""
from line.props import *
from line import kit as _k
from ten import film
from ten.film import START, CUTS, BEAT, BAR
import remember.rig as _rig, functools
HITS = getattr(film.E, 'HITS', ()); CALM = getattr(film.E, 'CALM', ())          # knocks: (frame, degrees); calm: (from, to) without a hand on the camera
def shake(f):
    """Right, up and roll in degrees: a slow breath, and a knock that dies in half a beat."""
    n = lambda s, *w: sum(a*math.sin(2*math.pi*h*f/24.+s*7.1+i*2.3) for i, (a, h) in enumerate(w)); q = 1.
    for a, b in CALM: q = min(q, 1-smooth(ramp(f, a-10, a))*(1-smooth(ramp(f, b, b+10))))
    x, y, r = (q*v for v in (n(1, (.13, .43), (.07, 1.07), (.03, 2.9)), n(2, (.12, .37), (.07, 1.21), (.035, 3.3)), n(3, (.16, .29), (.07, .83))))
    for i, (h, a) in enumerate(HITS):
        d = f-h
        if 0 <= d < 14: k = 2.*a*math.exp(-d/2.6); y += k*math.cos(d*2.35); x += .45*k*math.sin(d*2.0+.6)*(1 if i % 2 else -1); r += .55*k*math.cos(d*1.8+.4)*(-1 if i % 2 else 1)
    return x, y, r
_k.shake = shake                                                                          # line.kit.Cam asks this one now
def square(D, y, x=.5, lens=50, **k):
    """A still pose looking straight along +y from D cm away, with the point (0, 0, 0) at height y and x of the picture (0..1)."""
    h = D*18/lens; return dict(loc=((.5-x)*2*h*9/16, -D, (y-.5)*2*h), at=((.5-x)*2*h*9/16, 0, (y-.5)*2*h), lens=lens, **k)
def turned_(name, prof, mat, seg=64, parent=None, loc=(0, 0, 0), axis='z'):
    """A lathe standing on its axis: z up, or lying along x or y."""
    o = lathe(name, prof, mat, seg, parent, loc); o.rotation_euler = dict(z=(0, 0, 0), x=(0, math.pi/2, 0), y=(-math.pi/2, 0, 0))[axis]; return o
def glow(name, hex_, F, fn):
    """A light source whose strength follows fn(f)."""
    m = emission(name, hex_, 1.); e = next(q for q in m.node_tree.nodes if q.type == 'EMISSION'); bake_value(m.node_tree, e.inputs[1].path_from_id('default_value'), F, [float(fn(f)) for f in F]); return m
def solid(s, size, mat, depth=1., bevel=.05, face='AnekLatin-ExpandedExtraBold', name='letter'):
    """Letters as separate solids: a list of (letter, object, x of its middle, width), first letter starting at x = 0, standing on y = 0, front at z = depth."""
    out, x = [], 0.
    for ch in s:
        w = advance(ch, size, face)
        if ch != ' ': o = text(ch, size, mat, (0, 0, 0), (0, 0, 0), face, depth, 'LEFT', None, bevel); o.data.align_y = 'TOP_BASELINE'; o.name = name; out.append((ch, o, x+w/2, w))
        x += w
    return out
@functools.lru_cache(4000)
def advance(s, size, face='AnekLatin-ExpandedExtraBold'):
    """Width of a piece of type in the units of Blender's text object of this size."""
    from PIL import ImageFont
    f = ImageFont.truetype('/opt/phe/ttf/%s.ttf' % face, 1000); return f.getlength(s)/1000*size*TYPE_K
TYPE_K = .8757                                                                            # Blender draws this face a little smaller than its em

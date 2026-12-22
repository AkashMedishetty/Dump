"""The hall. 1 unit = 1 cm, everything life size. The PhE mark lies on the floor 8.4 m wide; every thing in the film stands on its own part of it."""
import math, numpy as np, bpy
from mathutils import Matrix, Vector
from phe3d.core import *
from kill_the_lights.plate import node_kit

K = 840/LW; W = LOGO['w']*K; RD = LOGO['rd']*K                                             # stroke 45.9 wide, dots 48.8 across
def C(x, y): return ((x-LW/2)*K, -(y-LH/2)*K)
DOT = {d['id']: C(d['x'], d['y']) for d in LOGO['dots']}
_P = {}
def path(id_, step=1.):
    """The stroke's centre line, evenly spaced, with unit tangents and left-hand normals."""
    if (id_, step) in _P: return _P[id_, step]
    p = np.array([C(*q) for q in stroke(id_)['pts']]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = max(2, int(round(d[-1]/step))+1); u = np.linspace(0, d[-1], n)
    q = np.stack([np.interp(u, d, p[:, 0]), np.interp(u, d, p[:, 1])], 1); t = np.gradient(q, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; _P[id_, step] = (u, q, t, np.stack([-t[:, 1], t[:, 0]], 1)); return _P[id_, step]
def length(id_): return path(id_)[0][-1]
def at(id_, s, off=0.):
    """Point and direction at arc length s (runs straight on past both ends), moved off to the left of the way."""
    u, q, t, n = path(id_); L_ = u[-1]; c = min(max(s, 0), L_); x = np.array([np.interp(c, u, q[:, 0]), np.interp(c, u, q[:, 1])]); a = float(np.interp(c, u, np.unwrap(np.arctan2(t[:, 1], t[:, 0])))); d = np.array([math.cos(a), math.sin(a)]); return x+d*(s-c)+off*np.array([-d[1], d[0]]), a
def outline(id_, h=None):
    """Closed outline of a stroke, counter-clockwise, round ends, half width h."""
    u, q, t, n = path(id_); h = h or W/2; a = np.linspace(math.pi/2, -math.pi/2, 36); P = np.vstack([q-n*h, [q[-1]+t[-1]*h*math.cos(b)-n[-1]*h*math.sin(b) for b in a], (q+n*h)[::-1], [q[0]-t[0]*h*math.cos(b)+n[0]*h*math.sin(b) for b in a]]); return P
def fits(s, off, L_, pad=0.):
    """Is a point inside the stroke, round ends included?"""
    r = W/2-pad; return abs(off) <= r and (0 <= s <= L_ or (s < 0 and s*s+off*off <= r*r) or (s > L_ and (s-L_)**2+off*off <= r*r))

# ------------------------------------------------------------------ the floor
def mat_floor(name='floor', hex_=BLUE, low='#1D54D6'):
    """Studio floor paint: rolled on, dead flat colour, a little satin; the life is in the roughness, a few scuffs and swept dust."""
    m = principled(name, hex_, rough=.5, spec=.35); b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); N, K_, M, rng, noise, mix, mapping, attr, bump, flakes = node_kit(m); tc = N('ShaderNodeTexCoord'); P = tc.outputs['Object']
    big = noise(P, .006, 6, .6); roll = noise(mapping(P, (1, .06, 1)), .11, 4, .6); fine = noise(P, .9, 4, .65); grit = noise(P, 5.5, 3, .6); scuff = noise(mapping(P, (1, .10, 1)), .05, 8, .72, 1.2); K_(mix(rng(M('ADD', M('MULTIPLY', big, .6), M('MULTIPLY', roll, .4)), .36, .64, 0, 1, True), low, hex_), b.inputs['Base Color'])
    r = M('ADD', rng(M('ADD', M('MULTIPLY', big, .5), M('MULTIPLY', fine, .5)), .35, .65, .36, .56), M('MULTIPLY', rng(scuff, .60, .66, 0, 1, True), -.10)); K_(r, b.inputs['Roughness']); K_(bump(M('ADD', M('MULTIPLY', fine, .5), M('MULTIPLY', grit, .5)), .16, .05), b.inputs['Normal']); return m

def mat_paint(name, hex_, worn=.5):
    """Stencil paint on that floor: the same skin, a hair of wear at the edges and where feet go."""
    m = principled(name, hex_, rough=.55, spec=.3); b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); N, K_, M, rng, noise, mix, mapping, attr, bump, flakes = node_kit(m); tc = N('ShaderNodeTexCoord'); g = N('ShaderNodeNewGeometry'); P = g.outputs['Position']; wear = rng(M('ADD', M('MULTIPLY', noise(P, .55, 6, .72), .6), M('MULTIPLY', noise(P, .05, 4, .6), .4)), .60, .66, 0, worn, True); K_(mix(wear, hex_, '#5E8DF4'), b.inputs['Base Color']); K_(bump(noise(P, 1.2, 4, .6), .15, .05), b.inputs['Normal']); return m

class Ink:
    """Flat strips of paint or tape, collected and laid as one mesh."""
    def __init__(s, z=.05): s.V, s.F, s.n, s.z = [], [], 0, z
    def poly(s, P, z=None):
        P = np.asarray(P, float); s.V.append(np.c_[P, np.full(len(P), s.z if z is None else z)]); s.F.append(tuple(range(s.n, s.n+len(P)))); s.n += len(P); return s
    def line(s, pts, w=2.):
        P = np.asarray(pts, float); t = np.gradient(P, axis=0) if len(P) > 2 else np.repeat((P[1]-P[0])[None], 2, 0); t = t/np.maximum(np.linalg.norm(t, axis=1), 1e-9)[:, None]; n = np.stack([-t[:, 1], t[:, 0]], 1)*w/2; m = len(P); s.V.append(np.vstack([np.c_[P+n, np.full(m, s.z)], np.c_[P-n, np.full(m, s.z)]])); s.F += [(s.n+m+i, s.n+m+i+1, s.n+i+1, s.n+i) for i in range(m-1)]; s.n += 2*m; return s
    def dash(s, pts, w=2., on=9., off=5.):
        P = np.asarray(pts, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(1, round(d[-1]/(on+off))); k = d[-1]/n/(on+off); on, off = on*k, off*k; x = 0
        while x < d[-1]-on*.5: e = min(x+on, d[-1]); u = np.r_[x, d[(d > x) & (d < e)], e]; s.line(np.stack([np.interp(u, d, P[:, 0]), np.interp(u, d, P[:, 1])], 1), w); x += on+off
        return s
    def ring(s, c, r, w=2., dash=None): a = np.linspace(0, 2*math.pi, 160); p = np.stack([c[0]+r*np.cos(a), c[1]+r*np.sin(a)], 1); return s.dash(p, w, *dash) if dash else s.line(p, w)
    def cross(s, x, y, r=8., w=2., rot=0.): a = np.array([math.cos(rot), math.sin(rot)])*r; b = np.array([-a[1], a[0]]); c = np.array([x, y]); return s.line([c-a, c+a], w).line([c-b, c+b], w)
    def arrow(s, a, b, w=1.6, h=9.):
        a, b = np.array(a, float), np.array(b, float); d = (b-a)/np.linalg.norm(b-a); n = np.array([-d[1], d[0]]); s.line([a, b-d*h*.8], w); return s.poly([b, b-d*h+n*h*.42, b-d*h-n*h*.42])
    def dim(s, a, b, off, w=1., tick=8.):
        a, b = np.array(a, float), np.array(b, float); t = (b-a)/np.linalg.norm(b-a); n = np.array([-t[1], t[0]]); p, q = a+n*off, b+n*off; s.line([p, q], w); k = (t+n)*tick/2
        for c, e in ((p, a), (q, b)): s.line([c-k, c+k], w*1.7).line([e+n*5*np.sign(off), c+n*4*np.sign(off)], w*.8)
        return (p+q)/2, math.atan2(t[1], t[0])
    def done(s, mat, name='paint'): return mesh_obj(name, np.vstack(s.V), s.F, mat, smooth=False)

def label(s, size, mat, x, y, rot=0., al='LEFT', face='AnekLatin-ExpandedMedium', z=.055): return text(s, size, mat, (x, y, z), rot=(0, 0, rot), align=al, face=face)

def marks(gap=None):
    """What a crew marks out on a floor before the load-in: the grid, a dashed line round every place, sizes, small words. Every number is the true one."""
    wh, so = mat_paint('paint-white', '#FFFFFF'), mat_paint('paint-soft', '#5C8AF6', .3); a, b = Ink(.05), Ink(.03)
    for x in range(-900, 901, 100): b.line([(x, -1300), (x, 1300)], .8 if x % 500 else 1.6)
    for y in range(-1300, 1301, 100): b.line([(-900, y), (900, y)], .8 if y % 500 else 1.6)
    for x in range(-600, 601, 300):
        for y in range(-900, 901, 300): a.cross(x, y, 7, 1.4)
    for i in ('P', 'h-stem', 'h-arch', 'E-top', 'E-bowl'): o = outline(i, W/2+6); a.dash(np.vstack([o, o[:1]]), 1.5, 9, 4.5)
    for k, c in DOT.items():
        a.ring(c, RD+6, 1.5, (9, 4.5))
        for q in range(4): d = np.array([math.cos(q*math.pi/2), math.sin(q*math.pi/2)]); a.line([np.array(c)+d*(RD+10), np.array(c)+d*(RD+17)], 1.2)
    x0, y0 = C(0, 0); x1, y1 = C(LW, LH); p, r = a.dim((x0, y0), (x1, y0), 44); label('8.40 m', 11, wh, p[0], p[1]+11, r, 'CENTER'); p, r = a.dim((x1, y1), (x1, y0), -38); label('3.06 m', 9, wh, p[0]+10, p[1], r, 'CENTER')
    c = np.array(C(96.35, 57.51)); e = c+45.51*K*np.array([math.cos(.62), math.sin(.62)])*.70; a.arrow(c, e, 1.2, 7).cross(*c, 7, 1.4); label('0.87 m', 7, wh, *(c+(e-c)*.42+np.array([-4, 6.5])), .62, 'CENTER'); a.cross(*C(231.74, 113.59), 7, 1.4).cross(*C(361.64, 107.98), 7, 1.4)
    return wh, so, a, b

def ground(size=5200): return rbox('floor', size, size, 4, .1, mat_floor(), loc=(0, 0, -2))

"""The ground of the whole film: a floor plan printed in white on electric-blue paper. All lines are geometry, so they stay sharp at any distance. 1 unit = 1 cm."""
import math, numpy as np
from phe3d.core import *
from the_chair.table import *
from rain_1610.page import mat_paper, mat_ink

class Ink:
    """Collects flat strips of ink and prints them as one mesh."""
    def __init__(s, z=.006): s.V, s.F, s.n, s.z = [], [], 0, z
    def line(s, pts, w=.05, closed=False):
        P = np.asarray(pts, float); P = np.vstack([P, P[:1]]) if closed else P; t = np.gradient(P, axis=0) if len(P) > 2 else np.repeat((P[1]-P[0])[None], 2, 0); t = t/np.maximum(np.linalg.norm(t, axis=1), 1e-9)[:, None]; n = np.stack([-t[:, 1], t[:, 0]], 1)*w/2; m = len(P); s.V.append(np.vstack([np.c_[P+n, np.full(m, s.z)], np.c_[P-n, np.full(m, s.z)]])); s.F += [(s.n+m+i, s.n+m+i+1, s.n+i+1, s.n+i) for i in range(m-1)]; s.n += 2*m; return s
    def dash(s, pts, w=.05, on=.9, off=.5):
        P = np.asarray(pts, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; x = 0
        while x < d[-1]-.05: u = np.r_[x, d[(d > x) & (d < min(x+on, d[-1]))], min(x+on, d[-1])]; s.line(np.stack([np.interp(u, d, P[:, 0]), np.interp(u, d, P[:, 1])], 1), w); x += on+off
        return s
    def arc(s, c, r, a0, a1, w=.05, dash=None): a = np.linspace(a0, a1, max(8, int(abs(a1-a0)*r*4))); p = np.stack([c[0]+r*np.cos(a), c[1]+r*np.sin(a)], 1); return s.dash(p, w, *dash) if dash else s.line(p, w)
    def cross(s, x, y, r=.5, w=.04): return s.line([(x-r, y), (x+r, y)], w).line([(x, y-r), (x, y+r)], w)
    def head(s, p, a, r=.6):
        b = s.n; s.V.append(np.array([(p[0]+r*math.cos(q), p[1]+r*math.sin(q), s.z) for q in (a, a+2.62, a-2.62)])); s.F.append((b, b+1, b+2)); s.n += 3; return s
    def dim(s, a, b, off, w=.035, tick=.5):
        """Dimension line between a and b, moved off to the left, with ticks."""
        a, b = np.array(a, float), np.array(b, float); t = (b-a)/np.linalg.norm(b-a); n = np.array([-t[1], t[0]]); p, q = a+n*off, b+n*off; s.line([p, q], w); k = (t+n)*tick/2
        for c, e in ((p, a), (q, b)): s.line([c-k, c+k], w*1.6).line([e+n*.4*np.sign(off), c+n*.35*np.sign(off)], w*.8)
        return (p+q)/2+n*.55, math.atan2(t[1], t[0])
    def done(s, mat, name='lines'): return mesh_obj(name, np.vstack(s.V), s.F, mat, smooth=False)

def offset_outline(id_, grow):
    """Closed outline of a stroke, grown by some centimetres."""
    u, q, t, n = path(id_); h = W/2+grow; a = np.linspace(math.pi/2, -math.pi/2, 30); return np.vstack([q+n*h, [q[-1]+t[-1]*h*math.cos(b)+n[-1]*h*math.sin(b) for b in a], (q-n*h)[::-1], [q[0]-t[0]*h*math.cos(b)-n[0]*h*math.sin(b) for b in a]])

def ground(hex_=BLUE, low='#1E57DA', size=460): return rbox('ground', size, size, .4, .05, mat_paper('ground', hex_, k=.38, low=low, tooth=.6), loc=(0, 0, -.2))

def plan(white=None, soft=None, labels=True, seats=True):
    white = white or mat_ink('ink-white', '#FFFFFF'); soft = soft or mat_ink('ink-soft', '#6E9BFF'); a, b = Ink(.006), Ink(.004); F, FM = 'AnekLatin-ExpandedSemiBold', 'AnekLatin-ExpandedMedium'; T = lambda s, sz, x, y, rot=0., al='LEFT', m=white, f=FM: text(s, sz, m, (x, y, .007), rot=(0, 0, rot), align=al, face=f)
    for x in np.arange(-150, 151, 10): b.line([(x, -160), (x, 160)], .03 if x % 50 else .06)
    for y in np.arange(-160, 161, 10): b.line([(-150, y), (150, y)], .03 if y % 50 else .06)
    for x in np.arange(-150, 151, 50):
        for y in np.arange(-150, 151, 50): a.cross(x, y, .9, .05)
    for i in ('P', 'h-stem', 'h-arch', 'E-top', 'E-bowl'): o = offset_outline(i, .85); a.dash(np.vstack([o, o[:1]]), .055, 1.5, .55)
    for k, c in DOT.items(): a.arc(c, RD+.85, 0, 2*math.pi, .055, (1.1, .5)); a.line([(c[0]-RD-2.2, c[1]), (c[0]-RD-1.2, c[1])], .045).line([(c[0]+RD+1.2, c[1]), (c[0]+RD+2.2, c[1])], .045).line([(c[0], c[1]-RD-2.2), (c[0], c[1]-RD-1.2)], .045)
    return a, b, white, soft, T

def dress(a, b, white, soft, T):
    """The small print a planner would put there. Every number is the true one."""
    x0, y0 = C(0, 0); x1, y1 = C(LW, LH); p, r = a.dim((x0, y0), (x1, y0), 7); T('138.0', .9, p[0], p[1]+.35, r, 'CENTER'); p, r = a.dim((x1, y1), (x1, y0), -6); T('50.2', .9, p[0]+1.1, p[1], r, 'CENTER')
    c = np.array(C(96.35, 57.51)); e = c+45.51*K*np.array([math.cos(.6), math.sin(.6)]); a.line([c, e], .035); a.cross(*c, .8); T('R 14.3', .8, *(c+(e-c)*.45+np.array([-.5, .7])), .6)
    c = np.array(C(231.74, 113.59)); a.cross(*c, .8); e = c+44.5*K*np.array([math.cos(2.3), math.sin(2.3)]); a.line([c, e], .035); T('R 14.0', .8, *(c+(e-c)*.62+np.array([.2, .8])), 2.3-math.pi); c = np.array(C(361.64, 107.98)); a.cross(*c, .8)
    for i, s in enumerate('ABCD'): q, an = at('P', -2.6, (i-1.5)*1.86); T(s, .62, q[0], q[1], 0, 'CENTER')
    for i in range(0, 60, 5): q, an = at('P', .8+i*1.64, -W/2-1.55); T(str(i+1), .5, q[0], q[1], an-math.pi/2, 'CENTER')
    q = C(330, 88); T('In', 1.0, q[0]+6.2, q[1]+.4); a.line([(q[0]+9.2, q[1]+.4), (q[0]+14, q[1]+.4)], .06).head((q[0]+14.6, q[1]+.4), 0, .55); x, y = C(0, 205); T('PurpleHat Events', 1.5, x, y, f='AnekLatin-ExpandedSemiBold'); T('Hyderabad. Sheet 1 of 1. Scale 1:1', .85, x, y-2.1); a.line([(x, y+2.4), (x1, y+2.4)], .06)

def draw(labels=True):
    a, b, w, s, T = plan()
    if labels: dress(a, b, w, s, T)
    a.done(w, 'plan'); b.done(s, 'grid'); return w, s

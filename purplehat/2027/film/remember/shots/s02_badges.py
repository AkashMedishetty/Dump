"""50-90. Out of the seat's blue: the blue head of a name badge. It tips away and 335 badges go down like dominoes: away from us, round the bend under
the windows, and back at the lens. The last one hesitates. Then it falls on us: white."""
from remember.world import *
RUN = lambda f: float(keys(f, [(52, -12), (56, 60, in2), (69, 385, lambda t: t), (83, 632, lambda t: t)]))
def build(F):
    w = World('blue', ('badges',), ring=False, lit=(-300, 50), fill=1.5); b = w.badges; L = length('P'); last = int(np.argmax(np.where(b.lane == 1, b.s, -1))); row = b.s > L-46; nudge = np.where(row, 1.4*b.jit[:, 1], 0)
    def ang(f):
        a = b.fall(RUN(f), 74., 5.); d = np.clip((RUN(f)-b.s-3*b.jit[:, 0])/74., 0, 1); a = 90-(90-b.REST)*d**2.1; over = settle(f, 0, 1, 1) if False else 0.
        x = f-82.; a[last] = 90 if x < 0 else 90+(-7*math.sin(min(x, 3.2)*.98)*(x < 3.2)); y = ramp(f, 85.2, 89.4); a[last] = a[last]-(88)*y**2.2; return a
    for m, k in ((w.C['gloss'], .38), (w.C['band'], .17)):    # thin plastic with the sun behind it: the shaded side glows instead of going grey
        q = nodes(m); q.inputs['Emission Color'].default_value = (1, .985, .955, 1) if m is w.C['gloss'] else (*lin(BLUE), 1); q.inputs['Emission Strength'].default_value = k
    b.bake(F, ang); motes(300, (-520, -120, -200, 300, 3, 150), (.05, .16), 8, 2.2, (.3, -.2, .1), F)
    o = b.ob[last]; o.data = o.data.copy(); m = coat('t-last', '#F6F7FA', .30, .05); o.data.materials[0] = m; q = nodes(m); q.inputs['Emission Color'].default_value = (1, .985, .955, 1)   # the sun shines through the last card as it comes down on us
    e_ = q.inputs['Emission Strength']; bake_value(m.node_tree, e_.path_from_id('default_value'), F, [.38+.97*in2(ramp(f, 85.4, 88.6)) for f in F])
    p, h = at('P', b.s[last], (b.lane[last]-1.5)*LANE); d = np.array([math.cos(h), math.sin(h)]); n = np.array([-d[1], d[0]]); q = p+d*11.5
    first = at('P', b.s[b.lane == 1].min(), -.5*LANE)[0]
    r = 90.
    # low behind the first card, then round to the far end of the run: rows of names stand in front of the lens, and the wave comes at us through them
    K = [(50, (first[0], first[1]-2.0, 12.8, first[0], first[1]+20, 12.8, 20)), (52, (first[0]+.5, first[1]-7, 13.6, first[0], first[1]+20, 11.6, 21)), (55, (first[0]+3, first[1]-34, 25, first[0]+1, first[1]+34, 5, 23)), *[(f, (x, y, z, x+r*math.cos(math.radians(a)), y+r*math.sin(math.radians(a)), z+r*math.tan(math.radians(e)), le)) for f, x, y, z, a, e, le in ((60, -354, -98, 40, 84, -2, 22), (66, -336, -66, 47, 44, -7, 22), (72, -326, -52, 43, 21, -8, 22), (78, -312, -48, 28, 11, -5, 23))], (83, (q[0]-17, q[1]-12, 10.5, p[0]+3, p[1]+1, 7.6, 27)), (86, (q[0]-9, q[1]-4., 6.4, p[0], p[1], 7.4, 25)), (89, (p[0]+d[0]*5.2, p[1]+d[1]*5.2, .95, p[0]+d[0]*1.0, p[1]+d[1]*1.0, 3.2, 23))]
    def cam(f):
        v = spline(f, K); c, t = np.array(v[:3]), np.array(v[3:6]); D = np.linalg.norm(t-c); fo = D if f < 86 else mix(D, 5., ramp(f, 86, 90))
        if f < 56: fo = float(keys(f, [(50, 3.), (52, 7.), (56, 60.)], smooth))
        return dict(loc=c+np.array([drift(f, 1, .8), 0, drift(f, 2, .6)])*ramp(f, 54, 62)*(1-ramp(f, 76, 82)), at=t, lens=v[6], roll=float(keys(f, [(50, 0), (57, -6), (66, 3), (76, 8), (84, 2), (90, 0)], smooth)), fstop=float(keys(f, [(50, .8), (55, .5), (62, 1.2), (74, 1.), (83, .5), (90, .7)], smooth)), focus=fo)
    w.camera(cam, F); return None, grade(w)

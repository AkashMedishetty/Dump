"""114-162. Two lengths of stage truss rush at each other. "We build" is milled into one, "it." into the other: the sentence is only there once they are joined. Then the pins drop in."""
from room.kit import *
A = START['r03_build']; R = 2.55; S = 30.; ZT = 150.; PIN = 4.3
def module(sx, C):
    """One end of a truss: four chords, end frame, lattice, weld beads, spigots on the left one. x = 0 is the joint."""
    p = []; L_ = 170.; add = lambda q, mi=0: p.append((*q, mi)); g = np.random.default_rng(3 if sx < 0 else 5); X = lambda x: sx*x
    ch = [(0, S/2), (0, -S/2), (S, S/2), (S, -S/2)]
    def weld(c, d, r, rr):
        """A row of small overlapping beads where a brace of radius r meets the chord centre c along direction d."""
        d = np.asarray(d, float)/np.linalg.norm(d); u = np.cross(d, [0, 1., 0]) if abs(d[1]) < .9 else np.cross(d, [1., 0, 0]); u /= np.linalg.norm(u); v = np.cross(d, u); n = 24
        for i in range(n): a = 2*math.pi*i/n; q = r*1.04*(math.cos(a)*u+math.sin(a)*v); t = math.sqrt(max(rr*rr-float(np.sum(np.cross(q, [1., 0, 0])**2)-0)*0-min((q-(q@np.array([1., 0, 0]))*np.array([1., 0, 0])) @ (q-(q@np.array([1., 0, 0]))*np.array([1., 0, 0])), rr*rr*.8), .2)); add(ball_part(np.asarray(c, float)+q+d*t, .30, (1, 1, 1), 6, 9), 1)
    for y, z in ch:
        r0 = R-.28; xr = 23.3 if sx < 0 and (y, z) == (0, S/2) else 7.35; ring = [(0., r0), (.16, R-.06), (.4, R), (xr-.15, R)]
        for (xa, ra), (xb, rb) in zip(ring[:-1], ring[1:]): add(tube_part((X(xa), y, z), (X(xb), y, z), ra, 72, rb))
        add(tube_part((X(xr-.15), y, z), (X(xr+.1), y, z), R, 72, R-.05)); add(tube_part((X(xr+.1), y, z), (X(L_), y, z), R-.05, 72)); V, F = tube_part((X(0), y, z), (X(.001), y, z), r0, 72, .01); add((V, F), 0)
        for i in range(44): a = 2*math.pi*i/44; add(ball_part((X(xr)+g.uniform(-.02, .02), y+R*math.cos(a), z+R*math.sin(a)), .235, (1, 1, 1), 6, 8), 1)
        if sx < 0: q = [(0, 2.0), (1., 2.02), (3.4, 1.86), (6.6, 1.34), (7.2, 1.1), (7.4, .8), (7.42, .01)]; [add(tube_part((-X(xa)*1., y, z), (-X(xb)*1., y, z), ra, 48, rb), 2) for (xa, ra), (xb, rb) in zip(q[:-1], q[1:])]
    e = 20.5 if sx < 0 else 8.
    for a, b in ((0, 1), (2, 3), (0, 2), (1, 3)): c, d = np.array([X(e), *ch[a]]), np.array([X(e), *ch[b]]); add(tube_part(c, d, 1.15, 40)); weld(c, d-c, 1.15, R); weld(d, c-d, 1.15, R)
    for a, b in ((0, 1), (2, 3), (0, 2), (1, 3)):
        for i in range(5):
            x0 = e+2.6+i*30.; c, d = np.array([X(x0), *ch[a]]), np.array([X(x0+27.), *ch[b]]); c, d = (c, d) if i % 2 == 0 else (np.array([X(x0), *ch[b]]), np.array([X(x0+27.), *ch[a]])); add(tube_part(c, d, 1.0, 36))
            if i < 2 and a in (0, 1): weld(c, d-c, 1.0, R); weld(d, c-d, 1.0, R)
    return merged('truss', p, [alu(), alu('r-weld', '#D9DCE2', .22, 1, .3), chrome('r-spigot', '#CFD3DA', .16)])
def build(F):
    FR = list(F); T_ = lambda f: f-A; at_ = (40., -60., ZT); psi = 116.; w = World('blue', (), ring=False, lit=(at_[0]+60, at_[1]+150), fill=1.35, glass=1.5); P = Place(at_, psi)
    L_, R_ = module(-1, w.C), module(1, w.C); V, G_ = flat_text('We build it.', 3.95); x0, x1 = V[:, 0].min(), V[:, 0].max(); V = V-[0, .36*3.95*.98]; me = [(V, G_)]
    def off(t): return 19.*(1-in2(t/12.)) if t < 12 else .34*abs(settle(t, 12, 2.4, 1.6))
    def shake(t): return .30*settle(t, 12, 2.1, 2.2)+.42*settle(t, 24, 2.4, 2.)+.30*settle(t, 36, 2.4, 2.) if t >= 12 else 0.
    def hoist(t): return 26*in3(ramp(t, 43, 52))
    cut = V[:, 0].min()+(x1-x0)*.782; paint = principled('r-letter', '#04062E', rough=.8, spec=.0); mid = (x0+x1)/2-cut
    for o, sx in ((L_, -1), (R_, 1)):
        o.parent = P.root; bake(o, FR, [Matrix.Translation((sx*off(T_(f)), 0, shake(T_(f))+hoist(T_(f)))) for f in FR])
        ids = [f for f in G_ if (np.mean([V[i, 0] for i in f]) < cut) == (sx < 0)]; used = sorted({i for f in ids for i in f}); m = {i: j for j, i in enumerate(used)}; W_ = V[used].copy(); W_[:, 0] -= cut; v, g_ = wrap_x(W_, [tuple(m[i] for i in f) for f in ids], R, .015); t = mesh_obj('words', v+[0, 0, S/2], g_, paint, False, o)
    pinm = chrome('r-pin', '#E3E6EB', .05); head = turned('pin', [(0, 2.9), (.5, 2.86), (1.02, 2.62), (1.1, 2.4), (1.1, 1.9), (.98, 1.75), (.62, 1.7), (.62, -6.), (.44, -6.6), (0, -6.7)], pinm, 48, 2); hm = head.data
    for i, (sx, zc, hit) in enumerate(((-1, S/2, 23), (1, S/2, 24.5), (-1, -S/2, 35), (1, -S/2, 36.5))):
        o = head if i == 0 else link(bpy.data.objects.new('pin', hm)); o.parent = P.root; h0 = 34. if zc > 0 else 15.; dur = 8.
        def z(t, hit=hit, h0=h0, dur=dur): return h0*(1-in2(ramp(t, hit-dur, hit))) if t < hit else .22*abs(settle(t, hit, 2.8, 1.3))
        bake(o, FR, [Matrix.Translation((sx*(PIN+off(T_(f))), 0, zc+R-1.75+z(T_(f))+shake(T_(f))+hoist(T_(f)))) for f in FR], [T_(f) >= hit-dur-.5 for f in FR])
    softbox(P, (-30, -150, 95), (0, 0, 0), 190, 90, 3.4e5); softbox(P, (0, -120, -62), (0, 0, 0), 200, 34, 6e4)
    def cam(f):
        t = T_(f); e = out3(ramp(t, -3, 13)); s = ramp(t, 10, 48); k = frame((mid*e, 0, S/2-7.), 90.-24*(1-e), 5.+13*(1-e)-2.5*s, 75.-18*(1-e)-3*s, .47, lens=58); return P.cam(dict(k, roll=11*(1-e)+1.1*shake(t), fstop=.26, focus=(mid*e, -R, S/2)))
    w.camera(cam, F); return None, grade(w)

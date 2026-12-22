"""Remember this cup. 10 s.
Straight from above: seven cups of chai on a round blue tray, one with a dashed ring round it. The ring goes, the cups change places on the beat, three at a time, two at a time,
faster and faster, then the whole tray spins and stops dead. Which one is yours? The tray leaves, one clean cup slides in: Take a new one. The lens goes into the tea and comes out of the next cup.
The game can be won: every move is a real one, and the tray turns exactly twice."""
from reels.kit import *
from remember.things import Tray
from kill_the_lights.plate import node_kit
N = 240; RING, ASK, OUT, NEW, DIVE = 42, 126, 174, 186, 229
C0 = np.array(DOT['P']); HOME = [np.zeros(2)]+[15.2*np.array([math.cos(a), math.sin(a)]) for a in np.radians(np.arange(6)*60+30)]          # places 0 in the middle, 1 to 6 round it: 30, 90, 150, 210, 270, 330 degrees
MINE = 6; SMALL = .95
def r2(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s], [s, c]])
def tri(k, way=1): return [('turn', (0, k, k % 6+1), way), ('swap', ((k+1) % 6+1, (k+2) % 6+1), way), ('swap', ((k+3) % 6+1, (k+4) % 6+1), -way)]   # the middle one and two neighbours go round, the other four swap in pairs
def star(k, way=1): return [('swap', ((k-1) % 6+1, k % 6+1), way), ('swap', ((k+1) % 6+1, (k+2) % 6+1), way), ('swap', ((k+3) % 6+1, (k+4) % 6+1), way)]
def hexa(way=1): return [('ring', (1, 2, 3, 4, 5, 6), way)]
MOVES = [(42, 54, star(6)), (54, 66, tri(5, -1)), (66, 72, hexa(1)), (72, 78, tri(2)), (78, 84, star(1, -1)), (84, 90, tri(4)), (90, 93, tri(1, -1)), (93, 96, star(2)), (96, 99, tri(3)), (99, 102, hexa(-1))]
def after(place, m):
    """Where the cup in this place goes in move m."""
    for kind, P, w in m:
        if place in P:
            i = P.index(place)
            if kind == 'swap': return P[1-i]
            if kind == 'ring': return P[(i+w) % 6]
            c = sum(HOME[p] for p in P)/3; a = [math.atan2(*(HOME[p]-c)[::-1]) for p in P]; o = sorted(range(3), key=lambda j: a[j]); return P[o[(o.index(i)+w) % 3]]
    return place
def way(place, m, t):
    """The road of the cup in this place during move m, t from 0 to 1."""
    p = HOME[place]
    for kind, P, w in m:
        if place not in P: continue
        if kind == 'ring': return r2(w*math.pi/3*t) @ p
        c = sum(HOME[q] for q in P)/len(P)
        if kind == 'turn': return c+r2(w*2*math.pi/3*t) @ (p-c)
        u = c/np.linalg.norm(c); s = 1 if P.index(place) == 0 else -1; return c+(p-c)*math.cos(math.pi*t)+u*(4.7*w*s*math.sin(math.pi*t))
    return p
PLACE = [list(range(7))]
for a, b, m in MOVES: PLACE.append([after(p, m) for p in PLACE[-1]])
LATE = [0, .5, 0, .8, .3, 0, .6]
def cup_at(i, f):
    """Cup i on the tray at frame f (may lie between frames)."""
    k = sum(f >= b for a, b, m in MOVES)
    if k == len(MOVES) or f < MOVES[k][0]: return HOME[PLACE[k][i]]
    a, b, m = MOVES[k]; n = b-a; d = LATE[i]*(n >= 6); return way(PLACE[k][i], m, float(smooth(ramp(f, a+.12*n+d*.5, b-(0 if d == 0 else 0))**.92)))
SPIN = lambda f: 4*math.pi*(ramp(f, 102, 122)**1.7*.90+.10*out3(ramp(f, 120, 126.))) if f < 126 else 4*math.pi+math.radians(7)*settle(f, 126, 1.5, 3.2)
ROCK = lambda f: 0. if f < 6 else math.radians(2.2)*settle(f, 6, 1.7, 2.6) if f < 42 else 0.
def tray_at(f):
    """Offset and turn of the tray: gone upwards by NEW."""
    o = 118*in3(ramp(f, OUT-2, NEW-2)); return np.array([-.12*o, o]), SPIN(f)+ROCK(f)+math.radians(38)*in2(ramp(f, OUT-2, NEW))
def fresh(f):
    """The new cup: slides in from below and stops on the beat."""
    t = ramp(f, NEW-9, NEW); y = -88*(1-t)**1.25 if f < NEW else 1.0*settle(f, NEW, 1.4, 2.2); return np.array([.16*y, y])
def slosh():
    """The tea answers every push like a pendulum: tilt of the surface (two directions) for eight cups, every frame. The eighth is the new one."""
    sub = 6; F0, F1 = -4, N+4; h = 1/24/sub; T = np.arange(F0*sub, F1*sub)/sub; out = np.zeros((8, F1-F0, 2)); w0, dm = 2*math.pi*2.7, 3.1
    for i in range(8):
        X = np.array([(tray_at(f)[0]+r2(tray_at(f)[1]) @ cup_at(i, f)) if i < 7 else fresh(f) for f in T]); A = np.zeros_like(X); A[1:-1] = (X[2:]-2*X[1:-1]+X[:-2])/h**2; A = np.stack([np.convolve(A[:, c], np.ones(5)/5, 'same') for c in (0, 1)], 1)/981.; q, v = np.zeros(2), np.zeros(2)
        for n in range(len(T)):
            a = np.clip(A[n], -2.2, 2.2); v = v+h*(-w0*w0*(q-.062*a)-2*dm*v); q = q+h*v
            if n % sub == 0: out[i, n//sub] = .105*np.tanh(q/.105)
    return F0, out
_S = None
def tea(V, i, f, hits):
    global _S
    if _S is None: _S = slosh()
    F0, Q = _S; q = Q[i, int(f)-F0]; W_ = V.copy(); W_[:, 2] += -(q[0]*V[:, 0]+q[1]*V[:, 1]); r = np.hypot(V[:, 0], V[:, 1])
    if i < 7 and 102 < f < 127: s = (SPIN(f+.5)-SPIN(f-.5))*24; W_[:, 2] += min(.30, .0009*s*s*.35)*((r/3.6)**2-.5)*2*.5
    for h, a in hits:
        if h <= f < h+14: p = (f-h)*.42; W_[:, 2] += a*math.exp(-(f-h)/5.)*np.sin(2*math.pi*(r-p)/.95)*np.exp(-((r-p)/.62)**2/2)
    return W_
def biscuit(parent, x, y):
    """An Osmania biscuit: round, short, brushed with milk and browned on top, a little uneven."""
    m = principled('biscuit', '#D79A54', rough=.62, spec=.18)
    if not m.get('done'):
        b = nodes(m); N_, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = node_kit(m); P = N_('ShaderNodeTexCoord').outputs['Object']; sp = N_('ShaderNodeSeparateXYZ'); K_(P, sp.inputs[0]); r = M('SQRT', M('ADD', M('MULTIPLY', sp.outputs[0], sp.outputs[0]), M('MULTIPLY', sp.outputs[1], sp.outputs[1]))); c = mix_(rng(M('ADD', r, M('MULTIPLY', noise(P, .9, 5, .6), .9)), 2.2, 3.3, 0, 1, True), '#C27A34', '#E9C084'); c = mix_(rng(noise(P, 5., 5, .7), .52, .72, 0, .35, True), c, '#A8622A'); K_(c, b.inputs['Base Color']); K_(bump(M('ADD', noise(P, 3.2, 5, .6), M('MULTIPLY', noise(P, 14., 3, .6), .35)), .5, .12), b.inputs['Normal']); m['done'] = 1
    o = turned('biscuit', [(0, 1.05), (1.6, 1.02), (2.45, .82), (2.85, .45), (2.8, .1), (2.6, 0), (0, 0)], m, 96, parent=parent, loc=(x, y, .18)); return [o]
WIDE, CLOSE, LENS = 103., 58., 90
def over(c, high, sy, **k):
    """Straight down on c, which stands at height sy (0..1) of the picture; the picture is `high` cm tall."""
    y = c[1]-(.5-sy)*high; D = high*LENS/36; return dict(loc=(c[0], y, D), at=(c[0], y, 0.), lens=LENS, up=(0, 1, 0), **k)
def build(F):
    w = World('white', (), ring=False, lit=(C0[0]+2, C0[1]-8), at_u=.76, el=31.2); C = w.C; lo, hi = min(F), max(F); T = Tray(C, h=3.0, cups=True); T.root.rotation_mode = 'QUATERNION'
    bake(T.root, F, [Matrix.Translation((*(C0+tray_at(f)[0]), 0)) @ Matrix.Rotation(tray_at(f)[1], 4, 'Z') for f in F], [f < NEW+1 for f in F])
    kids = [o for o in T.root.children_recursive if o.type == 'MESH']; bake(kids[0], F, [kids[0].matrix_basis.copy() for f in F], [f < NEW+1 for f in F]) if hi >= NEW else None
    clacks = [6]+[b for a, b, m in MOVES if b-a >= 6]+[ASK]
    for i, (e, t, V) in enumerate(T.cups):
        for ch in e.children:
            if ch.name.startswith('handle'): ch.rotation_euler = (0, 0, math.radians(-32))
        bake(e, F, [Matrix.Translation((*cup_at(i, f), T.z)) @ Matrix.Rotation(-(tray_at(f)[1] if f < 102 else 0), 4, 'Z') @ Matrix.Scale(SMALL, 4) for f in F]); shape_anim(t, F, [tea(V, i, f, [(h, .075) for h in clacks]) for f in F])
        if hi >= NEW: [bake(o, F, [o.matrix_basis.copy() for f in F], [f < NEW+1 for f in F]) for o in e.children]
    # the ring round yours
    g = Ink(T.z+.02).ring((0, 0), 5.35, .52, (2.0, 1.36)).done(w.M['word'], 'ring'); bake(g, F, [Matrix.Translation((*(C0+r2(ROCK(f)) @ HOME[MINE]), 0)) @ Matrix.Rotation(math.radians(-150*(1-out3(ramp(f, 3, 11)))-.9*f), 4, 'Z') @ Matrix.Scale(max(1e-3, back(ramp(f, 3, 9))), 4) for f in F], [3 <= f < RING for f in F])
    if hi > NEW-14:
        n = Tray(C, h=3.0, cups=True); e, t, V = n.cups[0]; keep = {e, *e.children}
        for o in list(n.root.children_recursive):
            if o not in keep: bpy.data.objects.remove(o)
        for ch in e.children:
            if ch.name.startswith('handle'): ch.rotation_euler = (0, 0, math.radians(-32))
        paper = principled('paper', SUNLIT, rough=.75, spec=.08); q = empty('napkin'); a = 8.8
        for k, (z, rot) in enumerate(((.02, 2.6), (.10, 0.))): V2, F2 = plate([(x-0, y-a) for x, y in rounded(2*a, 2*a, .5, 6)], .07, .02); o = mesh_obj('sheet', V2, F2, paper, smooth=False, parent=q); o.location = (0, 0, z); o.rotation_euler = (0, 0, math.radians(rot))
        for P, f_, kind in flat_mark(9.6, 1.9, -5.9): o = mesh_obj('m', [(x, y, .185) for x, y in P], f_, w.M['word'], smooth=False, parent=q)
        for o in biscuit(q, 4.9, 3.1): pass
        turn = lambda f: math.radians(-7+30*(1-out3(ramp(f, NEW-9, NEW+1)))); B = [Matrix.Translation((*(C0+fresh(f)), 0)) @ Matrix.Rotation(turn(f), 4, 'Z') for f in F]; vis = [f >= NEW-10 for f in F]
        for o in q.children: bake(o, F, [o.matrix_basis.copy() for f in F], vis)
        bake(q, F, B); e.parent = None; bake(e, F, [m @ Matrix.Translation((-2.9, 2.6, .19)) @ Matrix.Rotation(math.radians(7), 4, 'Z') @ Matrix.Scale(SMALL, 4) for m in B]); [bake(o, F, [o.matrix_basis.copy() for f in F], vis) for o in e.children]; shape_anim(t, F, [tea(V, 7, f, [(NEW, .09)]) for f in F])
    k1, k2 = over(C0, WIDE, .365), over(C0, CLOSE, .365); I_ = words_ink(); A = say(w, k1, ['Remember', 'this cup'], .655, 148, mat=I_); B_ = say(w, k1, ['Which one', 'is yours?'], .655, 148, mat=I_, dot=False); C_ = say(w, k2, ['Take', 'a new one'], .655, 148, mat=I_)
    end = C0+r2(math.radians(-7)) @ np.array([-2.9, 2.6])
    def cam(f):
        t0 = 1-out5(ramp(f, 1, 9)); high = WIDE; c = C0.copy(); sy = .365; hit = sum(settle(f, h, 2.4, 1.6, 1.) for h in [6, ASK, NEW] if f >= h)+.35*sum(settle(f, b, 2.6, 1.2, 1.) for a, b, m in MOVES if f >= b)
        high = WIDE-20*smooth(ramp(f, RING, 118)) if f < ASK-3 else mix(WIDE-20, WIDE, out3(ramp(f, ASK-3, ASK+2))); sy = mix(.365, .47, smooth(ramp(f, RING+4, 90)))*(f < ASK-3)+mix(.47, .365, out3(ramp(f, ASK-3, ASK+2)))*(f >= ASK-3)
        if f > OUT: high = mix(WIDE, CLOSE, quint(ramp(f, OUT+1, NEW+1)))
        high *= 1-.012*ramp(f, 6, RING) if f < RING else 1-.012*ramp(f, ASK, OUT) if ASK < f < OUT else 1-.02*ramp(f, NEW, DIVE)
        roll = 3.2*math.sin(2*math.pi*(f-RING)/48)*smooth(ramp(f, RING, RING+10))*(1-smooth(ramp(f, 100, 120))) if RING < f < ASK else 0.; tea_ = False
        if t0 > 0: q = C0+HOME[MINE]; high = math.exp(mix(math.log(high), math.log(9.5), t0)); c = mix(c, q, t0**.6); sy = mix(sy, .5, t0**.6)
        t1 = quint(ramp(f, DIVE-6, N))**1.1 if f > DIVE-6 else 0.
        if t1 > 0: high = math.exp(mix(math.log(high), math.log(9.0), t1)); u = min(1, t1*2.2); c = mix(c, end, u); sy = mix(sy, .5, u)
        q = over(c+np.array([drift(f, 1, .10), drift(f, 2, .10)])*(1-max(t0, t1)), high, sy); z = 5.4*max(t0, t1); q['loc'] = (q['loc'][0], q['loc'][1], q['loc'][2]+z+.35*hit); return dict(q, roll=roll+.10*hit, fstop=mix(5., 2., max(t0, t1)), focus=q['loc'][2]-4.6)
    w.camera(cam, F); g_ = grade(w); return shown([(A, 3, RING), (B_, ASK, OUT+2), (C_, NEW-1, N)]), g_
CUTS = [(build, 0, N)]; STILL = [(9, 42), (130, 174), (189, 228)]          # the holds: here the final may compute frames (see quick.py)
if __name__ == '__main__': print('yours starts in place', MINE, 'and ends in place', PLACE[-1][MINE])

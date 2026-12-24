"""The muggu: dots on a grid and one single line that goes round every dot and comes back to its beginning.
Between two neighbouring dots the line either crosses itself (open) or turns away (closed). Which gates are closed decides how many loops there are; here it is one.
A pattern mirrored left and right with an empty middle can never be less than two loops (a mirrored closed line may cross the axis squarely only twice, the frame needs four), so everything is mirrored but one gate, and that gate joins the two."""
import numpy as np, math, functools
D = 7.                                                                                    # cm from dot to dot
NX, TOP, MID, BOT = 7, 4, 12, 7                                                           # columns left and right of the axis; rows above, beside and below the empty middle
HOLE = 4                                                                                  # half the columns of the middle
ROWS = TOP+MID+BOT
def cells():
    C = set()
    for j in range(ROWS):
        for i in range(-NX, NX+1):
            if TOP <= j < TOP+MID and abs(i) <= HOLE: continue
            C.add((i, j))
    for i in range(-NX, NX+1):
        if i % 2 == 0: C.add((i, -1)); C.add((i, ROWS))                                   # points of the border: single dots that stand out
    return C
DIR = {'E': (1, 0), 'N': (0, -1), 'W': (-1, 0), 'S': (0, 1)}; OPP = dict(E='W', W='E', N='S', S='N')          # rows count downwards
def gate(c, d): a, b = c, (c[0]+DIR[d][0], c[1]+DIR[d][1]); return (min(a, b), max(a, b))
def gates(C): return {gate(c, d) for c in C for d in 'ES' if (c[0]+DIR[d][0], c[1]+DIR[d][1]) in C}
def trace(C, open_):
    """All loops: lists of (cell, from side, to side). A strand that comes through an open gate goes on into the opposite quarter of the next dot."""
    seen, loops = set(), []
    turn = lambda a, b: frozenset((a, b))
    for c0 in sorted(C):
        for q0 in (('N', 'E'), ('E', 'S'), ('S', 'W'), ('W', 'N')):
            if (c0, turn(*q0)) in seen: continue
            c, (a, b), L = c0, q0, []
            while True:
                if (c, turn(a, b)) in seen: break
                seen.add((c, turn(a, b))); L.append((c, a, b)); g = gate(c, b)
                if g in open_: c = (c[0]+DIR[b][0], c[1]+DIR[b][1]); a, b = OPP[b], OPP[a]          # straight through the crossing: it leaves the way it came, on the other side
                else: a, b = b, OPP[a]                                                    # the gate is closed: on round the same dot
            loops.append(L)
    return loops
mirror = lambda g: gate((-g[0][0], g[0][1]), next(d for d in DIR if (-g[0][0]+DIR[d][0], g[0][1]+DIR[d][1]) == (-g[1][0], g[1][1])))
@functools.lru_cache(None)
def design(seed=0):
    C = cells(); G = gates(C); best = None
    def rule(g):                                                                          # a quiet repeat: every other rung closed, always the same on both sides
        (a, b), (c, d) = g
        if a == c: return (abs(a) % 4 == 2 and b % 4 == 1)                                # between two rows
        x = min(abs(a), abs(c)); return (x % 4 == 1 and b % 4 == 3)                       # between two columns
    closed = {g for g in G if rule(g)}; closed |= {mirror(g) for g in closed}; O = G-closed; n = len(trace(C, O)); rng = np.random.default_rng(seed); pairs = sorted({min(g, mirror(g)) for g in G})
    while n > 2:                                                                          # join loops, always left and right together
        t = [None, n]
        for k in rng.permutation(len(pairs)):
            g = pairs[k]; Q = O ^ {g, mirror(g)}; m = len(trace(C, Q))
            if m < t[1]: t = [Q, m]; break
        if t[0] is None: break
        O, n = t
    if n == 2:
        T = trace(C, O); at = {}
        for k, L in enumerate(T):
            for c, a, b in L: at.setdefault(gate(c, a), set()).add(k); at.setdefault(gate(c, b), set()).add(k)
        for g in sorted(O, key=lambda g: (abs(g[0][0]-3), -g[0][1])):                     # one gate that both loops use, not on the axis
            if len(at.get(g, ())) == 2 and g[0][0] > 0 and len(trace(C, O-{g})) == 1: return C, O-{g}, 1
    return C, O, n
def centre(c): return np.array([c[0]*D, ((ROWS-1)/2-c[1])*D])                              # cm on the floor, up is +y
R_IN = .335                                                                               # how near a turn comes to its dot, in dots
def path(step=.12):
    """The one line as points on the floor (closed), with its length."""
    C, O, n = design(); assert n == 1; L = trace(C, O)[0]; V = {k: np.array([v[0], -v[1]], float) for k, v in DIR.items()}; out = []
    for c, a, b in L:
        m = centre(c); oa, ob = gate(c, a) in O, gate(c, b) in O; pa, pb = (V[a]*(.5 if oa else R_IN), V[b]*(.5 if ob else R_IN)); diag = (V[b]-V[a])/math.sqrt(2); ta = diag if oa else V[b]; tb = diag if ob else -V[a]; h = .5523*np.linalg.norm(pb-pa)/math.sqrt(2) if not (oa and ob) else np.linalg.norm(pb-pa)/3; h = h*(1.12 if oa != ob else 1.)
        t = np.linspace(0, 1, 26)[:-1, None]; q = (1-t)**3*pa+3*(1-t)**2*t*(pa+ta*h)+3*(1-t)*t*t*(pb-tb*h)+t**3*pb; out.append(m+q*D)
    P = np.vstack(out); P = np.vstack([P, P[:1]]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; u = np.linspace(0, d[-1], int(d[-1]/step)+1); return np.stack([np.interp(u, d, P[:, i]) for i in (0, 1)], 1), u
def check():
    """Every dot must be shut in by the line on all four sides, and the line must close."""
    P, u = path(.3); C = cells(); th = np.linspace(0, 2*np.pi, 73); from scipy.spatial import cKDTree; t = cKDTree(P); ok = 0
    for c in C: m = centre(c); near = P[t.query_ball_point(m, .56*D)]-m; a = np.degrees(np.arctan2(near[:, 1], near[:, 0])) % 360; ok += len(np.unique((a//45).astype(int))) == 8
    C, O, n = design(); asym = [g for g in O if mirror(g) not in O]; return dict(dots=len(C), loops=n, length_m=round(u[-1]/100, 2), ringed=ok, gates_not_mirrored=len(asym), nearest_dot_cm=round(float(min(t.query(centre(c))[0] for c in C)), 2), closes=float(np.linalg.norm(P[0]-P[-1])))
if __name__ == '__main__': print(check())

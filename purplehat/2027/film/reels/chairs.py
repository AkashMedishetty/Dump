"""Count the chairs. 12 s.
Seen from the stage. One lands in front of us, one to its left, one to its right, one more on the left. The one that should follow on the right never comes, but there is no time to notice:
the lens goes up and forty more come down, faster and faster, until all of them stamp once and stand still. How many? One is missing. It drops into its ring: We count twice. Then they all fold and go."""
from reels.kit import *
from remember.hero import parts, pose, base, SEAT_C
from remember.floor import mat_paint
N = 288; UP, ASK, DOWN, RING, LAND, SAY, GONE = 42, 126, 174, 186, 210, 213, 262
O = np.array([-30., -305.]); R0, DR, PITCH_ = 260., 86., 62.; ROWS = [5, 6, 7, 8, 9, 10]          # the speaker's place, the first row's distance, from row to row, from chair to chair
def seat(k, i): r = R0+DR*k; a = (i-(ROWS[k]-1)/2)*PITCH_/r; return O+r*np.array([math.sin(a), math.cos(a)]), -math.pi/2-a      # where the seat's middle is, and which way the chair looks: at the speaker
GAP = (0, 4)
def times():
    """When each chair lands. The gaps get shorter: one a beat, then sixteenths, then a roll."""
    T = {(0, 2): 6, (0, 1): 18, (0, 3): 30, (0, 0): 42, GAP: LAND}; L = lambda k, a, st, flip: [T.__setitem__((k, i), a+st*n) for n, i in enumerate(range(ROWS[k])[::-1] if flip else range(ROWS[k]))]
    L(1, 48, 3, True); L(2, 66, 2, False); L(3, 79.5, 1.5, True); L(4, 91.5, 1.5, False); L(5, 105, 1, True); return T
HIT = times(); FALL = 8.
def chair_mesh(C, M):
    """The film's chair in three moving parts, in the colours of the mark: indigo lines, blue dot. The mark itself is printed on the front of its back."""
    A, B, S = parts(); ink = coat('t-chair', '#23105F', .36, .06, spec=.35); mats = (ink, M['seat'], M['foot'], ink, M['word'], M['word']); out = []
    A0_, A1_, A2_ = np.array([19., 0.]), np.array([-15.5, 56.]), np.array([-21.5, 81.]); u = (A2_-A1_)/np.linalg.norm(A2_-A1_); mid = A1_+(A2_-A1_)*.62
    V, F, mi = [np.asarray(A[0], float)], [tuple(f) for f in A[1]], list(A[2]); n = len(V[0])
    for P, f, kind in flat_mark(25., 0., 0.):
        x, v = -P[:, 0], P[:, 1]; t = np.maximum(np.hypot(x/1.36, v/.62)/13., 1e-6); w_ = (1-t)*-1.2+t*(1-2.2*(1-(x/t/23)**2))+.07; V.append(np.stack([x, mid[0]+u[0]*v+u[1]*w_, mid[1]+u[1]*v-u[0]*w_], 1)); F += [tuple(i+n for i in q)[::-1] for q in f]; mi += [4 if kind == 'stroke' else 5]*len(f); n += len(P)
    for V_, F_, m_ in ((np.vstack(V), F, mi), B, S): o = mesh_obj('c', V_, F_, mats); o.data.polygons.foreach_set('material_index', list(m_)); out.append(link_out(o))
    return out
def leave(k, i): c = seat(k, i)[0]; g = seat(*GAP)[0]; return GONE+1.+np.linalg.norm(c-g)/62. if (k, i) != GAP else GONE+11.
def act(k, i, f, r):
    """One chair on one frame: how far shut, how high, leaning, turned. None while it is not there."""
    h, e = HIT[k, i], leave(k, i)
    if f < h-FALL or f > e+11: return None
    if f < h: t = ramp(f, h-FALL, h); q = 1-ramp(f, h-4.4, h)**1.7; return q, 360*(1-t**1.8), -.10*(1-ramp(f, h-6, h)), r[0]*(1-t)**1.2
    x = f-h; q = -.018*math.exp(-x/2.2)*math.sin(x*1.9); z = 1.6*abs(math.sin(x*1.05))*math.exp(-x/2.4)
    if h < ASK: t = ramp(f, ASK-6-r[1], ASK); z += 4*5.5*t*(1-t) if f < ASK else 1.3*abs(math.sin((f-ASK)*1.05))*math.exp(-(f-ASK)/2.)
    if f > e: q = in2(ramp(f, e, e+3.6)); z = 3*math.sin(math.pi*ramp(f, e, e+3.6))+620*ramp(f, e+3.2, e+10.5)**2.; return q, z, 0., r[0]*.8*ramp(f, e+3.2, e+10.5)
    return q, z, 0., 0.
P1, PG = seat(0, 2)[0], seat(*GAP)[0]
A_ = dict(T=(P1[0]-2, P1[1], 42), psi=90., dip=20., D=352., sy=.385, lens=40.); B_ = dict(T=(O[0], O[1]+415, 30), psi=90., dip=46., D=640., sy=.350, lens=28.); C_ = dict(T=(PG[0]-12, PG[1], 42), psi=90., dip=20., D=330., sy=.385, lens=40.)
vec = lambda d: np.array([*d['T'], d['psi'], d['dip'], math.log(d['D']), d['sy'], math.log(d['lens'])])
def at_(v, **k): return frame(v[:3], v[3], v[4], math.exp(v[5]), v[6], lens=math.exp(v[7]), **k)
def build(F):
    lo, hi = min(F), max(F); w = World('white', (), ring=False, lit=(P1[0]+38, P1[1]-30), at_u=.5, el=42., power=5.5, win=(344, 46, 990), wall_h=1100., pitch=402., bars=(3, 5), room=False); me = chair_mesh(w.C, w.M); r = rng_(5)
    for k, n in enumerate(ROWS):
        for i in range(n):
            j = (r.uniform(-1.3, 1.3), r.integers(0, 2)); P = [act(k, i, f, j) for f in F]
            if all(p is None for p in P): continue
            c, face = seat(k, i); face += r.normal(0, .012) if (k, i) != GAP else 0; M = [[], [], []]
            for p in P:
                q, z, lean, turn = p or (1, 900, 0, 0); a = face-math.pi/2; o = np.array([-math.sin(a)*SEAT_C[1], math.cos(a)*SEAT_C[1]]); B = Matrix.Translation((*c, 0)) @ Matrix.Rotation(turn, 4, 'Z') @ base(-o[0], -o[1], face)
                for m, x in zip(M, pose(q, 0., z, lean)): m.append(B @ x)
            for m, x in zip(me, M): ob = inst('chair', m); bake(ob, F, x, None if all(P) else [p is not None for p in P])
    rg = Ink(.05).ring((0, 0), 37., 3.6, (10.5, 6.8)).done(mat_paint('ring-w', SUNLIT, .15), 'ring'); bake(rg, F, [Matrix.Translation((*PG, 0)) @ Matrix.Rotation(math.radians(-140*(1-out3(ramp(f, RING-5, RING+4)))-1.6*(f-RING)), 4, 'Z') @ Matrix.Scale(max(1e-3, back(ramp(f, RING-5, RING+1))), 4) for f in F], [RING-5 <= f < SAY for f in F])
    ka, kb, kc = at_(vec(A_)), at_(vec(B_)), at_(vec(C_)); I_ = words_ink(); T1 = say(w, ka, ['Count', 'the chairs'], .665, 148, mat=I_); T2 = say(w, kb, ['How many?'], .700, 142, mat=I_, dot=False); T3 = say(w, kc, ['One is', 'missing'], .665, 148, mat=I_); T4 = say(w, kc, ['We count', 'twice'], .665, 148, mat=I_)
    va, vb, vc = vec(A_), vec(B_), vec(C_); CL = sorted(HIT.values())
    def cam(f):
        if f < DOWN-1:
            e = quint(ramp(f, UP-3, ASK-3)); t = ramp(f, UP-3, ASK-3); v = va+(vb-va)*np.array([e, e, e, e, smooth(t), smooth(t), e, smooth(t)]); push = .035*ramp(f, 0, UP)*(1-smooth(ramp(f, UP, UP+24))) if f < ASK-3 else .03*ramp(f, ASK-3, DOWN)
        elif f < GONE+2: e = quint(ramp(f, DOWN-1, RING+1)); v = vb+(vc-vb)*e; v[5] -= .10*math.sin(math.pi*ramp(f, DOWN-1, RING+1)); push = .03*(1-ramp(f, DOWN, RING))+.045*ramp(f, RING, GONE)
        else: e = quint(ramp(f, GONE+2, N)); v = vc+(va-vc)*e; push = .045*(1-e)
        v[5] -= push; j = sum(settle(f, h, 2.0, 2.0, 1.) for h in (6, 18, 30, 42, LAND) if f >= h)+.22*sum(settle(f, h, 2.2, 1.5, 1.) for h in CL if 42 < h < ASK and h <= f < h+12)+1.3*(settle(f, ASK, 2.0, 2.2) if f >= ASK else 0)
        q = at_(v); l, a = np.array(q['loc']), np.array(q['at']); s = math.exp(v[5])/340.; d = np.array([drift(f, 1, .9), drift(f, 3, .5), drift(f, 2, .7)])*math.sin(math.pi*ramp(f, 0, N)); up_ = np.array([0, 0, 1.1*j*s]); roll = 3.*math.sin(math.pi*ramp(f, UP, ASK))-3.*math.sin(math.pi*ramp(f, DOWN, RING))
        return dict(loc=l+d+up_, at=a+d*.6+up_*.4, lens=q['lens'], roll=roll+.18*j, fstop=float(keys(f, [(0, .42), (UP, .42), (80, 2.2), (DOWN, 3.), (RING, .42), (N, .42)], smooth)), focus=math.exp(v[5])-4)
    w.camera(cam, F); return shown([(T1, 0, UP+6), (T2, ASK, DOWN+3), (T3, RING-3, SAY), (T4, SAY, GONE+15)]), grade(w, haze=.06)
CUTS = [(build, 0, N)]; STILL = [(129, 174), (187, 207), (213, 264)]          # the holds: here the final may compute frames (see quick.py)
if __name__ == '__main__':
    for name, k in (('A', A_), ('B', B_), ('C', C_)):
        l, m, f = eye(at_(vec(k)))
        for n, c in (('gap', PG), ('first', P1), ('left', seat(0, 0)[0]), ('last l', seat(5, 0)[0]), ('last r', seat(5, 9)[0]), ('wall', np.array([O[0], 620.]))): d = m.T @ (np.array([*c, 0])-l); print(name, n, np.round((.5+f*d[0]/-d[2]/1080, .5-f*d[1]/-d[2]/1920), 3))
        print(name, 'height', round(l[2]))

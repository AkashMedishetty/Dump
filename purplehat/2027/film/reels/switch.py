"""Remember this switch. 12 s.
The tape is pulled off a switch: Remember this switch. Then the other three hundred start: waves, steps, squares, every lever on the beat, while the lens climbs and goes round them.
The one to remember is the only one that never moves. Which one was it? Khat: the sun goes out, and in the dark glow paint shows a ring and two words: That one. Khat: light.
The tape goes back on: We tape it. Then somebody pulls it off again."""
from reels.kit import *
from remember.hero import _disc
N = 288; GO, ASK, OFF, GLOW, ON, TAPE = 42, 126, 174, 182, 210, 234
PIT, ISL, TOP = 17., 132., 1.2                                                              # from switch to switch, from board to board, thickness of a board
CC = np.array([-62., -24.]); MINE = (0, 0, 3, 0); LATE = (0, 0, 1, 3)                         # middle of the first board; board and place of the switch to remember, and of the one that is always late
RB, ZC, ANG, LEV = 6.4, -4.6, 28., 4.3                                                       # the ball under the lever, its middle, how far the lever leans, its length
def place(p, q, i, j): return CC+np.array([ISL*p+PIT*(i-2), ISL*q+PIT*(j-2)])
H = place(*MINE); EARLY = {(0, 0, 2, 1): (24, 33), (0, 0, 4, 1): (30, 36), (0, 0, 3, 2): (33, 39), (0, 0, 2, 0): (36, 39.5), (0, 0, 4, 0): (39, 41.5)}      # the ones that cannot wait: on, off again
# ------------------------------------------------------------------ one switch: a porcelain ring, in it a ball that turns with the lever and shows blue when the switch is on
def soft(prof, n=2):
    P = np.array(prof, float)
    for _ in range(n): P = np.vstack([P[:1], np.stack([.75*P[:-1]+.25*P[1:], .25*P[:-1]+.75*P[1:]], 1).reshape(-1, 2)[1:-1], P[-1:]])
    return [tuple(q) for q in P]
RING = [(3.5, .5), (3.5, 1.95), (3.72, 2.2), (4.1, 2.22), (5.1, 1.85), (5.95, 1.2), (6.3, .5), (6.3, 0)]
KNOB = [(0, LEV), (.44, LEV-.03), (.78, LEV-.28), (.86, LEV-.75), (.70, LEV-1.3), (.45, LEV-1.9), (.34, .55), (.36, .30), (.50, .16), (.50, -.1)]
def join(parts, mats, name, flat=()):
    """parts: [(verts, faces, material index), ...] as one mesh."""
    VV, FF, MI, b = [], [], [], 0
    for v, f, mi in parts: v = np.asarray(v, float); VV.append(v); FF += [tuple(int(i)+b for i in q) for q in f]; MI += list(mi) if hasattr(mi, '__len__') else [mi]*len(f); b += len(v)
    me = bpy.data.meshes.new(name); me.from_pydata(np.vstack(VV).tolist(), [], FF); me.update(); [me.materials.append(m) for m in mats]; me.polygons.foreach_set('material_index', MI); me.polygons.foreach_set('use_smooth', [m not in flat for m in MI]); return me
def board(C):
    """A painted board with twenty-five porcelain rings screwed to it."""
    s = PIT*5+6; V, F = plate([(x, y-s/2) for x, y in rounded(s, s, 3.6, 10)], TOP, .14); P = [(V, F, 0)]; rv, rf = _disc(1, soft(RING), 72); sv, sf = _disc(1, soft([(0, .24), (.34, .22), (.42, .08), (.42, 0)], 1), 20)
    for i in range(5):
        for j in range(5):
            o = np.array([PIT*(i-2), PIT*(j-2), TOP]); P.append((rv+o, rf, 1))
            for k in (-1, 1): P.append((sv+o+[k*5.05, 0, 1.78], sf, 2))
    for a in (-1, 1):
        for b in (-1, 1): P.append((sv*1.9+[a*(s/2-3.2), b*(s/2-3.2), TOP], sf, 2))
    return join(P, (coat('t-board', '#2A66EE', .42, .06, spec=.14), C['china'], C['brass']), 'board', flat=(0,))
def lever(C, M):
    a = np.radians(np.linspace(0, 72, 17)); V, F = _disc(1, [(RB*math.sin(x), RB*math.cos(x)) for x in a], 64); mi = [0 if V[list(f), 1].mean() < 0 else 1 for f in F]; kv, kf = _disc(1, [(r, z+RB) for r, z in soft(KNOB)], 28)
    return join([(V, F, mi), (kv, kf, 2)], (C['china'], M['seat'], C['brass']), 'lever')
# ------------------------------------------------------------------ the game
def ring_of(c): return hash1(c*3+1, 5)
def score(p, q, i, j):
    """When this lever moves, and to what: [(frame, 1 on or 0 off), ...]."""
    if (p, q, i, j) == MINE: return [(OFF, 0), (ON, 1)]
    P = place(p, q, i, j); x, y = P-CC; c, r = 5*p+i, 5*q+j; d = math.hypot(x, y); h = float(np.linalg.norm(P-H)); E = [(t, 1-n) for n, t in enumerate(EARLY.get((p, q, i, j), ()))]+[(42+h/10., 1), (57-y/13., 0), (69+(x+y)/20., 1)]
    E += [(78+3*n, int(j < 5.4*hash1(c, 7+n))) for n in range(4)]+[(90+3*n, (c+r+n) % 2) for n in range(4)]
    E += [(102+d/8., 1), (105.5+d/8., 0), (109+d/8., 1)]+[(114, r % 2), (117, 1-r % 2), (120, c % 2), (123, 1-c % 2)]
    E += [(126, 1)] if (p, q, i, j) != LATE else [(126, 0), (135, 1)]
    out = []
    for t, s in E: out.append((max(t, out[-1][0]+2.5) if out and 42 < t < 126 else t, s))
    return out+[(213+h/9., 0)]
def lean(E, s0, f):
    """Lever position, 0 off to 1 on, with the knock at the end of its travel."""
    s, last, way_ = s0, -99, 0
    for t, n in E:
        if n == s: continue
        if f < t-2: break
        if f < t: return mix(s, n, in2((f-t+2)/2))
        s, last, way_ = n, t, n-s
    return s-.09*way_*abs(math.sin((f-last)*1.7))*math.exp(-(f-last)/1.3)
# ------------------------------------------------------------------ the tape
class Tape:
    """Stage tape across the lever, printed with the mark. At rest it hangs over what is under it like a tight skin; pulled, it curls up behind the line where it still sticks."""
    L, HW, Y = 11., 2.65, -3.75
    def __init__(s, w):
        s.x, s.v = np.linspace(-s.L, s.L, 133), np.linspace(-s.HW, s.HW, 23); X, V = np.meshgrid(s.x, s.v, indexing='ij'); Y = V+s.Y; r = np.hypot(X, Y); R_ = np.array(soft(RING)); h = np.where(r < 3.5, ZC+np.sqrt(np.maximum(RB*RB-r*r, 0)), np.interp(r, R_[:, 0], R_[:, 1])); h[r > 6.3] = 0
        K = np.array(soft(KNOB)); a = math.radians(ANG)
        for t in np.linspace(.1, LEV-.05, 60): rr = float(np.interp(t, K[::-1, 1], K[::-1, 0])); g = rr*rr-X**2-(Y+(RB+t)*math.sin(a))**2; h = np.where(g > 0, np.maximum(h, ZC+(RB+t)*math.cos(a)+np.sqrt(np.maximum(g, 0))), h)
        z = h.copy(); stuck = np.abs(s.x) > 8.9
        for _ in range(9000):
            u = np.pad(z, 1, 'edge'); n = .40*(u[:-2, 1:-1]+u[2:, 1:-1])+.10*(u[1:-1, :-2]+u[1:-1, 2:]); z = np.maximum(h, n); z[stuck] = h[stuck]
        s.Z = z+.04; mid = s.Z[:, 11]; s.S = np.r_[0, np.cumsum(np.hypot(np.diff(s.x), np.diff(mid)))]; s.D = np.gradient(mid, s.x)
        U = X.copy(); saw = .20*np.abs((np.arange(23)*.5) % 2-1); U[0] += saw; U[-1] -= saw; s.uv = np.stack([U.reshape(-1), V.reshape(-1)], 1); F = grid(133, 23)
        m = principled('t-tape', NAVY, rough=.60, spec=.16)
        if not m.get('done'):
            b = nodes(m); N_, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = node_kit(m); g = N_('ShaderNodeNewGeometry'); K_(mix_(g.outputs['Backfacing'], NAVY, '#DDE2EE'), b.inputs['Base Color']); P = N_('ShaderNodeUVMap').outputs[0]; sp = N_('ShaderNodeSeparateXYZ'); K_(P, sp.inputs[0]); k = 2*math.pi/.17; K_(bump(M('MULTIPLY', M('SINE', M('MULTIPLY', sp.outputs[0], k)), M('SINE', M('MULTIPLY', sp.outputs[1], k))), .35, .03), b.inputs['Normal']); m['done'] = 1
        s.root = empty('tape', (*H, TOP)); s.ob = [(uvs(mesh_obj('tape', np.c_[s.uv, np.zeros(len(s.uv))], F, m, parent=s.root), s.uv), s.uv, 0.)]
        for cx in (-6.05, 6.05):
            for P, f, kind in flat_mark(6.0, cx, 0.): s.ob.append((mesh_obj('m', np.c_[P, np.zeros(len(P))], f, w.M['word'], smooth=False, parent=s.root), P, .025))
    def at(s, q, fr, go, lift):
        """Places q (along, across) on the tape. fr: it sticks from the left end up to here. go: how far the loose tape has flown."""
        from scipy.ndimage import map_coordinates as mc
        u, v = q[:, 0], q[:, 1]; iu = lambda a: (a+s.L)/(2*s.L)*132; iv = (v+s.HW)/(2*s.HW)*22; z = mc(s.Z, [iu(u), iv], order=1, mode='nearest'); zx = (mc(s.Z, [iu(u)+1, iv], order=1, mode='nearest')-mc(s.Z, [iu(u)-1, iv], order=1, mode='nearest'))/(s.L/33); n = np.hypot(zx, 1); P = np.stack([u-zx/n*lift, v+s.Y, z+lift/n], 1)
        if fr >= s.L-1e-6: return P
        free = u > fr; fr_ = max(fr, -s.L); z0, sl, s0 = np.interp(fr_, s.x, s.Z[:, 11]), max(0., math.atan(float(np.interp(fr_, s.x, s.D)))), np.interp(fr_, s.x, s.S); t = np.interp(u, s.x, s.S)-s0; rho, top = 2.6, 2.62; k = (top-sl)*rho; c = np.clip(t, 0, k); ph = sl+c/rho; x = rho*(np.sin(ph)-math.sin(sl))+np.maximum(t-k, 0)*math.cos(top); y = rho*(math.cos(sl)-np.cos(ph))+np.maximum(t-k, 0)*math.sin(top)
        off = (mc(s.Z, [np.full(len(u), iu(fr_)), iv], order=1, mode='nearest')-z0)*np.exp(-np.maximum(t, 0)/1.1); Q = np.stack([fr_+x-np.sin(ph)*lift+go*math.cos(top), v+s.Y-.012*t*t-.35*go, z0+y+off+np.cos(ph)*lift+go*math.sin(top)*1.25], 1); return np.where(free[:, None], Q, P)
    def state(s, f):
        """Pulled off from 0, stuck back on at TAPE."""
        lip = 2.3*smooth(ramp(f, 268, 280))+.5*math.sin(f*1.1)*ramp(f, 274, 282)*(1-ramp(f, 284, N)) if f > 200 else 2.3
        if f < 60: x = f-.2; fr = s.L-2.3-(2*s.L-2.3)*clamp(x/5.4)**1.35 if x > 0 else s.L-2.3; return fr, 7.5*max(0., x-5.4)**1.25
        if f > 266: return s.L-lip, 0.
        x = TAPE-f; return (s.L if x <= 0 else s.L-2*s.L*clamp(x/4.6)**.8), 7.5*max(0., x-4.6)**1.25
    def bake(s, F):
        S = [s.state(f) for f in F]; vis = [f < 11 or f > TAPE-10 for f in F]
        for o, q, lift in s.ob: shape_anim(o, F, [s.at(q, fr-(1e-3 if fr < s.L else 0), go, lift) for fr, go in S]); bake(o, F, [Matrix.Identity(4)]*len(S), vis)
# ------------------------------------------------------------------ the camera
NEAR = dict(T=(H[0], H[1]-.6, TOP+1.6), psi=90., dip=50., D=62., sy=.365); FAR = dict(T=(CC[0]+2., CC[1], TOP+1.), psi=360., dip=61., D=214., sy=.355)
def build(F):
    lo, hi = min(F), max(F); w = World('blue', (), ring=False, lit=(CC[0]+4, CC[1]-22), at_u=.5, fill=1.15, win=(236, 46, 540), pitch=330.); C = w.C; bm, lm = board(C), lever(C, w.M)
    for p in range(-1, 3):
        for q in range(-1, 2):
            o = inst('board', bm); o.location = (*(CC+[ISL*p, ISL*q]), 0)
            for i in range(5):
                for j in range(5):
                    E = score(p, q, i, j); s0 = int((p, q, i, j) == MINE); P = place(p, q, i, j); l = inst('lever', lm); T = Matrix.Translation((*P, TOP+ZC)); bake(l, F, [T @ Matrix.Rotation(math.radians(ANG*(2*lean(E, s0, f)-1)), 4, 'X') for f in F])
    if lo < 12 or hi > TAPE-11: Tape(w).bake(F)
    k0, k1 = frame(**NEAR), frame(**FAR); glow = emission('glow', '#A9CBFF', 1.); t = glow.node_tree; ge = next(n for n in t.nodes if n.type == 'EMISSION'); lp, mm, gv = t.nodes.new('ShaderNodeLightPath'), t.nodes.new('ShaderNodeMapRange'), t.nodes.new('ShaderNodeMath'); gv.operation = 'MULTIPLY'; mm.inputs['To Min'].default_value, mm.inputs['To Max'].default_value = 30., 1.7; t.links.new(lp.outputs['Is Camera Ray'], mm.inputs[0]); t.links.new(mm.outputs[0], gv.inputs[0]); t.links.new(gv.outputs[0], ge.inputs[1])        # the paint lights what stands next to it more than the lens
    A = say(w, k0, ['Remember', 'this switch'], .665, 148); B = say(w, k1, ['Which one', 'was it?'], .665, 148, dot=False); G_ = say(w, k1, ['That one'], .700, 176, mat=glow); D_ = say(w, k0, ['We tape it'], .690, 156); G_.append(Ink(TOP+.05).ring(tuple(H), 8.45, 1.45, (3.5, 2.4)).done(glow, 'glow-ring'))
    v0, v1 = np.array([*NEAR['T'], NEAR['psi'], NEAR['dip'], math.log(NEAR['D']), NEAR['sy']]), np.array([*FAR['T'], FAR['psi'], FAR['dip'], math.log(FAR['D']), FAR['sy']])
    def cam(f):
        if f < ON+3:                                                                          # up and three quarters of a turn round the boards
            e = smooth(ramp(f, GO-3, ASK)); t = ramp(f, GO-3, ASK); u = quint(ramp(f, GO-3, GO+44)); v = v0+(v1-v0)*np.array([u, u, u, mix(e, quint(t), .35), quint(t), u, smooth(ramp(f, GO-3, GO+30))]); b = math.sin(math.pi*t)**1.3; v[4] += 25*b*(1-abs(2*t-1)*.2); v[5] += .17*b; v[6] += .12*b
        else: e = quint(ramp(f, ON+2, TAPE-1)); v = v1+(v0+[0, 0, 0, 360, 0, 0, 0]-v1)*np.array([e, e, e, smooth(ramp(f, ON+2, TAPE-1)), e, e, e]); v[4] += 9*math.sin(math.pi*ramp(f, ON+2, TAPE-1))
        v[4] = min(v[4], 84.); hold = (1-ramp(f, GO-3, GO+6)) if f < ASK else (1. if f < ON else ramp(f, TAPE-4, TAPE+6)); push = .045*ramp(f, 0, GO) if f < GO else .045*(1-smooth(ramp(f, GO, GO+20))) if f < ASK else .040*ramp(f, ASK, OFF) if f < ON else .040*(1-ramp(f, ON, ON+10))-.045*quint(ramp(f, ON+2, TAPE-2)) if f < TAPE-2 else .045*ramp(f, TAPE-2, N)-.045; D = math.exp(v[5]-push)
        j = sum(settle(f, h, 2.2, 1.7, a) for h, a in [(6, .5), (OFF, .9), (ON, .7), (TAPE, 1.)] if f >= h)+.45*sum(settle(f, h, 2.3, 1.5, 1.) for h in range(54, 127, 12) if f >= h); s = D/62.
        q = frame(v[:3]+np.array([drift(f, 1, .10), drift(f, 2, .10), 0])*hold*math.sin(math.pi*ramp(f, 0, N)), v[3], v[4], D*(1-.006*j), v[6]); roll = 5*math.sin(2*math.pi*ramp(f, GO, ASK))*(GO < f < ASK)-6*math.sin(math.pi*ramp(f, ON+2, TAPE))*(f > ON)
        return dict(q, roll=roll+.35*j, fstop=mix(.62, 2.6, ramp(s, 1., 3.2)), focus=D*(1-.006*j)-1.2)
    w.camera(cam, F); show = shown([(A, 0, GO+4), (B, ASK, OFF+2), (G_, GLOW-1, ON), (D_, TAPE-1, N)])
    wn = bpy.context.scene.world.node_tree.nodes; bg = [n for n in wn if n.type == 'BACKGROUND']; b0 = [n.inputs['Strength'].default_value for n in bg]; key, fill = w.H.key.data, w.H.fill.data; e0, e1 = key.energy, fill.energy; em = [n for m in bpy.data.materials if m.name.startswith(('out', 'lamp')) and m.use_nodes for n in m.node_tree.nodes if n.type == 'EMISSION']; g0 = [n.inputs['Strength'].default_value for n in em]
    def lit(f): return 1. if f < OFF+.5 or f >= ON+1 else (.30 if f < OFF+1.5 else (.045 if f < OFF+2.5 else (0. if f < ON else .55)))
    def each(f):
        show(f); k = lit(f); key.energy, fill.energy = e0*k, e1*k
        for n, v in list(zip(bg, b0))+list(zip(em, g0)): n.inputs['Strength'].default_value = v*k
        g = smooth(ramp(f, GLOW-1, GLOW+4))*(f < ON); gv.inputs[1].default_value = g
    g_ = grade(w)
    def fin(f): q = g_(f); q.update(haze=q.get('haze', 1.)*0.) if lit(f) < .5 else None; return q
    return each, fin
CUTS = [(build, 0, N)]; STILL = [(138, 174), (240, 288)]          # the holds: here the final may compute frames (see quick.py)
if __name__ == '__main__':
    k = frame(**FAR); l, m, f = eye(k)
    for n, P in dict(mine=(*H, 2), near=(CC[0]-45.5, CC[1], 1.2), far=(CC[0]+45.5, CC[1], 1.2), left=(CC[0]-45.5, CC[1]+45.5, 1.2), before=(CC[0]-ISL+45.5, CC[1], 1.2)).items(): d = m.T @ (np.array(P)-l); print(n, np.round((.5+f*d[0]/-d[2]/1080, .5-f*d[1]/-d[2]/1920), 3))

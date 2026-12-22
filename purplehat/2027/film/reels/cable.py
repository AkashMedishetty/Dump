"""Remember this cable. 11 s.
A ride. One cable out of nine is dark; the colour runs off ahead and we go after it, low over a real tangle, under cables that arch across the road, one on every beat. Then they lie side by side
again: Which one was it? Labels flip over, one a sixteenth, and one of them says: This one. We label them. The hall repeats every 340 cm, so the last move ends where the first one begins."""
from reels.kit import *
from reels.tangle import make, lane, NC, R, PITCH, LEN, MINE, GATES
N = 264; DRAIN, ASK, GO, LABEL, SAY, LEAVE = 36, 126, 174, 180, 210, 246
S1, S2 = 490., 575.; H0, DIP, LENS = 30., 38., 24
XK = [(42, 3.), (54, 52.), (66, 131.), (78, 214.), (90, 297.), (96, 341.), (102, 383.), (108, 424.), (117, 472.), (126, S1)]
def road_x(f):
    if f < 6: return -LEN+mix(S2+3, LEN, smooth(ramp(f+N, LEAVE, N+6)))
    if f < 42: return 3*ramp(f, 6, 42)**1.5
    if f < ASK: return float(spline(f, [(k, (x,)) for k, x in [(36, 1.6)]+XK+[(134, S1)]])[0])
    if f < GO: return S1+2.5*ramp(f, ASK, GO)
    if f < 194: return mix(S1+2.5, S2, quint(ramp(f, GO, 192)))
    if f < LEAVE: return S2+3*ramp(f, 194, LEAVE)
    return mix(S2+3, LEN, smooth(ramp(f, LEAVE, N+6)))
def rest(x, y=0.): a = math.radians(DIP); return dict(loc=(x, y, H0), at=(x+40*math.cos(a), y, H0-40*math.sin(a)), lens=LENS)
TOP = 2*R+.16
def tape(w, x0, lines, px, a, F, off=0.):
    """Two strips of stage tape across the cables, printed. a: the frame they are down. The roll goes from left to right."""
    k = rest(x0); lead = 1.30; out = []
    for i, t in enumerate(lines):
        y = .640+i*lead*px/1920; e = a-3+3*i; fr = lambda f, e=e: 30-60*ramp(f, e-6, e)**.9; n = '%s%d' % (lines[0], i); near, _ = on_floor(k, .5, y+.60*px/1920, TOP); far, _ = on_floor(k, .5, y-.60*px/1920, TOP); x1, x2 = near[0]+off, far[0]+off
        Y = np.linspace(-34, 34, 137); Z = np.where(np.abs(Y) < 13.6, TOP-.05, np.maximum(TOP-.05-(np.abs(Y)-13.6)*.62, .06)); Z = np.convolve(np.pad(Z, 3, 'edge'), np.ones(7)/7, 'valid'); V = [(x, q, z) for q, z in zip(Y, Z) for x in np.linspace(x1, x2, 5)]; b = mesh_obj('tape', V, grid(137, 5), reveal('tape-'+n, NAVY, F, fr, rough=.7, spec=.06)); m = reveal('ink-'+n, '#FFFFFF', F, fr, rough=.6, spec=.05); q = say(w, k, [t], y, px, mat=m, z=TOP, dot=i == len(lines)-1 and t[-1] != '?')
        for o in q: o.parent.location.x += off if o == q[0] else 0
        vis = [e-7 <= f for f in F]; r0 = 3.4; c = lathe('roll', [(1.9, 0), (r0, 0), (r0, x2-x1), (1.9, x2-x1), (1.9, 0)], coat('t-roll', NAVY, .6, .05, spec=.1), 64); core = lathe('core', [(1.7, -.05), (1.95, -.05), (1.95, x2-x1+.05), (1.7, x2-x1+.05), (1.7, -.05)], w.C['white'], 48); M = [Matrix.Translation((x1, fr(f), TOP+r0)) @ Matrix.Rotation(-(30-fr(f))/r0, 4, 'X') @ Matrix.Rotation(math.pi/2, 4, 'Y') for f in F]
        for o in (c, core): bake(o, F, M, [e-6 <= f < e for f in F])
        out += [(b, e), *[(o, e) for o in q]]
    return out
FLAG = ['Spare', 'House', 'Stream', 'This one', 'Lights', 'Screen', 'Mic 2', 'Mic 1', 'Stage']; ORDER = [8, 7, 6, 5, 4, 2, 1, 0, 3]
def flag(w, i, F):
    """A cable label: a sleeve round the cable and a card that flips over and lands on the beat."""
    mine = i == MINE; x = 611.+5.5*(NC-1-i); y = lane(i); C = w.C; q = empty('flag', (x, y, R+.02)); wd, hg = (15.4 if mine else 12.8), 5.0; V, F2 = plate(rounded(wd, hg, .35, 6), .07, .02); V = V[:, [1, 0, 2]]*np.array([1, -1, 1]); V[:, 1] -= wd/2-.0; V[:, 0] -= hg/2; hold = empty('hinge', (0, 0, 0), q); mat = coat('t-flagblue', NAVY, .5, .04, spec=.1) if mine else C['white']; o = mesh_obj('card', V, [f[::-1] for f in F2], mat, smooth=False, parent=hold); o.location = (0, 0, R+.10); ink = w.M['word'] if mine else words_ink()
    t = text(FLAG[i], 3.15, ink, (0, 0, 0), align='LEFT', face='AnekLatin-ExpandedSemiBold'); t.parent = hold; t.rotation_euler = (0, 0, -math.pi/2); t.location = (-1.05, -1.5, R+.19); s = lathe('sleeve', [(R+.05, 0), (R+.12, 0), (R+.12, hg), (R+.05, hg)], mat, 40, parent=q, loc=(-hg/2, 0, 0)); s.rotation_euler = (0, math.pi/2, 0)
    h = LABEL+3*ORDER.index(i)+(6 if mine else 0); a = [math.radians(-9)-math.radians(168)*(1-ramp(f, h-4, h)**1.6)*(f < h)+math.radians(9)*settle(f, h, 1.9, 2.2)*(f >= h) for f in F]; bake(hold, F, [Matrix.Rotation(v if True else 0, 4, 'X') for v in a]); vis = [f >= h-4 for f in F]
    for ob in (o, s, t): bake(ob, F, [ob.matrix_basis.copy() for f in F], vis)
def build(F):
    lo, hi = min(F), max(F); w = World('blue', (), ring=False, lit=(299-340., 0.), at_u=.5, el=31., win=(282, 46, 540), pitch=340., bars=(2, 3), half=2700.); C, _ = make(); ink = coat('t-rubber', '#F6F7FA', .42, .05, spec=.3)
    # the cable to remember: dark between two running lines
    LO = lambda f: -400. if f < DRAIN else (-60+560*ramp(f, DRAIN, 54)**1.35 if f < 60 else 9e3) if f < SAY-1 else 660-560*out3(ramp(f, SAY-1, SAY+9)); HI = lambda f: 9e3 if f < SAY-1 else 612+500*out3(ramp(f, SAY-1, SAY+9))
    m = ink.copy(); m.name = 't-mine'; t = m.node_tree; n, l = t.nodes, t.links; b = next(q for q in n if q.type == 'BSDF_PRINCIPLED'); g, sp = n.new('ShaderNodeNewGeometry'), n.new('ShaderNodeSeparateXYZ'); l.new(g.outputs['Position'], sp.inputs[0]); vs = []
    for op, fn in (('SUBTRACT', LO), ('SUBTRACT', HI)): v, a, c = n.new('ShaderNodeValue'), n.new('ShaderNodeMath'), n.new('ShaderNodeMapRange'); a.operation = op; l.new(sp.outputs[0], a.inputs[0]); l.new(v.outputs[0], a.inputs[1]); l.new(a.outputs[0], c.inputs[0]); c.inputs['From Min'].default_value = -2. if fn is LO else 2.; c.inputs['From Max'].default_value = 2. if fn is LO else -2.; bake_value(t, v.outputs[0].path_from_id('default_value'), F, [fn(f) for f in F]); vs.append(c)
    a = n.new('ShaderNodeMath'); a.operation = 'MULTIPLY'; l.new(vs[0].outputs[0], a.inputs[0]); l.new(vs[1].outputs[0], a.inputs[1]); mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; ci = [q for q in mx.inputs if q.type == 'RGBA']; ci[0].default_value = (*lin('#F6F7FA'), 1); ci[1].default_value = (*lin(NAVY), 1); l.new(a.outputs[0], mx.inputs[0]); l.new([q for q in mx.outputs if q.type == 'RGBA'][0], b.inputs['Base Color'])
    into = {k: i for i, (p, k) in enumerate(C)}
    for i in range(NC):
        P = C[i][0]; nx = C[i][1]; Q = C[nx][0]; Q = Q[(Q[:, 0] > -60) & (Q[:, 0] < 420)].copy(); k0 = np.argmax(Q[:, 0] > P[-1, 0]-LEN+.3); Q = Q[k0:]+np.array([LEN, 0, 0]); G = np.vstack([P, Q]) if hi > 100 else P; cu = bpy.data.curves.new('cable', 'CURVE'); cu.dimensions = '3D'; s = cu.splines.new('POLY'); s.points.add(len(G)-1); s.points.foreach_set('co', np.c_[G, np.ones(len(G))].reshape(-1).astype(np.float32)); s.use_smooth = True; cu.bevel_depth = R; cu.bevel_resolution = 6; cu.materials.append(m if i == MINE else ink); link(bpy.data.objects.new('cable', cu))
    def printed(x0, x1, seed):                                                             # what is written on every cable drum
        r = rng_(seed); q = text('PURPLEHAT EVENTS   3G 2.5 mm\u00b2   20 m', 1.05, None, face='AnekLatin-ExpandedMedium', align='LEFT'); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(q); me.materials.clear(); me.materials.append(principled('t-print', '#5E7FC8', rough=.6, spec=.1)); L_ = max(v.co.x for v in me.vertices)
        for v in me.vertices: a = (v.co.y-.36)/R; v.co.y = R*1.012*math.sin(a); v.co.z = R*1.012*math.cos(a)
        for i in range(NC):
            x = x0+r.uniform(0, 30)
            while x+L_ < x1: o = inst('print', me); o.location = (x, lane(i), R+.02); x += L_+16.
    printed(-20., 52., 1); printed(496., LEN+52., 2) if hi > 100 else None
    if lo < 60: tape(w, 0., ['Remember', 'this cable'], 132, 5, F)
    if hi > N-10: tape(w, 0., ['Remember', 'this cable'], 132, N+5, F, off=LEN)
    if hi > 110 and lo < 215: tape(w, S1, ['Which one', 'was it?'], 132, ASK+3, F)
    if hi > GO: tape(w, S2, ['We label', 'them'], 132, SAY+3, F); [flag(w, i, F) for i in range(NC)]
    PM = C[MINE][0]; ym = lambda x: float(np.interp(x, PM[:, 0], PM[:, 1])); ride = lambda f: smooth(ramp(f, 42, 60))*(1-smooth(ramp(f, 106, ASK)))
    yc = lambda f: ride(f)*(.42*np.mean([ym(road_x(f)+d) for d in (15, 25, 35, 45)]))
    def cam(f):
        x, r = road_x(f), ride(f); q = rest(x); y = yc(f); v = (yc(min(f+2, ASK))-yc(max(f-2, 42)))/4 if 42 < f < ASK else 0.; bump = sum(settle(f, h, 2.3, 1.7, .4) for h in (6, ASK, 192, SAY) if f >= h)+.6*sum(settle(f, h, 2.2, 1.4, .5) for h in (66, 78, 90, 96, 102, 108) if f >= h); z = mix(H0, 16.5+3.*math.sin(f*.21), r); dp = math.radians(mix(DIP, 21., r)); go = math.sin(math.pi*ramp(f, GO, 192))+math.sin(math.pi*ramp(f if f > 100 else f+N, LEAVE, N+6)); z -= 9*go; dp -= math.radians(8)*go; y -= 0.
        l_ = np.array([x, y+drift(f, 1, .25)*(1-r), z+.5*bump+drift(f, 2, .15)*(1-r)]); return dict(loc=l_, at=l_+40*np.array([math.cos(dp), math.sin(v*.10), -math.sin(dp)]), lens=LENS-3*r, roll=-clamp(v, -1.6, 1.6)*11*r+.8*bump, fstop=mix(.55, .9, r), focus=mix(40., 46., r))
    w.camera(cam, F); return None, grade(w)
CUTS = [(build, 0, N)]; STILL = [(7, 40), (129, 174), (215, 247)]          # the holds: here the final may compute frames (see quick.py)

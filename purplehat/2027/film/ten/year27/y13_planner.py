"""636-732. A planner on the wall: 52 round white discs, one for each week. They turn over, one after the other, very fast: booked. One stays white. A fingertip presses it; everything jumps off the wall and closes up to the mark, the last disc is its last dot."""
from ten.year27.things import *
from remember.floor import path, W as SW, RD, DOT
A = START['y13_planner']; K_ = .075; COL, ROW, PIT, LINE = 8, 7, 107., 116.; OPEN = 29; HIT = 26; GO = 28.; R_ = 41*K_; TH = .9; MW = 720.
def spot(i): return np.array([(i % COL-3.5)*PIT, 372-(i//COL)*LINE])
def pointing():
    """The hand of the kit with only the index finger out: the other three roll in, the thumb lies on them."""
    q = np.load(os.path.join(os.path.dirname(__file__), '..', '..', 'room', 'hand.npz')); V = q['open'].astype(float).copy(); F = [tuple(int(i) for i in f) for f in q['faces']]; ax = {'i': ((-1.5, 4.9), (-1.0, 12.3)), 'm': ((.85, 4.9), (1.7, 13.2)), 'r': ((2.75, 4.5), (4.5, 11.8)), 'p': ((4.1, 3.4), (6.2, 9.0))}
    def rel(P, a, b): a, b = np.array(a), np.array(b); l = np.linalg.norm(b-a); d = (b-a)/l; n = np.array([d[1], -d[0]]); return (P[:, :2]-a)@d, (P[:, :2]-a)@n, l, a, d, n
    D = np.stack([np.where(rel(V, *ax[k])[0] > -.8, np.abs(rel(V, *ax[k])[1]), 9+np.abs(rel(V, *ax[k])[1])) for k in 'imrp'], 1); own = D.argmin(1); near = D.min(1) < 1.25; th = V[:, 0] < -2.2-(V[:, 1] < 1)*0
    for j, (k, an) in enumerate((('i', (6, 16, 8)), ('m', (74, 98, 62)), ('r', (78, 98, 62)), ('p', (80, 96, 60)))):
        s, n_, l, a, d, n = rel(V, *ax[k]); w = own == j; w &= near & (s > -1.2) & ~((V[:, 0] < -2.6) & (V[:, 1] < 5.2)); S, Z, c = s[w], V[w, 2]*1., n_[w]; zc = np.median(V[(own == j) & near & (s > 1), 2])
        for f_, a_ in reversed(list(zip((0., .43, .72), an))):                                    # from the tip joint back to the knuckle
            s0 = f_*l; t = np.clip((S-s0)/1.3+.5, 0, 1); t = t*t*(3-2*t); r = np.radians(a_)*t; ds, dz = S-s0, Z-zc; S, Z = s0+ds*np.cos(r)-dz*np.sin(r), zc+ds*np.sin(r)+dz*np.cos(r)
        V[w, 0] = a[0]+S*d[0]+c*n[0]; V[w, 1] = a[1]+S*d[1]+c*n[1]; V[w, 2] = Z
    s = np.clip((-V[:, 0]-2.2)/2.5, 0, 1); s = s*s*(3-2*s)*(V[:, 1] > -3.2)*(own*0+1); r = np.radians(62)*s*(V[:, 1] < 5.5); x0, y0 = -2.2, .4; dx, dz = V[:, 0]-x0, V[:, 2]; V[:, 0], V[:, 2] = x0+dx*np.cos(r)+dz*np.sin(r)*.2, dz-dx*np.sin(r)*.9; r2 = np.radians(-28)*s*(V[:, 1] < 5.5); dx, dy = V[:, 0]-x0, V[:, 1]-y0; V[:, 0], V[:, 1] = x0+dx*np.cos(r2)-dy*np.sin(r2), y0+dx*np.sin(r2)+dy*np.cos(r2); return V, F
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(50); s_ = daylight(az=226, el=40, power=5.2, hex_='#FFF0DA', angle=.5); gobo(s_, (0, 0, 0), 150, (2, 3), (40., 40.), 1.9, 26, 9, 26, (7, 6), 600.); wall(TH/2+.05, paper('l-bluecard', '#1F5BEA', '#1A50D6', scale=.22, rough=.8), 500)
    w = coat('y-disc', '#FCFCFA', .28, .03, spec=.5); b_ = coat('y-discb', '#1746C8', .28, .03, spec=.5); ink = principled('y-num', '#1B0850', rough=.6); wn = principled('y-numw', '#FFFFFF', rough=.6); prof = [(0, 0), (R_-.10, 0), (R_-.03, .03), (R_, .10), (R_, TH/2)]; seg = 56; a_ = np.linspace(0, 2*math.pi, seg+1)[:-1]
    def half(sg): V = [(r*math.cos(t)*1., sg*(-TH/2+z), r*math.sin(t)) for t in a_ for r, z in prof]; m = len(prof); return V, [tuple((i*m+j, ((i+1) % seg)*m+j, ((i+1) % seg)*m+j+1, i*m+j+1)[::sg]) for i in range(seg) for j in range(m-1)]
    # where each disc goes: along the strokes of the mark, and to its three dots
    k = MW/840.; Q = []; ln = {n: path(n, 4.) for n in ('P', 'h-stem', 'h-arch', 'E-top', 'E-bowl')}; tot = sum(v[0][-1] for v in ln.values()); left = 49; pts = []
    for j, (n, (u, q, t, nn)) in enumerate(ln.items()): c = left if j == 4 else max(2, round(49*u[-1]/tot)); left -= c; pts += [(np.interp(x, u, q[:, 0])*k, np.interp(x, u, q[:, 1])*k, SW/2*k*K_) for x in np.linspace(0, u[-1], c)]
    pts += [(DOT[n][0]*k, DOT[n][1]*k, RD*k*K_) for n in ('P', 'h', 'E')]; pts = np.array(pts); S = np.array([spot(i) for i in range(52)]); from scipy.optimize import linear_sum_assignment as lsa; rest = [i for i in range(52) if i != OPEN]; C = np.hypot(*(S[rest][:, None]-pts[None, :51, :2]).transpose(2, 0, 1)); i_, j_ = lsa(C); to = np.zeros(52, int); to[OPEN] = 51; to[np.array(rest)[i_]] = j_; MY = 24.
    done = GO+15.; vis_d = [T_(f) < done for f in FR]
    for i in range(52):
        r = empty('week', (0, 0, 0)); o = empty('turn', (0, 0, 0), r); parts = [(*half(1), 0), (*half(-1), 1)]
        for sg, mi in ((1, 2), (-1, 3)): v, f = flat_text(str(i+1), 2.35*R_/3.07); v = np.asarray(v, float); parts.append((np.stack([v[:, 0]*sg, np.full(len(v), -sg*(TH/2+.012)), v[:, 1]-.80*R_/3.07], 1), f if sg > 0 else [tuple(q)[::-1] for q in f], mi))
        me = merged('disc', parts, [w, b_, ink, wn], False, o); me.data.shade_smooth(); me.data.set_sharp_from_angle(angle=math.radians(40)); t0 = -5+.40*i-(.4 if i > OPEN else 0); M, Mr = [], []; p0, p1 = S[i], pts[to[i], :2]+[0, MY]; sc = pts[to[i], 2]/R_; dl = (hash1(i, 4)*3.5 if i != OPEN else 4.); g_ = GO+dl; L_ = 7.5 if i != OPEN else 8.
        for f in FR:
            t = T_(f); u = ramp(t, t0, t0+6); turn = 180*back(u, 1.7) if i != OPEN else 0.; y = -2.4*math.sin(math.pi*u) if i != OPEN else 0.
            if i == OPEN: pr = smooth(ramp(t, HIT-2.5, HIT))*(1-smooth(ramp(t, GO, GO+2))); y += .36*pr; y += -.35*max(0, math.sin((t-14)*.8))*ramp(t, 14, 17)*(1-ramp(t, 20, 22))
            shock = math.exp(-max(0, t-HIT)/2.)*(t >= HIT)*math.sin((t-HIT)*1.8)*.35*math.exp(-np.hypot(*(p0-S[OPEN]))/260.); y += shock; v = ramp(t, g_, g_+L_); e = quint(v)*.35+back(v, 1.25)*.65; h = math.sin(math.pi*v); x = p0+(p1-p0)*e; q = np.array([-(p1-p0)[1], (p1-p0)[0]])*.22*h*(1 if hash1(i, 2) > .5 else -1); x = x+q; turn += (180 if i != OPEN else 360)*smooth(v); s_c = mix(1., sc, smooth(ramp(v, .15, .9))); M.append(Matrix.Translation((x[0]*K_, y-7.*h-(.02*(i % 7) if v > 0 else 0), x[1]*K_)) @ Matrix.Rotation(math.radians(turn), 4, 'Z')); Mr.append(Matrix.Diagonal((s_c, mix(1, .8, v), s_c, 1)))
        bake(r, FR, M); bake(o, FR, Mr); bake_vis(me, FR, vis_d)
    # the numbers are gone when the discs meet; then the mark itself, one piece
    wm = coat('y-mark', '#FFFFFF', .30, .03, spec=.5); parts = [(np.stack([np.asarray(v)[:, 0]*K_, np.full(len(v), -TH*.5-.03), (np.asarray(v)[:, 1]+MY)*K_], 1), f, 0) for v, f, _ in flat_mark(MW)]; mk = merged('mark', parts, [wm], False); m = mk.modifiers.new('t', 'SOLIDIFY'); m.thickness = TH*.8; m.offset = -1; m = mk.modifiers.new('b', 'BEVEL'); m.width = .06; m.segments = 2; m.limit_method = 'ANGLE'; bake_vis(mk, FR, [not v for v in vis_d])
    # the hand
    if T_(FR[0]) < 46:
        V, Q_ = pointing(); sk = principled('y-skin', '#8E5B3F', rough=.48, sss=.35, sss_radius=(1., .35, .2), spec=.4); global WHERE; root = empty('hand'); WHERE = dict(tip=(root, (0, 0, 0))); tilt = empty('h2', (0, 0, 0), root); hd = mesh_obj('hand', V, Q_, sk, True, tilt); m = hd.modifiers.new('s', 'SUBSURF'); m.render_levels = m.levels = 1
        tip = V[(V[:, 0] < 0) & (V[:, 0] > -2.6)]; tip = tip[tip[:, 1].argmax()]; hd.location = tuple(-tip-np.array([0, 0, .55])*1); nl = principled('y-nail', '#D8A58C', rough=.22, spec=.6); a = np.linspace(-1, 1, 7); Nv = [(x*.52*(1-.10*v*v), v*.62, -.16*(1-x*x)-.02) for v in np.linspace(-1, 1, 6) for x in a]; nail = mesh_obj('nail', Nv, [(i*7+j, i*7+j+1, i*7+j+8, i*7+j+7) for i in range(5) for j in range(6)], nl, True, tilt); nail.location = tuple(np.array(hd.location)+tip+[0.02, -1.05, -.62]); nail.rotation_euler = (.12, 0, -.06)
        cu, ja = principled('y-cuff', '#FFFFFF', rough=.8), pile_cloth('y-sleeve', '#160A52'); bx, by = V[V[:, 1] < -7][:, 0].mean(), -7.; ce = np.array([bx, 0, V[V[:, 1] < -6.6][:, 2].mean()])+np.array(hd.location)
        for nm, y0, y1, r0, r1, mt in (('cuff', -5.4, -9., 3.45, 3.6, cu), ('sleeve', -6.6, -60., 4.2, 6.2, ja)): z = np.linspace(y0, y1, 24); o = lathe(nm, [(r0-.35, 0)]+[(r0, .0)]+[(mix(r0, r1, q)+(.18*math.sin(q*40) if nm == 'sleeve' else 0), abs(v-y0)) for q, v in zip(np.linspace(0, 1, 24), z)], mt, 48, tilt); o.rotation_euler = (math.pi/2, 0, 0); o.location = (ce[0], y0+hd.location.y, ce[2])
        # palm to the wall, finger down on the disc, arm from the lower right
        fd = Vector((-.50, .52, .69)).normalized(); pn = (Vector((0, 1, 0))-fd*fd.y).normalized(); xn = fd.cross(pn); tilt.matrix_basis = Matrix((xn, fd, pn)).transposed().to_4x4(); M = []; p = spot(OPEN)*K_
        for f in FR: t = T_(f); c = smooth(ramp(t, 8, 19)); dn = smooth(ramp(t, HIT-4, HIT)); up_ = smooth(ramp(t, HIT+1, HIT+10)); M.append(Matrix.Translation((p[0]+34*(1-c)+46*up_**1.4, -TH/2-3.2*(1-dn)+.36*dn-9*(1-c)-14*up_, p[1]-40*(1-c)-34*up_)))
        bake(root, FR, M)
    area('low', (20, -110, -90), (0, 0, 0), 90, 15000., '#8FB2FF'); Lens(K_, 50, fstop=11., size=.9).go(cam, FR); return None, lambda f: dict(bloom=.07, vig=.13, contrast=1.08, sat=1.02)

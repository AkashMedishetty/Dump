"""225-300. White branches grow out of the cracks, up the pilasters and over the arch; hundreds of blue and white blossoms open with a snap on the off-beats. Real sun, real shadows."""
from ten.wall.things import *
A = START['a04_flower']
def surf(x, z):
    """How far the wall stands out at x, z."""
    a = abs(x); r = math.hypot(x, max(z-SPR, 0))
    if z > 588 and z < 712: return 16+46*smooth(ramp(z, 652, 678))*(1-smooth(ramp(z, 700, 730)))
    if 198 < a < 272 and z < 592: return 17
    if 206 < a < 270 and z >= 700: return 10
    if 120 < r < 166 and z > SILL: return 15
    if z < 62: return 9
    return 1
def way(P, r):
    """A path over the wall that keeps clear of the mouldings."""
    from scipy.ndimage import gaussian_filter1d as gf
    P = bez(*[(x, 0, z) for x, z in P], n=24); P, u = along(P, 5.); y = np.array([surf(x, z) for x, _, z in P]); y = np.maximum(gf(np.maximum.reduce([np.roll(y, k) for k in (-3, -2, -1, 0, 1, 2, 3)]).astype(float), 3.), 0); P[:, 1] = -(y+r*.8); return P
def stems():
    g = np.random.default_rng(12); S = []                                                    # (path, radius, first frame, speed)
    for s in (-1, 1):
        main = [(s*(236+34*math.sin(k*1.15+(0 if s > 0 else 1.9))), -20+k*62) for k in range(17)]; S.append((main, 7.5, -10 if s > 0 else -6, 17.)); S.append(([(s*(232-30*math.sin(k*1.25+.5)), 40+k*66) for k in range(12)], 4.6, 2, 15.))
        S.append(([(s*188, 60), (s*170, 118), (s*150, 190), (s*142, 290), (s*150, 380)]+[(s*(146+9*math.sin(a*5))*math.cos(a), SPR+(146+9*math.sin(a*5))*math.sin(a)) for a in np.linspace(.35, 2.05, 8)], 6.2, -2 if s < 0 else 3, 15.))
        S.append(([(s*290, 120), (s*318, 260), (s*300, 400), (s*330, 560), (s*312, 740), (s*340, 900)], 5., 0, 14.)); S.append(([(s*225, 590), (s*170, 640), (s*110, 735), (s*20, 770), (-s*70, 745)], 4.2, 18, 13.))
    out = []
    for P, r, t0, v in S:
        Q = way(P, r); out.append((Q, r, t0, v, True)); n = len(Q)
        for i in range(8, n-2, 13):
            d = Q[min(i+2, n-1)]-Q[i-2]; a = math.atan2(d[2], d[0])+(1 if (i//13) % 2 else -1)*g.uniform(.55, 1.15); L = g.uniform(42, 105); c = g.uniform(-.018, .018); q = [Q[i][[0, 2]]]
            for k in range(5): q.append(q[-1]+L/5*np.array([math.cos(a), math.sin(a)])); a += c*L/5*3+(.12 if math.cos(a) < 0 else -.12)*-1
            if any(math.hypot(x, max(z-SPR, 0)) < 118 and z > SILL-5 for x, z in q[1:]): continue
            out.append((way(q, r*.35), r*.42, t0+i*5./v, v*.8, False))
    return out
def grown(Q, r, t, t0, v, seg=9):
    """The branch at time t as rings of points: its end is a thin tip."""
    n = len(Q); u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; h = clamp((t-t0)*v, 0, u[-1]); q = np.minimum(u, h); P = np.stack([np.interp(q, u, Q[:, i]) for i in range(3)], 1); T = np.gradient(Q, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.cross(T, [0, 1, 0]); N /= np.maximum(np.linalg.norm(N, axis=1), 1e-6)[:, None]; B = np.cross(T, N); R = r*np.clip((h-q)/90., 0, 1)**.7*(1-.45*u/u[-1])*(1+.13*np.sin(u*.21+r)+.08*np.sin(u*.53)); a = np.linspace(0, 2*math.pi, seg, endpoint=False); return (P[:, None]+R[:, None, None]*(np.cos(a)[None, :, None]*N[:, None]+np.sin(a)[None, :, None]*B[:, None])).reshape(-1, 3)
def blossom(kind, mats, r=10.):
    """Five wide petals, cupped, notched at the tip, and a tuft of stamens. Faces +z."""
    V, F, MI = [], [], []; nu, nv = 8, 7; g = np.random.default_rng(kind)
    for q in range(5):
        a = 2*math.pi*q/5+g.normal(0, .06); b = len(V); tw = g.uniform(-.2, .2)
        for i in range(nu):
            for j in range(nv): u, v = i/(nu-1), (j/(nv-1)-.5)*2; w = .66*math.sin(math.pi*min(1, u*.70+.10))**.7; l = .10+u*(1.05-.10*math.exp(-(v/.35)**2)*u); y = v*w; z = .10+.46*u-.34*u*u+.24*y*y+.035*math.sin(5*v+q)*u+tw*y*u*.4; V.append((r*(l*math.cos(a)-y*math.sin(a)), r*(l*math.sin(a)+y*math.cos(a)), r*z))
        F += [(b+i*nv+j, b+(i+1)*nv+j, b+(i+1)*nv+j+1, b+i*nv+j+1) for i in range(nu-1) for j in range(nv-1)]; MI += [0]*((nu-1)*(nv-1))
    from line.props import ball_part
    for q in range(13): a = 2.4*q; s = math.sqrt(q/13); v, f = ball_part(np.array([.24*r*s*math.cos(a), .24*r*s*math.sin(a), r*(.42-.10*s)]), .05*r, (1, 1, 1), 4, 6); b = len(V); V += [tuple(p) for p in v]; F += [tuple(i+b for i in t) for t in f]; MI += [1]*len(f)
    o = mesh_obj('blossom', V, F, mats); o.data.polygons.foreach_set('material_index', MI); return link_out(o)
def petal(name, hex_, thr, k=.35):
    m, q = fresh(name, hex_, rough=.5, spec=.25)
    if q: nt = m.node_tree; N, K_ = nt.nodes.new, nt.links.new; o = next(x for x in nt.nodes if x.type == 'OUTPUT_MATERIAL'); tr, mx = N('ShaderNodeBsdfTranslucent'), N('ShaderNodeMixShader'); tr.inputs[0].default_value = (*lin(thr), 1); mx.inputs[0].default_value = k; K_(q[0].outputs[0], mx.inputs[1]); K_(tr.outputs[0], mx.inputs[2]); K_(mx.outputs[0], o.inputs['Surface'])
    return m
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(35); M = plasters(); whole(M); ground(); s = day(205, 40, 6.6); gobo(s, (120, 0, 520), 1500, (2, 4), (330., 330.), 20, 0, 5, 300, (60, 40), 3600)
    bark = plaster_('w-bark', '#F4F6FA', '#D5DDEF', 0); gold = principled('w-stamen', '#F2B544', rough=.5); wh, bl, sky_ = petal('w-white', '#FBFCFF', '#E8F0FF'), petal('w-blue', '#1F5BF0', '#2E74FF'), petal('w-sky', '#6FA4FF', '#8FBCFF'); B = [blossom(i, [m, gold]) for i, m in enumerate((wh, bl, bl, wh, sky_, bl, wh))]; g = np.random.default_rng(4); seg = 9
    lm = petal('w-leaf', '#0F2F9E', '#2459E0', .25); a_ = np.linspace(0, 1, 9); lw = np.sin(a_*math.pi)**.8*4.2; leaf = link_out(mesh_obj('leaf', [(x*21, s_*w, 2.5*math.sin(x*3)-.25*abs(s_)*w) for x, w in zip(a_, lw) for s_ in (-1, 0, 1)], [(i*3+j, (i+1)*3+j, (i+1)*3+j+1, i*3+j+1) for i in range(8) for j in range(2)], lm)); n_ = 0
    for Q, r, t0, v, main in stems():
        n = len(Q); S = [grown(Q, r, T_(f), t0-13, v*1.75) for f in FR]; o = mesh_obj('stem', S[len(S)//2], [(i*seg+j, i*seg+(j+1) % seg, (i+1)*seg+(j+1) % seg, (i+1)*seg+j) for i in range(n-1) for j in range(seg)], bark); shape_anim(o, FR, S) if np.abs(S[-1]-S[0]).max() > 1e-3 else None
        L = np.linalg.norm(np.diff(Q, axis=0), axis=1).sum(); pts = [(g.uniform(.12, 1), 0) for _ in range(int(L/36))] if main else [(1., 1)]+[(g.uniform(.3, 1), 0) for _ in range(3 if r > 1.9 else 2)]
        for u, tip in pts:
            for lf in ((False, True) if g.random() < .5 else (False,)):
                p = Q[int(u*(n-1))]; tb = t0-13+u*L/(v*1.75)+3; tb = 7.5+15*math.ceil((tb-7.5)/15)+g.uniform(-1.6, 2.4)+1.5*(p[2]/500)
                if lf: tb -= 4
                if tb > 56: tb = 52.5+g.uniform(-2, 6)
                nrm = Vector((g.normal(0, .45), -1, g.normal(.25, .45))).normalized(); s0 = g.uniform(.95, 1.9)*(1.15 if tip else 1); q = nrm.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Rotation(g.uniform(0, 6.28), 4, 'Z'); o = link(bpy.data.objects.new('flower', leaf if lf else B[int(g.integers(len(B)))])); base = Vector(p)+nrm*(r*.7+1); K = []; n_ += 1; tilt = g.uniform(-.8, .8)
                if lf: q = q @ Matrix.Rotation(-.55, 4, 'Y'); s0 *= .9
                for f in FR: d = T_(f)-tb; k = back(ramp(d, 0, 5.5), 2.6); bud = smooth(ramp(d, -9, -1))*.42; sx = max(.001, bud*.42+(1-bud*.42)*k if d > 0 else bud*.42); sz = max(.001, bud*1.35*(1-ramp(d, 0, 4))+k*ramp(d, 0, 4)); K.append(Matrix.Translation(base) @ Matrix.Rotation(tilt*(1-out3(ramp(d, 0, 16)))+.05*math.sin(T_(f)*.13+p[0]), 4, 'Y') @ q @ Matrix.Rotation(1.2*(1-out3(ramp(d, 0, 12))), 4, 'Z') @ Matrix.Diagonal((s0*sx, s0*sx, s0*sz, 1)))
                bake(o, FR, K, [T_(f) > tb-9 for f in FR])
    print('blossoms', n_)
    pc = path_cam([(-3, (-31., -696., 289.), (0, 0, 330.), 1.4, 35, 9.), pose(0, P225, 9.), (17, (60., -400., 330.), (150., 0., 440.), 4., 32, 8.), (36, (185., -330., 560.), (150., 0., 650.), 7., 30, 8.), (54, (70., -660., 440.), (20., 0., 430.), 1., 33, 9.), pose(75, P300), (79, (0, -905., 330.), (0, 0, 340.), 0., 35, 11.)])
    Cam(cam, lambda f: pc(T_(f)), FR); return None, lambda f: dict(bloom=.07, vig=.14, contrast=1.10, clean=.5)

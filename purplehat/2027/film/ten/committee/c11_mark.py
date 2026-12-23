"""768-890: from above, on electric blue. Four goosenecks come in from the edges, stretch out and bend themselves into the mark; their rings of light hop off and are its dots. Then they spring up at the lens: white."""
from ten.committee.things import *
import json
A = START['c11_mark']; BOUNCES = (4, 2); MK = json.load(open(os.path.dirname(os.path.abspath(__file__))+'/../type/mark.json')); CM = 22./439; MY = 3.4; R_ = 12.75*CM; LOCK = 44; UP = 113          # cm to a unit of the mark; how far above the middle it lies; half a stroke; when it is one; when they leave
def xy(p): return ((p[0]-219.5)*CM, MY-(p[1]-79.92)*CM)
def way_in():
    """For each neck: the whole way of its head, and from where on it is the stroke; the dot its ring becomes."""
    G = {k: np.array([xy(q) for q in v]) for k, v in MK['mid'].items()}; D = {q['id']: xy((q['x'], q['y'])) for q in MK['parts'] if q['kind'] == 'dot'}; z = lambda P, h=R_: np.c_[P, np.full(len(P), h)]; out = []
    p = G['P'][::-1]; e = bez((-24, -9.), (-17, -7.), (p[0][0]-3.2, p[0][1]-.4), tuple(p[0]), n=40); out.append((z(e), z(p), D['dot-P'], 2, 27))
    s, a = G['h-stem'], G['h-arch']; rh = .28; b = s[-1]; T_ = np.linspace(0, math.pi, 14)[1:-1]; turn = np.c_[np.full(12, b[0]), b[1]+rh-rh*np.sin(T_), R_+rh*(1-np.cos(T_))]; s2 = s[s[:, 1] > b[1]+rh]; up_ = np.c_[np.full(12, b[0]), np.linspace(b[1]+rh, a[0][1], 12), np.full(12, R_+2*rh)]; ar = np.c_[a, R_+2*rh*(1-np.clip(np.linspace(0, 1.4, len(a)), 0, 1))]; e = bez((s[0][0]-5, 40), (s[0][0]-3.5, 25), (s[0][0]-.1, s[0][1]+4), tuple(s[0]), n=40); out.append((z(e), np.vstack([z(s2), turn, up_, ar]), D['dot-h'], 7, 34))
    p = G['E-bowl']; e = bez((26, 1.), (19, .2), (p[0][0]+3., p[0][1]), tuple(p[0]), n=40); out.append((z(e), z(p), D['dot-E'], 11, 35)); p = G['E-top'][::-1]; e = bez((27, 12.), (19, 9.5), (p[0][0]+3., p[0][1]+.1), tuple(p[0]), n=40); out.append((z(e), z(p), None, 17, 36)); return out
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(50); s_ = daylight(az=226, el=40, power=4.6, hex_='#FFF1E0', sky_hex='#7FA2FF', sky=.55, angle=.5); gobo(s_, (1., 4., 0.), 95, (2, 3), (21., 23.), 1.3, 26, 5, 15, (4, 3), 320); m = mats()
    mesh_obj('top', [(-200, -200, 0), (200, -200, 0), (200, 200, 0), (-200, 200, 0)], [(0, 1, 2, 3)], coat('c-bluetop', '#1F5BEA', .42, .03, spec=.35), False); D = 100.; cz = lambda t: mix(D*.80, D, smooth(ramp(t, -2, 46)))-2.4*ramp(t, 46, 122)
    for i, (E_, S__, dot, t0, t1) in enumerate(way_in()):
        P = np.vstack([E_[:-1], S__]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; s0 = s[len(E_)-1]; Ls = s[-1]-s0; k0 = 26.; pos = lambda u: np.array([np.interp(u, s, P[:, j]) for j in range(3)])
        def ends(t):
            u = ramp(t, t0, t1); e = 1-(1-u)**2.1; h = mix(0, s[-1], e)+.55*math.sin(math.pi*ramp(t, t1, t1+4))*0; q = max(0., h-k0); q = mix(q, s0, smooth(ramp(t, t1-9, t1+2)))
            if t > UP: q = mix(s0, s[-1]-.02, in2(ramp(t, UP, UP+3.5)))
            return max(q, 0.), max(h, q+.4)
        flat = lambda t: smooth(ramp(t, t1, LOCK))*(1-ramp(t, UP-2, UP))
        SH, PT = [], []; n = 56; pr = np.array(RING)/.56*R_
        for f in FR:
            t = T_(f); q, h = ends(t); x = np.linspace(q, h, 200); C = np.stack([np.interp(x, s, P[:, j]) for j in range(3)], 1); wv = (1-ramp(t, t1-6, t1+3))
            if wv > 0: tn = np.gradient(C, axis=0); tn /= np.maximum(np.linalg.norm(tn, axis=1), 1e-9)[:, None]; C = C+np.stack([-tn[:, 1], tn[:, 0], 0*tn[:, 0]], 1)*(1.1*wv*np.sin((x-h)*.42+t*.55)*np.clip((h-x)/9., 0, 1))[:, None]
            C[:, 2] += 1.2*wv
            fl = flat(t); V = rings(C, prof=tuple(mix(np.array(RING)*1.05, np.full(6, R_), fl))); PT.append(C); L_ = h-q
            if fl > 0:                                                                        # the ends get round, as the mark has them
                V = V.reshape(-1, 18, 3); c = V.mean(1); tn = np.gradient(c, axis=0); tn /= np.maximum(np.linalg.norm(tn, axis=1), 1e-9)[:, None]; uu = np.linspace(0, L_, len(V))
                nc = 14; ph = np.linspace(0, math.pi/2, nc)
                for j in range(nc): V[j] = c[0]-tn[0]*R_*fl*math.cos(ph[j])+(V[nc]-c[nc])*max(math.sin(ph[j]), .01)*1.; V[-1-j] = c[-1]+tn[-1]*R_*fl*math.cos(ph[j])+(V[-1-nc]-c[-1-nc])*max(math.sin(ph[j]), .01)
                V = V.reshape(-1, 3)
            SH.append(V)
        st, k = fresh('c-turn%d' % i, '#DDE2EC', rough=.16, metal=1.); I = nodes(st).inputs; nt = st.node_tree; wh = [smooth(ramp(T_(f), t1-2, LOCK)) for f in FR]
        bake_value(nt, I['Metallic'].path_from_id('default_value'), FR, [1-w for w in wh]); bake_value(nt, I['Roughness'].path_from_id('default_value'), FR, [mix(.16, .42, w) for w in wh])
        for c in range(3): a, b = lin('#DDE2EC')[c], lin('#FFFFFF')[c]; bake_value(nt, I['Base Color'].path_from_id('default_value'), FR, [mix(a, b, w) for w in wh], c)
        o = mesh_obj('neck', SH[0], quads(len(SH[0])//18, 18), st, True); shape_anim(o, FR, SH)
        # the head leads; when it is there it lets its ring go and slips into the neck
        hd = empty('head'); M = []; v = []
        for f, C in zip(FR, PT):
            t = T_(f); d = C[-1]-C[-6]; d /= np.linalg.norm(d); d[2] = 0; k = 1-smooth(ramp(t, t1-1, t1+5)); lift = 0.
            if t >= UP: k = back(ramp(t, UP, UP+3), 1.4); j = ramp(t, UP+.5, UP+6.5)**1.6; lift = j; x, y = C[-1][:2]; to = [(-4.5, 6.), (3., 11.), (5.5, -3.), (-3.5, -5.)][i]; p = Vector((mix(x, to[0]*.22, j), mix(y, to[1]*.22+MY*0, j), mix(R_, 77.6, j))); q = Vector((*d[:2], 0)).lerp(Vector((0, 0, 1)), min(1, j*3+.25*ramp(t, UP, UP+2))).normalized()
            else: p = Vector((*C[-1][:2], max(C[-1][2], 1.9*k+.02))); q = Vector(d)
            M.append(Matrix.Translation(p) @ q.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Scale(max(k, .001)*(1+.9*lift), 4)); v.append(t < t1+5 or t >= UP)
        bake(hd, FR, M, None); parts = [lathe('stem', [(.5, -.5), (.8, -.3), (.95, .3), (1.0, 2.4), (.9, 2.5)], m['steel'], 48, hd), lathe('cap', [(1.0, 3.4), (1.5, 3.42), (1.62, 3.6), (1.5, 3.8), (1.0, 3.8)], m['steel'], 48, hd), lathe('foam', [(1.0, 3.7), (1.55, 3.85), (1.86, 4.6), (1.98, 6.2), (1.86, 7.8), (1.45, 9.0), (.8, 9.65), (0, 9.8)], m['foam'], 64, hd)]; [bake_vis(q, FR, v) for q in parts]
        e = glow('c-ringm%d' % i, '#CFE0FF', FR, lambda f: 7. if T_(f) < LOCK else 1.+6*math.exp(-(T_(f)-LOCK)/4.)); rg = lathe('ring', [(1.0, -.5), (1.75, -.45), (2.02, -.2), (2.02, .26), (1.75, .48), (1.0, .5), (1.0, -.5)], e, 64); RM, rv = [], []
        for f, H_ in zip(FR, M):
            t = T_(f); at0 = H_ @ Matrix.Translation((0, 0, 2.95)); u = ramp(t, t1-1, t1+7)
            if dot is None or u <= 0: k = 1-ramp(t, t1, t1+3) if dot is None else 1.; RM.append(at0 @ Matrix.Scale(max(k, .001), 4)); rv.append(k > 0 and t < UP); continue
            a = M[max(0, min(range(len(FR)), key=lambda j: abs(T_(FR[j])-(t1-1))))] if T_(FR[0]) <= t1-1 else None
            c0 = pos(s[-1]); d = c0-pos(s[-1]-.3); d /= np.linalg.norm(d); l0 = Vector((c0[0]+d[0]*2.95, c0[1]+d[1]*2.95, 2.)); l = l0.lerp(Vector((*dot, .30)), smooth(u)); l.z += 4.2*math.sin(math.pi*u); q0 = Vector((*d[:2], 0)).to_track_quat('Z', 'Y'); q1 = Quaternion((1, 0, 0), 0); w = back(ramp(t, t1+6, t1+10), 2.); RM.append(Matrix.LocRotScale(l, q0.slerp(q1, smooth(u)), Vector((mix(1., R_/2.02, smooth(u)),)*3))); rv.append(t < UP+1)
        bake(rg, FR, RM, rv)
        if dot: w = principled('c-dot', '#FFFFFF', rough=.42); dd = lathe('dot', [(0, .34), (R_*.86, .34), (R_*.97, .28), (R_, .15), (R_, 0)][::-1], w, 64); bake(dd, FR, [Matrix.Translation((*dot, .0)) @ Matrix.Scale(max(.001, back(ramp(T_(f), t1+6, t1+11), 2.4)), 4) for f in FR], [t1+6 < T_(f) < UP+1 for f in FR])
    a_ = area('strip', (-40, 20, 60), (0, 4, 0), 14, 2.2e4, '#FFFFFF', 60); area('low', (30, -40, 30), (0, 0, 0), 30, 1.1e4, '#9DBCFF')
    def fn(f): t = T_(f); z = cz(t); r = -14*(1-smooth(ramp(t, 0, 46))); return dict(loc=(0, 0, z), at=(0, 0, 0), up=(math.sin(math.radians(r)), math.cos(math.radians(r)), 0), lens=57., fstop=11., focus=(0, 0, .6))
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.09, vig=.12, contrast=1.07, ev=1.9*in2(ramp(T_(f), UP+2, UP+8)), sat=1.02-.75*ramp(T_(f), UP+4, UP+8))

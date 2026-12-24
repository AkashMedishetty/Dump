"""The world of "Lanyards on holiday.": a white room with a blue floor in low winter sun, the box, the badges, and the lanyards. 1 unit = 1 cm.
Every lanyard has a way of its own: out of the box, over the floor, round the tree, up its side, and at the end a place where it hangs as a bough. run() says where all of them are at a frame."""
from ten.kit import *
from ten.season.edit import TIP, ON, GO, HOPS, END, YEAR
HT, RB, BACK, BOXAT = 296., 92., 330., (0., -222.)                                             # the tree: height, radius at the foot; the wall behind it; the middle of the box
def link_out(o): me = o.data; bpy.data.objects.remove(o); return me
def env(z): return RB*np.maximum(1-np.asarray(z, float)/HT, 0)**.93                           # radius of the tree at a height
def ribbon_mat(name='s-ribbon', print_=True):
    """Woven ribbon: diagonal rib, stitched edges, colour from the mesh, the PhE mark woven in every 14 cm. uv: along and across, in cm."""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m, k = fresh(name, '#1C55EE', rough=.52, spec=.35, sheen=.35, sheen_tint='#BBD0FF'); b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; nt = m.node_tree; sp = N('ShaderNodeSeparateXYZ'); uv = N('ShaderNodeTexCoord').outputs['UV']; K_(uv, sp.inputs[0]); u, v = sp.outputs[0], sp.outputs[1]; at_ = N('ShaderNodeAttribute'); at_.attribute_name = 'tint'; col = at_.outputs['Color']; pr = N('ShaderNodeAttribute'); pr.attribute_name = 'ink'
    rib = M('SINE', M('MULTIPLY', M('ADD', u, M('MULTIPLY', M('PINGPONG', v, .5), 1.2)), 2*math.pi/.17)); cross = M('SINE', M('MULTIPLY', v, 2*math.pi/.11)); edge = M('GREATER_THAN', M('ABSOLUTE', v), .78); h = M('ADD', M('MULTIPLY', rib, .6), M('MULTIPLY', cross, .4)); c = mix_(M('MULTIPLY', M('ADD', h, 1.), .10), col, '#05103F'); c = mix_(M('MULTIPLY', edge, .22), c, '#0A1F8A')
    if print_:
        im = Image.new('L', (1024, 128), 0); d = ImageDraw.Draw(im); kx = 1024/14.
        for V, F, _ in flat_mark(4.0, 0, 0):
            for f in F: d.polygon([(512+V[i][0]*kx, 64-V[i][1]*kx) for i in f], fill=255)
        t = N('ShaderNodeTexImage'); t.image = picture('s-print', np.asarray(im, np.float32)/255); t.extension = 'REPEAT'; cb = N('ShaderNodeCombineXYZ'); K_(M('DIVIDE', u, 14.), cb.inputs[0]); K_(M('ADD', M('DIVIDE', v, 1.75), .5), cb.inputs[1]); K_(cb.outputs[0], t.inputs[0]); c = mix_(t.outputs[0], c, pr.outputs['Color'])
    K_(c, b.inputs['Base Color']); K_(bump(h, .35, .025), b.inputs['Normal']); o = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); tr, mx = N('ShaderNodeBsdfTranslucent'), N('ShaderNodeMixShader'); K_(c, tr.inputs[0]); mx.inputs[0].default_value = .22; K_(b.outputs[0], mx.inputs[1]); K_(tr.outputs[0], mx.inputs[2]); K_(mx.outputs[0], o.inputs['Surface']); return m
TINT = (('#1C55EE', '#FFFFFF'), ('#FBFBFA', '#1C55EE'), ('#6FA2FF', '#FFFFFF'), ('#1238B4', '#FFFFFF'))          # ribbon, woven mark
def ribbons_mesh(name, Q, cols, mat, W=1.8, parent=None):
    """Q: (n, m, 3, 3) points of n bands, m along, 3 across. cols: number of the colour of each."""
    n, m = Q.shape[:2]; i = np.arange(n*m*3).reshape(n, m, 3); F = np.stack([i[:, :-1, :-1], i[:, 1:, :-1], i[:, 1:, 1:], i[:, :-1, 1:]], -1).reshape(-1, 4); o = mesh_obj(name, Q.reshape(-1, 3), F.tolist(), mat, True, parent); L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q[0, :, 1], axis=0), axis=1))]; uv = np.zeros((n, m, 3, 2)); uv[..., 0] = L_[None, :, None]+(np.arange(n)*3.7)[:, None, None]; uv[..., 1] = np.array([-.5, 0, .5])*W; uvs(o, uv.reshape(-1, 2))
    for nm, j in (('tint', 0), ('ink', 1)): a = o.data.attributes.new(nm, 'FLOAT_COLOR', 'POINT'); c = np.array([(*lin(TINT[k][j]), 1.) for k in cols], np.float32); a.data.foreach_set('color', np.repeat(c, m*3, 0).ravel())
    return o
def bands(C, S, N_, W=1.8, crown=.10):
    """Middle line C, side S, normal N_ (n, m, 3) -> three points across."""
    return np.stack([C-S*W/2, C+N_*crown, C+S*W/2], 2)
def unit(v): return v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)

# ------------------------------------------------------------------ all lanyards
class Swarm:
    M = 24; LEN = 58.; DS = 3.; W = 2.3
    def __init__(s, seed=3):
        g = np.random.default_rng(seed); T_ = 20; A, Z, tier = [], [], []
        for j in range(T_):
            sk = j//2; z = 40+(HT-38)*((sk+.34*(j % 2))/(T_/2-.66)); n = max(11, int(2*math.pi*(env(z-14)+4)/(9.2 if j % 2 else 8.0))); a = (np.arange(n)+.5*(j % 2)+g.uniform(-.22, .22, n))*2*math.pi/n+j*.37; A.append(a); Z.append(z+g.normal(0, 2.6, n)); tier += [j]*n
        s.a, s.z, s.tier = np.concatenate(A), np.concatenate(Z), np.array(tier); s.n = n = len(s.a); s.g = g; s.col = g.choice(4, n, p=(.50, .24, .14, .12)); s.rnd = g.uniform(0, 1, (n, 6))
        # the place at the end: out from the trunk, over the edge, down
        u = np.linspace(0, 1, s.M); L_ = s.LEN*np.clip((HT+14-s.z)/80., .40, 1.)*np.where(s.tier % 2, .82, 1.); th0, th1 = np.radians(np.where(s.tier % 2, 34, 12)+14*s.rnd[:, 0]), np.radians(-34-22*s.rnd[:, 1]-14*(s.tier % 2)); q = np.clip((u[None]-.06)/(.62+.2*s.rnd[:, 2:3]), 0, 1); q = q*q*(3-2*q); th = th0[:, None]+(th1-th0)[:, None]*q; ds = L_[:, None]/(s.M-1); r = np.cumsum(np.cos(th)*ds, 1); r -= r[:, :1]; h = np.cumsum(np.sin(th)*ds, 1); h -= h[:, :1]; R0 = np.maximum(env(s.z-16)*1.06+np.where(s.tier % 2, -10, 10)*np.clip((HT+20-s.z)/160, .2, 1)+6*(s.rnd[:, 3]-.5)-r[:, -1], .8); s.R0 = R0
        ca, sa = np.cos(s.a), np.sin(s.a); rad = np.stack([ca, sa, 0*ca], 1)[:, None]; side = np.stack([-sa, ca, 0*ca], 1)[:, None]; bend = (s.rnd[:, 4:5]-.5)*9*u[None]**1.6; s.C1 = (R0[:, None]+r)[..., None]*rad+(s.z[:, None]+h)[..., None]*np.array([0, 0, 1.])+bend[..., None]*side; tw = (s.rnd[:, 5:6]-.5)*1.3*np.sin(u[None]*math.pi); N1 = np.stack([-np.sin(th)]*3, -1)*rad+np.cos(th)[..., None]*np.array([0, 0, 1.]); s.S1 = unit(side*np.cos(tw)[..., None]+N1*np.sin(tw)[..., None]); s.N1 = unit(N1*np.cos(tw)[..., None]-side*np.sin(tw)[..., None]); s.gap = 4.6*(1-u)**1.3*np.minimum(1, (R0/20)[:, None])+1.3*np.ones_like(u)
        # the way there
        s.t1 = 92+84*(s.tier/(T_-1.))**1.05+g.uniform(-5, 5, n); s.dur = 44+14*g.uniform(0, 1, n); s.t0 = np.maximum(s.t1-s.dur, TIP+1+g.uniform(0, 12, n)); s.t1 = np.maximum(s.t1, s.t0+36); P, NN, S_ = [], [], []
        for i in range(n):
            w = g.normal(0, 1, 6); rr = 128+17*w[0]; a1 = s.a[i]; zt = s.z[i]; x0, y0 = BOXAT; pre = [(x0+5*w[1], y0+2, 13+4*w[2]), (x0+7*w[1], y0-26, 13+3*w[2]), (x0+16*w[1], y0-62, 2+abs(w[2])*3), (x0+34+30*w[1], y0-104+16*w[3], 1.5+abs(w[4])*2), (x0+118+16*w[1], y0-62+22*w[3], 1.5)]; b0 = math.atan2(y0+36, 168); turns = (a1-b0) % (2*math.pi)
            if turns < 2.6: turns += 2*math.pi
            climb = 1.2+3.6*(zt/HT); fl = max(turns-climb, .5); k = np.linspace(0, 1, 26)[1:]; orb = []
            for q_ in k:
                b_ = b0+turns*q_; e = q_*turns; c = np.clip((e-fl)/(turns-fl), 0, 1); c2 = c*c*(3-2*c); z = (zt)*c**1.15; R_ = mix(mix(205, rr, min(1, e/1.1)), float(env(z))+7, smooth(min(1, max(0, (e-fl+.7)/1.1)))); orb.append((R_*math.cos(b_), R_*math.sin(b_), max(z, 1.2+abs(w[4]))))
            Q, L__ = along(bez(*pre, *orb, n=8), s.DS); r_ = np.hypot(Q[:, 0], Q[:, 1]); on = np.clip((Q[:, 2]-6)/26, 0, 1)[:, None]; nn = unit(np.stack([Q[:, 0]/r_, Q[:, 1]/r_, np.full(len(Q), .33)], 1)*on+np.array([0, 0, 1.])*(1-on)); P.append(Q); NN.append(nn); S_.append(L__[-1])
        s.S = np.array(S_); K = max(map(len, P)); s.P = np.stack([np.vstack([p, np.repeat(p[-1:], K-len(p), 0)]) for p in P]); s.NN = np.stack([np.vstack([p, np.repeat(p[-1:], K-len(p), 0)]) for p in NN]); s.K = K
        s.badge = np.nonzero((g.uniform(0, 1, n) < .34) & (s.tier < T_-1))[0]; front = np.abs((s.a[s.badge]+math.pi/2+.10+math.pi) % (2*math.pi)-math.pi)*60+np.abs(s.z[s.badge]-168); s.odd = int(s.badge[front.argmin()])          # the one that hangs upside down: in front, at eye height
    def run(s, t):
        """(middle lines, sides, normals) (n, M, 3) of all lanyards at frame t, and how far each has settled 0..1."""
        u = np.linspace(0, 1, s.M)[None]; x = np.clip((t-s.t0)/(s.t1-s.t0), 0, 1); e = x*x*(3-2*x)*.45+.55*(1-(1-x)**1.7); d = (e*(s.S+s.LEN*.5))[:, None]-(1-u)*s.LEN*.98; d = np.clip(d, 0, s.S[:, None]-.01); i = np.minimum((d/s.DS).astype(int), s.K-2); f = (d/s.DS-i)[..., None]; ii = np.arange(s.n)[:, None]; C = s.P[ii, i]*(1-f)+s.P[ii, i+1]*f; N_ = unit(s.NN[ii, i]*(1-f)+s.NN[ii, i+1]*f); T = unit(s.P[ii, i+1]-s.P[ii, i]); S = unit(np.cross(N_, T)); ph = s.rnd[:, :1]*40; run_ = np.clip(d/60, 0, 1)
        C = C+S*(3.4*np.sin(d*.115-t*.55+ph)*run_)[..., None]+N_*((1.5+1.5*np.sin(d*.21-t*.8+ph*2))*run_)[..., None]; T = unit(np.gradient(C, axis=1)); S = unit(np.cross(N_, T)); N_ = unit(np.cross(T, S)); w = np.clip((t-s.t1[:, None]+9-5*(1-u))/13, 0, 1); w = (w*w*(3-2*w))[..., None]; dd = np.maximum(t-s.t1-2, 0)[:, None]; sw = (u**1.5)*(3.2*np.exp(-dd/9)*np.sin(dd*.55+ph)+.5*np.sin(t*.10+ph)*np.minimum(1, dd/9)); C1 = s.C1+s.S1*sw[..., None]+s.N1*(.35*sw)[..., None]
        return C*(1-w)+C1*w, unit(S*(1-w)+s.S1*w), unit(N_*(1-w)+s.N1*w), w[:, -1, 0]
    def mesh(s, C, S, N_, w):
        """Two bands for each lanyard."""
        g_ = (1.4*(1-w[:, None])+s.gap*w[:, None])[..., None]; A = bands(C-S*g_, S, N_, s.W); B = bands(C+S*g_, S, N_, s.W); return np.stack([A, B], 1).reshape(-1, s.M, 3, 3)
    def ends(s, C, S, N_, w, t):
        """Matrices of the clips (z along the ribbon's way on, y away from its face): they ride at its end, and in the tree they hang down."""
        E = C[:, -1]; T = unit(C[:, -1]-C[:, -3]); out = np.stack([np.cos(s.a), np.sin(s.a), 0*s.a], 1); dn = unit(np.array([0, 0, -1.])+.16*np.sin(t*.11+s.rnd[:, :1]*30)*np.stack([-np.sin(s.a), np.cos(s.a), 0*s.a], 1)); Z = unit(T*(1-w[:, None])+dn*w[:, None]); Y = unit(N_[:, -1]*(1-w[:, None])+out*w[:, None]); X = unit(np.cross(Y, Z)); Y = np.cross(Z, X); M = np.zeros((s.n, 4, 4)); M[:, :3, 0], M[:, :3, 1], M[:, :3, 2], M[:, :3, 3], M[:, 3, 3] = X, Y, Z, E, 1; return M

# ------------------------------------------------------------------ clips and badges
def clip_mesh():
    """Crimp, swivel and snap hook in one, about 4.6 long along +z, thin in y."""
    ch = chrome('s-chrome', '#E6E9EF', .10); r = empty('c'); obs = [rbox('crimp', 2.5, .55, 1.0, .10, ch, 2, loc=(0, 0, .35), parent=None)]; obs.append(tube('hook', [(0, 0, 1.0), (0, 0, 1.6), (.55, 0, 2.1), (.75, 0, 2.9), (.45, 0, 3.7), (-.10, 0, 3.95), (-.55, 0, 3.5), (-.62, 0, 2.9)], .17, ch, 10, 3)); obs.append(tube('gate', [(-.60, 0, 2.95), (-.28, 0, 1.9)], .12, ch, 8, 2)); obs.append(turned_('sw', [(0, .85), (.38, .85), (.42, 1.0), (.42, 1.3), (0, 1.4)], ch, 14)); parts = []
    for o in obs: M = np.array(o.matrix_basis if o.name != 'crimp' else Matrix.Translation(o.location)); v = np.array([p.co[:] for p in o.data.vertices]); v = (Matrix.Translation(o.location).to_3x3() and v)+np.array(o.location); parts.append((v, [tuple(p.vertices) for p in o.data.polygons], 0)); bpy.data.objects.remove(o)
    bpy.data.objects.remove(r); return link_out(merged('clip', parts, [ch], True))
BW, BH = 8.6, 11.6
WHO = (('Asha', 'Speaker'), ('Rahul', 'Crew'), ('Meera', 'Delegate'), ('Kiran', 'Crew'), ('Zoya', 'Speaker'), ('Arjun', 'Delegate'), ('Divya', 'Crew'), ('Farah', 'Delegate'), ('Joseph', 'Volunteer'), ('Leela', 'Speaker'), ('Imran', 'Crew'), ('Neha', 'Delegate'))
def badge_meshes():
    """Badges that hang along +z from the hook (z = 3.6 on), face towards +y."""
    w = coat('s-card', '#FBFBF9', .28, .03, spec=.5); bl = coat('s-cardb', '#1C55EE', .30, .03, spec=.5); ink = principled('s-print', '#1B0850', rough=.6); wh = principled('s-pw', '#FFFFFF', rough=.5); P = np.array(rounded(BW, BH, .8, 6)); slot = np.array([(x, y+BH-1.35) for x, y in rounded(1.9, .5, .24, 5)])[::-1]; out = []; Z0 = 3.35+.9
    for nm, role in WHO:
        o = cut_sheet('b', P, [slot], .22, [w, w]); V = np.array([v.co[:] for v in o.data.vertices]); F = [tuple(p.vertices) for p in o.data.polygons]; bpy.data.objects.remove(o); pos = lambda x, z, y: np.stack([-np.asarray(x, float), np.full(len(x), y), Z0+BH-1.35+.25-np.asarray(z, float)-0*0], 1); parts = [(np.stack([-V[:, 0], .11-V[:, 1], Z0+BH-V[:, 2]-.9], 1), F, 0)]; top = Z0+BH-.9
        q = lambda x, y: np.stack([np.asarray(x, float), np.full(len(x), .118), top-np.asarray(y, float)], 1); b_ = lambda x, y: np.stack([-np.asarray(x, float), np.full(len(x), -.118), top-np.asarray(y, float)], 1); H = np.array([(-BW/2+.02, .9), (BW/2-.02, .9), (BW/2-.02, 2.0), (-BW/2+.02, 2.0)]); parts.append((q(H[:, 0], H[:, 1]), [(0, 1, 2, 3)], 1))
        for s_, sz, y, mi in ((nm, 2.5, 5.7, 2), (role, 1.05, 3.9, 2)): v, f = flat_text(s_, sz, wide=7.6); v = np.asarray(v, float); parts.append((q(v[:, 0], v[:, 1]+y), f, mi))
        R_ = P*[.985, .985]+[0, .08]; parts.append((b_(R_[:, 0], R_[:, 1]), [tuple(range(len(R_)))], 1))
        for v, f, _ in flat_mark(5.4, 0, 5.2): v = np.asarray(v, float); parts.append((np.stack([-v[:, 0], np.full(len(v), -.126), top-v[:, 1]], 1), f, 3))
        out.append(link_out(merged('badge', parts, [w, bl, ink, wh], False)))
    return out
class Tags:
    """Clips on all lanyards and badges on every third."""
    def __init__(s, sw):
        s.sw = sw; cm = clip_mesh(); bm = badge_meshes(); s.c = [link(bpy.data.objects.new('clip', cm)) for _ in range(sw.n)]; s.b = {int(i): link(bpy.data.objects.new('badge', bm[(int(i)*5+3) % len(bm)])) for i in sw.badge}
    def bake(s, F, poses, flip=None):
        """poses: {f: (C, S, N, w)}. flip(f) -> degrees by which the odd one is still upside down."""
        E = {f: s.sw.ends(*poses[f], f) for f in F}
        for i, o in enumerate(s.c): bake(o, F, [Matrix(E[f][i].tolist()) for f in F])
        for i, o in s.b.items():
            r = s.sw.rnd[i]; M = []
            for f in F:
                w = float(poses[f][3][i]); d = max(0, f-s.sw.t1[i]); tn = 34*math.sin(f*.085+r[0]*9)*(.35+r[1])*w+70*math.exp(-d/12)*math.sin(d*.35)*w; m = Matrix(E[f][i].tolist()) @ Matrix.Translation((0, 0, 3.0)) @ Matrix.Rotation(math.radians(tn if i != s.sw.odd else tn*.25), 4, 'Z')
                if i == s.sw.odd and flip: m = m @ Matrix.Rotation(math.radians(flip(f)), 4, 'Y')
                M.append(m @ Matrix.Translation((0, 0, -3.0)))
            bake(o, F, M)

# ------------------------------------------------------------------ the room and its light
def room(F, sun_k=lambda f: 1., shift=(0, 0)):
    """White panelled walls, a sealed blue floor, tall windows on the left. sun_k: how strong the day still is. Returns the sun."""
    s_ = daylight(az=207, el=19, power=7.2, hex_='#FFEFD9', sky_hex='#9CBCFF', sky=1.7, angle=.6); e0 = s_.data.energy; bake_value(s_.data, 'energy', F, [e0*sun_k(f) for f in F]); bg = bpy.context.scene.world.node_tree.nodes['Background']; bake_value(bpy.context.scene.world.node_tree, bg.inputs[1].path_from_id('default_value'), F, [1.7*(.16+.84*sun_k(f)) for f in F]); gobo(s_, (0, 0, 150), 1500, (4, 3), (185., 175.), 11., 0, 7, 100, shift, 9000.)
    m, k = fresh('s-floor', '#1F5BEA', rough=.3, spec=.26); b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; K_(rng(noise(P, .02, 6, .64), .35, .65, .18, .40), b.inputs['Roughness']); K_(mix_(rng(noise(P, .010, 6, .62), .35, .65, 0, 1, True), '#1746CC', '#225FF2'), b.inputs['Base Color']); K_(bump(noise(P, 1.2, 4, .6), .05, .05), b.inputs['Normal']); mesh_obj('floor', [(-1200, -1200, 0), (1200, -1200, 0), (1200, BACK, 0), (-1200, BACK, 0)], [(0, 1, 2, 3)], m, False)
    w = principled('s-wall', '#F6F5F1', rough=.75, spec=.2); X, Y0, Z_ = 620., -900., 640.; O = [mesh_obj('walls', [(-X, BACK, 0), (X, BACK, 0), (X, BACK, Z_), (-X, BACK, Z_), (X, Y0, 0), (X, Y0, Z_), (-X, Y0, 0), (-X, Y0, Z_)], [(0, 1, 2, 3), (1, 4, 5, 2), (4, 6, 7, 5), (6, 0, 3, 7), (3, 2, 5, 7)], w, False)]; fr = []
    def frame_(cx, z0, wd, ht, ax, at_, sg):                                                      # a flat moulding, raised by 2.4
        for x0, x1, a0, a1 in ((cx-wd/2, cx+wd/2, z0, z0+4), (cx-wd/2, cx+wd/2, z0+ht-4, z0+ht), (cx-wd/2, cx-wd/2+4, z0, z0+ht), (cx+wd/2-4, cx+wd/2, z0, z0+ht)):
            c = ((x0+x1)/2, at_, (a0+a1)/2) if ax == 'y' else (at_, (x0+x1)/2, (a0+a1)/2); o = rbox('mould', x1-x0 if ax == 'y' else 2.4, 2.4 if ax == 'y' else x1-x0, a1-a0, .8, w, 2, loc=c); fr.append(o)
    for i in range(-3, 4): frame_(i*172, 118, 146, 420, 'y', BACK-1, 1); frame_(i*172, 26, 146, 66, 'y', BACK-1, 1)
    for i in range(6): frame_(BACK-110-i*200, 118, 170, 420, 'x', X-1, 1); frame_(BACK-110-i*200, 26, 170, 66, 'x', X-1, 1)
    O.append(rbox('skirt', 2*X, 3, 14, .8, w, 2, loc=(0, BACK-1.5, 7))); O.append(rbox('rail', 2*X, 4, 5, 1., w, 2, loc=(0, BACK-2, 104))); pn = glow('s-pane', '#CFE0FF', F, lambda f: 1.1*(.25+.75*sun_k(f)))
    for i in range(5):
        y = BACK-150-i*230
        for a in range(2):
            for z in range(4): O.append(mesh_obj('pane', [(-X+1, y-76+a*78, 70+z*112), (-X+1, y-4+a*78, 70+z*112), (-X+1, y-4+a*78, 176+z*112), (-X+1, y-76+a*78, 176+z*112)], [(0, 1, 2, 3)], pn, False))
        frame_(y, 60, 176, 466, 'x', -X+1, 1)
    for o in O+fr: o.visible_shadow = False
    return s_

# ------------------------------------------------------------------ the box
BX, BY, BZ = 62., 42., 33.
def box():
    """White cardboard, open at the top, with its label; and the lid, its own object with its hinge at the back edge. Origin: middle of the foot."""
    c = paper('s-board', '#FCFBF8', '#F1EFE9', scale=.5, rough=.8); inn = principled('s-boardin', '#D9DEEA', rough=.9); root = empty('box'); t = .5
    for sx, sy, lx, ly in ((BX, t, 0, -BY/2+t/2), (BX, t, 0, BY/2-t/2), (t, BY-2*t, -BX/2+t/2, 0), (t, BY-2*t, BX/2-t/2, 0)): rbox('side', sx, sy, BZ, .12, c, 2, loc=(lx, ly, BZ/2), parent=root)
    rbox('foot', BX-.4, BY-.4, t, .1, c, 2, loc=(0, 0, t/2), parent=root); lb = principled('s-label', '#1C55EE', rough=.5); wh = principled('s-pw', '#FFFFFF', rough=.5); mesh_obj('label', [(x, -BY/2-.03, z) for x, z in rounded(38, 13, 1.2, 8)], [tuple(range(len(rounded(38, 13, 1.2, 8))))], lb, False, root).location = (0, 0, 8.5)
    v, f = flat_text('Lanyards %d' % YEAR, 4.6, wide=33.); v = np.asarray(v, float); mesh_obj('lt', np.stack([v[:, 0], np.full(len(v), -BY/2-.06), v[:, 1]+16.2], 1), f, wh, False, root); v, f = flat_text('PurpleHat Events', 2.0); v = np.asarray(v, float); mesh_obj('lt2', np.stack([v[:, 0], np.full(len(v), -BY/2-.06), v[:, 1]+11.6], 1), f, wh, False, root)
    hinge = empty('lid', (0, BY/2+.5, BZ+.6), root); L_ = BX+1.6; D = BY+1.6; H_ = 6.5; rbox('top', L_, D, t, .15, c, 2, loc=(0, -D/2+.3, 0), parent=hinge)
    for sx, sy, lx, ly in ((L_, t, 0, -D+.3+t/2), (L_, t, 0, .3-t/2), (t, D, -L_/2+t/2, -D/2+.3), (t, D, L_/2-t/2, -D/2+.3)): rbox('rim', sx, sy, H_, .12, c, 2, loc=(lx, ly, -H_/2), parent=hinge)
    return root, hinge
def heap(parent, n=70, seed=4, top=24., W=1.8, m=44):
    """Lanyards lying in the box, loop over loop."""
    g = np.random.default_rng(seed); C, S, N_ = [], [], []
    for i in range(n):
        q = np.cumsum(g.normal(0, 1, (m, 2)), 0); a = g.uniform(0, 6.3)+np.cumsum(np.repeat(g.normal(0, .32, 9), 5)[:m]); d = np.cumsum(np.stack([np.cos(a), np.sin(a)], 1)*2.3, 0); d -= d.mean(0); d = np.stack([(BX/2-7)*np.sin(d[:, 0]/14+g.uniform(0, 6)), (BY/2-7)*np.sin(d[:, 1]/11+g.uniform(0, 6))], 1); z = top*(i/n)**.7+2.2*np.sin(np.linspace(0, g.uniform(6, 14), m)+g.uniform(0, 6))+2; P = np.stack([d[:, 0], d[:, 1], z], 1); t = unit(np.gradient(P, axis=0)); nn = unit(np.array([0, 0, 1.])+.5*np.sin(np.linspace(0, 9, m)+i)[:, None]*np.stack([-t[:, 1], t[:, 0], 0*t[:, 0]], 1)); s = unit(np.cross(nn, t)); C.append(P); S.append(s); N_.append(nn)
    return ribbons_mesh('heap', bands(np.array(C), np.array(S), np.array(N_), W), g.choice(4, n, p=(.5, .26, .14, .10)), ribbon_mat(), W, parent)

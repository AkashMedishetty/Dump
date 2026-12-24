"""44-132: a white kurta on a line in hard sun. A handful of blue flies past the lens and hits the chest; then indigo, then blue again."""
from ten.holi.things import *
from ten.holi import kurta as KU
A = START['h02_kurta']; BOUNCES = (3, 2); V0 = 940.
T1, T2, T3 = (h[0] for h in KU.HITS)
W1 = warp((-4, -.150), (T1-6, -.060), (T1, .050), (T1+4, .078), (T1+33, .200), (T1+50, .260)); W2 = warp((T2-8, -.12), (T2, .050), (T2+4, .085), (T2+22, .16), (T2+44, .22)); W3 = warp((T3-8, -.12), (T3, .050), (T3+4, .085), (T3+33, .19))
SHOTS = ((W1, BLU, 0., 0., .66), (W2, IND, -7., -11., .50), (W3, BLU, 9., 6., .56))
def linen():
    m, k = fresh('h-linen', '#FAF9F5', rough=.9, spec=.1, sheen=.25, sheen_tint='#FFFFFF')
    if not k: return m, None, None
    b, N, K, M, rng, noise, mix_, mapping, attr, bump, flakes = k; nt = m.node_tree; uv = N('ShaderNodeUVMap').outputs[0]; a, c = noise(mapping(uv, (260, 22, 1)), 1., 2, .5), noise(mapping(uv, (22, 260, 1)), 1., 2, .5); h = M('ADD', a, c); im = _img_(); t = N('ShaderNodeTexImage'); t.image = im; K(uv, t.inputs[0]); col = mix_(rng(h, .8, 1.25, 0, 1, True), '#EFEDE6', '#FCFBF8'); mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; K(t.outputs['Alpha'], mx.inputs['Factor']); K(col, mx.inputs[6]); K(t.outputs['Color'], mx.inputs[7]); K(mx.outputs[2], b.inputs['Base Color']); K(bump(h, .35, .03), b.inputs['Normal'])
    tr, ms, o = N('ShaderNodeBsdfTranslucent'), N('ShaderNodeMixShader'), next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); K(mx.outputs[2], tr.inputs[0]); ms.inputs[0].default_value = .28; K(b.outputs[0], ms.inputs[1]); K(tr.outputs[0], ms.inputs[2]); K(ms.outputs[0], o.inputs['Surface']); return m, im, None
RES = 700; LO, HI = (-60., -62.), (60., 58.)                                                # the pattern as a square picture
def _img_(): im = bpy.data.images.new('stain', RES, RES, alpha=True, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; im.alpha_mode = 'CHANNEL_PACKED'; return im
def where(V, T, Q):
    """The triangle of the pattern in which each point lies, and its weights there."""
    a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; d = (b[:, 0]-a[:, 0])*(c[:, 1]-a[:, 1])-(c[:, 0]-a[:, 0])*(b[:, 1]-a[:, 1]); I, W = [], []
    for q in Q: u = ((q[0]-a[:, 0])*(c[:, 1]-a[:, 1])-(c[:, 0]-a[:, 0])*(q[1]-a[:, 1]))/d; v = ((b[:, 0]-a[:, 0])*(q[1]-a[:, 1])-(q[0]-a[:, 0])*(b[:, 1]-a[:, 1]))/d; i = np.argmax(np.minimum(np.minimum(u, v), 1-u-v)); I.append(i); W.append((1-u[i]-v[i], u[i], v[i]))
    return np.array(I), np.array(W)
def build(F):
    FR = list(F); t_ = lambda f: f-A; cam = begin(50); s_ = big_sun(az=222, el=34, power=6.0, sky=.60); wall(40, plaster()); gobo(s_, (0, 40, -10), 420, (3, 4), (66., 74.), 5., 70, 6, 60, (18, 10), 1200); D = KU.load(); S, FC, V, W0, n, nb, new = D['S'], D['F'], D['V'], D['W'], int(D['n']), int(D['nb']), D['new']; Sf = lambda f: S[int(clamp(t_(f)+3, 0, len(S)-1))]
    from scipy.ndimage import gaussian_filter1d
    mat, im, _ = linen(); P = {f: Sf(f) for f in FR}; o = mesh_obj('kurta', P[FR[0]], FC, mat, True); shape_anim(o, FR, [P[f] for f in FR]); X = W0[:, [0, 2]]; uvs(o, (X-np.array(LO))/(np.array(HI)-np.array(LO))); so = o.modifiers.new('s', 'SOLIDIFY'); so.thickness = .12
    T = FC[:len(FC)//2]; nor = {}
    for f in FR: p = P[f]; g = np.cross(p[T[:, 1]]-p[T[:, 0]], p[T[:, 2]]-p[T[:, 0]]); N_ = np.zeros((n, 3)); [np.add.at(N_, T[:, i], g) for i in range(3)]; N_ /= np.maximum(np.linalg.norm(N_, axis=1), 1e-9)[:, None]; nor[f] = N_*(-1 if N_[:, 1].mean() > 0 else 1)
    def on(Q, H_, name, Fs, m, smooth_=True, solid=0.):
        """Something sewn on: points of the pattern Q, heights over the cloth H_."""
        Q, H_ = np.asarray(Q, float), np.asarray(H_, float)[:, None]; I, w = where(V[:n], T, Q); sh = [(p[T[I]]*w[..., None]).sum(1)+(nor[f][T[I]]*w[..., None]).sum(1)*H_ for f, p in P.items()]; q = mesh_obj(name, sh[0], Fs, m, smooth_); shape_anim(q, FR, sh); uvs(q, (Q-np.array(LO))/(np.array(HI)-np.array(LO))); return q
    z = np.linspace(17.6, -8, 34); xs = (-1.75, -1.7, -1.3, 1.3, 1.7, 1.75); hs = (.05, .30, .36, .36, .30, .05); Q = [(x, k) for k in z for x in xs]; G = [(6*i+j, 6*i+j+1, 6*i+j+7, 6*i+j+6) for i in range(33) for j in range(5)]; on(Q, list(hs)*34, 'placket', G, mat)
    th = principled('h-thread', '#D9D6CC', rough=.8)
    for x0 in (-1.42, 1.42): zz = np.arange(17.2, -7.6, -.46); Q = [(x0+a*.05, k-b*.30) for k in zz for a, b in ((-1, 0), (1, 0), (1, 1), (-1, 1))]; on(Q, [.40]*len(Q), 'stitch', [(4*i, 4*i+1, 4*i+2, 4*i+3) for i in range(len(zz))], th, False)
    bt = principled('h-button', '#1C55EE', rough=.25, coat=.6, coat_rough=.08); a = np.linspace(0, 2*math.pi, 24, endpoint=False)
    for zb in (13.4, 6.4, -.6):
        pr = ((0, .52), (.34, .50), (.50, .60), (.66, .58), (.74, .46), (.72, .34)); Q = [(r*math.cos(q), zb+r*math.sin(q)) for r, h in pr for q in a]; on(Q, [h for r, h in pr for q in a], 'button', [(i*24+j, i*24+(j+1) % 24, (i+1)*24+(j+1) % 24, (i+1)*24+j) for i in range(5) for j in range(24)], bt)
    ring_ = [i for i in range(nb) if abs(V[i][0]) < 9.65 and V[i][1] > 17. and not (abs(V[i][0]) > 9.4 and V[i][1] < 25.3)]; ring_ = sorted(ring_, key=lambda i: V[i][0]); loop = [i for i in ring_ if V[i][0] >= 0]+[int(new[i]) for i in ring_[::-1]]+[i for i in ring_ if V[i][0] < 0]     # from the middle of the front, round the back, to the middle again
    C = []
    for f in FR:
        p = gaussian_filter1d(P[f][loop], 1.6, axis=0, mode='nearest'); c = p.mean(0); u = p-c; u[:, 2] = 0; u /= np.maximum(np.linalg.norm(u, axis=1), .1)[:, None]; C.append(np.concatenate([p+u*e+np.array([0, 0, k]) for e, k in ((.25, -.5), (.42, .2), (.40, 1.2), (.25, 2.3), (.05, 3.3))]))
    m = len(loop); q = mesh_obj('collar', C[0], [(i*m+j, i*m+j+1, (i+1)*m+j+1, (i+1)*m+j) for i in range(4) for j in range(m-1)], mat, True); shape_anim(q, FR, C); q.modifiers.new('s', 'SOLIDIFY').thickness = .22; uvs(q, np.tile([[.97, .97]], (5*m, 1)))
    rp = principled('h-rope', '#E9E4D6', rough=.85); tube('line', [(x, .5, 24.6-.0009*(x*x-300)*-1) for x in np.linspace(-150, 150, 60)], .42, rp, 14, 2); wd = walnut('h-peg', '#C99557', '#A8743C', axis=2)
    for x in (-17.5, 17.5):
        for y in (-.75, 1.75): e = rbox('peg', 1.25, .85, 8.4, .22, wd, loc=(x, y, 24.2)); e.rotation_euler = (math.radians(-6 if y < 0 else 6), 0, 0)
        tube('spring', [(x-.72, 0, 25.2), (x+.72, 0, 25.2)], .55, chrome(), 16, 4)
    c = sims.get('wall')
    def what(f):
        out = []
        for i, (w, col, x, zz_, k) in enumerate(SHOTS):
            u = w(t_(f)); r = w(t_(round(f))); neg = min(u, 0.); live = r > -.14 and t_(round(f)) >= (0, T2-7, T3-7)[i] and u < .30; out.append((c, max(u, 0.) if live else None, Matrix.Translation((x, -1.5+V0*neg, zz_+50*neg)) @ Matrix.Diagonal(((-1 if i == 1 else 1)*k, k, k, 1)) @ Matrix.Rotation(i*2.2, 4, 'Y'), {0: col}, *thinner(1-.97*smooth(ramp(t_(round(f)), (T1, T2, T3)[i]+9, (T1, T2, T3)[i]+(27, 24, 24)[i])))))
        return out
    du = Dust(cam, s_, what, body=2.4); last = {}
    G_ = np.stack(np.meshgrid((np.arange(RES)+.5)/RES*(HI[0]-LO[0])+LO[0], (np.arange(RES)+.5)/RES*(HI[1]-LO[1])+LO[1]), -1)
    from scipy.ndimage import map_coordinates
    def each(f):
        du(f); R, Al = np.zeros((RES, RES, 3), np.float32), np.zeros((RES, RES), np.float32)
        for i, (w, col, x, zz_, k) in enumerate(SHOTS):
            u = w(t_(f))
            if u <= .03: continue
            st = stain(c, u, [0, 2], (-60, -60), (60, 60), 500, k=1.5, blur=1.5); a = i*2.2; q = (G_-np.array([x, zz_]))/k*((-1 if i == 1 else 1), 1); xx, yy = q[..., 0]*math.cos(a)-q[..., 1]*math.sin(a), q[..., 0]*math.sin(a)+q[..., 1]*math.cos(a); cv = map_coordinates(st, [(yy+60)/120*500, (xx+60)/120*500], order=1); R = R*(1-cv[..., None])+PAL[col]*cv[..., None]; Al = 1-(1-Al)*(1-cv)
        im.pixels.foreach_set(np.dstack([R/np.maximum(Al, 1e-3)[..., None], Al]).astype(np.float32).ravel()); im.update()
    cam_ = path_cam([(-3, (26, -92, -4), (2, 0, 8), 8., 50, 40.), (5, (10, -128, -6), (0, 0, 0), 3., 50, 40.), (12, (5, -122, -5), (0, 0, -2), 1., 50, 40.), (30, (-10, -108, -7), (0, 0, -3), -2., 50, 40.), (42, (-22, -112, -8), (0, 0, -3), -4., 50, 40.), (58, (6, -120, -6), (0, 0, -3), 2., 50, 40.), (78, (20, -104, -2), (0, 0, -1), 4., 50, 40.), (91, (28, -58, 2), (4, 0, 2), 9., 50, 40.)])
    def fn(f): t = t_(f); return whip(cam_(t), -34*in3(ramp(t, 83, 89)))
    Cam(cam, fn, FR); return each, lambda f: dict(bloom=.06, vig=.12, contrast=1.08, sat=1.04)

"""518-756: a flame hops from the brass lamp to a small clay lamp on the polished floor and runs on: seven hundred light up one after the other and draw the mark, blue glass for its dots, all of it doubled in the floor; the lens rises.
756-826: a draft. The flames lean over and go out in one wave, their smoke hangs in blue light, then it is dark."""
from ten.lamp.things import *
from reels.kit import path as mark_path, W as MW, RD, DOT
import cv2
A = START['g_mark']; BOUNCES = (3, 2); OUT = 238; U = .665; YS = 2.05; ROWS = 4; PITCH = MW/ROWS; LAMPAT = np.array([0., 372., 0.])          # U: cm for one unit of the mark; YS: longer in depth, so that from the last place of the lens it stands upright
HOP = (3, 16); RUN = (('P', 16, 66), ('h-stem', 56, 78), ('h-arch', 68, 92), ('E-top', 84, 98), ('E-bowl', 90, 116)); DOTS_ = dict(P=70, h=94, E=118)
TX, TY, TP = 10, 10, 160                                                               # the sheet of small flames: tiles and their size
def places():
    """Every small lamp: x, y, the frame it catches, 1 for blue glass."""
    P, T, B = [], [], []
    for n, a, b in RUN:
        u, q, t, nn = mark_path(n, 2.); L_ = u[-1]; m = int(L_/PITCH)+1
        for r in range(ROWS):
            off = (r-(ROWS-1)/2)*PITCH*.98; ins = PITCH*.5
            for i in range(m+2):
                d = -PITCH*.9+(L_+PITCH*1.8)*i/(m+1); e = max(0., -d, d-L_); 
                if e > 0 and math.hypot(off, e) > MW*.5: continue
                dc = clamp(d, 0, L_); j = float(np.interp(dc, u, np.arange(len(u)))); k = min(int(j), len(u)-1); p = q[k]+nn[k]*off+t[k]*(d-dc)
                if len(P) and min(np.hypot(*(np.array(P)-p).T)) < PITCH*.72: continue
                P.append(p); T.append(a+(b-a)*(dc/L_)+abs(off)/PITCH*.8+hash1(len(P), 2)*.8); B.append(0)
    for n, c in DOT.items():
        for k, (rr, cnt) in enumerate(((0, 1), (.42, 6), (.88, 12))):
            for i in range(cnt): a_ = 2*math.pi*(i+.5*(k == 2))/cnt; P.append(np.array(c)+RD*rr*np.array([math.cos(a_), math.sin(a_)])*1.0); T.append(DOTS_[n]+k*1.3+.25*i*(k > 0)); B.append(1)
    P = np.array(P); Y_ = P[:, 1]*U*YS; return np.c_[P[:, 0]*U*(1+(Y_+40)*.91/1130), Y_], np.array(T), np.array(B)          # and a little wider at the back, against the perspective
def gone(p): return OUT+4+24*(p[0]+290)/580+4*hash1(int(p[0]*7), 3)                          # when the draft takes a flame
def flame_sheet():
    """100 small pictures: 0-47 calm, 48-55 catching, 56-79 leaning over and going out."""
    f = '/opt/phe/work/ten/lamp/fire/sheet3.npy'
    if os.path.exists(f): return np.load(f)
    S = np.zeros((TX*TY, TP, TP, 4), np.float32)
    for i in range(48): S[i] = FI.flame(TP, i/24.*1.2, .7+3*(i//16)*0, fat=.15, low=.4, sway=.06, wick=.4)
    for i in range(8): u = (i+1)/8; S[48+i] = FI.flame(TP, i/24., .7, h=.12+.88*back(u, 1.8), fat=.15, low=.4, sway=.06+.1*(1-u), power=1.6-.6*u, wick=.4)
    for i in range(24): u = i/23; S[56+i] = FI.flame(TP, i/16., .7, h=1-.8*in2(max(0, (u-.45)/.55)), fat=.15, low=.4, lean=1.05*out3(min(1, u*2.2)), sway=.07, soot=1-.9*max(0, (u-.7)/.3), power=1-.5*max(0, (u-.6)/.4), wick=.4)
    os.makedirs(os.path.dirname(f), exist_ok=True); np.save(f, S); return S
SW, SH, SN = 96, 208, 40
def smoke_sheet():
    f = '/opt/phe/work/ten/lamp/fire/smokes6.npy'
    if os.path.exists(f): return np.load(f)
    R = [FI.smoke(SW, [i/24. for i in range(1, SN+1)], lambda t: 1.6*math.exp(-t/.7), W=13., H=13.*SH/SW, seed=60+k, rise=19., wide=.55, calm=1.2+.12*k, curl=.62+.03*k, dens=2.6, life=1.7, wind=lambda t: 7.*math.exp(-t/.5), src=lambda t: (-3., .3), soft=5.) for k in range(12)]; S = np.concatenate(R); np.save(f, S); return S
def tiles(name, S, nx):
    n, h, w = S.shape[:3]; ny = -(-n//nx); I = np.zeros((ny*h, nx*w, 4), np.float32)
    for i in range(n): r, c = i//nx, i % nx; I[r*h:(r+1)*h, c*w:(c+1)*w] = S[i] if S.ndim == 4 else np.dstack([S[i]*q for q in (*SMOKE, .5)])
    im = light_picture(name, nx*w, ny*h); put_picture(im, I); return im, nx, ny
def tile_mat(name, im, nx, ny, k=1.):
    """Shows one tile of a sheet: the object's own colour says which (red) and how bright (green)."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K_ = nt.nodes.new, nt.links.new
    def M(op, a, b=None):
        q = N('ShaderNodeMath'); q.operation = op
        for i, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): q.inputs[i].default_value = v
            else: K_(v, q.inputs[i])
        return q.outputs[0]
    oi = N('ShaderNodeObjectInfo'); sp = N('ShaderNodeSeparateColor'); K_(oi.outputs['Color'], sp.inputs[0]); i = M('ROUND', M('MULTIPLY', sp.outputs[0], 1000.)); g = sp.outputs[1]; uv = N('ShaderNodeSeparateXYZ'); K_(N('ShaderNodeTexCoord').outputs['UV'], uv.inputs[0]); u = M('DIVIDE', M('ADD', uv.outputs[0], M('FLOORED_MODULO', i, float(nx))), float(nx)); v = M('DIVIDE', M('ADD', uv.outputs[1], M('SUBTRACT', float(ny-1), M('FLOOR', M('DIVIDE', M('ADD', i, .01), float(nx))))), float(ny)); c = N('ShaderNodeCombineXYZ'); K_(u, c.inputs[0]); K_(v, c.inputs[1]); t = N('ShaderNodeTexImage'); t.image = im; K_(c.outputs[0], t.inputs[0]); e, tr, ad, o = N('ShaderNodeEmission'), N('ShaderNodeBsdfTransparent'), N('ShaderNodeAddShader'), N('ShaderNodeOutputMaterial'); K_(t.outputs[0], e.inputs[0]); K_(M('MULTIPLY', g, k), e.inputs[1]); K_(M('SUBTRACT', 1., M('MULTIPLY', t.outputs[1], g)), tr.inputs[0]); K_(e.outputs[0], ad.inputs[0]); K_(tr.outputs[0], ad.inputs[1]); K_(ad.outputs[0], o.inputs[0]); return m
def lit_attr(o, foot=(0., -1.5, 4.2), k=1., soft=1.6):
    """What the little flame gives every point of its own lamp, worked out here: no grain, no lamp."""
    me = o.data; me.update(); P = np.array([v.co[:] for v in me.vertices]); N = np.array([v.normal[:] for v in me.vertices]); d = np.array(foot)-P; r2 = (d*d).sum(1); l = d/np.sqrt(r2)[:, None]; e = k*(np.clip((N*l).sum(1), 0, 1)*.9+.10)*16./(r2+soft**2); a = me.attributes.new('lit', 'FLOAT', 'POINT'); a.data.foreach_set('value', e.astype(np.float32)); return o
def self_lit(name, hex_, glow_, **k):
    m, q = fresh(name, hex_, **k)
    if q: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = q; a = N('ShaderNodeAttribute'); a.attribute_name = 'lit'; oi = N('ShaderNodeObjectInfo'); sp = N('ShaderNodeSeparateColor'); K_(oi.outputs['Color'], sp.inputs[0]); b.inputs['Emission Color'].default_value = (*lin(glow_), 1); K_(M('MULTIPLY', a.outputs['Fac'], sp.outputs[1]), b.inputs['Emission Strength']); P = N('ShaderNodeTexCoord').outputs['Object']; K_(bump(noise(P, 3., 5, .65), .25, .05), b.inputs['Normal'])
    return m
def joined(name, obs):
    """Several solids as one mesh that can stand in many places."""
    V, F, MI, L_, mats, b = [], [], [], [], [], 0
    for o in obs:
        me = o.data; m = me.materials[0]; m in mats or mats.append(m); V += [v.co[:] for v in me.vertices]; F += [tuple(i+b for i in p.vertices) for p in me.polygons]; MI += [mats.index(m)]*len(me.polygons); a = np.zeros(len(me.vertices), np.float32); 'lit' in me.attributes and me.attributes['lit'].data.foreach_get('value', a); L_.append(a); b += len(me.vertices); bpy.data.objects.remove(o)
    o = mesh_obj(name, V, F, mats, True); o.data.polygons.foreach_set('material_index', MI); o.data.attributes.new('lit', 'FLOAT', 'POINT').data.foreach_set('value', np.concatenate(L_)); return link_out(o)
def diya():
    """A thrown clay lamp, 6.6 cm, pinched to a lip at the front (-y), oil, a wick."""
    c = self_lit('p-clay', '#A8502A', '#FF7A22', rough=.75, spec=.25); prof = [(0, .0), (1.7, 0), (2.0, .12), (2.7, .9), (3.15, 1.75), (3.25, 2.05), (3.12, 2.18), (2.95, 2.05), (2.6, 1.3), (1.9, .75), (0, .6)]; seg = 40; V = []
    for k in range(seg):
        a = 2*math.pi*k/seg; q = abs((a+math.pi/2+math.pi) % (2*math.pi)-math.pi); s = math.exp(-(q/.42)**2)
        for r, z in prof: u = clamp((r-1.6)/1.6); V.append((r*(1+.22*s*u)*math.cos(a), r*(1+.22*s*u)*math.sin(a), z))
    m = len(prof); b = lit_attr(mesh_obj('clay', V, [(k*m+i, ((k+1) % seg)*m+i, ((k+1) % seg)*m+i+1, k*m+i+1) for k in range(seg) for i in range(m-1)], c), k=.34); oil = lit_attr(lathe('oil', [(2.62, 1.42), (0, 1.42)], self_lit('p-oil2', '#5A3206', '#FFA53A', rough=.04, spec=.6), 32), k=.30); w = lit_attr(tube('w', [(0, .6, 1.5), (0, -1.0, 1.7), (0, -2.6, 2.05), (0, -3.2, 2.35)], .24, self_lit('p-wick2', '#E9DCC4', '#FFB860', rough=.9), 8, 2), k=.25); return joined('diya', [b, oil, w])
def bowl():
    """Blue glass: the light sits inside it."""
    g = self_lit('p-bluebowl', '#0C3FD8', '#2A6CFF', rough=.06, coat=1., coat_rough=.02, spec=.6); prof = [(0, 0), (1.9, 0), (2.3, .25), (3.1, 1.5), (3.4, 2.9), (3.36, 3.05), (3.2, 2.95), (2.85, 1.6), (2.0, .7), (0, .55)]; o = lathe('g', prof, g, 40); lit_attr(o, (0, 0, 3.4), .5); V = np.array([v.co[2] for v in o.data.vertices]); a = np.zeros(len(V), np.float32); o.data.attributes['lit'].data.foreach_get('value', a); o.data.attributes['lit'].data.foreach_set('value', (a+.9+.5*V/3).astype(np.float32)); w = lit_attr(lathe('wx', [(2.5, 1.3), (0, 1.3)], self_lit('p-oil3', '#0A2E9A', '#5C97FF', rough=.04, spec=.6), 32), (0, 0, 3.6), .4); return joined('bowl', [o, w])
X0, X1, Y0, Y1, RES = -520., 520., -960., 420., 2.5
def noise2(x, y, t): return sum(a*np.sin(x*kx+y*ky+t*w+p) for a, kx, ky, w, p in ((.42, .031, .21, .9, 0.), (.30, -.052, .37, -1.3, 1.9), (.20, .11, .62, 1.7, 4.1), (.16, -.17, 1.05, -2.3, 2.7)))
def reflections(P, B, eye, gain):
    """The floor is polished like still water: under every flame its light runs towards the lens, long, and a little broken by slow ripples."""
    n, K_ = len(P), 150; L_ = np.linspace(4, 640, K_); h, w = int((Y1-Y0)/RES), int((X1-X0)/RES)
    def go(f, lv):
        G = np.zeros((h, w, 2), np.float32); k = gain(f)
        if k <= 0: return np.zeros((h, w, 3), np.float32)
        t = f/24.; d = np.array(eye(f)[:2])-P; D = np.linalg.norm(d, axis=1)[:, None]; u = d/D; x, y = P[:, :1]+u[:, :1]*L_, P[:, 1:]+u[:, 1:]*L_; s = noise2(x, y, t); x = x+(1.2+L_*.013)*noise2(x*.6+40, y*.8, t*.8); a = np.exp(-L_/210.)*np.clip(.42+1.05*s, 0, 1.6)*lv[:, None]*(L_ < D*.93); i, j = ((y-Y0)/RES).astype(int), ((x-X0)/RES).astype(int); ok = (i >= 0) & (i < h) & (j >= 0) & (j < w); np.add.at(G, (i[ok], j[ok], np.broadcast_to(B[:, None], x.shape)[ok]), a[ok]); G = cv2.GaussianBlur(G, (0, 0), 1.0); return k*(G[..., :1]*np.float32([1., .44, .030])+G[..., 1:]*np.float32([.05, .26, 1.])*1.2)
    return go
def floor_mat(im):
    m = polished('p-floorm', '#061A62', .07); nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); N, K_ = nt.nodes.new, nt.links.new; b.inputs['Coat Weight'].default_value = 1.; b.inputs['Coat IOR'].default_value = 2.3; t = N('ShaderNodeTexImage'); t.image = im; t.extension = 'CLIP'; mp = N('ShaderNodeMapping'); mp.vector_type = 'POINT'; mp.inputs['Location'].default_value = (-X0/(X1-X0), -Y0/(Y1-Y0), 0); mp.inputs['Scale'].default_value = (1/(X1-X0), 1/(Y1-Y0), 1); K_(N('ShaderNodeTexCoord').outputs['Object'], mp.inputs[0]); K_(mp.outputs[0], t.inputs[0]); K_(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.; return m
def build(F):
    FR = list(F); T_ = lambda f: f-A; bpy.context.scene.cycles.transparent_max_bounces = 90; cam = begin(28); P, T, B = places(); n = len(P); G_ = np.array([gone(p) for p in P]); ph = np.array([int(hash1(i, 4)*94) for i in range(n)]); print('lamps', n, 'blue', B.sum())
    night = lambda t: 1-.72*smooth(ramp(t, OUT+30, OUT+62))*1.; stage(k=.20, wide=1700., silk_y=540., lamp=False, flowers=False, high=2800., card=False); fl = bpy.data.objects['floor']; gi = light_picture('glowmap', int((X1-X0)/RES), int((Y1-Y0)/RES)); fl.data.materials.clear(); fl.data.materials.append(floor_mat(gi)); lp = samai(); lp.location = tuple(LAMPAT)
    for o in foot_garland(marigolds()): o.matrix_basis = Matrix.Translation(tuple(LAMPAT)) @ o.matrix_basis
    P0 = np.array([*P[int(np.argmin(T))], 2.35]); hopa = LAMPAT+np.array(wick_at(0))
    pc = path_cam([(-3, (-52., 268., 112.), (-4., 348., 96.), 4., 34, 9., tuple(hopa)), (4, (-62., 250., 108.), (-14., 336., 92.), 0., 32, 9., tuple(hopa)), (11, (-190., 0., 74.), (-150., 150., 50.), -6., 30, 5.6, tuple(hopa*.5+P0*.5)), (18, (-306., -196., 42.), (-246., -56., 10.), -7., 30, 5.6, tuple(P0)), (36, (-316., -262., 62.), (-206., 20., 8.), -5., 30, 8., (-240, -30, 3)), (56, (-214., -330., 84.), (-110., 40., 4.), -3., 30, 8., (-130, 20, 3)), (76, (-60., -420., 118.), (10., -10., 2.), 2., 30, 8., (0, -40, 3)), (96, (80., -580., 176.), (90., -50., 0.), 2., 30, 11., (120, -40, 3)), (126, (0., -1001., 480.), (0., -119., 0.), 0., 30, 16., (0, 0, 3)), (180, (0., -966., 520.), (0., -111., 0.), 0., 30, 16., (0, 0, 3)), (240, (0., -929., 560.), (0., -103., 0.), 0., 30, 16., (0, 0, 3)), (311, (0., -900., 580.), (0., -98., 0.), 0., 30, 16., (0, 0, 3))]); fn = lambda f: pc(T_(f)); Cam(cam, fn, FR); eye = {f: np.array(fn(f)['loc']) for f in FR}
    D, W_ = diya(), bowl(); fm = tile_mat('small-fire', *tiles('fires', flame_sheet(), TX), 1.0); sm = tile_mat('small-smoke', *tiles('smokes', smoke_sheet(), 20), 2.6); q = pane('fp', 5.6*FI.SPAN, 5.6*FI.SPAN, FI.FOOT, fm); FMe = link_out(q); q = pane('sp', 24., 24.*SH/SW, .005, sm); SMe = link_out(q); late = T_(FR[-1]) > OUT
    con = lambda o, i, v: curve_(o, i, FR, v)
    level = np.zeros((len(FR), n))
    for i in range(n):
        x, y = P[i]; a = hash1(i, 5)*6.28 if B[i] else math.radians(90+(hash1(i, 5)-.5)*50+(180 if hash1(i, 6) > .5 else 0)); sc = .97+.06*hash1(i, 8); o = link(bpy.data.objects.new('l', W_ if B[i] else D)); o.matrix_basis = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Scale(sc, 4); off = Vector((0, 0, 1.55)) if B[i] else Matrix.Rotation(a, 4, 'Z') @ Vector((0, -3.15, 2.2)); w = Vector((x, y, 0))+off; ti, br = [], []
        for f in FR:
            t = T_(f); d = t-T[i]; g = t-G_[i]
            if d < 0 or g > 12: ti.append(0); br.append(0.); continue
            if g > 0: ti.append(56+min(23, int(g*2))); br.append(1-smooth(ramp(g, 8, 12)))
            elif d < 4: ti.append(48+min(7, int(d*2))); br.append(1.)
            else: k = (int(d)+ph[i]) % 94; ti.append(k if k < 48 else 94-k); br.append(1.)
        lv = np.array(br)*np.array([1.+.9*math.exp(-max(T_(f)-T[i], 0)/3.)-.7*smooth(ramp(T_(f)-G_[i], 0, 10)) for f in FR]); level[:, i] = lv; con(o, 1, lv)
        if max(br) > 0: o2 = link(bpy.data.objects.new('fl', FMe)); o2.visible_shadow = o2.visible_diffuse = False; bake(o2, FR, [upright(tuple(w), eye[f]) @ Matrix.Scale(sc*(.90+.22*hash1(i, 9))*(1+.75*smooth(ramp(T_(f), 80, 126))), 4) for f in FR]); con(o2, 0, np.array(ti)/1000.); con(o2, 1, br); bake_vis(o2, FR, [v > 0 for v in br])
        if late and T_(FR[-1]) > G_[i]+7 and i % 6 == 0:
            o3 = link(bpy.data.objects.new('sm', SMe)); o3.visible_shadow = o3.visible_diffuse = o3.visible_glossy = False; j = [int(T_(f)-G_[i]-8) for f in FR]; bake(o3, FR, [upright(tuple(w), eye[f]) @ Matrix.Scale(3.1+1.2*hash1(i, 13), 4) @ Matrix.Diagonal((1 if hash1(i, 14) < .5 else -1, 1, 1, 1)) for f in FR]); con(o3, 0, np.array([((i//6*5) % 12)*SN+clamp(k, 0, SN-1) for k in j])/1000.); con(o3, 1, [.46*(.45+.55*hash1(i, 11)) if 0 <= k < SN else 0. for k in j]); bake_vis(o3, FR, [0 <= k < SN for k in j])
    # the brass lamp behind, and the flame that leaves it
    FL = Flames(FR, lambda f: fn(f)['loc'])
    for i in range(5): FL.add('w%d' % i, 7.4, tuple(LAMPAT+np.array(wick_at(i))+np.array([0, 0, -.35])), lambda f, i=i: (lambda g: None if g > 13 else dict(h=(1+.06*FI.wob(0, f/24., i, w=(2., 5., 8.)))*(1-.75*in2(ramp(g, 5, 13))), fat=.135, low=.3, sway=.05, lean=1.0*out3(ramp(g, 0, 5)), soot=1-.9*ramp(g, 8, 13)))(T_(f)-OUT-15), 256, 1., 16000., seed=i*1.7)
    def hop(f): u = ramp(T_(f), *HOP); q = hopa*(1-u)+P0*u; q[2] = hopa[2]*(1-u**1.7)+P0[2]*u**1.7+34*math.sin(math.pi*u)*(1-u*.3); return tuple(q)
    FL.add('hop', 6.4, hop, lambda f: dict(h=1.05, fat=.16, low=1., wick=.2, sway=.10, lean=.55*math.sin(math.pi*ramp(T_(f), *HOP)), rough=.18) if HOP[0]-1 <= T_(f) < HOP[1]+1 else None, 384, .8, 26000., seed=5.)
    Y, X = np.mgrid[0:gi.size[1], 0:gi.size[0]]; ix, iy = ((P[:, 0]-X0)/RES).astype(int), ((P[:, 1]-Y0)/RES).astype(int); k0 = max(FR[0], 0)
    streaks = reflections(P, B, lambda f: eye[f], lambda f: .30*smooth(ramp(T_(f), 60, 118)))
    def each(f):
        FL.each(f); j = FR.index(f); g = np.zeros((gi.size[1], gi.size[0], 2), np.float32); np.add.at(g, (iy, ix, B), level[j]*(1+.06*np.sin(f*.9+ph))); q = lambda I, s: cv2.GaussianBlur(I, (0, 0), s/RES)*(s/RES)**2; w = q(g[..., 0], 5.)*1.+q(g[..., 0], 15.)*.34+q(g[..., 0], 55.)*.075; r_ = streaks(f, level[j]); b = q(g[..., 1], 6.)*1.+q(g[..., 1], 18.)*.30+q(g[..., 1], 50.)*.05; I = w[..., None]*np.float32([1., .56, .10])*.40+b[..., None]*np.float32([.03, .22, 1.])*.36+r_; put_picture(gi, np.dstack([I[::-1], np.ones(I.shape[:2], np.float32)]))
    for o in bpy.context.scene.objects:
        if o.type == 'LIGHT': o.visible_glossy = False
    for i, x in enumerate((-520, -260, 0, 260, 520)): area('wash%d' % i, (x, 480, 8), (x, 540, 300), 60, 90000., '#3F80FF', 20)
    for nm, q_ in (('grazer', .16), ('grazer2', .16), ('fl', .2)):
        o = bpy.data.objects.get(nm); o and setattr(o.data, 'energy', o.data.energy*q_)
    lamps = [(o.data, o.data.energy) for o in bpy.context.scene.objects if o.type == 'LIGHT' and not o.name.startswith(('w0', 'w1', 'w2', 'w3', 'w4', 'hop'))]
    b = area('smokeback', (0, 380, 420), (0, 0, 20), 300, 5.0e5, '#6FA2FF', 120); b.visible_glossy = False; W0 = next(n_ for n_ in bpy.context.scene.world.node_tree.nodes if n_.type == 'BACKGROUND').inputs[1]; ws = W0.default_value
    def each2(f):
        each(f); k = 1-smooth(ramp(T_(f), OUT+46, OUT+66)); W0.default_value = ws*max(k, .02)
        for l, e in lamps: l.energy = e*max(k, .01)
        b.data.energy = 5.0e5*(1+.9*smooth(ramp(T_(f), OUT, OUT+20)))*max(k, .0)
    return each2, lambda f: dict(bloom=.10, thr=1., vig=.20, contrast=1.18, sat=1.06, ev=.12-5.*in2(ramp(T_(f), OUT+50, OUT+69)))
def curve_(o, i, FR, v):
    from remember.rig import _bag, curve
    curve(o.animation_data.action if o.animation_data and o.animation_data.action else _bag(o), o, 'color', i, FR, list(np.asarray(v, float)), True)

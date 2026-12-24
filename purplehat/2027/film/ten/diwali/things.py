"""What "It starts with one." is made of: the clay lamps and small flames of "The lamp.", and fields of lights that know when they catch. 1 unit = 1 cm (the city: 1 m)."""
from ten.lamp.things import *
from ten.lamp import things as LT
from reels.kit import path as mark_path, W as MW, RD, DOT
import cv2
TX, TY, TP = 10, 10, 160
def flame_sheet():
    """100 small pictures: 0-47 calm, 48-55 catching, 56-79 leaning over and going out."""
    f = '/opt/phe/work/ten/lamp/fire/sheet3.npy'
    if os.path.exists(f): return np.load(f)
    S = np.zeros((TX*TY, TP, TP, 4), np.float32)
    for i in range(48): S[i] = FI.flame(TP, i/24.*1.2, .7+3*(i//16)*0, fat=.15, low=.4, sway=.06, wick=.4)
    for i in range(8): u = (i+1)/8; S[48+i] = FI.flame(TP, i/24., .7, h=.12+.88*back(u, 1.8), fat=.15, low=.4, sway=.06+.1*(1-u), power=1.6-.6*u, wick=.4)
    for i in range(24): u = i/23; S[56+i] = FI.flame(TP, i/16., .7, h=1-.8*in2(max(0, (u-.45)/.55)), fat=.15, low=.4, lean=1.05*out3(min(1, u*2.2)), sway=.07, soot=1-.9*max(0, (u-.7)/.3), power=1-.5*max(0, (u-.6)/.4), wick=.4)
    os.makedirs(os.path.dirname(f), exist_ok=True); np.save(f, S); return S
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
def curve_(o, i, FR, v):
    from remember.rig import _bag, curve
    curve(o.animation_data.action if o.animation_data and o.animation_data.action else _bag(o), o, 'color', i, FR, list(np.asarray(v, float)), True)
# ------------------------------------------------------------------ fields of lights
def points(name, P, r, col, T, FR, t_of, gain=1., k=1., off=None, rise=3., flash=.8, seg=6):
    """Many small lights as one mesh. P (n, 3), r radius, col (n, 3) linear, T the frame each one catches, off the frame it goes out. They are only seen, they never light: no grain."""
    P = np.asarray(P, float); n = len(P); r = np.broadcast_to(np.asarray(r, float), n); col = np.broadcast_to(np.asarray(col, float), (n, 3)); T = np.asarray(T, float); g = np.broadcast_to(np.asarray(gain, float), n); off = np.full(n, 1e6) if off is None else np.asarray(off, float); B, F0 = ball_part((0, 0, 0), 1., (1, 1, 1), max(3, seg//2+1), seg); m = len(B); V = (P[:, None]+B[None]*r[:, None, None]).reshape(-1, 3); me = bpy.data.meshes.new(name); FF = np.array([f if len(f) == 4 else (*f, f[-1]) for f in F0]); tri = [f for f in F0 if len(f) == 3]; qd = [f for f in F0 if len(f) == 4]; F = []
    for f, c in ((tri, 3), (qd, 4)):
        if f: F.append((np.array(f)[None]+np.arange(n)[:, None, None]*m).reshape(-1, c))
    loops = np.concatenate([q.ravel() for q in F]); tot = np.concatenate([np.full(len(q), q.shape[1]) for q in F]); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel().astype(np.float32)); me.loops.add(len(loops)); me.loops.foreach_set('vertex_index', loops.astype(np.int32)); me.polygons.add(len(tot)); me.polygons.foreach_set('loop_start', np.r_[0, np.cumsum(tot)[:-1]].astype(np.int32)); me.polygons.foreach_set('loop_total', tot.astype(np.int32)); me.update()
    for nm, v in (('T', T), ('G', g), ('O', off)): me.attributes.new(nm, 'FLOAT', 'POINT').data.foreach_set('value', np.repeat(v, m).astype(np.float32))
    me.attributes.new('C', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', np.repeat(col, m, 0).ravel().astype(np.float32)); mt, tv = time_mat(name, k, rise, flash); me.materials.append(mt); o = link(bpy.data.objects.new(name, me)); o.visible_shadow = o.visible_diffuse = False; bake_value(mt.node_tree, tv, FR, [float(t_of(f)) for f in FR]); return o
def mathkit(nt):
    N, K_ = nt.nodes.new, nt.links.new
    def M(op, a, b=None, c=None):
        q = N('ShaderNodeMath'); q.operation = op
        for i, v in enumerate((a, b, c)):
            if v is None: continue
            if isinstance(v, (int, float)): q.inputs[i].default_value = v
            else: K_(v, q.inputs[i])
        return q.outputs[0]
    return N, K_, M
def alive(nt, T, O, time, rise=3., flash=.8):
    """How bright a light is at the moment `time` when it catches at T and goes out at O: a jump, a flash, then calm."""
    N, K_, M = mathkit(nt); d = M('SUBTRACT', time, T); on = M('MINIMUM', M('MAXIMUM', M('DIVIDE', d, rise), 0.), 1.); fl = M('MULTIPLY', M('EXPONENT', M('MULTIPLY', M('MAXIMUM', d, 0.), -.22)), flash); out = M('MINIMUM', M('MAXIMUM', M('DIVIDE', M('SUBTRACT', O, time), 4.), 0.), 1.); return M('MULTIPLY', M('MULTIPLY', on, M('ADD', fl, 1.)), out)
def time_mat(name, k, rise=3., flash=.8):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K_, M = mathkit(nt); m.cycles.emission_sampling = 'NONE'
    def A_(s): q = N('ShaderNodeAttribute'); q.attribute_name = s; return q
    v = N('ShaderNodeValue'); v.name = 'NOW'; e, o = N('ShaderNodeEmission'), N('ShaderNodeOutputMaterial'); K_(A_('C').outputs['Vector'], e.inputs[0]); K_(M('MULTIPLY', M('MULTIPLY', A_('G').outputs['Fac'], k), alive(nt, A_('T').outputs['Fac'], A_('O').outputs['Fac'], v.outputs[0], rise, flash)), e.inputs[1]); K_(e.outputs[0], o.inputs[0]); return m, v.outputs[0].path_from_id('default_value')
GOLD, WARM, ICE = np.array([1., .50, .12]), np.array([1., .62, .26]), np.array([.10, .34, 1.])
def dusk(name, k, z=(40., 520.), low='#4F8CFF', high='#0E2FA6'):
    """The blue hour behind a pane: brighter towards the ground, a little uneven, as if there were weather in it."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K_, M = mathkit(nt); tc, sp = N('ShaderNodeTexCoord'), N('ShaderNodeSeparateXYZ'); K_(tc.outputs['Object'], sp.inputs[0]); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 2.2/(z[1]-z[0]); n.inputs['Detail'].default_value = 3; K_(tc.outputs['Object'], n.inputs['Vector']); f = M('ADD', M('DIVIDE', M('SUBTRACT', sp.outputs[2], z[0]), z[1]-z[0]), M('MULTIPLY', M('SUBTRACT', n.outputs[0], .5), .9)); c = N('ShaderNodeValToRGB'); c.color_ramp.elements[0].color = (*lin(low), 1); c.color_ramp.elements[1].color = (*lin(high), 1); K_(f, c.inputs[0]); e, o = N('ShaderNodeEmission'), N('ShaderNodeOutputMaterial'); K_(c.outputs[0], e.inputs[0]); e.inputs[1].default_value = k; K_(e.outputs[0], o.inputs[0]); m.cycles.emission_sampling = 'NONE'; return m
class Glow:
    """The light of many small flames on the floor, worked out on a map and put into the floor's own material: no grain. reflect: long broken reflections towards the lens."""
    def __init__(s, floor, X, Y, res, base='#071C66', rough=.07, near=.40, w=(5., 15., 48.)):
        s.X, s.Y, s.res, s.near, s.w = X, Y, res, near, w; s.im = light_picture('glowmap', int((X[1]-X[0])/res), int((Y[1]-Y[0])/res)); m = polished('p-floorm', base, rough); nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); N, K_ = nt.nodes.new, nt.links.new; b.inputs['Coat Weight'].default_value = 1.; b.inputs['Coat IOR'].default_value = 2.2; t = N('ShaderNodeTexImage'); t.image = s.im; t.extension = 'CLIP'; mp = N('ShaderNodeMapping'); mp.inputs['Location'].default_value = (-X[0]/(X[1]-X[0]), -Y[0]/(Y[1]-Y[0]), 0); mp.inputs['Scale'].default_value = (1/(X[1]-X[0]), 1/(Y[1]-Y[0]), 1); K_(N('ShaderNodeTexCoord').outputs['Object'], mp.inputs[0]); K_(mp.outputs[0], t.inputs[0]); K_(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.; m.cycles.emission_sampling = 'NONE'; floor.data.materials.clear(); floor.data.materials.append(m)
    def show(s, P, lv, eye=None, streak=0., t=0., col=(1., .56, .10), L=420.):
        h, w = s.im.size[1], s.im.size[0]; g = np.zeros((h, w), np.float32); i, j = ((P[:, 1]-s.Y[0])/s.res).astype(int), ((P[:, 0]-s.X[0])/s.res).astype(int); ok = (i >= 0) & (i < h) & (j >= 0) & (j < w); np.add.at(g, (i[ok], j[ok]), lv[ok]); q = lambda a: cv2.GaussianBlur(g, (0, 0), max(a/s.res, .6))*(max(a, .6*s.res)/s.res)**2; I = (q(s.w[0])+.34*q(s.w[1])+.075*q(s.w[2]))[..., None]*np.float32(col)*s.near*(2.5/s.res)**0
        if streak and eye is not None:
            L_ = np.linspace(4, L, 90); d = np.array(eye[:2])-P; D = np.linalg.norm(d, axis=1)[:, None]+1e-6; u = d/D; on = lv > .02; x, y = P[on, :1]+u[on, :1]*L_, P[on, 1:]+u[on, 1:]*L_; n2 = lambda x, y, t: sum(a*np.sin(x*kx+y*ky+t*w_+p) for a, kx, ky, w_, p in ((.42, .031, .21, .9, 0.), (.30, -.052, .37, -1.3, 1.9), (.20, .11, .62, 1.7, 4.1), (.16, -.17, 1.05, -2.3, 2.7))); a = np.exp(-L_/(L*.33))*np.clip(.45+n2(x, y, t), 0, 1.6)*lv[on, None]*(L_ < D[on]*.95); x = x+(1.+L_*.012)*n2(x*.6+40, y*.8, t*.8); i, j = ((y-s.Y[0])/s.res).astype(int), ((x-s.X[0])/s.res).astype(int); ok = (i >= 0) & (i < h) & (j >= 0) & (j < w); G = np.zeros((h, w), np.float32); np.add.at(G, (i[ok], j[ok]), a[ok]); I = I+cv2.GaussianBlur(G, (0, 0), 1.)[..., None]*np.float32([1., .46, .035])*streak
        put_picture(s.im, np.dstack([I[::-1], np.ones((h, w), np.float32)]).astype(np.float32))
def lamps(FR, t_of, P, T, eye, off=None, size=1., grow=None, body=True, turn=None):
    """Clay lamps with their flames at the places P (n, 2), catching at T. Returns how bright each one is, (frames, n), for the floor."""
    n = len(P); D = diya() if body else None; fm = tile_mat('small-fire', *tiles('fires', flame_sheet(), TX), 1.); q = pane('fp', 5.4*FI.SPAN, 5.4*FI.SPAN, FI.FOOT, fm); FMe = link_out(q); E = {f: np.array(eye(f)) for f in FR}; level = np.zeros((len(FR), n)); ph = [int(hash1(i, 4)*94) for i in range(n)]
    for i in range(n):
        x, y = P[i]; a = turn[i] if turn is not None else hash1(i, 5)*6.28; sc = size*(.95+.10*hash1(i, 8)); off_ = Matrix.Rotation(a, 4, 'Z') @ Vector((0, -3.15*sc, 2.2*sc)); w = Vector((x, y, 0))+off_; ti, br = [], []
        for f in FR:
            t = t_of(f); d = t-T[i]; g = t-off[i] if off is not None else -1
            if d < 0 or g > 12: ti.append(0); br.append(0.)
            elif g > 0: ti.append(56+min(23, int(g*2))); br.append(1-smooth(ramp(g, 8, 12)))
            elif d < 4: ti.append(48+min(7, int(d*2))); br.append(1.)
            else: k = (int(d)+ph[i]) % 94; ti.append(k if k < 48 else 94-k); br.append(1.)
        lv = np.array(br)*np.array([1.+.9*math.exp(-max(t_of(f)-T[i], 0)/3.) for f in FR]); level[:, i] = lv
        if body: o = link(bpy.data.objects.new('l', D)); o.matrix_basis = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Scale(sc, 4); curve_(o, 1, FR, lv)
        if max(br) > 0: o2 = link(bpy.data.objects.new('fl', FMe)); o2.visible_shadow = o2.visible_diffuse = False; bake(o2, FR, [upright(tuple(w), E[f]) @ Matrix.Scale(sc*(.90+.22*hash1(i, 9))*(grow(f) if grow else 1.), 4) for f in FR]); curve_(o2, 0, FR, np.array(ti)/1000.); curve_(o2, 1, FR, br); bake_vis(o2, FR, [v > 0 for v in br])
    return level
# ------------------------------------------------------------------ the one lamp, for the closest look
def clay():
    m, k = fresh('w-clay', '#A24A27', rough=.78, spec=.28, sss=.12, sss_radius=(1., .35, .15))
    if k:
        b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; a = N('ShaderNodeAttribute'); a.attribute_name = 'wet'; s = N('ShaderNodeAttribute'); s.attribute_name = 'soot'; big, mid, fine = noise(P, .55, 6, .62), noise(P, 2.6, 6, .7), noise(P, 17., 5, .75); throw = noise(mapping(P, (.12, .12, 7.5)), 1., 4, .6)
        c = mix_(rng(big, .3, .7, 0, 1, True), '#8E3D1E', '#B9603A'); c = mix_(M('MULTIPLY', rng(fine, .50, .68, 0, 1, True), .75), c, '#D99A70'); c = mix_(M('MULTIPLY', rng(noise(P, 5.5, 5, .7), .60, .70, 0, 1, True), .55), c, '#5E2410'); c = mix_(M('MULTIPLY', rng(noise(P, .9, 7, .72), .56, .70, 0, 1, True), .40), c, '#D8B79C'); c = mix_(M('MULTIPLY', a.outputs['Fac'], .8), c, '#4A1A0B'); c = mix_(M('MULTIPLY', s.outputs['Fac'], rng(mid, .3, .6, .6, 1., True)), c, '#120906'); K_(c, b.inputs['Base Color']); K_(M('SUBTRACT', rng(mid, .3, .7, .66, .92), M('MULTIPLY', a.outputs['Fac'], .48)), b.inputs['Roughness']); K_(bump(M('ADD', M('ADD', M('MULTIPLY', throw, .8), M('MULTIPLY', mid, .45)), M('MULTIPLY', fine, .55)), 1., .10), b.inputs['Normal'])
    return m
def fine_diya(seed=0):
    """6.8 cm across, thrown and pinched by hand: ridges, a thumb's dent, oil that has soaked in, soot at the lip. The lip looks to -y, the flame stands at LIP."""
    g = np.random.default_rng(seed); prof = bez((0, .0), (1.5, 0), (1.95, .1), (2.45, .62), (2.95, 1.35), (3.28, 2.05), (3.36, 2.30), (3.24, 2.44), (3.05, 2.36), (2.82, 1.95), (2.35, 1.25), (1.6, .82), (.7, .66), (0, .62), n=9)[:, :2]; seg = 220; m = len(prof); V, W_, S_ = [], [], []; ph = g.uniform(0, 6.28, 5)
    for k in range(seg):
        a = 2*math.pi*k/seg; q = abs((a+math.pi/2+math.pi) % (2*math.pi)-math.pi); s = math.exp(-(q/.40)**2); side = math.exp(-((q-.62)/.26)**2); wob = .035*math.sin(3*a+ph[0])+.022*math.sin(5*a+ph[1])+.012*math.sin(11*a+ph[2])
        for i, (r, z) in enumerate(prof): u = clamp((r-1.6)/1.7); rr = r*(1+.27*s*u**1.3-.085*side*u+wob*u); zz = z-.16*s*u*u*(z > 1.)+.05*math.sin(2*a+ph[3])*u+.018*math.sin(z*21+a*.7); V.append((rr*math.cos(a), rr*math.sin(a), zz)); inn = i > m*.52; W_.append(clamp((.9 if inn else 0)*(1 if z < 2.0 else .55)+s*.8*(z > 1.2)*(not inn))); S_.append(s*clamp((z-1.7)/.6)*(.95 if q < .3 else .5))
    o = mesh_obj('fine', V, [(k*m+i, ((k+1) % seg)*m+i, ((k+1) % seg)*m+i+1, k*m+i+1) for k in range(seg) for i in range(m-1)], clay(), True)
    for nm, v in (('wet', W_), ('soot', S_)): o.data.attributes.new(nm, 'FLOAT', 'POINT').data.foreach_set('value', np.array(v, np.float32))
    oil = principled('w-oil', '#8A4E0A', rough=.012, spec=.6, coat=1., coat_rough=.01); n = 200; rr = [(1.0, 2.02), (.985, 2.04), (.95, 2.00), (.9, 1.98), (0, 1.98)]; VV = []
    for f_, z in rr:
        for k in range(n): a = 2*math.pi*k/n; q = abs((a+math.pi/2+math.pi) % (2*math.pi)-math.pi); s = math.exp(-(q/.40)**2); R = 2.93*(1+.22*s)*f_; VV.append((R*math.cos(a), R*math.sin(a), z+.03))
    oi = mesh_obj('oil', VV, [(i*n+k, i*n+(k+1) % n, (i+1)*n+(k+1) % n, (i+1)*n+k) for i in range(4) for k in range(n)], oil, True); W = bez((.5, 1.7, 1.93), (-.2, .5, 2.02), (.12, -1.0, 2.04), (0, -2.5, 2.20), (0, -3.5, 2.50), (0, -3.95, 2.78), n=22); u = np.linspace(0, 1, len(W)); T_ = np.gradient(W, axis=0); T_ /= np.linalg.norm(T_, axis=1)[:, None]; A_ = np.cross(T_, [0, 0, 1.]); A_ /= np.linalg.norm(A_, axis=1)[:, None]; B_ = np.cross(T_, A_); k = int(len(W)*.88); parts = [o, oi]
    for j in range(3): t = u*44+j*2.094; Q = W+(A_*np.cos(t)[:, None]+B_*np.sin(t)[:, None])*.115; parts += [vtube('w', Q[:k+1], np.full(k+1, .135), cotton(), 12, 2), vtube('wb', Q[k:], np.linspace(.13, .085, len(Q)-k), char_mat(), 10, 3)]
    for i in range(26): t = int(g.integers(4, k)); d = g.normal(0, 1, 3); d /= np.linalg.norm(d); p = W[t]; parts.append(tube('fluff', bez(p+d*.2, p+d*.34+g.normal(0, .06, 3), p+d*.50+g.normal(0, .14, 3), n=5), .007, cotton(), 5, 1))
    return parts
LIP = Vector((0, -3.98, 2.72))

"""The hall. 176-220: the blue comes flying, pulls itself taut in a steel frame six metres wide, loops snap round the tube. 319-330: the white one is hoisted. 330-440: there it hangs, the same words in "the nice one"; a phone on a flight case. 440-484: the old one drops in front of it.
484-682: round behind the frame. There stands the store: thousands of rolls, their ends are the mark."""
from ten.kit import *
from ten.twoam import art
from ten.twoam.cloth import OUT, W_, H_, IN, FOOT
from remember.things import grid
A, HO, NI, OL, ST = (START[k] for k in ('h02_frame', 'h09_hoist', 'h10_nice', 'h11_old', 'h12_store')); BOUNCES = (4, 2)
FALLS = OL; HIT = OL+6; RING = 352; BEHIND = START['h13_round']                                             # the old one lets go, is down; the phone rings; from here the lens is behind the frame
SYL = (363, 389, 393, 397, 401, 406, 412)
BACK = 760.; STORE = 1150.                                                                      # the blue wall of the hall; the store stands where it was, further off
R, PIT = 5.0, 10.4; NX_, NZ_ = 92, 172; ZC = 640.; MW = 610.                                 # radius of a roll, distance of two; how many; height of the middle of the mark, its width
def slow(f):
    """The mark stands one bar longer: from 580 its scene runs slower, at 662 it is on its old way again, 44 frames later."""
    if f <= 580: return float(f)
    if f >= 662: return f-44.
    u = (f-580)/82.; return 580+82*.35*(u**3-2*u*u+u)+38*(3*u*u-2*u**3)+82*(u**3-u*u)
def level(f): return clamp(max([math.exp(-max(f-s, 0)/2.4) for s in SYL if f >= s-.4] or [0]))
def cloth(name, pic, ground, ink, light=.0):
    """Printed backdrop cloth: a fine weave, a satin breath, the print in one colour."""
    m, k = fresh(name, ground, rough=.62, spec=.22, sheen=.18, sheen_tint='#FFFFFF')
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; t = N('ShaderNodeTexImage'); t.image = bpy.data.images.load(OUT+pic); t.image.colorspace_settings.name = 'Non-Color'; t.extension = 'CLIP'; t.interpolation = 'Cubic'; uv = N('ShaderNodeUVMap').outputs[0]; K_(uv, t.inputs[0]); sp = N('ShaderNodeSeparateXYZ'); K_(uv, sp.inputs[0]); q = mapping(uv, (W_, H_, 1)); n = noise(q, .05, 5, .6); f = noise(q, 1.6, 3, .6); K_(mix_(t.outputs[0], ground, ink), b.inputs['Base Color']); K_(bump(M('ADD', M('MULTIPLY', n, 1.), M('MULTIPLY', f, .05)), .30, 2.2), b.inputs['Normal'])
    nt = m.node_tree; o = next(n_ for n_ in nt.nodes if n_.type == 'OUTPUT_MATERIAL'); tr, mx = N('ShaderNodeBsdfTranslucent'), N('ShaderNodeMixShader'); K_(mix_(t.outputs[0], ground, ink), tr.inputs[0]); mx.inputs[0].default_value = .22; K_(b.outputs[0], mx.inputs[1]); K_(tr.outputs[0], mx.inputs[2]); K_(mx.outputs[0], o.inputs['Surface']); return m
def sheet(name, S, UV, n, mat, FR, vis=None):
    o = mesh_obj(name, S[0].reshape(-1, 3), [tuple(q) for q in grid(*n)[:, ::-1]], mat); uvs(o, UV.reshape(-1, 2))
    if len(FR) > 1: shape_anim(o, FR, [s.reshape(-1, 3) for s in S])
    s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .3; s.offset = 0
    if vis is not None: bake_vis(o, FR, vis)
    return o
def steel():
    """The frame: square to the world, round tube, feet with braces, joints with bolts."""
    st = alu('h-steel', '#D5DAE4', .24); a, z0, z1 = W_/2+IN, FOOT-IN, FOOT+H_+IN; P = []
    for p, q, r in (((-a, 0, 0), (-a, 0, z1), 2.6), ((a, 0, 0), (a, 0, z1), 2.6), ((-a, 0, z0), (a, 0, z0), 2.6), ((-a, 0, z1), (a, 0, z1), 2.6)): P.append((*tube_part(p, q, r, 32), 0))
    for sx in (-1, 1):
        for q in ((sx*a, 130, 0), (sx*a, -90, 0)): P.append((*tube_part((sx*a, 0, 2.6), (q[0], q[1], 2.6), 2.6, 28), 0))
        P.append((*tube_part((sx*a, 120, 3), (sx*a, 0, 210), 2.0, 24), 0)); P += [(*ball_part((sx*a, 0, z), 4.1, (1, 1, 1), 12, 20), 0) for z in (z0, z1)]
        for z in (z0, z1): P.append((*tube_part((sx*a, 0, z-9), (sx*a, 0, z+9), 3.5, 32), 0)); P.append((*tube_part((sx*(a-9), 0, z), (sx*(a+2), 0, z), 3.5, 32), 0))
    merged('frame', P, [st]); rg = coat('h-foot', '#1C55EE', .5, .05); [rbox('pad', 16, 16, 2, .6, rg, loc=(sx*a, y, 1)) for sx in (-1, 1) for y in (130, -90)]
def loops(D, FR, t_of, name='loops', y0=0., vis=None):
    """Elastic loops with a ball, from an eyelet in the hem round the tube. Each one stretches, then snaps."""
    n = D['n']; S = D['P']; P_ = [tuple(q) for q in D['loops']]; att = D['att']; wh = principled('h-elastic', '#FFFFFF', rough=.5); br = brass('n-brass', '#E0AE55', .2); a, z0, z1 = W_/2+IN, FOOT-IN, FOOT+H_+IN; V0 = None; F = []; MI = []; fr = []
    for f in FR:
        V = []; F = []; MI = []; t = t_of(f); s = S[int(clamp(t, 0, len(S)-1))]; b0 = 0
        for (i, j), at_ in zip(P_, att):
            p = np.array(s[i, j], float); p[1] += y0; e = np.array([p[0], y0, p[2]]); top = i == n[0]-1; bot = i == 0; lf = j == 0; q = np.array([p[0] if (top or bot) and not (lf or j == n[1]-1) else (-a if lf else a), y0, z1 if top else z0 if bot else p[2]]); u = 1. if at_ <= 0 else back(ramp(t, at_-1.5, at_+1.5), 2.6); d = q-p; L_ = np.linalg.norm(d)+1e-6; d /= L_; sd = np.cross(d, [0, 1, 0]); tip = p+d*(L_+3.4)*max(u, .02)
            for sg in (-1, 1): v, f_ = tube_part(p+sd*.8*sg, tip+sd*2.2*sg+np.array([0, 2.9*sg, 0]), .38, 8); V.append(v); F += [tuple(x+b0 for x in q_) for q_ in f_]; MI += [0]*len(f_); b0 += len(v)
            v, f_ = ball_part(tip+d*.6+np.array([0, -3.2, 0]), 2.0, (1, 1, 1), 8, 12); V.append(v); F += [tuple(x+b0 for x in q_) for q_ in f_]; MI += [1]*len(f_); b0 += len(v); v, f_ = ball_part(p, 1.9, (1, .35, 1), 6, 14); V.append(v); F += [tuple(x+b0 for x in q_) for q_ in f_]; MI += [2]*len(f_); b0 += len(v)
        fr.append(np.vstack(V))
    o = mesh_obj(name, fr[0], F, [wh, coat('n-blue', '#1C55EE', .3, .03), br]); o.data.polygons.foreach_set('material_index', MI)
    if len(FR) > 1: shape_anim(o, FR, fr)
    if vis is not None: bake_vis(o, FR, vis)
def flat(f, amp=1., seed=0.):
    """The taut cloth, breathing."""
    D = FLY; X, Z = D['uv'][..., 0]*W_-W_/2, D['uv'][..., 1]*H_; ed = np.minimum(1, np.minimum(np.minimum(X+W_/2, W_/2-X), np.minimum(Z, H_-Z))/70.); s = np.array(D['P'][-1], float); s[..., 1] = amp*ed*(3.2*np.sin(X/140.+f*.06+seed)*np.sin(Z/170.+f*.045)); sc = 5.; lx = np.abs(((X+W_/2)/45.6+.5) % 1-.5)*2; lz = np.abs((Z/45.8+.5) % 1-.5)*2; s[..., 2] += sc*(lx**2)*(np.exp(-Z/9.)-np.exp(-(H_-Z)/9.)); s[..., 0] += sc*(lz**2)*(np.exp(-(X+W_/2)/9.)-np.exp(-(W_/2-X)/9.)); return s
def drop(f, d0, d1, y, wave=1.):
    """A cloth that unrolls downwards between d0 and d1 (frames), hits its end and swings. Returns the points and the middle and radius of what is still rolled."""
    D = FLY; X, Z = D['uv'][..., 0]*W_-W_/2, D['uv'][..., 1]*H_; top = FOOT+H_+34.; dep = H_-Z; u = ramp(f, d0, d1)**1.7; end = H_*u; rr = 3.4+9.*math.sqrt(max(0, 1-u)); s = np.stack([X, np.full_like(X, y), top-dep], -1); zc = top-end; o = dep > end; a = (dep-end)/rr; s[..., 1] = np.where(o, y-rr+rr*np.cos(a), s[..., 1]); s[..., 2] = np.where(o, zc-rr*np.sin(a), s[..., 2]); t = f-d1
    if t > 0:
        q = dep/H_; s[..., 1] += wave*(-46.*np.exp(-t/9.)*math.sin(t*.40)*q**1.4 + 15*np.exp(-t/8.)*np.sin(q*9.-t*1.25+X/210.)*q*min(1, t/2.) + 1.2*np.sin(X/90.+f*.05)*q); s[..., 2] += 11.*math.exp(-t/2.4)*abs(math.sin(t*.9))*q
    elif t > -14: s[..., 1] += 9*np.sin(dep/60.-f*1.3)*np.minimum(1, dep/200.)*(~o)
    return s, (zc, rr)
def hall(FR, behind):
    fl, k = fresh('h-floor', '#DCE4F4', rough=.30, spec=.4); b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeNewGeometry').outputs['Position']; n = noise(P, .010, 6, .6); K_(mix_(rng(n, .35, .7, 0, 1, True), '#C6D2EC', '#EEF2FA'), b.inputs['Base Color']); K_(rng(n, .35, .65, .20, .42), b.inputs['Roughness']); mesh_obj('floor', [(-3000, -4000, 0), (3000, -4000, 0), (3000, 3000, 0), (-3000, 3000, 0)], [(0, 1, 2, 3)], fl, False)
    if not behind:
        w = paper('h-wall', '#1638B0', '#112E98', scale=.06); mesh_obj('wall', [(-2600, BACK, 0), (2600, BACK, 0), (2600, BACK, 1900), (-2600, BACK, 1900)], [(0, 1, 2, 3)], w, False); wh = coat('h-pipe', '#E9EFFB', .4, .05); rbox('skirt', 5200, 6, 26, 1., wh, loc=(0, BACK-3, 13))
        for x in (-560, 560): rbox('col', 46, 46, 1900, 4, wh, loc=(x, BACK-20, 950))
    # above: two chain hoists on a beam
    wh = coat('h-pipe', '#E9EFFB', .4, .05); rbox('beam', 1700, 20, 34, 3, wh, loc=(0, -30, FOOT+H_+190)); [(rbox('hoist', 26, 24, 40, 5, coat('n-blue', '#1C55EE', .3, .03), loc=(x, -30, FOOT+H_+150)), tube('chain', [(x, -30, FOOT+H_+130), (x, -30, FOOT+H_+36)], 1.0, alu('h-steel'), 10, 2)) for x in (-250, 250)]
def case(FR):
    """A blue flight case in front, and on it the phone."""
    root = empty('case', (2., -762., 0)); bl = coat('h-case', '#1C55EE', .42, .06); al = alu('h-steel', '#D5DAE4', .24); H = 138.; rbox('box', 70, 50, H-14, 1., bl, loc=(0, 0, 14+(H-14)/2), parent=root)
    for x in (-35, 35):
        for y in (-25, 25): rbox('edge', 2.6, 2.6, H-13, .5, al, loc=(x, y, 14+(H-14)/2), parent=root); ball('cor', 3.4, al, (x, y, H-1.), 24, root); turned_('w', [(0, -2), (6, -2), (6, 2), (0, 2)], principled('h-tyre', '#12183F', rough=.5), 40, root, (x*.8, y*.75, 6), 'x')
    for y in (-25, 25): rbox('e', 71, 2.6, 2.6, .5, al, loc=(0, y, H), parent=root)
    for x in (-35, 35): rbox('e', 2.6, 51, 2.6, .5, al, loc=(x, 0, H), parent=root)
    pr, mt = phone(OUT+'late-call00.png', k=1.5); M = []
    for f in FR: bz = max(smooth(ramp(f, a, a+1))*(1-smooth(ramp(f, a+5, a+6))) for a in (RING-1, RING+6)); lv = level(f); q = math.sin(f*2.9)*bz+.8*lv*math.sin(f*2.4); M.append(Matrix.Translation((2.+.35*q, -782., H+1.2+abs(q)*.12)) @ Matrix.Rotation(math.radians(-6+1.4*q), 4, 'Z') @ Matrix.Rotation(math.radians(24), 4, 'X') @ Matrix.Translation((0, 7.7, 0)))
    bake(pr, FR, M); rest_ = rbox('rest', 9, 2.4, 5.6, .5, al, loc=(1.6, -12., H+2.6), parent=root); tex = mt.node_tree.nodes[mt['tex']]; em = nodes(mt).inputs['Emission Strength']; im = {}
    def each(f):
        em.default_value = 0. if f < RING else 1.6; n = 'late-talk%d' % int(round(8*level(f)*(.7+.3*abs(math.sin(f*2.))))) if f >= SYL[0]-3 else 'late-call%02d' % (f % 18)
        if n not in im: im[n] = bpy.data.images.load(OUT+n+'.png')
        tex.image = im[n]
    return each, root
# ------------------------------------------------ the store
def picture_of_mark():
    """Which roll is what: 0 indigo, 1 white (strokes), 2 blue (dots). Rows are set into each other like pipes."""
    from PIL import Image, ImageDraw
    k = 3; im = Image.new('L', (1000*k, 1700*k), 0); d = ImageDraw.Draw(im); W0 = lambda p: ((p[0]+500)*k, (650-p[1])*k)
    for V, F, kind in flat_mark(MW):
        for q in F: d.polygon([W0(V[i]) for i in q], fill=1 if kind == 'stroke' else 2)
    a = np.asarray(im); out = []
    for j in range(NZ_):
        for i in range(NX_): x = (i-(NX_-1)/2+.5*(j % 2)-.25)*PIT; z = R+2+j*PIT*.866; u, v = W0((x, z-ZC)); c = a[int(clamp(v, 0, 1699*k)), int(clamp(u, 0, 1000*k-1))] if abs(z-ZC) < 600 else 0; out.append((x, z, int(c)))
    return out
MASK = OUT+'mark.png'; MASK_W, MASK_H = 660., 280.                                             # the exact mark in the wall's coordinates, cm
def mask_file():
    from PIL import Image, ImageDraw
    if os.path.exists(MASK): return
    k = 16; im = Image.new('RGB', (int(MASK_W*k), int(MASK_H*k))); d = ImageDraw.Draw(im)
    for V, F, kind in flat_mark(MW):
        for q in F: d.polygon([((V[i][0]+MASK_W/2)*k, (MASK_H/2-V[i][1])*k) for i in q], fill=(255, 0, 0) if kind == 'stroke' else (0, 255, 0))
    im.resize((int(MASK_W*k/2), int(MASK_H*k/2)), Image.LANCZOS).save(MASK+'.%d.png' % os.getpid()); os.replace(MASK+'.%d.png' % os.getpid(), MASK)
def painted(m, k, col, white, dot, FR):
    """The mark lies over all ends like paint: strokes white, dots blue, sharp across the rolls. It is there from SHOW on."""
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; mask_file(); P = N('ShaderNodeSeparateXYZ'); K_(N('ShaderNodeNewGeometry').outputs['Position'], P.inputs[0]); c = N('ShaderNodeCombineXYZ'); K_(M('ADD', M('DIVIDE', P.outputs[0], MASK_W), .5), c.inputs[0]); K_(M('ADD', M('DIVIDE', M('SUBTRACT', P.outputs[2], ZC), MASK_H), .5), c.inputs[1]); t = N('ShaderNodeTexImage'); t.image = bpy.data.images.load(MASK, check_existing=True); t.image.colorspace_settings.name = 'Non-Color'; t.extension = 'CLIP'; K_(c.outputs[0], t.inputs[0]); s = N('ShaderNodeSeparateColor'); K_(t.outputs[0], s.inputs[0]); v = N('ShaderNodeValue'); v.name = 'ON'; bake_value(m.node_tree, 'nodes["ON"].outputs[0].default_value', FR, [float(f >= SHOW) for f in FR]); K_(mix_(M('MULTIPLY', s.outputs[1], v.outputs[0]), mix_(M('MULTIPLY', s.outputs[0], v.outputs[0]), col, white), dot), b.inputs['Base Color']); return m
def roll_end(name, base, dark, line, FR):
    """The end of a wound roll: fine rings, a paper core."""
    m, k = fresh(name, base, rough=.6, spec=.2); b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; uv = N('ShaderNodeUVMap').outputs[0]; sp = N('ShaderNodeSeparateXYZ'); K_(uv, sp.inputs[0]); r = sp.outputs[0]; w = M('SINE', M('ADD', M('MULTIPLY', r, 26.), M('MULTIPLY', noise(N('ShaderNodeTexCoord').outputs['Object'], .25, 2, .5), 6.))); g_ = M('MULTIPLY', rng(w, .2, 1., 0, 1, True), line); painted(m, k, mix_(g_, base, dark), mix_(g_, '#FBFCFF', '#D3DDF2'), mix_(g_, '#4F8BFF', '#3B78F2'), FR); K_(bump(w, .35, .08), b.inputs['Normal']); return m
WHITE_END = None
def labels_():
    """The small labels: (text, x offset, size)."""
    return ('v1', 'v2', 'v2b', 'final', 'final 2', 'final final', 'v7', 'logo bigger', 'v3', 'the nice one', 'v12', 'v4', 'really final', 'v5', 'blue', 'bluer')
def store(FR):
    global WHITE_END; Q = picture_of_mark(); g = np.random.default_rng(8); seg = 28; a = np.arange(seg)/seg*2*math.pi; prof = [(0, .35, .0), (1.15, .35, 1.15), (1.16, -.30, 1.2), (1.75, -.30, 1.7), (1.8, 0, 1.8), (R-.12, 0, R-.12), (R, .14, R), (R, 26., R)]                          # core, its edge, the wound face
    unit = np.array([(r*math.cos(t), y, r*math.sin(t)) for r, y, _ in prof for t in a]); ur = np.repeat([p[2] for p in prof], seg); quad = np.array([(i*seg+j, i*seg+(j+1) % seg, (i+1)*seg+(j+1) % seg, (i+1)*seg+j) for i in range(len(prof)-1) for j in range(seg)]); end = roll_end('s-indigo', '#150F8E', '#0C0758', .8, FR); ck = fresh('s-core', '#0D0850', rough=.7); core = painted(ck[0], ck[1], '#0D0850', '#E3E9F7', '#2F6CF0', FR)
    for c in (0, 1, 2):
        P = [(x, z) for x, z, k in Q if k == c]; n = len(P); yo = g.normal(0, .55, n).clip(-1.4, 1.4); V = (unit[None]+np.stack([[p[0] for p in P], yo, [p[1] for p in P]], 1)[:, None]).reshape(-1, 3); F = (quad[None]+(np.arange(n)*len(unit))[:, None, None]).reshape(-1, 4); me = bpy.data.meshes.new('rolls'); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel().astype(np.int32)); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 4, dtype=np.int32)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); me.materials.append(end); me.materials.append(core); mi = np.where((np.arange(len(F)) % len(quad)) < seg*3, 1, 0); me.polygons.foreach_set('material_index', mi.astype(np.int32)); o = link(bpy.data.objects.new('rolls%d' % c, me)); o.location = (0, STORE, 0); uvs(o, np.c_[np.tile(ur, n), np.zeros(n*len(unit))])
        if c == 1: WHITE_END = min(P, key=lambda p: (p[0]-DIVE[0])**2+(p[1]-DIVE[1])**2)
    # labels on the ends, near where the lens comes by
    lk = fresh('s-label', '#2A28C4', rough=.6, spec=.2); pl = pb = painted(lk[0], lk[1], '#2A28C4', '#E6ECFA', '#6F9FFF', FR); ik = principled('n-ink', '#1B0850', rough=.6); w_ = principled('n-w', '#FFFFFF', rough=.6); T = labels_(); near = sorted([q for q in Q if q[2] == 0], key=lambda q: (q[0]-CLOSE[0])**2*.9+(q[1]-CLOSE[1])**2)[:190]
    first = {(0, 0): 'final', (1, 0): 'final 2', (-1, 0): 'v1', (0, 1): 'the nice one', (0, -1): 'v2'}
    for i, (x, z, c) in enumerate(near):
        dx, dz = round((x-near[0][0])/PIT), round((z-near[0][1])/(PIT*.866)); s = first.get((dx, dz)) or T[int(hash1(i, 5)*len(T))]; ro = (hash1(i, 2)-.5)*.16; e = empty('l', (x, STORE-1.75, z-2.6*0)); e.rotation_euler = (math.pi/2, ro, 0); wd = min(8.6, 1.5+advance(s, 1.9/TYPE_K, 'AnekLatin-ExpandedSemiBold')); two = len(s) > 8; s2 = s.rsplit(' ', 1)[0]+'\n'+s.rsplit(' ', 1)[1] if two and ' ' in s else s; wd = min(8.4, 1.4+max(advance(q, 1.9/TYPE_K, 'AnekLatin-ExpandedSemiBold') for q in s2.split('\n'))); rbox('tag', wd, 5.0 if two else 2.9, .10, .04, pb if c == 1 else pl, loc=(0, 0, 0), parent=e); s = s2; sz = 1.9 if wd < 8.4 else 1.9*7.2/max(advance(q, 1.9/TYPE_K, 'AnekLatin-ExpandedSemiBold') for q in s2.split('\n')); t = text(s, sz/TYPE_K, ik if c == 1 else w_, (0, .08, .062), (0, 0, 0), 'AnekLatin-ExpandedSemiBold', 0., 'CENTER', e); bake_vis(t, FR, [f < 545 for f in FR])
    tag = [((x, z), c) for x, z, c in Q if (x, z) not in {(q[0], q[1]) for q in near}]
    if True:
        L_ = [q for q, c in tag if abs(q[0]-WHITE_END[0])+abs(q[1]-WHITE_END[1]) > 1]; mesh_obj('tags', [(x+a, STORE-1.7, z+b) for x, z in L_ for a, b in ((-2.6-hash1(x, z)*1.2, -1.4), (2.6+hash1(x, z)*1.2, -1.4), (2.6+hash1(x, z)*1.2, 1.4), (-2.6-hash1(x, z)*1.2, 1.4))], [(4*i, 4*i+1, 4*i+2, 4*i+3) for i in range(len(L_))], pl, False)
    from ten.twoam import n01_night as nt; mm = bpy.data.materials.new('s-moon'); nt.moon(); o = next(q for q in bpy.data.objects if q.name.startswith('moon')); bpy.data.objects.remove(next(q for q in bpy.data.objects if q.name.startswith('sky'))); o.parent = None; o.rotation_mode = 'XYZ'; o.rotation_euler = (math.pi/2, 0, 0); o.scale = ((R-.05)/nt.RM,)*3; o.location = (WHITE_END[0], STORE-2.4, WHITE_END[1]); bake_vis(o, FR, [slow(f) >= 612 for f in FR]); e_ = next(q for q in o.data.materials[0].node_tree.nodes if q.type == 'EMISSION'); bake_value(o.data.materials[0].node_tree, e_.inputs[1].path_from_id('default_value'), FR, [.8+2.6*smooth(ramp(slow(f), 622, 637)) for f in FR])
    mesh_obj('backing', [(-2600, STORE+27, 0), (2600, STORE+27, 0), (2600, STORE+27, 2400), (-2600, STORE+27, 2400)], [(0, 1, 2, 3)], paper('h-wall2', '#1638B0', '#112E98', scale=.06), False); al = alu('h-steel', '#D5DAE4', .24)
    for sx in (-1, 1): rbox('post', 10, 40, 1580, 1., al, loc=(sx*(NX_*PIT/2+9), STORE+12, 790))
CLOSE = (-238., 330.); DIVE = (92., 676.)
FLY = None; SHOW = 521
def build(F):
    global FLY; FR = list(F); mid = FR[len(FR)//2]; behind = mid >= BEHIND; FLY = np.load(OUT+'flight.npz'); cam = begin(30); s_ = daylight(az=226, el=33, power=5.0, hex_='#FFE9CC', sky_hex='#7FA8FF', sky=.55, angle=.5) if not behind else daylight(az=218, el=33, power=4.6, hex_='#FFEBD2', sky_hex='#7FA8FF', sky=.60, angle=.5)
    gobo(s_, (0, 0, 420) if not behind else (0, STORE, 640), 900., (3, 5), (240., 250.), 13., 40, 5, 160, (30, 10), 3200.); hall(FR, behind); steel(); old = cloth('h-old', 'old.png', '#1C55EE', '#FFFFFF'); new = cloth('h-new', 'nice.png', '#FBFCFF', '#1C55EE'); UV = FLY['uv']; n = FLY['n']; ea = None
    if mid < HO:                                                                             # it flies in
        t = lambda f: f-A+3; S = [FLY['P'][int(clamp(t(f), 0, len(FLY['P'])-1))].astype(float) for f in FR]; still = flat(0); S = [mix_a(s, still, smooth(ramp(t(f), 22, 46))) for s, f in zip(S, FR)]; sheet('old', S, UV, n, old, FR); loops(FLY, FR, t, vis=[t(f) > 6 for f in FR])
    elif mid < NI:                                                                           # the white one goes up
        lift = lambda f: 1-out3(ramp(f, HO-3, NI+1)); S = []
        for f in FR: s = flat(f, 1.); u = lift(f); s[..., 2] -= 620*u; s[..., 1] += -26*u*np.sin(UV[..., 1]*7+f*.9)-30*u; S.append(s)
        sheet('new', S, UV, n, new, FR); [rbox('bar', W_+20, 4, 5, 1, alu('h-steel', '#D5DAE4', .24), loc=(0, 0, 0)) for _ in ()]
    else:
        sheet('new', [flat(f, .8, 1.) for f in FR], UV, n, new, FR); FL = dict(FLY); loops(FL, FR, lambda f: 55)
        if mid < BEHIND: ea, _ = case(FR)
        if FR[-1] >= FALLS-6:
            S, G = [], []
            for f in FR: s, (z, r) = drop(max(f, FALLS-3), FALLS-1, HIT, -26.); S.append(s); G.append(Matrix.Translation((0, -26.-(0 if f > HIT else r)+(s[0, 0, 1]+26. if f > HIT else 0), z if f < HIT else s[0, 0, 2])))
            sheet('old', S, UV, n, old, FR, [f >= FALLS-1 for f in FR]); al = alu('h-steel', '#D5DAE4', .24); b_ = turned_('low', [(0, -W_/2-7), (2.3, -W_/2-7), (2.3, W_/2+7), (0, W_/2+7)], al, 32, None, (0, 0, 0), 'x'); q = empty('lb'); b_.parent = q; bake(q, FR, G); bake_vis(b_, FR, [f >= FALLS-1 for f in FR]); tp = turned_('top', [(0, -W_/2-7), (2.6, -W_/2-7), (2.6, W_/2+7), (0, W_/2+7)], al, 32, None, (0, -26., FOOT+H_+34.), 'x'); bake_vis(tp, FR, [f >= FALLS-1 for f in FR])
    if behind:
        store(FR)
        for o in bpy.data.objects:
            if o.name.startswith(('new', 'old', 'frame', 'loops', 'beam', 'low', 'top')): o.visible_shadow = False
    f1 = area('front', (-700, -1300, 700), (0, 0, 380), 700, 1.5e7, '#DCE8FF'); f1.visible_glossy = False
    if behind: f2 = area('st', (500, 100, 900), (0, STORE, 620), 500, 1.3e7, '#E6EEFF'); f2.visible_glossy = False
    mid_ = FOOT+H_/2
    C1 = path_cam([(-2, (60, -880, 420), (0, -300, 640), 12., 24, 11.), (4, (50, -960, 340), (0, -200, 560), 9., 24, 11.), (12, (10, -1010, 200), (0, 0, 420), 4., 24, 11.), (22, (-60, -1000, 190), (0, 0, 335), -3., 25, 11.), (32, (-90, -960, 200), (0, 0, 318), -1., 26, 11.), (47, (-50, -890, 215), (0, 0, 318), 0., 26, 11.)])
    C2 = path_cam([(-2, (-330, -420, 60), (-60, 0, 180), -14., 22, 11.), (5, (-280, -560, 330), (-20, 0, 360), -8., 23, 11.), (13, (-100, -960, 300), (0, 0, 340), -1., 24, 11.)])
    C3 = path_cam([(-2, (30, -1150, 330), (0, 0, 335), 0., 26, 16., (0, 0, 380)), (12, (22, -1050, 280), (0, 0, 325), 0., 26, 16., (0, 0, 380)), (25, (14, -885, 178), (0, 0, 302), 0., 26, 16., (0, -250, 300)), (60, (6, -874, 164), (0, 0, 298), 0., 26, 16., (0, -350, 300)), (108, (2, -842, 160), (0, 0, 296), 0., 26, 16., (0, -350, 300)), (116, (0, -850, 163), (0, 0, 300), 0., 26, 16., (0, -200, 300)), (150, (-20, -900, 200), (0, 0, 330), -1., 26, 10., (0, -26, 330)), (157, (-90, -900, 220), (-60, 0, 340), -3., 25, 11., (0, -26, 330)), (161, (-330, -640, 260), (-210, 0, 340), -7., 23, 11., (-250, 0, 330)), (164.5, (-470, -300, 300), (-330, 0, 350), -9., 22, 14., (-310, 0, 330)), (168, (-520, 40, 330), (-470, STORE, 230), -8., 44, 20., (-470, STORE, 230)), (174, (-400, 640, 325), (-330, STORE, 300), -6., 40, 16., (-330, STORE, 300)), (181, (-262, STORE-90, 328), (-242, STORE, 329), -4., 30, 14., (-242, STORE, 329)), (197, (-236, STORE-47, 331), (-234, STORE, 331), 1., 29, 14., (-234, STORE, 331)), (207, (-150, STORE-330, 420), (-130, STORE, 430), 2., 25, 14., (-130, STORE, 430)), (222, (-6, STORE-940, 560), (0, STORE, 566), 0., 24, 14., (0, STORE, 566)), (250, (0, STORE-1010, 556), (0, STORE, 556), 0., 24, 14., (0, STORE, 556)), (288, (8, STORE-930, 560), (2, STORE, 562), 0., 24, 14., (0, STORE, 562)), (298, (74, STORE-430, 655), (78, STORE, 660), 2., 26, 14., (80, STORE, 660)), (304, (DIVE[0], STORE-110, DIVE[1]), (DIVE[0], STORE, DIVE[1]), 1., 29, 16., (DIVE[0], STORE, DIVE[1])), (308., (DIVE[0], STORE-15.2, DIVE[1]), (DIVE[0], STORE, DIVE[1]), 0., 30, 22., (DIVE[0], STORE-2.4, DIVE[1]))])
    def fn(f):
        if f < HO-4 or mid < HO: return C1(f-A)
        if mid < NI: return C2(f-HO)
        k = C3(slow(f)-NI)
        if behind and WHITE_END: e = smooth(ramp(slow(f), 614, 632)); d = Vector((WHITE_END[0]-DIVE[0], 0, WHITE_END[1]-DIVE[1]))*e; k['loc'] = tuple(Vector(k['loc'])+d); k['at'] = tuple(Vector(k['at'])+d)
        return k
    global WHERE; WHERE = {} if ea is None else dict(phone=(bpy.data.objects['phone'], (0, 0, .8)), top=(bpy.data.objects['phone'], (0, 8.6, .8)), low=(bpy.data.objects['phone'], (0, -8.6, .8)), left=(bpy.data.objects['phone'], (-4.6, 0, .8)), right=(bpy.data.objects['phone'], (4.6, 0, .8)))
    Cam(cam, fn, FR); return ea, lambda f: dict(bloom=.08+.10*math.exp(-max(f-NI, 0)/20.)*(f >= NI), vig=.14, contrast=1.07, sat=1.02, ev=.22*(f >= BEHIND)-1.1*smooth(ramp(slow(f), 622, 638)))
def mix_a(a, b, u): return a*(1-u)+b*u

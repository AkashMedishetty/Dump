"""The venue, at real scale (1 unit = 1 m): moving-head lamps with a working iris, haze beams, truss, wet stage floor, drape, crowd."""
from .core import *

def nolight(m):
    """Emissive surface that is seen, not used as a light source. Keeps the render clean."""
    try: m.cycles.emission_sampling = 'NONE'
    except Exception: pass
    return m

def inst(src, loc=(0, 0, 0), rot=(0, 0, 0), scale=1., parent=None):
    o = bpy.data.objects.new(src.name, src.data); o.location = loc; o.rotation_euler = rot; o.scale = (scale,)*3 if np.isscalar(scale) else scale
    return link(o, parent)

def join(objs, name):
    """Bake several objects into one mesh (materials kept), so a prop can be instanced cheaply."""
    dg = bpy.context.evaluated_depsgraph_get(); V = []; F = []; MI = []; SM = []; mats = []
    for o in objs:
        bpy.context.view_layer.update(); e = o.evaluated_get(dg) if o.type != 'MESH' else o; me = e.to_mesh() if o.type != 'MESH' else o.data; M = o.matrix_world; b = len(V)
        V += [tuple(M @ v.co) for v in me.vertices]; idx = []
        for mt in me.materials:
            if mt not in mats: mats.append(mt)
            idx.append(mats.index(mt))
        for p in me.polygons: F.append([b+i for i in p.vertices]); MI.append(idx[p.material_index] if idx else 0); SM.append(p.use_smooth)
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update()
    for mt in mats: me.materials.append(mt)
    me.polygons.foreach_set('material_index', MI); me.polygons.foreach_set('use_smooth', SM)
    for o in objs: bpy.data.objects.remove(o, do_unlink=True)
    return link(bpy.data.objects.new(name, me))

# ------------------------------------------------------------------ iris diaphragm
class Iris:
    """Real leaf geometry: N crescent blades pivoting on a ring. set(a) closes them to an opening of radius a*R."""
    def __init__(s, R, mat, n=16, parent=None, z=0.):
        s.R, s.n = R, n; s.piv = 1.0; s.rb = .98; s.w = .52; s.span = math.radians(172); s.root = empty('iris', (0, 0, z), parent); s.b = []
        V = []; F = []; m = 44
        for i in range(m+1):
            t = i/m; a = -t*s.span; w = s.w*(.55+.45*math.sin(math.pi*min(1, .12+t*.95))**.6)
            c, q = math.cos(a), math.sin(a); z0 = .11*(1-t)-.055
            for rr, dz in ((s.rb+w*.18, 0), (s.rb-w*.82, 0)):
                V.append(((rr*c-s.rb)*R, rr*q*R, z0*R)); V.append(((rr*c-s.rb)*R, rr*q*R, (z0-.010)*R))
        for i in range(m):
            k = i*4; F += [(k, k+4, k+6, k+2), (k+1, k+3, k+7, k+5), (k, k+1, k+5, k+4), (k+2, k+6, k+7, k+3)]
        F += [(0, 2, 3, 1), (m*4, m*4+1, m*4+3, m*4+2)]
        src = mesh_obj('blade', V, F, mat, smooth=False, parent=s.root); s.b = [src]
        for k in range(1, n): s.b.append(inst(src, parent=s.root))
        s.V2 = np.array([(v[0]/R, v[1]/R) for v in V[2::4]]); s._tab()
        s.set(.8)
    def _open(s, be):
        c, q = math.cos(be), math.sin(be); x = s.V2[:, 0]*c-s.V2[:, 1]*q+s.piv; y = s.V2[:, 0]*q+s.V2[:, 1]*c; return float(np.min(np.hypot(x, y)))
    def _tab(s): s.be = np.linspace(0, -1.25, 260); s.op = np.array([s._open(b) for b in s.be]); k = int(np.argmin(s.op)); s.be, s.op = s.be[:k+1], s.op[:k+1]
    def set(s, a):
        be = float(np.interp(-a, -s.op, s.be))
        for k, o in enumerate(s.b):
            t = 2*math.pi*k/s.n; o.location = (s.piv*s.R*math.cos(t), s.piv*s.R*math.sin(t), 0); o.rotation_euler = (0, 0, t+be)
        return be

# ------------------------------------------------------------------ haze beam
def beam_mat(name, hex_, power, length, r0, r1, core=1.7, noise=.75, nscale=.55, fall=1.15, hot=0.):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K = nt.nodes.new, nt.links.new
    def math_(op, a, b=None, clamp=False):
        n = N('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
        for i, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: K(v, n.inputs[i])
        return n.outputs[0]
    geo = N('ShaderNodeNewGeometry'); dot = N('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'; K(geo.outputs['Normal'], dot.inputs[0]); K(geo.outputs['Incoming'], dot.inputs[1])
    soft = math_('POWER', math_('ABSOLUTE', dot.outputs['Value']), core)
    tc = N('ShaderNodeTexCoord'); sp = N('ShaderNodeSeparateXYZ'); K(tc.outputs['Object'], sp.inputs[0]); u = math_('DIVIDE', sp.outputs[2], length, True)
    r = math_('ADD', math_('MULTIPLY', u, (r1-r0)/r0), 1.); fo = math_('POWER', r, -fall); tail = math_('POWER', math_('SUBTRACT', 1., u, True), .55)
    pos = N('ShaderNodeMapping'); pos.name = 'SMOKE'; K(geo.outputs['Position'], pos.inputs[0]); nz = N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = nscale; nz.inputs['Detail'].default_value = 4.5; nz.inputs['Roughness'].default_value = .58
    nz.inputs['Distortion'].default_value = .7; K(pos.outputs[0], nz.inputs['Vector'])
    mr = N('ShaderNodeMapRange'); mr.inputs[1].default_value = .32; mr.inputs[2].default_value = .72; mr.inputs[3].default_value = 1-noise; mr.inputs[4].default_value = 1+noise*.8; K(nz.outputs[0], mr.inputs[0])
    st = math_('MULTIPLY', math_('MULTIPLY', soft, fo), math_('MULTIPLY', tail, mr.outputs[0])); pw = N('ShaderNodeMath'); pw.operation = 'MULTIPLY'; pw.name = 'POWER'; pw.inputs[1].default_value = power; K(st, pw.inputs[0])
    e = N('ShaderNodeEmission'); e.inputs[0].default_value = (*lin(hex_), 1); K(pw.outputs[0], e.inputs[1])
    if hot:
        mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (*lin(hex_), 1); mx.inputs[7].default_value = (1, 1, 1, 1); K(math_('MULTIPLY', math_('POWER', fo, 2.2), hot, True), mx.inputs['Factor']); K(mx.outputs[2], e.inputs[0])
    t = N('ShaderNodeBsdfTransparent'); a = N('ShaderNodeAddShader'); K(t.outputs[0], a.inputs[0]); K(e.outputs[0], a.inputs[1]); o = N('ShaderNodeOutputMaterial'); K(a.outputs[0], o.inputs[0]); return nolight(m)

def beam(name, mat, r0, r1, length, parent=None, z0=0., seg=56):
    o = lathe(name, [(r0+(r1-r0)*u, u*length) for u in np.linspace(0, 1, 9)], mat, seg=seg, parent=parent); o.location.z = z0
    o.visible_shadow = False; o.visible_diffuse = False; o.visible_volume_scatter = False; return o

def dim(m, v): m.node_tree.nodes['POWER'].inputs[1].default_value = v

# ------------------------------------------------------------------ moving-head lamp. Local unit: head radius = 1. Hangs from z=0 downwards.
TILT_Z = -3.45
class Lamp:
    def __init__(s, M, parent=None, loc=(0, 0, 0), scale=.2, hero=False, stand=False):
        s.root = empty('lamp', loc, parent); s.root.scale = (scale,)*3; s.scale = scale; s.stand = stand
        if stand: s.root.rotation_euler = (math.pi, 0, 0)
        s.pan = empty('pan', (0, 0, 0), s.root); s.head = empty('head', (0, 0, TILT_Z), s.pan)
        if hero or 'kit' not in M: parts = s.build(M, hero)
        if hero: [setattr(o, 'parent', p) for o, p in parts['base']]; [setattr(o, 'parent', p) for o, p in parts['yoke']]; [setattr(o, 'parent', p) for o, p in parts['head']]
        else:
            if 'kit' not in M:
                M['kit'] = {}
                for k in ('base', 'yoke', 'head'): M['kit'][k] = join([o for o, _ in parts[k]], 'lamp-'+k); M['kit'][k].location = (0, 0, -500)
            inst(M['kit']['base'], parent=s.root); inst(M['kit']['yoke'], parent=s.pan); inst(M['kit']['head'], parent=s.head)
    def build(s, M, hero):
        B, Y, H = [], [], []; blk, sat, met, rub = M['black'], M['satin'], M['metal'], M['rubber']; seg = 128 if hero else 40
        def add(L, o, loc=None, rot=None, par=None):
            if loc: o.location = loc
            if rot: o.rotation_euler = rot
            L.append((o, par)); return o
        # base
        add(B, rbox('b', 3.0, 2.3, .82, .16, blk), (0, 0, -.41), par=s.root); add(B, rbox('b2', 2.7, 2.0, .16, .05, rub), (0, 0, .03), par=s.root)
        for sx in (-1, 1): add(B, tube('grip', [(sx*1.62, -.62, -.2), (sx*1.78, -.5, -.2), (sx*1.78, .5, -.2), (sx*1.62, .62, -.2)], .085, rub, seg=14), par=s.root)
        add(B, rbox('dsp', 1.0, .05, .42, .02, M['screen']), (-.55, -1.16, -.4), par=s.root)
        if hero:
            add(B, text('A 07', .25, M['amber'], (-.78, -1.192, -.4), (math.pi/2, 0, 0), 'AnekLatin-SemiBold'), par=s.root); add(B, text('STANDBY', .12, M['blue'], (-.3, -1.192, -.4), (math.pi/2, 0, 0), 'AnekLatin-SemiBold'), par=s.root)
            for i in range(4): add(B, lathe('btn', [(0, .05), (.05, .05), (.06, 0)], sat, seg=20), (.22+i*.17, -1.15, -.4), (math.pi/2, 0, 0), par=s.root)
        # yoke
        add(Y, lathe('turn', [(0, -.8), (1.0, -.8), (1.04, -.86), (1.04, -.98), (.9, -1.02), (0, -1.02)], sat, seg=seg), par=s.pan)
        add(Y, rbox('bar', 3.42, 1.05, .52, .2, blk), (0, 0, -1.26), par=s.pan)
        for sx in (-1, 1):
            add(Y, rbox('arm', .44, 1.12, 2.7, .19, blk, seg=8 if hero else 4), (sx*1.49, 0, -2.42), par=s.pan)
            add(Y, lathe('hub', [(0, .16), (.40, .16), (.46, .10), (.46, -.12)], sat, seg=seg//2), (sx*1.66, 0, TILT_Z), (0, sx*math.pi/2, 0), par=s.pan)
            if hero:
                add(Y, lathe('hub2', [(.0, .19), (.2, .19), (.22, .15)], met, seg=48), (sx*1.66, 0, TILT_Z), (0, sx*math.pi/2, 0), par=s.pan)
                for k in range(6): a = k*math.pi/3; add(Y, lathe('scr', [(0, .05), (.045, .05), (.055, 0)], met, seg=12), (sx*1.80, .33*math.cos(a), TILT_Z+.33*math.sin(a)), (0, sx*math.pi/2, 0), par=s.pan)
                for zz in (-1.75, -2.9): add(Y, lathe('scr', [(0, .035), (.05, .035), (.06, 0)], met, seg=12), (sx*1.70, .3, zz), (0, sx*math.pi/2, 0), par=s.pan)
        # head: tail, fins, barrel, focus ring, bezel
        P = [(0, -1.95), (.52, -1.95), (.74, -1.86), (.90, -1.66), (.97, -1.3), (.985, -.7), (.985, .52), (.95, .56), (.95, .62), (1.0, .66), (1.0, .98)]
        add(H, lathe('body', P, blk, seg=seg), par=s.head)
        nf = 40 if hero else 20
        for k in range(nf):
            a = 2*math.pi*k/nf; add(H, rbox('fin', .20, .045, 1.02, .018, sat, seg=2), (1.0*math.cos(a), 1.0*math.sin(a), -1.02), (0, 0, a), par=s.head)
        for sx in (-1, 1): add(H, lathe('boss', [(0, .34), (.36, .34), (.40, .3), (.44, 0)], sat, seg=seg//2), (sx*.94, 0, 0), (0, sx*math.pi/2, 0), par=s.head)
        if hero:
            k = knurl('focus', 1.075, .50, met, n=120, rows=11, depth=.030, chamfer=.03); [bpy.data.objects.remove(c, do_unlink=True) for c in list(k.children)]; add(H, k, (0, 0, 1.02), par=s.head)
        else: add(H, lathe('focus', [(1.0, 1.0), (1.07, 1.03), (1.07, 1.5), (1.0, 1.53)], met, seg=seg), par=s.head)
        add(H, lathe('bezel', [(1.0, 1.54), (1.06, 1.57), (1.10, 1.66), (1.10, 1.94), (1.07, 2.0), (1.0, 2.01), (.955, 1.97), (.93, 1.86), (.92, 1.5), (.90, .9), (.98, .86)], blk, seg=seg), par=s.head)
        if hero:
            add(H, lathe('ring', [(.955, 1.975), (.935, 1.965), (.932, 1.93)], M['steel'], seg=seg), par=s.head)
        return dict(base=B, yoke=Y, head=H)
    def optics(s, M, hexc='#FFB066', power=60):
        """Glass, iris and source, for close-ups."""
        s.iris = Iris(.86, M['blade'], 16, s.head, 1.02)
        lathe('well', [(.90, 1.5), (.90, .4), (0, .4)], M['well'], seg=96, parent=s.head)
        s.src = nolight(bpy.data.materials.new('src')); s.src.use_nodes = True; nt = s.src.node_tree; nt.nodes.clear(); N, K = nt.nodes.new, nt.links.new
        tc = N('ShaderNodeTexCoord'); ln = N('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; K(tc.outputs['Object'], ln.inputs[0]); r = N('ShaderNodeValToRGB'); K(ln.outputs['Value'], r.inputs[0])
        r.color_ramp.interpolation = 'EASE'; r.color_ramp.elements[0].position = .05; r.color_ramp.elements[0].color = (1, 1, 1, 1); r.color_ramp.elements[1].position = .92; r.color_ramp.elements[1].color = (.012, .012, .012, 1); el = r.color_ramp.elements.new(.34); el.color = (.22, .22, .22, 1)
        mu = N('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.name = 'POWER'; mu.inputs[1].default_value = power; K(r.outputs[0], mu.inputs[0]); e = N('ShaderNodeEmission'); e.name = 'COL'; e.inputs[0].default_value = (*lin(hexc), 1); K(mu.outputs[0], e.inputs[1]); o = N('ShaderNodeOutputMaterial'); K(e.outputs[0], o.inputs[0])
        d = lathe('srcd', [(0, 0), (.9, 0)], s.src, seg=64, parent=s.head); d.location.z = .55
        prof = [(.925*math.sin(a)/math.sin(.62), 1.62+.27*(math.cos(a)-math.cos(.62))/(1-math.cos(.62))) for a in np.linspace(.0001, .62, 26)]+[(.925*u, 1.50) for u in np.linspace(1, 0.0001, 6)]
        s.lens = lathe('lens', prof, M['lens'], seg=128, parent=s.head); s.lens.visible_shadow = False
    def aim(s, target):
        bpy.context.view_layer.update(); inv = s.root.matrix_world.inverted(); t = inv @ Vector(target); d = t-Vector((0, 0, TILT_Z)); h = math.hypot(d.x, d.y)
        s.set(math.atan2(d.x, -d.y), math.atan2(h, -d.z)); return s
    def set(s, pan, tilt): s.p, s.t = pan, tilt; s.pan.rotation_euler = (0, 0, pan); s.head.rotation_euler = (math.pi-tilt, 0, 0)
    def beam(s, mat, r1, length, r0=.9): s.bm = beam('beam', mat, r0, r1/s.scale, length/s.scale, s.head, 1.9); return s.bm
    def spot(s, hex_, watts, deg, blend=.25, soft=.5):
        l = bpy.data.lights.new('spot', 'SPOT'); l.energy = watts; l.color = lin(hex_); l.spot_size = math.radians(deg); l.spot_blend = blend; l.shadow_soft_size = soft*s.scale
        o = link(bpy.data.objects.new('spot', l), s.head); o.location = (0, 0, 2.05); o.rotation_euler = (math.pi, 0, 0); s.sp = l; return l

def kit_mats():
    M = dict(black=anodised('k-black', '#0B0B10', .40, .16, scale=1.4, streak=(1, 1, 6)), satin=principled('k-satin', '#121218', rough=.5, spec=.5, bump=(70, .06, .01)),
             metal=anodised('k-metal', '#4A4A55', .30, .10, metal=1., scale=1.2, streak=(1, 1, 8)), rubber=principled('k-rub', '#08080A', rough=.72, spec=.3), steel=principled('k-steel', '#A9A9B8', rough=.14, metal=1.),
             blade=anodised('k-blade', '#33333D', .28, .08, metal=1., scale=2., streak=(1, 9, 1)), well=principled('k-well', '#050507', rough=.6), screen=principled('k-scr', '#020205', rough=.08, spec=.6),
             amber=nolight(emission('k-amber', '#FF9A3D', 3.2)), blue=nolight(emission('k-blue', '#4F8BFF', 3.2)))
    g = principled('k-lens', '#FFFFFF', rough=0., trans=1., ior=1.47, spec=.5); b = next(n for n in g.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    if 'Thin Film Thickness' in b.inputs: b.inputs['Thin Film Thickness'].default_value = 420; b.inputs['Thin Film IOR'].default_value = 1.38
    M['lens'] = g; return M

# ------------------------------------------------------------------ truss, floor, wall of light
def truss_module(mat, size=.4, length=1., r=.024, d=.011):
    o = []; h = size/2-r
    for y in (-h, h):
        for z in (-h, h): o.append(tube('c', [(0, y, z), (length, y, z)], r, mat, seg=14, cap=2))
    for a, b in (((-h, -h), (-h, h)), ((h, -h), (h, h)), ((-h, -h), (h, -h)), ((-h, h), (h, h))):
        for k in range(2): x = k*length/2; o.append(tube('d', [(x, *a), (x+length/4, *b)], d, mat, seg=8, cap=1)); o.append(tube('d', [(x+length/4, *b), (x+length/2, *a)], d, mat, seg=8, cap=1))
    m = join(o, 'truss'); return m

def truss(src, a, b, parent=None):
    a, b = Vector(a), Vector(b); L_ = (b-a).length; n = max(1, round(L_)); q = (b-a).to_track_quat('X', 'Z'); out = []
    for i in range(n): o = inst(src, a+(b-a)*(i/n), parent=parent); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = q; o.scale = (L_/n, 1, 1); out.append(o)
    return out

def wet_floor(name='floor', size=60, rough=(.04, .30), scale=.35, hex_='#040407', seams=2.0):
    """Black stage deck with a skin of water on it: puddles are mirror, the rest satin; board seams every couple of metres."""
    m = principled(name, hex_, rough=.2, spec=.6, coat=0); nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); N, K = nt.nodes.new, nt.links.new
    g = N('ShaderNodeNewGeometry'); n1 = N('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = scale; n1.inputs['Detail'].default_value = 7; n1.inputs['Roughness'].default_value = .62; K(g.outputs['Position'], n1.inputs['Vector'])
    mr = N('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs[1].default_value = .42; mr.inputs[2].default_value = .60; mr.inputs[3].default_value = rough[0]; mr.inputs[4].default_value = rough[1]; K(n1.outputs[0], mr.inputs[0]); K(mr.outputs[0], b.inputs['Roughness'])
    n2 = N('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 90; n2.inputs['Detail'].default_value = 3; K(g.outputs['Position'], n2.inputs['Vector'])
    m2 = N('ShaderNodeMath'); m2.operation = 'MULTIPLY'; K(n2.outputs[0], m2.inputs[0]); K(mr.outputs[0], m2.inputs[1]); bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = .35; bp.inputs['Distance'].default_value = .004; K(m2.outputs[0], bp.inputs['Height']); K(bp.outputs[0], b.inputs['Normal'])
    s = size/2; return mesh_obj(name, [(-s, -s, 0), (s, -s, 0), (s, s, 0), (-s, s, 0)], [(0, 1, 2, 3)], m, smooth=False)

# ------------------------------------------------------------------ people: smooth-union signed distance bodies, meshed once, instanced by the thousand
def _cap(P, a, b, ra, rb):
    a, b = np.array(a, np.float32), np.array(b, np.float32); d = b-a; t = np.clip(((P-a)@d)/(d@d+1e-9), 0, 1); return np.linalg.norm(P-a-t[..., None]*d, axis=-1)-(ra+(rb-ra)*t)
def _ell(P, c, r): r = np.array(r, np.float32); q = (P-np.array(c, np.float32))/r; k = np.linalg.norm(q, axis=-1); return (k-1)*r.min()
def _smin(a, b, k): h = np.clip(.5+.5*(b-a)/k, 0, 1); return b*(1-h)+a*h-k*h*(1-h)

def _rot(v, k, a): v, k = np.array(v, float), np.array(k, float)/np.linalg.norm(k); return v*math.cos(a)+np.cross(k, v)*math.sin(a)+k*np.dot(k, v)*(1-math.cos(a))

def person(seed, pose, mat, vox=.013):
    """One spectator facing +Y, seen from behind. 1.55 to 1.85 m tall, feet at z=0. mat = [cloth, phone body, phone screen]."""
    os.makedirs('/opt/phe/cache', exist_ok=True); ck = f'/opt/phe/cache/p4_{seed}_{pose}_{vox}.npz'
    if not os.path.exists(ck): _person_mesh(seed, pose, vox, ck)
    h = np.load(ck); return _person_obj(h['V'], h['F'], h['ph'] if len(h['ph']) else None, mat, np.random.default_rng(seed+99))

def _person_mesh(seed, pose, vox, ck):
    from skimage.measure import marching_cubes
    r = np.random.default_rng(seed); J = lambda s=.03: r.uniform(-s, s); H = r.uniform(.90, 1.05); wd = r.uniform(.86, 1.08)
    lean = J(.05); sway = J(.05); sh = 1.41; sw = .165*wd; neck = (sway*.8, lean*.6, 1.50); hd = (sway+J(.03), lean+.025+J(.02), 1.645)
    lo = np.array([-.62, -.40, -.02]); hi = np.array([.62, .62, 2.36]); g = [np.arange(l, h, vox, dtype=np.float32) for l, h in zip(lo, hi)]; P = np.stack(np.meshgrid(*g, indexing='ij'), -1)
    X, Y, Z = P[..., 0], P[..., 1], P[..., 2]
    def sub(d, prim, args, k, pad=.06):
        """Union one primitive, only evaluating the voxels near it."""
        if prim is _cap: pts = np.array([args[0], args[1]]); m = max(args[2], args[3])
        else: pts = np.array([np.array(args[0])-np.array(args[1]), np.array(args[0])+np.array(args[1])]); m = 0
        i0 = np.maximum(((pts.min(0)-m-pad-k-lo)/vox).astype(int), 0); i1 = np.minimum(((pts.max(0)+m+pad+k-lo)/vox).astype(int)+2, d.shape); sl = tuple(slice(a, b) for a, b in zip(i0, i1))
        if any(a >= b for a, b in zip(i0, i1)): return d
        q = prim(P[sl], *args); d[sl] = _smin(d[sl], q, k) if k else np.minimum(d[sl], q); return d
    D = np.full(P.shape[:3], .5, np.float32); c = lambda *a: (_cap, a); e = lambda *a: (_ell, a)
    U = lambda pr, k: sub(D, pr[0], pr[1], k)
    U(e((sway*.5, lean*.3, 1.21), (.172*wd, .118, .30)), .01); U(e((sway*.2, 0, .98), (.162*wd, .122, .19)), .09)
    U(c((-sw+sway*.7, lean*.5, sh), (sw+sway*.7, lean*.5, sh), .062, .062), .10); U(c((sway*.7, lean*.5-.01, 1.42), neck, .058, .050), .07)
    for sx in (-1, 1): k = (sx*(.10+J(.02)), .02+J(.03), .50); U(c((sx*.085, 0, .92), k, .092, .066), .05); U(c(k, (sx*(.11+J(.03)), -.01, .06), .064, .048), .03); U(c((sx*.115, -.02, .035), (sx*.125, .13, .03), .045, .04), .03)
    hood = r.random() < .22
    if hood: U(c((sway*.7-.05, lean*.5-.07, 1.47), (sway*.7+.05, lean*.5-.07, 1.47), .055, .055), .05)
    HD = np.full(P.shape[:3], .5, np.float32); V_ = lambda pr, k: sub(HD, pr[0], pr[1], k)
    V_(e(hd, (.071, .092, .112)), 0); V_(e((hd[0], hd[1]+.05, hd[2]-.055), (.050, .05, .058)), .03); hair = int(r.integers(0, 6)); T = lambda x, y, z: (hd[0]+x, hd[1]+y, hd[2]+z)
    if hair in (0, 5): V_(e(T(0, -.012, .022), (.080, .098, .104)), .012)                                                                              # short
    if hair == 1: V_(e(T(0, -.02, .02), (.085, .096, .108)), .015); [V_(c(T(x, -.055, -.02), T(x*1.35+J(.02), -.085+J(.02), -.34+J(.05)), .046, .022), .035) for x in (-.045, 0, .045)]   # long, loose
    if hair == 2: V_(e(T(0, -.016, .018), (.080, .095, .105)), .012); V_(c(T(0, -.10, .03), T(J(.03), -.15, -.06), .034, .034), .02); V_(c(T(J(.03), -.15, -.06), T(J(.05), -.13, -.28), .034, .012), .02)   # ponytail
    if hair == 3: V_(e(T(0, -.014, .02), (.080, .096, .106)), .012); V_(e(T(J(.02), -.085, .095), (.046, .046, .044)), .02)                               # bun
    if hair == 4: V_(e(T(0, -.018, .026), (.096, .108, .114)), .02)                                                                                    # curls
    amp = {0: .006, 5: .004, 1: .008, 2: .006, 3: .005, 4: .013}[hair]; f1, f2 = r.uniform(0, 6, 3), r.uniform(0, 6, 3); fr = 95 if hair == 4 else 130; zf = 60 if hair == 4 else 14
    n = np.sin(X*fr+f1[0]+3*np.sin(Z*zf*.6+f2[0]))*np.sin(Y*fr*.9+f1[1]+2*np.sin(Z*zf+f2[1]))+.6*np.sin(X*fr*2.1+Y*fr*1.7+f1[2])*np.sin(Z*zf*2.3+f2[2]); mask = np.clip((.03-HD)/.03, 0, 1)*np.clip((hd[1]+.045-Y)*18, 0, 1)*np.clip((Z-(hd[2]-.42 if hair in (1, 2) else hd[2]-.06))*16, 0, 1)
    HD -= amp*n*mask
    for sx in (-1, 1): V_(e(T(sx*.074, .004, -.012), (.011, .020, .030)), .010)
    D[:] = _smin(D, HD, .03); phone = None
    def arm(sx, el, wr, hand='fist'):
        nonlocal phone
        s0 = np.array((sx*sw+sway*.7, lean*.5, sh)); el, w = np.array(el, float), np.array(wr, float); U(c(s0, el, .054, .042), .05); slv = s0+(el-s0)*r.uniform(.55, 1.); U(c(s0, slv, .062, .060), .03)
        U(c(el, el+(w-el)*.5, .041, .037), .03); U(c(el+(w-el)*.45, w, .037, .026), .02); d = (w-el)/np.linalg.norm(w-el); d = d+np.array([0, .12, .25]); d /= np.linalg.norm(d); nrm = np.array([0, 1., 0]); side = np.cross(d, nrm); side /= np.linalg.norm(side); nrm = np.cross(side, d)
        for o in (-.022, 0, .022): U(c(w+d*.02+side*o*.6, w+d*.082+side*o*1.25, .0175, .0155), .016)
        if hand == 'open':
            sp = r.uniform(.6, 1.5); curl = r.uniform(.05, .5)
            for o, l in ((-.033, .068), (-.0115, .080), (.0115, .076), (.032, .060)):
                b = w+d*.090+side*o; d1 = d+side*o*5.5*sp+nrm*curl*.3; d1 /= np.linalg.norm(d1); m = b+d1*l*.52; d2 = d1+nrm*curl; d2 /= np.linalg.norm(d2); U(c(b, m, .0098, .0090), .010); U(c(m, m+d2*l*.52, .0090, .0074), .003)
            b = w+d*.030-side*sx*.024; d1 = d*.62-side*sx*.78; d1 /= np.linalg.norm(d1); m = b+d1*.045; d2 = d*.9-side*sx*.35; d2 /= np.linalg.norm(d2); U(c(b, m, .0125, .0105), .012); U(c(m, m+d2*.034, .0105, .0085), .004)
        else:
            for o in (-.028, -.0095, .0095, .028): b = w+d*.092+side*o; U(c(b, b+nrm*.034-d*.006, .0115, .0110), .006); U(c(b+nrm*.034-d*.006, b+nrm*.030-d*.034, .0105, .0100), .004)
            U(c(w+d*.04-side*sx*.03, w+d*.075+nrm*.038-side*sx*.012, .0125, .0105), .010)
        if hand == 'phone': phone = w+d*.155+nrm*.022
    if pose == 'rest':
        for sx in (-1, 1): arm(sx, (sx*(sw+.085), -.02+J(), 1.13), (sx*(sw+.06+J(.03)), .09+J(.05), .90))
    if pose == 'clap': arm(-1, (-sw-.10, .10, 1.18), (-.035, .30, 1.36), 'open'); arm(1, (sw+.10, .10, 1.18), (.035+J(.02), .31, 1.35), 'open')
    if pose == 'phone': a = r.choice([-1, 1]); arm(a, (a*(sw+.06), .19, 1.50+J()), (a*(.09+J(.04)), .30, 1.72+J(.06)), 'phone'); arm(-a, (-a*(sw+.08), 0, 1.14), (-a*(sw+.03), .14, .95))
    if pose == 'phone2': arm(-1, (-sw-.07, .17, 1.40), (-.070, .30, 1.64), 'fist'); arm(1, (sw+.07, .17, 1.40), (.050, .30, 1.64), 'phone')
    if pose == 'up': arm(-1, (-sw-.12+J(), .03, 1.62), (-sw-.07+J(.07), .06, 1.86+J(.04)), 'open'); arm(1, (sw+.12+J(), .03, 1.62), (sw+.07+J(.07), .06, 1.86+J(.04)), 'open')
    if pose == 'fist': a = r.choice([-1, 1]); arm(a, (a*(sw+.09), .06, 1.63), (a*(sw+.05+J(.05)), .10, 1.88)); arm(-a, (-a*(sw+.09), -.02, 1.14), (-a*(sw+.04), .10, .93))
    if pose == 'one': a = r.choice([-1, 1]); arm(a, (a*(sw+.12), .02, 1.60), (a*(sw+.13+J(.08)), .05, 1.85), 'open'); arm(-a, (-a*(sw+.09), -.02, 1.14), (-a*(sw+.04), .10, .93))
    ph = r.uniform(0, 6, 4); fz = r.uniform(18, 30); body = np.clip((Z-.85)*6, 0, 1)*np.clip((1.45-Z)*14, 0, 1)
    D += (.0030*np.sin(Z*fz+ph[0]+5*np.sin(X*7+ph[1])+3*np.sin(Y*9+ph[3]))+.0022*np.sin(Z*fz*1.9+X*31+ph[2]+3*np.sin(Y*14)))*body
    V, F, _, _ = marching_cubes(D, 0., spacing=(vox,)*3); V = (V+lo)*np.array([1, 1, H]); np.savez_compressed(ck, V=V.astype(np.float32), F=F[:, ::-1].astype(np.int32), ph=np.zeros(0) if phone is None else phone*np.array([1, 1, H]))

def _person_obj(V, F, c, mat, r):
    J = lambda s=.03: r.uniform(-s, s); o = mesh_obj('person', V, F, mat[0] if isinstance(mat, (list, tuple)) else mat)
    if c is not None and isinstance(mat, (list, tuple)):
        c = np.asarray(c, float); body = rbox('ph', .076, .010, .160, .005, mat[1], seg=2); body.location = c; q = [(-.0345, -.0062, -.075), (.0345, -.0062, -.075), (.0345, -.0062, .075), (-.0345, -.0062, .075)]; scr = mesh_obj('ps', q, [(0, 1, 2, 3)], mat[2], smooth=False); scr.location = c
        body.rotation_euler = scr.rotation_euler = (-.10+J(.08), J(.10), J(.18)); o = join([o, body, scr], 'person'); me = o.data; uv = me.uv_layers.new(name='UV'); p = me.polygons[len(me.polygons)-1]
        for li, t in zip(p.loop_indices, ((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[li].uv = t
    return o

def screen_mat(img, power=1.6):
    """Phone screens show the show."""
    m = bpy.data.materials.new('phscr'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K = nt.nodes.new, nt.links.new; t = N('ShaderNodeTexImage'); t.image = bpy.data.images.load(img); uv = N('ShaderNodeUVMap'); uv.uv_map = 'UV'; K(uv.outputs[0], t.inputs[0])
    e = N('ShaderNodeEmission'); K(t.outputs[0], e.inputs[0]); e.inputs[1].default_value = power; o = N('ShaderNodeOutputMaterial'); K(e.outputs[0], o.inputs[0]); return nolight(m)

def crowd(kinds, spots, seed=5, scale=(.95, 1.05)):
    r = np.random.default_rng(seed); out = []
    for (x, y, z) in spots: s = kinds[int(r.integers(len(kinds)))]; out.append(inst(s, (x, y, z), (0, 0, r.uniform(-.22, .22)), r.uniform(*scale)))
    return out

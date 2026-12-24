"""What stands in the halls of "Mic check.", life size, 1 unit = 1 cm. The microphone stands on the origin; the stage lies towards +y, the seats and the door towards -y."""
from ten.kit import *
from remember.things import shape_anim, uvs, grid, weave
from remember.hero import parts as chair_parts, pose as chair_pose
from room.night import shaft, chords, satin
from mathutils.noise import noise as pn
_area = area
def area(*a, **k): o = _area(*a, **k); o.visible_camera = False; return o
HW, YB, YF, HZ = 1050., 1300., -1800., 950.                                                # the hall: half its width, back wall, wall with the door, ceiling
PAL = dict(blue=dict(wall='#1344DC', low='#0A2CA6', floor='#0A2C9C', glow='#2C6AFF', wash='#3F7BFF', gold='#FF9A2A', k=1.),
           white=dict(wall='#F1F4FB', low='#C9D3EA', floor='#E4EAF6', glow='#EEF4FF', wash='#F4F8FF', gold='#5C93FF', k=1., beam='#2C6AFF'),
           gold=dict(wall='#F6D08A', low='#E9A848', floor='#D9A95E', glow='#FFDC96', wash='#FFF3DC', gold='#FFF1D6', k=1.1),
           indigo=dict(wall='#17148A', low='#100C66', floor='#0D0B56', glow='#3B4CFF', wash='#6D8DFF', gold='#FF9A2A', k=.9))
def mathy(m):
    """Small helpers for a node tree."""
    nt = m.node_tree; N, K = nt.nodes.new, nt.links.new
    def M(op, *a):
        q = N('ShaderNodeMath'); q.operation = op
        for i, v in enumerate(a): K(v, q.inputs[i]) if hasattr(v, 'links') else setattr(q.inputs[i], 'default_value', v)
        return q.outputs[0]
    return nt, N, K, M

# ------------------------------------------------------------------ the microphone
TILT = 24.; ZC = 139.; HR = 3.2; HEAD_AT = 14.2; SZ = 1.2                                            # it leans towards -y; height of the clip; radius of the grille; how far up its middle sits
def head_c(): a = math.radians(TILT); return Vector((0, -SZ*HEAD_AT*math.sin(a), ZC+SZ*HEAD_AT*math.cos(a)))
def grille(fine=True, parent=None, mat=None):
    """Woven steel, pressed into a ball: every wire goes over one and under the next."""
    R, p = HR, .165 if fine else .24; top = math.radians(112); n = int(R*top/p); k = 8 if fine else 4; sg = 7 if fine else 4; rw = p*.27; V, F, b = [], [], 0; a = np.linspace(0, 2*math.pi, sg, endpoint=False)
    for ax in (0, 1):
        for i in range(-n, n+1):
            c = i*p; h = math.sqrt(max((R*top)**2-c*c, 0)); m = int(h/p)*2*k+1
            if m < 5: continue
            s = np.linspace(-(m//2)/k*p, (m//2)/k*p, m); w = rw*1.02*np.cos(math.pi*(s/p))*(1 if (i % 2 == 0) == (ax == 0) else -1)
            u, v = (s, np.full(m, c)) if ax == 0 else (np.full(m, c), s); r = np.hypot(u, v)+1e-9; th = r/R; q = np.stack([np.sin(th)*u/r, np.sin(th)*v/r, np.cos(th)], 1); P = q*(R+w)[:, None]
            T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; B = np.cross(T, q); B /= np.linalg.norm(B, axis=1)[:, None]; C = np.cross(B, T)
            V.append((P[:, None]+rw*(np.cos(a)[None, :, None]*B[:, None]+np.sin(a)[None, :, None]*C[:, None])).reshape(-1, 3)); g = np.arange(m*sg).reshape(m, sg)+b; j = np.roll(np.arange(sg), -1); F.append(np.stack([g[:-1], g[:-1][:, j], g[1:][:, j], g[1:]], -1).reshape(-1, 4)); b += m*sg
    V, F = np.vstack(V), np.vstack(F); me = bpy.data.meshes.new('grille'); me.vertices.add(len(V)); me.loops.add(F.size); me.polygons.add(len(F)); me.vertices.foreach_set('co', V.reshape(-1).astype(np.float32)); me.loops.foreach_set('vertex_index', F.reshape(-1).astype(np.int32)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 4, dtype=np.int32)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', [True]*len(F)); me.materials.append(mat or principled('mc-steel', '#C9CFDB', metal=1., rough=.24)); return link(bpy.data.objects.new('grille', me), parent)
class Mic:
    """s.root carries everything, s.neck turns (the upper tube and the head)."""
    def __init__(s, fine=False, parent=None, loc=(0, 0, 0), lit=1.):
        st, bk = principled('mc-chrome', '#DDE2EC', metal=1., rough=.11), coat('mc-body', '#1138C4', .26, .05, spec=.6); fm = principled('mc-foam', '#050A26', rough=.95, spec=.1); rb = principled('mc-rubber', '#080B22', rough=.55); br = principled('mc-gold', '#E9B04E', metal=1., rough=.18)
        s.root = empty('mic', loc, parent); s.neck = empty('neck', (0, 0, 0), s.root); T = lambda n, p, m, par, sg=48, k=2: __import__('remember.things', fromlist=['turned']).turned(n, p, m, sg, k, parent=par)
        T('base', [(0, 2.7), (3., 2.7), (4.2, 2.5), (13.4, 1.7), (15.2, 1.2), (15.6, .5), (15.4, 0)], bk, s.root, 96); T('ring', [(15.45, .15), (15.95, .25), (15.95, .75), (15.45, .85)], st, s.root, 96); T('collar', [(0, 2.6), (2.6, 2.6), (2.6, 4.2), (1.9, 5.2), (1.3, 5.6)], st, s.root)
        T('tube', [(1.25, 3), (1.25, 92), (0, 92)], st, s.root, 40, 1); T('clutch', [(1.25, 88.5), (2.0, 88.8), (2.15, 90), (2.15, 95), (1.9, 96.4), (.9, 97)], rb, s.root, 40); T('ring2', [(2.1, 91.6), (2.3, 91.7), (2.3, 92.6), (2.1, 92.7)], br, s.root, 40)
        T('rod', [(.8, 96), (.8, ZC-4.6), (0, ZC-4.6)], st, s.neck, 32, 1); T('nut', [(.8, ZC-6), (1.35, ZC-5.8), (1.35, ZC-3.4), (.6, ZC-3)], rb, s.neck, 28, 1)
        s.head = empty('head', (0, 0, ZC), s.neck); s.head.rotation_euler = (math.radians(TILT), 0, 0); s.head.scale = (SZ,)*3; T('clip', [(1.62, -3.6), (2.05, -3.4), (2.15, 1.6), (2.0, 2.2), (1.7, 2.3)], rb, s.head, 40, 1); rbox('lug', 1.5, 1.6, 3.2, .3, rb, loc=(0, .5, ZC-2.6), parent=s.neck)
        T('body', [(0, -8.2), (1.05, -8.2), (1.2, -8.), (1.42, -5), (1.62, 0), (1.85, 5), (2.25, 9.2), (2.7, 10.9), (2.95, 11.5)], bk, s.head, 56); T('band', [(2.95, 11.35), (3.28, 11.5), (3.40, 11.8), (3.40, 13.1), (3.28, 13.4), (3.0, 13.5)], br, s.head, 72); T('switch', [(0, 0), (.38, 0), (.38, .22), (0, .25)], st, s.head, 20, 1).matrix_basis = Matrix.Translation((0, -1.9, 6)) @ Matrix.Rotation(math.pi/2, 4, 'X')
        s.ball = empty('ball', (0, 0, HEAD_AT), s.head); grille(fine, s.ball); fo = ball('foam', HR-.32, fm, seg=48, parent=s.ball)
        if fine: b, N, K, M, rng, noise, mix_, mapping, attr, bump, flakes = (nodes(fm),)+tuple(node_kit(fm)); K(bump(noise(N('ShaderNodeTexCoord').outputs['Object'], 9., 4, .7), .9, .1), b.inputs['Normal'])
        if lit:                                                                              # its own small lights: the hero is always clearly there
            for p, e, hx, sz in (((-46, -74, 196), 1.5e4, '#FFFFFF', 26), ((40, 34, 176), 1.5e4, '#FFB452', 16), ((-38, 40, 190), 1.2e4, '#8FB6FF', 18)): l = area('micl', p, (0, -4, 148), sz, e*lit, hx); l.parent = s.root; l.data.spread = math.radians(50)

# ------------------------------------------------------------------ the hall
def wall_mat(name, pal, gold=0., s=1., F=None, fn=None, depth=0.):
    """Painted flutes, washed with light from the floor: bright below, deep above. gold: warm lamps at the foot of the wall every three metres (along uv.x)."""
    m, k = fresh(name, pal['wall'], rough=.55, spec=.25)
    if not k: return m
    b = nodes(m); nt, N, K, M = mathy(m); uv = N('ShaderNodeSeparateXYZ'); K(N('ShaderNodeUVMap').outputs[0], uv.inputs[0]); u, z = uv.outputs[0], uv.outputs[1]
    wash = M('ADD', M('MULTIPLY', M('EXPONENT', M('MULTIPLY', z, -1/230.)), 1.15), .16); e1 = N('ShaderNodeMix'); e1.data_type = 'RGBA'; e1.inputs[6].default_value = (*lin(pal['low']), 1); e1.inputs[7].default_value = (*lin(pal['glow']), 1); K(M('MINIMUM', wash, 1.), e1.inputs['Factor'])
    dm = N('ShaderNodeValue'); dm.name = 'dim'; dm.outputs[0].default_value = 1.; st = M('MULTIPLY', wash, .85*s*pal['k'])
    if gold:                                                                                # a fan of warm light over each lamp
        c = M('SUBTRACT', M('FLOORED_MODULO', u, 300.), 150.); w = M('ADD', 9., M('MULTIPLY', z, .20)); g = M('MULTIPLY', M('EXPONENT', M('MULTIPLY', -1., M('POWER', M('DIVIDE', M('ABSOLUTE', c), w), 2.))), M('EXPONENT', M('MULTIPLY', z, -1/125.))); g = M('MULTIPLY', g, gold*2.1); bc = N('ShaderNodeMix'); bc.data_type = 'RGBA'; K(M('MINIMUM', M('MULTIPLY', g, 1.6), 1.), bc.inputs['Factor']); bc.inputs[6].default_value = (*lin(pal['wall']), 1); bc.inputs[7].default_value = (.02, .012, .004, 1); K(bc.outputs[2], b.inputs['Base Color']); mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; K(M('MINIMUM', M('MULTIPLY', M('DIVIDE', g, M('ADD', g, st)), 1.35), 1.), mx.inputs['Factor']); K(e1.outputs[2], mx.inputs[6]); mx.inputs[7].default_value = (*lin(pal['gold']), 1); K(mx.outputs[2], b.inputs['Emission Color']); st = M('MAXIMUM', st, g)
    else: K(e1.outputs[2], b.inputs['Emission Color'])
    K(M('MULTIPLY', st, dm.outputs[0]), b.inputs['Emission Strength'])
    if F is not None and fn: bake_value(nt, dm.outputs[0].path_from_id('default_value'), F, [float(fn(f)) for f in F])
    return m
def flutes(name, a, b, h, mat, parent, pitch=50., dp=13., n=7, z0=0.):
    """A wall of half-round flutes from a to b (x, y), standing; the hall is on its left."""
    a, b = np.array(a, float), np.array(b, float); L_ = np.linalg.norm(b-a); d = (b-a)/L_; nn = np.array([-d[1], d[0]]); k = max(1, int(round(L_/pitch))); s = np.linspace(0, L_, k*n+1); o = dp*np.abs(np.sin(math.pi*s*k/L_))**.8; P = a+s[:, None]*d+o[:, None]*nn; V = np.vstack([np.c_[P, np.full(len(s), z0)], np.c_[P, np.full(len(s), h)]]); m = len(s)
    ob = mesh_obj(name, V, [(i, i+1, m+i+1, m+i) for i in range(m-1)], mat, True, parent); uvs(ob, np.vstack([np.c_[s, np.zeros(m)], np.c_[s, np.full(m, h-z0)]])); return ob
def floor_mat(name, hex_, rough=.13):
    m, k = fresh(name, hex_, rough=rough, spec=.55, coat=.35, coat_rough=.05)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; K_(rng(noise(P, .018, 6, .64), .35, .68, rough-.05, rough+.16), b.inputs['Roughness']); sp = N('ShaderNodeSeparateXYZ'); K_(P, sp.inputs[0]); j = lambda o: M('LESS_THAN', M('ABSOLUTE', M('SUBTRACT', M('FLOORED_MODULO', o, 150.), 75.)), .35); K_(mix_(M('MAXIMUM', j(sp.outputs[0]), j(sp.outputs[1])), hex_, '#04103F'), b.inputs['Base Color']); return m
def quad(name, P, mat, parent=None, uv=None):
    o = mesh_obj(name, P, [(0, 1, 2, 3)], mat, False, parent); uv is not None and uvs(o, np.array(uv, float)); return o
class Hall:
    """The room. pal: its colours. F, wash: how bright the walls are washed, per frame. door: opens(f) in degrees or None. side: which side walls are there."""
    def __init__(s, pal='blue', F=(0,), wash=None, x=0., key=1., keyfn=None, door=None, sides=(-1, 1), front=True, back=True, gold=1.7, soft=1., n='', cone=1., fill=1., rim=1.):
        p = PAL[pal]; s.p = p; s.F = list(F); s.n = n = n or pal; s.root = R = empty('hall', (x, 0, 0)); W = lambda nm, g=0., k=1.: wall_mat('mh-%s-%s' % (nm, n), p, g, k, s.F, wash)
        quad('floor', [(-HW, YF-20, 0), (HW, YF-20, 0), (HW, YB+20, 0), (-HW, YB+20, 0)], floor_mat('mh-floor-'+n, p['floor'], .13 if pal != 'white' else .2), R)
        a_ = np.linspace(0, 2*math.pi, 160, endpoint=False); mesh_obj('disc', [(150*math.cos(e), 150*math.sin(e), .06) for e in a_], [tuple(range(160))], coat('mh-disc-'+n, dict(blue='#EEF2FB', white='#1B57F0', gold='#FFF6E4', indigo='#DDE4FA')[pal], .30, .03, spec=.4), False, R)
        cl = principled('mh-ceil-'+n, dict(blue='#041478', white='#D5DFF3', gold='#E9B863', indigo='#0B0848')[pal], rough=.8, spec=.1); quad('ceil', [(-HW, YF-20, HZ), (-HW, YB+20, HZ), (HW, YB+20, HZ), (HW, YF-20, HZ)], cl, R)
        if back: flutes('back', (HW, YB), (-HW, YB), HZ, W('back', gold*.9), R)
        if 1 in sides: flutes('right', (HW, YF), (HW, YB), HZ, W('side', gold, .62), R)
        if -1 in sides: flutes('left', (-HW, YB), (-HW, YF), HZ, W('side', gold, .62), R)
        s.hinge = None
        if front:
            DW, DH = 130., 320.; mt = W('front', 0., .8); flutes('front', (-HW, YF), (-DW, YF), HZ, mt, R); flutes('front', (DW, YF), (HW, YF), HZ, mt, R); flutes('front', (-DW, YF), (DW, YF), HZ, mt, R, z0=DH); jm = coat('mh-jamb', '#0A1F86', .35); [rbox('jamb', 10, 40, DH, 1., jm, loc=(q*(DW+3), YF-6, DH/2), parent=R) for q in (-1, 1)]; rbox('head', 2*DW+16, 40, 12, 1., jm, loc=(0, YF-6, DH+4), parent=R); dl = coat('mh-door', '#0B2AA0' if pal != 'white' else '#E9EDF7', .28, .04)
            for q in (-1, 1):
                h = empty('hinge', (q*DW, YF-4, 0), R); rbox('leaf', DW-.3, 6, DH, .8, dl, loc=(-q*(DW/2), 0, DH/2), parent=h); tube('bar', [(-q*(DW-12), 7, 85), (-q*(DW-12), 7, 175)], 1.7, principled('mc-chrome', '#DDE2EC', metal=1., rough=.11), 20, 4, h)
                if door: bake(h, s.F, [Matrix.Translation((q*DW, YF-4, 0)) @ Matrix.Rotation(q*math.radians(door(f)*(1 if q > 0 else .25)), 4, 'Z') for f in s.F])
        # light: the white cone from above on the microphone, a wide soft blue from above, two rims from the back
        def lamp(o): o.parent = R; return o
        l = bpy.data.lights.new('key', 'SPOT'); l.energy = 1.; l.color = lin('#FFFFFF'); l.spot_size = math.radians(17.2); l.spot_blend = .06; l.shadow_soft_size = 2.; s.key = link(bpy.data.objects.new('key', l), R); s.key.visible_glossy = False; s.key.location = (0, 0, 860); KE = 7.e6*key; s.KE = KE; kf = keyfn or (lambda f: 1.); bake_value(l, 'energy', s.F, [max(1., KE*kf(f)) for f in s.F])
        if cone: s.cone = shaft((0, 0, 858), (0, 0, 2), 4, 130, 'mh-cone-'+n, '#4A84FF'); bpy.context.scene.collection.objects[-1].parent = R; nt = bpy.data.materials['mh-cone-'+n].node_tree; bake_value(nt, nt.nodes['k'].outputs[0].path_from_id('default_value'), s.F, [.8*cone*kf(f) for f in s.F])
        w = wash or (lambda f: 1.); s.front = lamp(area('front', (-420, -560, 470), (0, 0, 120), 260, 1., '#F2F6FF', 260)); s.front.visible_glossy = False; bake_value(s.front.data, 'energy', s.F, [max(1., 3.0e6*fill*p['k']*w(f)) for f in s.F]); s.soft = lamp(area('soft', (0, 100, HZ-40), (0, 0, 0), 1500, 1., p['wash'], 2000)); s.soft.visible_glossy = False; bake_value(s.soft.data, 'energy', s.F, [max(1., 4.6e6*soft*p['k']*w(f)) for f in s.F]); s.rims = []
        for q, hx in ((-1, p['wash']), (1, p['gold'])): o = lamp(area('rim', (q*330, 330, 330), (0, 0, 120), 150, 1., hx, 260)); o.data.spread = math.radians(100); bake_value(o.data, 'energy', s.F, [max(1., (2.6e6 if hx == p['gold'] else 1.8e6)*soft*rim*w(f)) for f in s.F]); o.visible_glossy = False; s.rims.append(o)
def truss_lights(H, FR, aim_, on, rows=((-420, 10), (120, 10), (640, 10), (1080, 10)), z=780., span=880., groups=8, k=.9, length=1050., gold=(3,), r1=46.):
    """Moving lights on their trusses. aim_(f, i, n, row) -> (pan, tilt) in degrees (tilt 0: straight down), on(f, group) -> 0..1"""
    R = H.root; al = principled('mh-truss', '#BFC8DA', metal=1., rough=.32); hd = principled('mh-head', '#0A1550', rough=.35, spec=.5); T = []
    for y, n in rows: T += chords((-HW, y, z+34), (HW, y, z+34), 34, 2.4, 1.1, 40)
    merged('truss', T, [al], True, R); LV, LF = lathe_part([(0, -14), (8, -13.5), (12, -8), (13, 6), (13, 17), (11.4, 18), (11.2, 15)], 28); BV, BF = box_part(26, 18, 12); YV, YF_ = box_part(3, 9, 30); body = merged('mhead', [(LV, LF, 0)], [hd]); base = merged('mbase', [(BV+[0, 0, 12], BF, 0), (YV+[-15.5, 0, -6], YF_, 0), (YV+[15.5, 0, -6], YF_, 0), (BV*[1.35, .5, .3]+[0, 0, 7.], BF, 0)], [hd], False); [setattr(o, 'hide_render', True) for o in (body, base)]; i = 0; s_, u_ = 28, 7
    L0 = [glow('mh-lens%d-%s' % (g, H.n), '#FFC878' if g in gold else '#F2F6FF', FR, lambda f, g=g: .04+26*on(f, g)) for g in range(groups)]; q_ = np.linspace(0, 1, u_+1); a = np.linspace(0, 2*math.pi, s_+1); CV = np.array([((11.+(r1-11.)*q)*math.cos(e), (11.+(r1-11.)*q)*math.sin(e), 16.5+length*q) for q in q_ for e in a]); CF = [(j*(s_+1)+c, j*(s_+1)+c+1, (j+1)*(s_+1)+c+1, (j+1)*(s_+1)+c) for j in range(u_) for c in range(s_)]; CU = np.array([(c/s_, q) for q in q_ for c in range(s_+1)])
    for y, n in rows:
        for c in range(n):
            g = i % groups; x = (c-(n-1)/2)*2*span/n; o = link(bpy.data.objects.new('b', base.data), R); o.location = (x, y, z-2); h = link(bpy.data.objects.new('h', body.data), R); M = []
            for f in FR: p, t = aim_(f, c, n, y); M.append(Matrix.Translation((x, y, z-10)) @ Matrix.Rotation(math.radians(p), 4, 'Z') @ Matrix.Rotation(math.pi-math.radians(t), 4, 'X'))
            bake(h, FR, M); e = lathe('lens', [(11.4, 16), (0, 16.6)], L0[g], 24, parent=h); e.visible_diffuse = False; i += 1
            if not k: continue
            bm = beam_mat('mh-beam%d-%s' % (g, H.n), '#FFCB80' if g in gold else H.p.get('beam', H.p['wash']), FR, lambda f, g=g: k*on(f, g)); v = mesh_obj('beam', CV, CF, bm, True, h); uvs(v, CU); v.visible_shadow = v.visible_diffuse = v.visible_glossy = False
def asleep(H, FR, rows=((120, 8), (640, 8))):
    """The same lights, hanging there, dark."""
    truss_lights(H, FR, lambda f, i, n, y: ((i*67) % 90-45, 8+(i*31) % 17), lambda f, g: 0., rows=rows, k=0.)
def beam_mat(name, hex_, FR, fn):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; m.node_tree.nodes.clear(); nt, N, K, M = mathy(m); lw = N('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5; f = M('POWER', M('SUBTRACT', 1., lw.outputs['Facing']), 2.4); sp = N('ShaderNodeSeparateXYZ'); K(N('ShaderNodeUVMap').outputs[0], sp.inputs[0]); v = M('ADD', M('MULTIPLY', M('POWER', M('SUBTRACT', 1., sp.outputs[1]), 1.6), 1.), 0.); st = N('ShaderNodeValue'); e, t, ad, o = N('ShaderNodeEmission'), N('ShaderNodeBsdfTransparent'), N('ShaderNodeAddShader'), N('ShaderNodeOutputMaterial'); e.inputs[0].default_value = (*lin(hex_), 1); K(M('MULTIPLY', M('MULTIPLY', f, v), st.outputs[0]), e.inputs[1]); K(t.outputs[0], ad.inputs[0]); K(e.outputs[0], ad.inputs[1]); K(ad.outputs[0], o.inputs[0]); bake_value(nt, st.outputs[0].path_from_id('default_value'), FR, [float(fn(f)) for f in FR]); return m
def lathe_part(prof, seg=32):
    P = np.array(prof, float); m = len(P); a = 2*math.pi*np.arange(seg)/seg; V = np.stack([np.outer(np.cos(a), P[:, 0]), np.outer(np.sin(a), P[:, 0]), np.tile(P[:, 1], (seg, 1))], -1).reshape(-1, 3); return V, [(k*m+i, (k+1) % seg*m+i, (k+1) % seg*m+i+1, k*m+i+1) for k in range(seg) for i in range(m-1)]
def box_part(x, y, z):
    V = np.array([(a*x/2, b*y/2, c*z/2) for c in (-1, 1) for b in (-1, 1) for a in (-1, 1)], float); return V, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]

# ------------------------------------------------------------------ confetti
CW_, CL_ = 2.6, 5.6
def conf_mats(): return [principled('mf-white', '#F7F9FF', rough=.42, spec=.35), principled('mf-blue', '#1B57F0', rough=.40, spec=.4), principled('mf-pale', '#CFE0FF', rough=.42, spec=.35)]
def quat_R(g, n, flat=1.):
    """Random turns: flat 0 any way round, 1 lying down with a small tilt. Returns two edge directions (n, 3)."""
    a = g.uniform(0, 2*math.pi, n); t = g.normal(0, 1, n)*(.30 if flat else 1.6); q = g.normal(0, 1, n)*(.30 if flat else 1.6); u = np.stack([np.cos(a)*np.cos(t), np.sin(a)*np.cos(t), np.sin(t)], 1); w = np.stack([-np.sin(a), np.cos(a), np.sin(q)], 1); w -= u*(u*w).sum(1)[:, None]; w /= np.linalg.norm(w, axis=1)[:, None]; return u, w
def spin(u, w, ang):
    """Turn both edges of each piece about its own long edge by ang."""
    n = np.cross(u, w); c, s = np.cos(ang)[:, None], np.sin(ang)[:, None]; return u, w*c+n*s
def pieces(P, u, w, sc=1.): a, b = u*CL_/2*sc, w*CW_/2*sc; return np.stack([P-a-b, P+a-b, P+a+b, P-a+b], 1).reshape(-1, 3)
def confetti(name, FR, shape, n, parent, seed=5, share=(.46, .40, .14)):
    """shape(f) -> (n*4, 3) corner points"""
    S = [shape(f) for f in FR]; o = mesh_fast(name, S[0], np.arange(4*n).reshape(-1, 4), conf_mats(), parent); g = np.random.default_rng(seed); o.data.polygons.foreach_set('material_index', g.choice(3, n, p=share).astype(np.int32))
    if len(FR) > 1 and max(np.abs(q-S[0]).max() for q in S[1:]) > 1e-3: shape_anim(o, FR, S)
    return o
def mesh_fast(name, V, F, mats, parent=None, smooth=False):
    F = np.asarray(F, np.int32); k = F.shape[1]; me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.loops.add(F.size); me.polygons.add(len(F)); me.vertices.foreach_set('co', np.asarray(V, np.float32).reshape(-1)); me.loops.foreach_set('vertex_index', F.reshape(-1)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, k, dtype=np.int32)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', [smooth]*len(F)); [me.materials.append(m) for m in mats]; return link(bpy.data.objects.new(name, me), parent)
RM = 330.
def mound(x, y):
    """The heap round the microphone: up to its neck in the middle."""
    r = np.hypot(x, y); a = np.arctan2(y, x); e = RM*(1+.10*np.sin(3*a+1)+.06*np.sin(7*a+2.)); u = np.clip(r/e, 0, 1); return 126*(1-u**1.7)**1.15*(1+.07*np.sin(x*.031+1)*np.cos(y*.027))+5*np.sin(x*.075+y*.04)*(u < 1)*(1-u)
class Heap:
    """One solid block of confetti falls, bursts and becomes a heap. t: frames after it hits the floor. Later (blow) a ring drives it out over the floor."""
    B, HB = 190., 330.
    def __init__(s, n=46000, seed=4):
        g = np.random.default_rng(seed); s.n = n; s.g = g; a = g.uniform(0, 2*math.pi, n); u = np.sqrt(g.uniform(0, 1, n)); e = RM*(1+.10*np.sin(3*a+1)+.06*np.sin(7*a+2.))*1.02; s.fx, s.fy = u*e*np.cos(a), u*e*np.sin(a); s.fz = mound(s.fx, s.fy)+g.uniform(0, 7, n)+.6; s.bx, s.by, s.bz = s.block(a, u); jit = g.normal(0, 3., (3, n)); s.bx, s.by, s.bz = s.bx+jit[0], s.by+jit[1], s.bz+jit[2]; s.u = u; s.a = a; s.late = g.uniform(0, 1, n); s.e0, s.e1 = quat_R(g, n, 0), quat_R(g, n, 1); s.fly = g.uniform(0, 1, n) < .16; s.v = g.uniform(.5, 1.5, n); s.w = g.normal(0, .5, n); s.rs = 95+(820)*np.sqrt(g.uniform(0, 1, n)); s.as_ = a+g.normal(0, .25, n)
    def block(s, a, u):
        c, si = np.cos(a), np.sin(a); m = np.maximum(np.abs(c), np.abs(si)); q = np.clip(u/.62, 0, 1); return s.B*q*c/m, s.B*q*si/m, np.where(u < .62, s.HB, s.HB*np.clip(1-(u-.62)/.38, 0, 1))
    def at(s, t):
        if t < 0: z = -.5*t*(90.-t*5.); P = np.stack([s.bx, s.by, s.bz+z], 1); return P, s.e0
        k = np.clip((t-2.2*s.late*(s.bz/s.HB))/(8.+5*s.late), 0, 1); k3 = 1-(1-k)**2.6; x, y = s.bx+(s.fx-s.bx)*k3, s.by+(s.fy-s.by)*k3; z = s.bz+(s.fz-s.bz)*(1-(1-k)**2.); r = np.hypot(x, y); z = np.maximum(z, mound(x, y)*min(1, t/3)+.6)
        # what is thrown off
        d = np.where(s.fly, 1., 0.); T_ = 13+9*s.v; h = np.clip(t/T_, 0, 1); arc = 4*h*(1-h)*(70+190*s.v)*(1-s.u*.3); out = h*(120+330*s.v*s.late); x += d*out*np.cos(s.a); y += d*out*np.sin(s.a); rr = np.hypot(x, y); z = np.where(s.fly, (z*(1-h)+h*(mound(x, y)+1.))+arc, z); q = np.clip(t/(10+8*s.late), 0, 1)
        q = np.where(s.fly, h, q); u0, w0 = s.e0; u1, w1 = s.e1; sp = spin(u0, w0, (1-q)*t*s.w); uu = sp[0]*(1-q)[:, None]+u1*q[:, None]; ww = sp[1]*(1-q)[:, None]+w1*q[:, None]; uu /= np.linalg.norm(uu, axis=1)[:, None]+1e-6; ww /= np.linalg.norm(ww, axis=1)[:, None]+1e-6; return np.stack([x, y, z], 1), (uu, ww)
    def core(s, t, na=96, nu=40):
        """What is under the pieces, so that nobody can look through the heap."""
        a = np.linspace(0, 2*math.pi, na, endpoint=False); u = np.linspace(0, 1, nu); A, U = np.meshgrid(a, u, indexing='ij'); A, U = A.ravel(), U.ravel(); e = RM*(1+.10*np.sin(3*A+1)+.06*np.sin(7*A+2.)); fx, fy = U*e*np.cos(A), U*e*np.sin(A); bx, by, bz = s.block(A, U); k = clamp(t/11.) if t > 0 else 0.; k3 = 1-(1-k)**2.6; z0 = -.5*t*(90.-t*5.) if t < 0 else 0.; x, y = bx+(fx-bx)*k3, by+(fy-by)*k3; z = bz+(mound(fx, fy)-bz)*(1-(1-k)**2)+z0; return np.stack([x*.985, y*.985, z-3.5], 1)
    def core_faces(s, na=96, nu=40): g = np.arange(na*nu).reshape(na, nu); j = np.roll(np.arange(na), -1); return np.stack([g[:, :-1], g[j][:, :-1], g[j][:, 1:], g[:, 1:]], -1).reshape(-1, 4)
    def blown(s, t):
        """t: frames after the drum. The ring runs out, everything jumps and lands spread over the floor."""
        P, (u, w) = s.at(60.)
        if t <= 0: return P, (u, w)
        r = np.hypot(P[:, 0], P[:, 1]); s0 = t-(r+140)/62.; T_ = 9+6*s.late; h = np.clip(s0/T_, 0, 1); o = 1-(1-h)**1.6; R = r+(np.maximum(s.rs, r*.6)-r)*o; a = s.a+(s.as_-s.a)*o; x, y = np.where(h > 0, R*np.cos(a), P[:, 0]), np.where(h > 0, R*np.sin(a), P[:, 1]); z = P[:, 2]*(1-h)+h*(.4+2.2*s.late)+4*h*(1-h)*(60+120*s.v); q = np.sin(math.pi*h)*9*s.w; return np.stack([x, y, z], 1), spin(u, w, q)
    def core_blown(s, t):
        V = s.core(60.); r = np.hypot(V[:, 0], V[:, 1]); h = np.clip((t-(r+140)/62.)/8., 0, 1); V[:, 2] = V[:, 2]*(1-smooth_(h))-6*smooth_(h); V[:, :2] *= (1+.5*h)[:, None]; return V
def smooth_(t): return t*t*(3-2*t)
def core_mat(): 
    m, k = fresh('mf-core', '#1B57F0', rough=.6, spec=.2)
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; v = N('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = .3; K_(N('ShaderNodeNewGeometry').outputs['Position'], v.inputs['Vector']); s = N('ShaderNodeSeparateColor'); K_(v.outputs['Color'], s.inputs[0]); K_(mix_(M('GREATER_THAN', s.outputs[0], .5), '#1B4FDC', '#C9D6F4'), b.inputs['Base Color'])
    return m
def strewn(H, n=9000, seed=9, r0=40., r1=950., FR=(0,), y0=None):
    """What lies on the floor afterwards."""
    g = np.random.default_rng(seed); r = r0+(r1-r0)*np.sqrt(g.uniform(0, 1, n)); a = g.uniform(0, 2*math.pi, n); P = np.stack([r*np.cos(a), r*np.sin(a), g.uniform(.4, 2.4, n)], 1); u, w = quat_R(g, n, 1); V = pieces(P, u, w); return confetti('strewn', [FR[0]], lambda f: V, n, H.root, seed)
def in_air(H, FR, fn, n=2600, seed=11, box=(-700, 700, -900, 700, 20, 760), keep=None, sc=1.):
    """Pieces in the air. fn(f) -> seconds of falling (0 holds them still)."""
    g = np.random.default_rng(seed); x0, x1, y0, y1, z0, z1 = box; B = np.stack([g.uniform(x0, x1, n), g.uniform(y0, y1, n), g.uniform(z0, z1, n)], 1)
    if keep: B = B[keep(B)]; n = len(B)
    u, w = quat_R(g, n, 0); v = g.uniform(3.5, 7., n); ph = g.uniform(0, 6.28, n); sp = g.normal(0, .35, n)
    def shape(f): t = fn(f); P = B.copy(); P[:, 0] += 14*np.sin(t*.16+ph); P[:, 1] += 10*np.cos(t*.13+ph*2); P[:, 2] = z0+(P[:, 2]-z0-v*t) % (z1-z0) if t else P[:, 2]; return pieces(P, *spin(u, w, sp*t), sc)
    S = [shape(f) for f in FR]
    return confetti('air', FR, lambda f, D=dict(zip(FR, S)): D[f], n, H.root, seed)

# ------------------------------------------------------------------ sixty organ pipes
def pipe_mat(FR, front, name='mp-chrome'):
    """Chrome with a band of light that runs up: front(f) is its height."""
    m = principled(name, '#E3E8F2', metal=1., rough=.085); 
    if m.get('done'): return m
    m['done'] = 1; b = nodes(m); nt, N, K, M = mathy(m); sp = N('ShaderNodeSeparateXYZ'); K(N('ShaderNodeNewGeometry').outputs['Position'], sp.inputs[0]); v = N('ShaderNodeValue'); d = M('SUBTRACT', v.outputs[0], sp.outputs[2]); g = M('ADD', M('EXPONENT', M('MULTIPLY', -1., M('POWER', M('DIVIDE', d, 16.), 2.))), M('MULTIPLY', M('MULTIPLY', M('GREATER_THAN', d, 0.), M('EXPONENT', M('MULTIPLY', d, -1/150.))), .55)); lw = N('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .4; K(M('MULTIPLY', M('MULTIPLY', g, 2.6), M('SUBTRACT', 1.1, lw.outputs['Facing'])), b.inputs['Emission Strength']); b.inputs['Emission Color'].default_value = (*lin('#9CC0FF'), 1); bake_value(nt, v.outputs[0].path_from_id('default_value'), FR, [float(front(f)) for f in FR]); return m
def pipe_parts(r, h):
    """One flue pipe: foot, languid, mouth with its two lips, body, open top."""
    ft = 26+r*1.6; body = [(1.6, 0), (2.2, .5), (r*.98, ft), (r, ft+.6), (r, h-1.2), (r+.35, h-.9), (r+.35, h), (r-.5, h), (r-.5, h-30)]; P = [(*lathe_part(body, 36), 0)]; w, mh = r*.80, r*.62; y = lambda x, e=0.: -math.sqrt(max((r+e)**2-x*x, 0)); X = np.linspace(-w, w, 9)
    V = [(x, y(x, .12), ft+1.2) for x in X]+[(x, y(x, .12), ft+1.2+mh) for x in X]; P.append((np.array(V), [(i, i+1, 10+i, 9+i) for i in range(8)], 1))        # the dark mouth
    top = [(x, y(x, .5), ft+1.2+mh+(1-abs(x)/w)*r*2.4) for x in X]; V = [(x, y(x, .5), ft+1.2+mh) for x in X]+top; P.append((np.array(V), [(i, i+1, 10+i, 9+i) for i in range(8)], 2)); lo = [(x, y(x, .5), ft+1.2-(1-abs(x)/w)*r*1.5) for x in X]; V = lo+[(x, y(x, .5), ft+1.2) for x in X]; P.append((np.array(V), [(i, i+1, 10+i, 9+i) for i in range(8)], 2)); return P
def pipes(H, FR, up, front, x0=0., y0=560.):
    """up(f, i, row) -> 0 in the floor .. 1 standing. Three rows of twenty, small in front, up to five metres behind."""
    cm, dk, gd = pipe_mat(FR, front), principled('mp-dark', '#03082A', rough=.7), principled('mc-gold', '#E9B04E', metal=1., rough=.18); n = 0
    for row, (y, h0, h1, r0, r1, m) in enumerate(((0, 120, 235, 9., 13., 20), (105, 235, 370, 12.5, 17., 20), (215, 350, 505, 16., 22., 20))):
        for i in range(m):
            u = (i+.5)/m*2-1; k = abs(u); w = .5+.5*math.cos(k*math.pi*2.) if row == 1 else (1-k)**1.1 if row == 2 else k; h = mix(h0, h1, w); r = mix(r0, r1, w); x = x0+u*(455+row*30)+(10 if row == 1 else 0); o = merged('pipe', pipe_parts(r, h), [cm, dk, gd], True, H.root); bake(o, FR, [Matrix.Translation((x, y0+y, (up(f, i, row)-1)*(h+20))) for f in FR]); c = lathe('collar', [(r+.8, 0), (r+.8, 2.2), (r+3.2, 2.0), (r+3.6, 0)], gd, 36, H.root, (x, y0+y, 0)); n += 1
    return n

def cards(H):
    """White and gold sails behind the lens: only metal sees them."""
    PL = Place((0, 0, 0), 90.)
    for x, y, z, w, h, k, hx in ((-620, -420, 420, 200, 900, 7., '#FFFFFF'), (-210, -760, 460, 130, 900, 6., '#EAF1FF'), (330, -700, 420, 90, 900, 8., '#FFB14A'), (720, -300, 420, 220, 900, 6., '#FFFFFF'), (0, -500, 930, 1200, 160, 5., '#DCE8FF')): m = mirror(PL, (x, y, z), (0, 650, 240), w, h, k, hx); m.parent = H.root

# ------------------------------------------------------------------ the dhol
def dhol(H, name='dhol'):
    """A barrel drum along the x axis, 86 cm long, 60 wide. Returns its empty; skins at x = -43 and 43; and the material values of the ring on the skin."""
    R = lambda x: 25.5+5.5*(1-(x/43.)**2); e = empty(name, (0, 0, 0), H.root); wd, k = fresh('md-wood', '#A8622C', rough=.26, coat=.6, coat_rough=.08)
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; q = noise(mapping(P, (.05, 1., 1.)), .35, 6, .62, 1.); K_(mix_(rng(q, .36, .64, 0, 1, True), '#6E3411', '#C27A38'), b.inputs['Base Color'])
    B = lathe('barrel', [(R(x)-1.5, x) for x in (-41,)]+[(R(x), x) for x in np.linspace(-41, 41, 36)]+[(R(41)-1.5, 41)], wd, 96, e); B.rotation_euler = (0, math.pi/2, 0); sk, k = fresh('md-skin', '#F6F2E8', rough=.5, spec=.3)
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; K_(mix_(rng(noise(P, .12, 5, .6), .35, .7, 0, 1, True), '#F8F6F0', '#E6DECB'), b.inputs['Base Color'])
    bl, gd, br = coat('md-hoop', '#1746DC', .30, .04), principled('md-rope', '#E7A93A', rough=.6, sheen=.3, sheen_tint='#FFE3A0'), principled('md-ropeb', '#1B52EA', rough=.6, sheen=.3, sheen_tint='#9FC0FF'); parts = []
    for q in (-1, 1):
        r = R(41); s = lathe('skin', [(0, 43.3), (r*.5, 43.2), (r-.6, 42.8), (r+.7, 42.2), (r+1.2, 41.), (r+1.2, 39.8)], sk, 96, e); s.rotation_euler = (0, q*math.pi/2, 0); a = np.linspace(0, 2*math.pi, 97); ring = lambda x, rr: np.stack([np.full(97, q*x), rr*np.cos(a), rr*np.sin(a)], 1); parts.append((*tube_mesh(ring(41., r+2.1), 1.35, 14, 1), 0)); parts.append((*tube_mesh(ring(38.2, r+1.7), .55, 10, 1), 1)); parts.append((*tube_mesh(ring(42.9, r-2.6), .28, 8, 1), 0))
    n = 20
    for i in range(n):                                                                      # rope from hoop to hoop, in a zigzag, blue one way and gold the other
        for d, mi in ((1, 1), (-1, 2)): x = np.linspace(-40, 40, 40); an = 2*math.pi*(i+(x/80+.5)*d*1.)/n; rr = R(x)+1.0+(.55 if d > 0 else 0)*0; parts.append((*tube_mesh(np.stack([x, rr*np.cos(an), rr*np.sin(an)], 1), .62, 10, 1), mi))
    merged('ropes', parts, [bl, gd, br], True, e); return e
def strap(H, P, w, mat, name='strap'):
    """A flat band along points (n, 3); its width lies along x of the drum."""
    P = np.asarray(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; W_ = np.cross(T, [0, 1., 0]); W_ /= np.linalg.norm(W_, axis=1)[:, None]; W_ = np.cross(T, W_); V = np.vstack([P-W_*w/2, P+W_*w/2]); n = len(P); o = mesh_obj(name, V, [(i, i+1, n+i+1, n+i) for i in range(n-1)], mat, True); so = o.modifiers.new('s', 'SOLIDIFY'); so.thickness = .4; return o

# ------------------------------------------------------------------ the garland
def flower_part(g, r, n=190):
    """A marigold: many small ruffled petals round a ball. (points, faces)"""
    i = np.arange(n)+.5; ph = np.arccos(1-2*i/n*.93); th = math.pi*(1+5**.5)*i+g.uniform(0, 6); d = np.stack([np.sin(ph)*np.cos(th), np.sin(ph)*np.sin(th), np.cos(ph)], 1); t = np.cross(d, g.normal(0, 1, (n, 3))); t /= np.linalg.norm(t, axis=1)[:, None]; b = np.cross(d, t); L = r*(.62+.3*g.uniform(0, 1, n))[:, None]; w = r*.25; V, F = [], []
    U = [(-.35, .0, .45), (.35, .0, .45), (-1, .55, .82), (0, .35, .86), (1, .55, .82), (-.8, .95, 1.0), (0, .75, 1.12), (.8, .95, 1.0)]; Q = [(0, 1, 4, 3), (0, 3, 2, 2), (2, 3, 6, 5), (3, 4, 7, 6)]
    for x, y, h in U: V.append(d*r*h+t*(x*w)+b*(y-.5)*r*.40+d*(y*r*.12))
    V = np.stack(V, 1).reshape(-1, 3); F = [tuple(dict.fromkeys(8*k+q for q in f)) for k in range(n) for f in Q]; return V, F
def garland(H, FR, state, n=27, seed=3, r=3.0, long=50.):
    """A heavy garland round the neck of the microphone. state(f) -> (height above its place, how wide the loop is 0..1, swing left/right, swing to and fro)"""
    g = np.random.default_rng(seed); mats = []
    for nm, a, b_ in (('mg-or', '#FF8A10', '#C24E00'), ('mg-ye', '#FFC21F', '#E08A00')):
        m, k = fresh(nm, a, rough=.65, spec=.2, sheen=.3, sheen_tint='#FFE2A0'); mats.append(m)
    parts = [flower_part(g, r*g.uniform(.94, 1.08)) for _ in range(n)]; cnt = [len(p[0]) for p in parts]; F, b, MI = [], 0, []
    for i, (V, f) in enumerate(parts): F += [tuple(q+b for q in t) for t in f]; b += len(V); MI += [0 if i % 2 else 1]*len(f)
    U = np.arange(n)/n; Rn = [Matrix.Rotation(g.uniform(0, 6.28), 3, Vector(g.normal(0, 1, 3)).normalized()) for _ in range(n)]; L0 = [p[0] @ np.array(R).T for p, R in zip(parts, Rn)]
    def curve_(dz, wide, sx, sy):
        a = np.linspace(-math.pi, math.pi, 400); d = (1+np.cos(a))/2; hang = d**.92*long*(1-.55*wide); x = np.sin(a)*(5.4+4.6*d+(11-4*d)*wide); y = 5.2-d*(13.+13*wide)-5.*np.sin(math.pi*d)*(1-wide); z = ZC+2.-hang; x = x+sx*d*d*long; y = y+sy*d*d*long; z = z+dz+(sx*sx+sy*sy)*d*20; P = np.stack([x, y, z], 1); q = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; return np.stack([np.interp((U+.5/n)*q[-1], q, P[:, i]) for i in range(3)], 1)
    def shape(f): C_ = curve_(*state(f)); return np.vstack([l+c for l, c in zip(L0, C_)])
    o = mesh_obj('garland', shape(FR[0]), F, mats, True, H.root); o.data.polygons.foreach_set('material_index', MI); shape_anim(o, FR, [shape(f) for f in FR]); return o

# ------------------------------------------------------------------ haze close to the floor
def fog(H, FR, dens, seed=1, n=6, z1=70., hex_='#7FA8FF'):
    """Sheets of drifting mist, seen from low down. dens(f) 0..1"""
    for i in range(n):
        m = bpy.data.materials.new('mfog%d' % i); m.use_nodes = True; m.node_tree.nodes.clear(); nt, N, K, M = mathy(m); P = N('ShaderNodeNewGeometry').outputs['Position']; mp = N('ShaderNodeMapping'); K(P, mp.inputs[0]); bake_value(nt, mp.inputs['Location'].path_from_id('default_value'), FR, [float(f)*(2.2+.5*i)+i*400 for f in FR]); nz = N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = .006; nz.inputs['Detail'].default_value = 5; nz.inputs['Roughness'].default_value = .55; K(mp.outputs[0], nz.inputs['Vector']); r = N('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHSTEP'; r.inputs[1].default_value = .40; r.inputs[2].default_value = .72; K(nz.outputs[0], r.inputs[0]); d = N('ShaderNodeValue'); bake_value(nt, d.outputs[0].path_from_id('default_value'), FR, [float(dens(f)) for f in FR]); a = M('MULTIPLY', M('MULTIPLY', r.outputs[0], .34), d.outputs[0]); e, t, mx, o = N('ShaderNodeEmission'), N('ShaderNodeBsdfTransparent'), N('ShaderNodeMixShader'), N('ShaderNodeOutputMaterial'); e.inputs[0].default_value = (*lin(hex_), 1); e.inputs[1].default_value = .8; K(a, mx.inputs[0]); K(t.outputs[0], mx.inputs[1]); K(e.outputs[0], mx.inputs[2]); K(mx.outputs[0], o.inputs[0]); z = 6+z1*(i/(n-1))**1.3; q = quad('fog', [(-HW, -900, z), (HW, -900, z), (HW, YB, z), (-HW, YB, z)], m, H.root); q.visible_shadow = q.visible_diffuse = q.visible_glossy = False
# ------------------------------------------------------------------ soap bubbles as big as heads
def bubble_mat():
    m = bpy.data.materials.get('mb-soap')
    if m: return m
    m = bpy.data.materials.new('mb-soap'); m.use_nodes = True; m.node_tree.nodes.clear(); nt, N, K, M = mathy(m); lw = N('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5; fc = lw.outputs['Facing']; P = N('ShaderNodeTexCoord').outputs['Object']; nz = N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = .13; nz.inputs['Detail'].default_value = 3; nz.inputs['Distortion'].default_value = 1.4; K(P, nz.inputs['Vector']); c = N('ShaderNodeValToRGB'); K(M('FRACT', M('ADD', M('MULTIPLY', nz.outputs[0], 2.2), M('MULTIPLY', fc, 1.6))), c.inputs[0]); e = c.color_ramp.elements; e[0].color = (*lin('#BFD6FF'), 1); e[1].color = (*lin('#BFD6FF'), 1)
    for p, h in ((.25, '#3F83FF'), (.5, '#FFFFFF'), (.72, '#FFC25E')): x = e.new(p); x.color = (*lin(h), 1)
    g, t, em, ad, mx, o = N('ShaderNodeBsdfGlossy'), N('ShaderNodeBsdfTransparent'), N('ShaderNodeEmission'), N('ShaderNodeAddShader'), N('ShaderNodeMixShader'), N('ShaderNodeOutputMaterial'); g.inputs['Roughness'].default_value = .02; K(c.outputs[0], g.inputs[0]); K(c.outputs[0], em.inputs[0]); K(M('MULTIPLY', M('POWER', fc, 3.), 1.6), em.inputs[1]); K(M('ADD', .05, M('MULTIPLY', M('POWER', fc, 2.2), .75)), mx.inputs[0]); K(t.outputs[0], mx.inputs[1]); K(g.outputs[0], ad.inputs[0]); K(em.outputs[0], ad.inputs[1]); K(ad.outputs[0], mx.inputs[2]); K(mx.outputs[0], o.inputs[0]); return m
def bubbles(H, FR, time, spots=None, n=30, seed=6, box=(-190, 190, -120, 420, 60, 380)):
    """time(f): how long they have been drifting. They wobble while they move."""
    g = np.random.default_rng(seed); m = bubble_mat(); x0, x1, y0, y1, z0, z1 = box; S = list(spots or [])+[(g.uniform(x0, x1), g.uniform(y0, y1), g.uniform(z0, z1), g.uniform(8, 14)) for _ in range(n)]
    src = ball('bub', 1., m, seg=56, parent=H.root); src.hide_render = True
    for i, (x, y, z, r) in enumerate(S):
        o = link(bpy.data.objects.new('bubble', src.data), H.root); o.visible_shadow = False; a, b_, vx, vz = g.uniform(0, 6.28), g.uniform(.25, .4), g.uniform(.5, 1.6), g.uniform(.5, 1.5); M = []
        for f in FR: t = time(f); w = .055*math.sin(t*b_*1.7+a); M.append(Matrix.LocRotScale(Vector((x+vx*t+5*math.sin(t*.11+a), y+3*math.sin(t*.09+a*2), z+vz*t+4*math.sin(t*.13+a))), Quaternion((0, 0, 1), a), Vector((r*(1+w), r*(1-w*.5), r*(1-w)))))
        bake(o, FR, M)
# ------------------------------------------------------------------ eight metres of velvet
def curtain(H, FR, open_, y=300., w=640., h=800., x0=0., zb=2.):
    """Two halves on a rail. open_(f): 0 shut, 1 gathered at the sides; the hem comes after the rail."""
    v = velvet('mv-velvet', '#1140D0', '#9CBCFF'); nu, nv = 190, 34; u, k = np.linspace(0, 1, nu), np.linspace(0, 1, nv); U, K_ = np.meshgrid(u, k, indexing='ij'); g = np.random.default_rng(3); ph = np.cumsum(1+.45*np.sin(np.arange(nu)*.11+1)); ph = ph/ph[-1]*13*2*math.pi
    for q in (-1, 1):
        def shape(f, q=q):
            o_ = open_(f); lag = lambda kk: smooth_(np.clip((o_*1.35-kk*.35), 0, 1)); L_ = lag(K_); X = w/2*(1-U)*(1-.80*L_)+w/2*L_*1.0; A = 11*(1+1.1*L_)*(.75+.4*K_); vel = math.sin(math.pi*clamp(o_)); Y = A*np.sin(ph[:, None]+K_*.5)+8*np.sin(ph[:, None]*.37+1)*K_-60*vel*K_**1.5*np.sin(math.pi*U*.9+.2); X = X+3*np.cos(ph)[:, None]; Z = h-(h-zb)*K_+22*vel*K_**2*np.sin(ph[:, None]*.25+2); return np.stack([x0+q*X, y+Y, Z], -1).reshape(-1, 3)
        F = [tuple(f) for f in grid(nu, nv)]; o = mesh_obj('curtain', shape(FR[0]), F if q < 0 else [f[::-1] for f in F], v, True, H.root); shape_anim(o, FR, [shape(f) for f in FR])
    tube('rail', [(x0-w/2-40, y, h+6), (x0+w/2+40, y, h+6)], 3.4, principled('mc-gold', '#E9B04E', metal=1., rough=.18), 20, 4, H.root)
# ------------------------------------------------------------------ the mirror ball
def mirror_ball(H, FR, place, turn, R=46., lit=lambda f: 1., hw=HW, yb=YB, yf=YF, n=1000):
    """place(f) -> (x, y, z), turn(f) -> degrees. Its flecks of light run over the walls and the floor."""
    nb = 34; V, F, b = [], [], 0
    for i in range(nb):
        t0, t1 = math.pi*(i+.04)/nb, math.pi*(i+.96)/nb; m = max(4, int(2*nb*math.sin((t0+t1)/2)))
        for j in range(m): a0, a1 = 2*math.pi*(j+.04)/m, 2*math.pi*(j+.96)/m; V += [(R*math.sin(t)*math.cos(a), R*math.sin(t)*math.sin(a), R*math.cos(t)) for t, a in ((t0, a0), (t1, a0), (t1, a1), (t0, a1))]; F.append((b, b+1, b+2, b+3)); b += 4
    e = empty('mball', (0, 0, 0), H.root); mesh_obj('tiles', V, F, principled('mm-tile', '#EDF1F8', metal=1., rough=.03), False, e); ball('coreb', R*.985, principled('mm-core', '#07103F', rough=.4), seg=48, parent=e); gd = principled('mc-gold', '#E9B04E', metal=1., rough=.18); lathe('cap', [(0, R+5), (3, R+5), (3.4, R+1), (12, R-1.4), (13, R-2.6)], gd, 40, e); c = empty('chain', (0, 0, 0), H.root); tube('wire', [(0, 0, R+4), (0, 0, 900)], .8, principled('mc-chrome', '#DDE2EC', metal=1., rough=.11), 12, 2, c)
    bake(e, FR, [Matrix.Translation(place(f)) @ Matrix.Rotation(math.radians(turn(f)), 4, 'Z') for f in FR]); bake(c, FR, [Matrix.Translation(place(f)) for f in FR])
    g = np.random.default_rng(8); th = np.arccos(g.uniform(-.95, .75, n)); a0 = g.uniform(0, 6.28, n); sz = g.uniform(6., 12., n)
    def dots(f):
        p = np.array(place(f)); a = a0+math.radians(turn(f)); d = np.stack([np.sin(th)*np.cos(a), np.sin(th)*np.sin(a), np.cos(th)], 1); T = np.full(n, 1e9); ax = np.zeros(n, int)
        for k, lo, hi in ((0, -hw+18, hw-18), (1, yf+20, yb-18), (2, .8, 1e6)): q = np.where(d[:, k] > 0, (hi-p[k])/np.maximum(d[:, k], 1e-6), (lo-p[k])/np.minimum(d[:, k], -1e-6)); ax = np.where(q < T, k, ax); T = np.minimum(T, q)
        c = p+d*T[:, None]; E = np.eye(3); u = E[(ax+1) % 3]; w = E[(ax+2) % 3]; u1 = u-d*(u*d).sum(1)[:, None]*0; s_ = sz*(T/900.)**.5*(c[:, 1] > (150 if hw < HW else -1e9)); st = np.minimum(1/np.maximum(np.abs(d[np.arange(n), ax]), .3), 2.2); return np.stack([c-u1*s_[:, None]*st[:, None], c-w*s_[:, None], c+u1*s_[:, None]*st[:, None], c+w*s_[:, None]], 1).reshape(-1, 3)
    o = mesh_fast('flecks', dots(FR[0]), np.arange(4*n).reshape(-1, 4), [glow('mm-fleck', '#EAF2FF', FR, lambda f: 5.*lit(f))], H.root); shape_anim(o, FR, [dots(f) for f in FR]); o.visible_shadow = o.visible_diffuse = False
# ------------------------------------------------------------------ two hundred chairs
def chairs(H, FR, q, rows=10, half=10, y0=-300., dy=92., dx=54., aisle=110., gold=False, tip=None):
    """q(f, distance from the microphone, k) -> 0 stands open, 1 lies shut on its back. They face the stage (+y)."""
    mats = [coat('mk-white', '#F4F6FC', .32, .05, spec=.5), coat('mk-seat', '#1B52EA', .40, .05, spec=.4), principled('mk-foot', '#10163A', rough=.6), coat('mk-white', '#F4F6FC', .32, .05, spec=.5)]; src = []
    for V, F, mi in chair_parts(): o = mesh_obj('chs', V, F, mats); o.data.polygons.foreach_set('material_index', mi); src.append(o.data); bpy.data.objects.remove(o)
    k = 0
    for r in range(rows):
        for c in range(half):
            for s in (-1, 1):
                x, y = s*(aisle+dx*(c+.5)-dx/2+27), y0-r*dy; B = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(-math.atan2(x, 900-y)*-.55*-1, 4, 'Z'); d = math.hypot(x, y); P = [chair_pose(*q(f, d, k)) for f in FR]
                for i, me in enumerate(src): o = link(bpy.data.objects.new('ch', me), H.root); bake(o, FR, [B @ p[i] for p in P])
                k += 1
# ------------------------------------------------------------------ the carpet
def carpet(H, FR, laid, y0=-1690., y1=-17., W_=150., T=.9, core=7.):
    """A roll of blue carpet comes from the door and stops at the foot of the stand. laid(f): how many cm are down."""
    m, k = fresh('mc-pile', '#1B52EA', rough=.95, spec=.06, sheen=.35, sheen_tint='#9FC0FF')
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeUVMap').outputs[0]; K_(bump(noise(P, 1.4, 4, .7), .7, .3), b.inputs['Normal']); K_(mix_(rng(noise(P, .9, 4, .7), .35, .65, 0, 1, True), '#123FC4', '#2A62F5'), b.inputs['Base Color'])
    L_ = y1-y0; sg = np.r_[np.arange(0, L_-1, 4.), L_]; w = np.linspace(-1, 1, 9)
    def verts(x):
        x = min(x, L_); r0 = math.sqrt(core**2+T*max(0., L_-x)/math.pi); rest = np.maximum(sg-x, 0); r = np.sqrt(np.maximum(r0**2-T*rest/math.pi, core**2*.9)); th = 2*math.pi*(r0-r)/T; fl = sg <= x; gone = clamp((L_-x)/60.); out = []
        for side in (1, 0): rr = r-(T if side else 0); Y = np.where(fl, sg, x+rr*np.sin(th)); Z = np.where(fl, T if side else 0., r0-rr*np.cos(th))+.12; out.append(np.stack([np.repeat(w[None]*W_/2, len(sg), 0), np.repeat((y0+Y)[:, None], 9, 1), np.repeat(Z[:, None], 9, 1)], -1).reshape(-1, 3))
        return np.vstack(out)
    n = len(sg)*9; F = grid(len(sg), 9); e = lambda i, j: i*9+j; rim = [(e(i, 0), e(i, 0)+n, e(i+1, 0)+n, e(i+1, 0)) for i in range(len(sg)-1)]+[(e(i, 8), e(i+1, 8), e(i+1, 8)+n, e(i, 8)+n) for i in range(len(sg)-1)]+[(e(len(sg)-1, j), e(len(sg)-1, j)+n, e(len(sg)-1, j+1)+n, e(len(sg)-1, j+1)) for j in range(8)]; o = mesh_obj('carpet', verts(laid(FR[0])), [tuple(f)[::-1] for f in F]+[tuple(f+n) for f in F]+rim, m, True, H.root); uv = np.stack([np.repeat(w[None]*W_/2, len(sg), 0), np.repeat(sg[:, None], 9, 1)], -1).reshape(-1, 2); uvs(o, np.vstack([uv, uv])); shape_anim(o, FR, [verts(laid(f)) for f in FR]); return L_
def laid_end(y0=-1690., y1=-17.): return y1-y0
# ------------------------------------------------------------------ fountains of golden sparks
def sparks(H, FR, time, xs=(-150., 150.), y=60., n=1100, seed=5, high=430., len_=1., lamp=1.):
    """time(f): frames since they were lit; more than 40 is steady. Each spark is a thin streak along its own path."""
    g = np.random.default_rng(seed); N = n*len(xs); life = g.uniform(17, 34, N); born = g.uniform(0, 1, N)*life; sx = np.repeat(np.array(xs), n); v = g.normal(0, 1, (N, 3))*[1.35, 1.35, 0]; vz = g.uniform(.55, 1., N)*math.sqrt(2*1.0*high); G = 1.0; wd = g.uniform(.22, .62, N)
    def pos(a): a = a[:, None]; return np.concatenate([sx[:, None]+v[:, :1]*a, y+v[:, 1:2]*a, 8+vz[:, None]*a-.5*G*a*a], 1)
    a_ = 2*math.pi*np.arange(3)/3
    def shape(f):
        t = time(f); ag = np.mod(t+born, life); alive = (ag <= t); ag = np.where(alive, ag, 0); P, Q = pos(ag), pos(np.maximum(ag-.95*len_, 0)); P[:, 2] = np.maximum(P[:, 2], .5); Q[:, 2] = np.maximum(Q[:, 2], .5); D = P-Q; D /= np.linalg.norm(D, axis=1)[:, None]+1e-6; U = np.cross(D, [0, 1., 0]); U /= np.linalg.norm(U, axis=1)[:, None]+1e-6; W = np.cross(D, U); r = (wd*np.clip((life-ag)/7., 0, 1)*alive)[:, None]; R = [P]+[Q*.35+P*.65+r*(math.cos(e)*U+math.sin(e)*W) for e in a_]+[Q]; return np.stack(R, 1).reshape(-1, 3)
    f0 = np.array([(0, 1, 2), (0, 2, 3), (0, 3, 1), (4, 2, 1), (4, 3, 2), (4, 1, 3)]); on = lambda f: 1. if time(f) > 0 else 0.; o = mesh_fast('sparks', shape(FR[0]), (f0[None]+5*np.arange(N)[:, None, None]).reshape(-1, 3), [glow('ms-spark', '#FFC163', FR, lambda f: 26*on(f))], H.root); shape_anim(o, FR, [shape(f) for f in FR]); o.visible_shadow = o.visible_diffuse = False; bd = principled('ms-pot', '#0A1550', rough=.35)
    for x in xs: lathe('pot', [(0, 9), (5, 9), (7, 8), (8, 0)], bd, 32, H.root, (x, y, 0)); l = area('spk', (x, y-6, 150), (x*.2, y-80, 60), 60, 1., '#FFA63A', 260); l.parent = H.root; l.visible_glossy = False; bake_value(l.data, 'energy', FR, [max(1., 9e5*lamp*on(f)*(1+.12*math.sin(f*2.1+x))) for f in FR])
# ------------------------------------------------------------------ the banner
def banner(H, FR, down, y=330., w=460., h=620., zt=790., x0=0., flip=False):
    """down(f): 0 rolled up .. 1 hanging; the end swings out and snaps."""
    im = ink_mask(['Check.'], 292*(w/460.)*.80, .56, .5, 'ExpandedExtraBold', w=1080, h=int(1080*h/w)); im = im[:, ::-1] if flip else im; m = satin('mn-sat', '#1448E0', '#3F7BFF', im); nu, nv = 40, 90; u, k = np.linspace(-1, 1, nu), np.linspace(0, 1, nv); U, K_ = np.meshgrid(u, k, indexing='ij')
    def shape(f): d, sw = down(f); L_ = K_*h*d; r = np.maximum(K_-.0, 0); Y = 7*np.sin(K_*9+U*1.2)*(.25+.75*K_)*(1-.5*abs(sw))+sw*90*K_**1.6+2.5*np.sin(U*8+K_*5); return np.stack([x0+U*w/2, y-Y, zt-L_*(1-.06*abs(sw)*K_)], -1).reshape(-1, 3)
    o = mesh_obj('banner', shape(FR[0]), [tuple(f) for f in grid(nu, nv)], m, True, H.root); uvs(o, np.stack([(U+1)/2, 1-K_], -1).reshape(-1, 2)); shape_anim(o, FR, [shape(f) for f in FR]); gd = principled('mc-gold', '#E9B04E', metal=1., rough=.18); tube('pole', [(x0-w/2-14, y, zt+2), (x0+w/2+14, y, zt+2)], 3.2, gd, 24, 5, H.root); p = tube('weight', [(-w/2-8, 0, 0), (w/2+8, 0, 0)], 2.4, gd, 24, 5, H.root); M = []
    for f in FR: S = shape(f).reshape(nu, nv, 3)[:, -1].mean(0); M.append(Matrix.Translation((x0, S[1], S[2])))
    bake(p, FR, M)

# ------------------------------------------------------------------ everything at once, held still
def chaos(H, FR, time, mic_turn, seed=0, dh=None, seats=8, side=1):
    """All of the show round the microphone, seen from the stage towards the door. time(f): 0 while everything hangs in the air. mic_turn(f): degrees; 180 looks at the lens, 0 at the door."""
    m = Mic(parent=H.root); R_ = [Matrix.Rotation(math.radians(mic_turn(f)), 4, 'Z') for f in FR]; bake(m.neck, FR, R_); gd = garland(H, [FR[0]], lambda f: (0, 0, .03, 0)); bake(gd, FR, R_); carpet(H, [FR[0]], lambda f: laid_end()); strewn(H, n=11000, FR=FR); chairs(H, [FR[0]], lambda f, d, k: (0, 0, 0), rows=seats, half=7)
    in_air(H, FR, lambda f: time(f), 3800, box=(-520, 520, -1100, 110, 20, 640), keep=lambda B: (np.hypot(B[:, 0], B[:, 1]) > 26)); bubbles(H, FR, lambda f: 30+time(f), [(-60, 40, 176, 9), (58, -40, 205, 13), (-86, -60, 222, 12), (22, -120, 232, 11), (84, 24, 130, 10), (-30, -160, 150, 12), (120, -140, 160, 13)], 26, box=(-260, 260, -700, -120, 90, 420)); sparks(H, FR, lambda f: 60+time(f), xs=(-215., 215.), y=-210., len_=1., lamp=.16)
    dq = empty('dq', (side*112, -150, 270), H.root); dq.rotation_euler = (0, 0, math.radians(150 if side > 0 else 30)); d = dhol(H); d.parent = dq; web = weave('md-web', '#1B52EA', .5)
    for q in (-1, 1): st = strap(H, [(q*36*(1-u)**.9, 0, 34+470*u) for u in np.linspace(0, 1, 30)], 7., web); st.parent = d
    M = empty('stickp', (0, 0, 0), d); u = np.linspace(0, 1, 40); tube('stick', np.stack([4.-9*np.sin(u*math.pi)*.6-5.5*u**6, 0*u, 38-41*u], 1), 1.05, principled('md-stick', '#D9A15A', rough=.35, coat=.4), 20, 5, M); dl = area('drl', (side*20, 60, 360), (side*112, -150, 270), 60, 1.2e5, '#FFF6E8'); dl.parent = H.root; dl.visible_glossy = False; dl.data.spread = math.radians(50); dh = dh or (lambda f: (0., 38.)); bake(d, FR, [Matrix.Rotation(math.radians(dh(f)[0]), 4, 'Y') for f in FR]); bake(M, FR, [Matrix.Translation((44.6, 0, 38)) @ Matrix.Rotation(math.radians(-dh(f)[1]), 4, 'Y') @ Matrix.Translation((0, 0, -38)) for f in FR]); return m

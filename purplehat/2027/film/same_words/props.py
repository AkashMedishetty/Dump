"""Same Words: every hero prop is punctuation first, hardware second. Planar in XZ, stem on the Z axis, 1 unit = 1 m."""
import math, numpy as np, bpy
from mathutils import Vector, Matrix
from phe3d.core import *

# ------------------------------------------------------------------ the question mark every prop is built on
def qspine(R, stem, a0=200, a1=-60, n=90):
    """Hook round the origin, a reverse curve of the same radius, then a plumb stem on x=0. Returns points and the stem's end."""
    p = [(R*math.cos(a), 0, R*math.sin(a)) for a in np.linspace(math.radians(a0), math.radians(a1), n)]
    x0, z0 = p[-1][0], p[-1][2]; cx, cz = 2*x0, 2*z0
    p += [(cx+R*math.cos(a), 0, cz+R*math.sin(a)) for a in np.linspace(math.radians(180+a1), math.radians(180), n//3)[1:]]
    x1, z1 = p[-1][0], p[-1][2]; k = max(2, int(stem/(R*.08)))
    p += [(0, 0, z1-stem*i/k) for i in range(1, k+1)]
    return np.array(p), z1-stem

def fbm1(x, seed=0, octs=4):
    r = np.random.default_rng(seed); y = np.zeros_like(x, float)
    for o in range(octs): y += np.sin(x*2**o*r.uniform(.8, 1.2)+r.uniform(0, 6.28))*.5**o
    return y/1.6

def nz(m): nt = m.node_tree; return nt, nt.nodes.new, nt.links.new, next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')

# ------------------------------------------------------------------ materials
def mat_cloth(name, hex_, thread=.00036, wet=.5, sheen=.25, trans=.0):
    """Umbrella pongee: a fine twill, darker and glossier where it is soaked."""
    m = principled(name, hex_, rough=.5, sheen=sheen, sheen_tint='#FFFFFF', spec=.5, sss=.12, sss_radius=(1, 1, 1.1)); nt, N, K, b = nz(m); b.inputs['Subsurface Scale'].default_value = .003; b.inputs['Anisotropic'].default_value = .35
    if m.get('done'): return m
    uv = N('ShaderNodeUVMap'); sep = N('ShaderNodeSeparateXYZ'); K(uv.outputs[0], sep.inputs[0])
    def wave(sock, scale):
        mu = N('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = scale; K(sock, mu.inputs[0]); s = N('ShaderNodeMath'); s.operation = 'SINE'; K(mu.outputs[0], s.inputs[0]); return s.outputs[0]
    ad = N('ShaderNodeMath'); K(sep.outputs[0], ad.inputs[0]); K(sep.outputs[1], ad.inputs[1]); tw = wave(ad.outputs[0], 2*math.pi/thread/1.4); w2 = wave(sep.outputs[0], 2*math.pi/thread)
    mx = N('ShaderNodeMath'); K(tw, mx.inputs[0]); K(w2, mx.inputs[1]); bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = .16; bp.inputs['Distance'].default_value = .0002; K(mx.outputs[0], bp.inputs['Height'])
    tc = N('ShaderNodeTexCoord'); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 26; n.inputs['Detail'].default_value = 7; n.inputs['Roughness'].default_value = .6; K(tc.outputs['Object'], n.inputs['Vector'])
    wr = N('ShaderNodeTexNoise'); wr.inputs['Scale'].default_value = 60; wr.inputs['Detail'].default_value = 2; K(tc.outputs['Object'], wr.inputs['Vector'])
    b2 = N('ShaderNodeBump'); b2.inputs['Strength'].default_value = .10; b2.inputs['Distance'].default_value = .0016; K(wr.outputs[0], b2.inputs['Height']); K(bp.outputs[0], b2.inputs['Normal']); K(b2.outputs[0], b.inputs['Normal'])
    mr = N('ShaderNodeMapRange'); mr.inputs[1].default_value = .42; mr.inputs[2].default_value = .62; mr.inputs[3].default_value = .50; mr.inputs[4].default_value = .50-wet*.32; K(n.outputs[0], mr.inputs[0]); K(mr.outputs[0], b.inputs['Roughness'])
    cr = N('ShaderNodeMix'); cr.data_type = 'RGBA'; m2 = N('ShaderNodeMapRange'); m2.inputs[1].default_value = .42; m2.inputs[2].default_value = .62; K(n.outputs[0], m2.inputs[0]); K(m2.outputs[0], cr.inputs['Factor'])
    c = lin(hex_); cr.inputs[6].default_value = (*c, 1); cr.inputs[7].default_value = (*[x*(1-.24*wet) for x in c], 1); K(cr.outputs[2], b.inputs['Base Color'])
    m['done'] = 1; return m

def mat_steel(name='steel', rough=.2, hex_='#C6CAD4', brushed=0.): return principled(name, hex_, rough=rough, metal=1., bump=(900, brushed, .0002) if brushed else None)

def mat_water(name='water', hex_='#FFFFFF', emit=0., emit_hex=BLUE, density=0.):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K = nt.nodes.new, nt.links.new
    g = N('ShaderNodeBsdfGlass'); g.inputs['IOR'].default_value = 1.333; g.inputs['Roughness'].default_value = 0; g.inputs['Color'].default_value = (*lin(hex_), 1); o = N('ShaderNodeOutputMaterial')
    if emit:
        e = N('ShaderNodeEmission'); e.inputs[0].default_value = (*lin(emit_hex), 1); e.inputs[1].default_value = emit; ad = N('ShaderNodeAddShader'); K(g.outputs[0], ad.inputs[0]); K(e.outputs[0], ad.inputs[1]); K(ad.outputs[0], o.inputs[0])
    else: K(g.outputs[0], o.inputs[0])
    return m

# ------------------------------------------------------------------ 1. the umbrella
def umbrella(M, R=.062, rod=.0112, neck=.006, length=.186, r_max=.0222, r_hem=.0168, r_tip=.0074, panels=8, drops=0, seed=4):
    """Hangs by its crook, tip down: from the front a question mark, from the side a tapered exclamation mark."""
    root = empty('umbrella'); sp, zc = qspine(R, neck); tube('crook', sp, rod, M['lacquer'], seg=64, cap=14, parent=root)
    k = 9; tube('crookcap', sp[:k], rod*1.03, M['steel'], seg=64, cap=14, parent=root); d = Vector(sp[k]-sp[k-1]).normalized()
    rg = lathe('capring', [(rod*1.0, -.0010), (rod*1.10, -.0008), (rod*1.12, 0), (rod*1.10, .0008), (rod*1.0, .0010)], M['steel'], parent=root); rg.location = sp[k-1]; rg.rotation_mode = 'QUATERNION'; rg.rotation_quaternion = d.to_track_quat('Z', 'Y')
    lathe('collar', [(0, zc+.006), (rod*1.02, zc+.006), (rod*1.10, zc+.0045), (rod*1.10, zc+.0015), (rod*1.03, zc+.0006), (rod*1.03, zc-.0006), (rod*1.14, zc-.0016), (rod*1.16, zc-.008), (rod*1.02, zc-.011), (rod*.8, zc-.012), (rod*.8, zc-.03)], M['steel'], parent=root)
    # furled canopy: every panel wraps over the next like a cigar leaf; the free edges run down in a slow twist
    zt = zc-.0115; zb = zt-length; nz_ = 240; per = 60; rng = np.random.default_rng(seed)
    ph = np.concatenate([np.linspace(0, .90, per-20, endpoint=False), np.linspace(.90, 1, 20, endpoint=False)]); th0 = np.concatenate([(k+ph)/panels*2*math.pi for k in range(panels)]); phs = np.tile(ph, panels); kk = np.repeat(np.arange(panels), per)
    step = rng.uniform(.75, 1.25, panels)[kk]; off = (rng.uniform(-.16, .16, panels)); offk = off[kk]*(1-phs)+off[(kk+1) % panels]*phs; V = []; UV = []; tz = np.array([0, .05, .14, .30, .39, .45, .62, .82, .95, 1.]); rz = np.array([r_hem, r_hem*1.06, r_max*.985, r_max*1.02, r_max*.90, r_max*.965, r_max*.86, r_max*.62, r_tip*1.12, r_tip])
    from scipy.interpolate import PchipInterpolator
    prof_r = PchipInterpolator(tz, rz); xg = np.linspace(0, 2*np.pi, 512, endpoint=False)
    long_ = [sum(rng.uniform(.3, 1)*np.sin(n*xg+rng.uniform(0, 6.28)) for n in range(9, 40, 4))/4 for _ in range(4)]          # tension creases that run the length of a panel
    for i in range(nz_+1):
        t = i/nz_; z = zt-length*t; tw = -1.75*t-.10*math.sin(3*t+1); Rb = float(prof_r(t))
        edge = np.clip((phs-.945)/.055, 0, 1); e = edge*edge*(3-2*edge); shell = np.sin(np.pi*np.clip(phs/.945, 0, 1)*.5)**1.2                       # convex leaf, then a hard drop at its edge
        h = (.0044*(1-t)**.6+.0008)*step; r = Rb-h*.62+h*shell*(1-e)+Rb*.030*np.sin(np.pi*phs)*(1-e)
        w = t*3; a0 = int(w) % 4; f = w-int(w); cr = (1-f)*np.interp(th0, xg, long_[a0], period=2*np.pi)+f*np.interp(th0, xg, long_[(a0+1) % 4], period=2*np.pi)
        r = r+.00017*cr*(1-.45*t)*(1+3.2*math.exp(-((t-.39)/.045)**2)+1.2*math.exp(-((t-.97)/.06)**2))
        if t < .10: r = r+(.0022*(phs)**2*(1-e)+.0012*np.sin(phs*np.pi*2+kk))*(1-t/.10)**1.6                                                    # the hem relaxes and flares
        a = th0+tw+offk*(1-.7*t); hem = (.0075*np.cos(np.pi*np.clip(phs/.945, 0, 1)*2)-.0075)*.5*max(0, 1-t*10)
        V += list(np.stack([r*np.cos(a), r*np.sin(a), z+hem], 1)); UV += list(np.stack([th0*r_max*1.5, np.full_like(a, z)], 1))
    m = len(th0); F = [(i*m+k, i*m+(k+1) % m, (i+1)*m+(k+1) % m, (i+1)*m+k) for i in range(nz_) for k in range(m)]
    c = mesh_obj('canopy', V, F, M['cloth'], parent=root); uv = c.data.uv_layers.new(name='UVMap'); li = np.empty(len(c.data.loops), int); c.data.loops.foreach_get('vertex_index', li); uv.data.foreach_set('uv', np.array(UV, np.float32)[li].ravel())
    sol = c.modifiers.new('s', 'SOLIDIFY'); sol.thickness = .0005; sol.offset = -1
    P = np.array(V); hem_i = np.arange(m); tube('hem', [P[i]*[1.004, 1.004, 1]+[0, 0, -.0016] for i in list(hem_i[::3])+[0]], .00042, M['thread'], seg=6, cap=1, parent=root)      # stitched hem
    lathe('throat', [(rod*.8, zt-.004), (r_hem*.93, zt-.008), (r_hem*.9, zt-.03)], M['cloth_in'], parent=root)
    for k in range(panels):                                                                                                                       # rib ends
        i = k*per+int(per*.60); p = P[i]; q = np.array([p[0]*1.05, p[1]*1.05, zt+.0035]); ball(f'rib{k}', .0015, M['steel'], q, 24, parent=root); tube(f'ribt{k}', [q, p*[1.03, 1.03, 1]+[0, 0, -.006]], .0008, M['steel'], seg=12, cap=3, parent=root)
    ts = .39; js = int(nz_*ts); hs = int(nz_*.0072/length); g = np.unwrap(np.arctan2(P[js*m:(js+1)*m, 1], P[js*m:(js+1)*m, 0])); st = []; ns = 200; rows = [-1, -.86, .86, 1]                            # strap hugs the folds and bridges the valleys
    ro = np.hypot(P[js*m:(js+1)*m, 0], P[js*m:(js+1)*m, 1]); order = np.argsort(g % (2*np.pi)); ga = (g % (2*np.pi))[order]; ra = ro[order]
    for n in range(ns):
        aa = 2*math.pi*n/ns; win = max(np.interp((aa+x) % (2*np.pi), ga, ra, period=2*np.pi) for x in np.linspace(-.17, .17, 9)); zz = zt-length*ts+.0010*math.sin(aa+2)
        for q in rows: rr = win+(.0010 if abs(q) < .9 else .0004); st.append((rr*math.cos(aa), rr*math.sin(aa), zz+q*.0072))
    mesh_obj('strap', st, [(n*4+j, n*4+j+1, ((n+1) % ns)*4+j+1, ((n+1) % ns)*4+j) for n in range(ns) for j in range(3)], M['strap'], parent=root)
    ang = math.radians(-58); d = Vector((math.cos(ang), math.sin(ang), 0)); rs = max(np.interp((ang+x) % (2*np.pi), ga, ra, period=2*np.pi) for x in np.linspace(-.17, .17, 9))
    sn = lathe('snap', [(0, .0020), (.0030, .0019), (.0042, .0013), (.0046, .0004), (.0046, -.001)], M['blue'], parent=root); sn.location = d*(rs+.0010)+Vector((0, 0, zt-length*ts)); sn.rotation_mode = 'QUATERNION'; sn.rotation_quaternion = d.to_track_quat('Z', 'Y')
    zf = zb; lathe('ferrule', [(r_tip*1.02, zf+.007), (r_tip*1.12, zf+.006), (r_tip*1.12, zf-.001), (r_tip*.98, zf-.003), (r_tip*.66, zf-.0045), (r_tip*.56, zf-.017), (r_tip*.44, zf-.0205), (0, zf-.0218)], M['steel'], parent=root)
    if drops:                                                                                                                                     # beads: few big ones low on the folds, many fine ones
        rr = np.random.default_rng(seed+9); BV = []; BF = []; hemi = []; A = 12; E = 5
        for i in range(E):
            e_ = math.pi/2*i/E
            for k in range(A): a = 2*math.pi*k/A; hemi.append((math.cos(e_)*math.cos(a), math.cos(e_)*math.sin(a), math.sin(e_)*.55))
        hemi.append((0, 0, .55)); hemi = np.array(hemi); hf = [(i*A+k, i*A+(k+1) % A, (i+1)*A+(k+1) % A, (i+1)*A+k) for i in range(E-1) for k in range(A)]+[((E-1)*A+k, (E-1)*A+(k+1) % A, E*A) for k in range(A)]
        for _ in range(drops):
            i = int(nz_*rr.beta(1.3, .9)*.97); k = rr.integers(0, m)
            if phs[k] > .90: continue
            p = P[i*m+k]; q = P[min(i+2, nz_)*m+k]; s_ = P[i*m+(k+2) % m]; n = np.cross(s_-p, q-p); L_ = np.linalg.norm(n)
            if L_ < 1e-13: continue
            n /= L_; n = -n if np.dot(n[:2], p[:2]) < 0 else n; sz = .00022+.00085*rr.random()**4; u = np.cross(n, [0, 0, 1.]); u /= np.linalg.norm(u)+1e-9; v = np.cross(n, u); b0 = len(BV)
            BV += list(p+n*.00004+sz*(hemi[:, :1]*u+hemi[:, 1:2]*v*(1+.7*rr.random())+hemi[:, 2:]*n)); BF += [tuple(b0+j for j in f_) for f_ in hf]
        mesh_obj('beads', BV, BF, M['bead'], parent=root)
    return root, zf-.0218

def mat_bead(name='bead'):
    """Water sitting on cloth: you see the cloth through it, a bright window in it and a thin dark rim."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K = nt.nodes.new, nt.links.new
    t = N('ShaderNodeBsdfTransparent'); g = N('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = .02; fr = N('ShaderNodeFresnel'); fr.inputs[0].default_value = 1.5; mx = N('ShaderNodeMixShader'); lw = N('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .35
    cr = N('ShaderNodeMix'); cr.data_type = 'RGBA'; cr.inputs[6].default_value = (1, 1, 1, 1); cr.inputs[7].default_value = (.42, .46, .62, 1); K(lw.outputs['Facing'], cr.inputs['Factor']); K(cr.outputs[2], t.inputs[0])
    o = N('ShaderNodeOutputMaterial'); K(fr.outputs[0], mx.inputs[0]); K(t.outputs[0], mx.inputs[1]); K(g.outputs[0], mx.inputs[2]); K(mx.outputs[0], o.inputs[0]); return m

def water_ball(M, r=.0205, loc=(0, 0, 0), wob=(.05, .03), phase=0., seg=128):
    """A floating ball of water, held by surface tension, breathing in its two lowest modes."""
    b = ball('drop', r, M['water'], loc, seg); co = np.empty(len(b.data.vertices)*3); b.data.vertices.foreach_get('co', co); P = co.reshape(-1, 3); n = P/r
    b['base'] = r
    def shape(ph):
        z = n[:, 2]; x = n[:, 0]; k = 1+wob[0]*math.sin(ph)*(3*z*z-1)/2+wob[1]*math.sin(ph*1.7+1)*(5*z**3-3*z)/2+wob[1]*.6*math.sin(ph*1.3+2)*(x*x-(1-z*z)/2)*2
        b.data.vertices.foreach_set('co', (P*k[:, None]).ravel()); b.data.update()
    shape(phase); return b, shape

def line(M, top, z0, x=0., y=0., r=.0006): return tube('line', [(x, y, z0), (x, y, z0+top*.5), (x, y, z0+top)], r, M['steel'], seg=10, cap=2)

# ------------------------------------------------------------------ rain: every drop is a thin line that ends in a dot
def mat_rain(name='rain', power=2.2):
    """Backlit water: bright where it faces the light behind it, clear in the middle, never grey."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K = nt.nodes.new, nt.links.new
    t = N('ShaderNodeBsdfTransparent'); e = N('ShaderNodeEmission'); e.inputs[0].default_value = (*lin('#EAF2FF'), 1); e.inputs[1].default_value = power; lw = N('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5
    mr = N('ShaderNodeMapRange'); mr.inputs[1].default_value = .1; mr.inputs[2].default_value = .85; mr.inputs[3].default_value = .16; mr.inputs[4].default_value = .95; K(lw.outputs['Facing'], mr.inputs[0]); mx = N('ShaderNodeMixShader'); K(mr.outputs[0], mx.inputs[0]); K(t.outputs[0], mx.inputs[1]); K(e.outputs[0], mx.inputs[2])
    o = N('ShaderNodeOutputMaterial'); K(mx.outputs[0], o.inputs[0]); return m

def rain(mat, n, view, near=.35, far=2.9, half=(.30, .52), z0=0., size=(.0009, .0021), seed=3, clear=.055, tail=(9, 22), top=None):
    """n drops in the view cone. view = (camera loc, forward unit, right unit); half = half-width and half-height of the cone at 1 m.
    Drops near the axis are left out so nothing touches the punctuation. Returns the object and a per-drop fall offset setter."""
    r = np.random.default_rng(seed); C, f, rt = [np.array(v, float) for v in view]; up = np.array([0, 0, 1.]); dep = (near**3+(far**3-near**3)*r.random(n))**(1/3); V = []; F = []; A = 8
    ring = [(math.cos(2*math.pi*k/A), math.sin(2*math.pi*k/A)) for k in range(A)]; X = r.uniform(-1, 1, n)*half[0]*dep; Z = r.uniform(-1, 1, n)*half[1]*dep; count = 0
    for d, x, z in zip(dep, X, Z):
        p = C+f*d+rt*x+up*(z+z0)
        if math.hypot(p[0], p[1]) < clear: continue
        s = r.uniform(*size)*(1+1.2*r.random()**6); L_ = s*r.uniform(*tail); b = len(V); count += 1
        prof = [(0, -s), (s*.72, -s*.70), (s, 0), (s*.74, s*.72), (s*.30, s*1.75), (s*.17, s*3.2), (s*.10, L_*.7), (0, L_)]     # bead, neck, hair-thin tail
        for pr, pz in prof:
            for cx, cy in ring: V.append((p[0]+pr*cx, p[1]+pr*cy, p[2]+pz))
        for i in range(len(prof)-1):
            for k in range(A): k2 = (k+1) % A; F.append((b+i*A+k, b+i*A+k2, b+(i+1)*A+k2, b+(i+1)*A+k))
    o = mesh_obj('rain', V, F, mat); o.visible_shadow = False; o.visible_diffuse = False; o.visible_glossy = False; return o

# ------------------------------------------------------------------ helpers shared by the hanging hardware
def set_uv(o, UV):
    uv = o.data.uv_layers.new(name='UVMap') if not o.data.uv_layers else o.data.uv_layers[0]; li = np.empty(len(o.data.loops), int); o.data.loops.foreach_get('vertex_index', li); uv.data.foreach_set('uv', np.asarray(UV, np.float32)[li].ravel())

def arclen(p): p = np.asarray(p, float); return np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
def resample(p, step): p = np.asarray(p, float); d = arclen(p); u = np.linspace(0, d[-1], max(2, int(d[-1]/step)+1)); return np.stack([np.interp(u, d, p[:, i]) for i in range(3)], 1)
def cut(p, s0, s1): p = np.asarray(p, float); d = arclen(p); u = np.r_[s0, d[(d > s0+1e-6) & (d < s1-1e-6)], s1]; return np.stack([np.interp(u, d, p[:, i]) for i in range(3)], 1)

def cord(name, pts, r, mat, seg=28, step=None, parent=None):
    """Tube with metric UVs (u round the cord, v along it) so a woven cover can run true through every bend."""
    P = resample(pts, step or r*.35); V, F = tube_mesh(P, r, seg, 5); o = mesh_obj(name, V, F, mat, parent=parent); d = arclen(P); keep = (len(V)-2)//seg; UV = np.zeros((len(V), 2)); a = np.arange(seg)/seg*2*np.pi*r
    for j in range(keep): UV[j*seg:(j+1)*seg, 0] = a; UV[j*seg:(j+1)*seg, 1] = d[np.clip(j-5, 0, len(d)-1)]
    set_uv(o, UV); return o

def mat_braid(name, hex_, hex2, pitch=.0021, rough=.6, fleck=0.):
    """Cloth-covered cable: two families of yarns crossing at 45 degrees, light on their crowns, dark in the crossings."""
    m = principled(name, hex_, rough=rough, sheen=.35, sheen_tint='#FFFFFF', spec=.35); nt, N, K, b = nz(m)
    if m.get('done'): return m
    uv = N('ShaderNodeUVMap'); s = N('ShaderNodeSeparateXYZ'); K(uv.outputs[0], s.inputs[0])
    def M(op, a, b_=None, clamp=False):
        n = N('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
        for i, v in enumerate((a, b_)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: K(v, n.inputs[i])
        return n.outputs[0]
    k = math.pi/pitch; A = M('SINE', M('MULTIPLY', M('ADD', s.outputs[0], s.outputs[1]), k)); B = M('SINE', M('MULTIPLY', M('SUBTRACT', s.outputs[0], s.outputs[1]), k)); over = M('GREATER_THAN', M('MULTIPLY', A, B), 0)
    ha = M('ABSOLUTE', A); hb = M('ABSOLUTE', B); h = M('MAXIMUM', M('MULTIPLY', ha, .9), M('MULTIPLY', hb, 1.)); h2 = M('MULTIPLY', ha, hb); yarn = M('SINE', M('MULTIPLY', M('ADD', s.outputs[0], M('MULTIPLY', s.outputs[1], .3)), k*7)); H = M('ADD', M('ADD', h2, M('MULTIPLY', h, .5)), M('MULTIPLY', yarn, .07))
    bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = .75; bp.inputs['Distance'].default_value = pitch*.35; K(H, bp.inputs['Height']); K(bp.outputs[0], b.inputs['Normal'])
    mr = N('ShaderNodeMapRange'); mr.inputs[1].default_value = .0; mr.inputs[2].default_value = .55; K(h2, mr.inputs[0]); cr = N('ShaderNodeMix'); cr.data_type = 'RGBA'; cr.inputs[6].default_value = (*lin(hex2), 1); cr.inputs[7].default_value = (*lin(hex_), 1); K(mr.outputs[0], cr.inputs['Factor']); K(cr.outputs[2], b.inputs['Base Color'])
    m['done'] = 1; return m

def mat_mesh(name, wire='#D4D8E2', foam=BLUE, pitch=.00175, thick=.36, glow=0.):
    """Woven steel grille over electric-blue foam, as shading: UVs are in metres from each pole, so the weave stays even."""
    m = principled(name, wire, rough=.24, metal=1.); nt, N, K, b = nz(m)
    if m.get('done'): return m
    uv = N('ShaderNodeUVMap'); s = N('ShaderNodeSeparateXYZ'); K(uv.outputs[0], s.inputs[0])
    def M(op, a, b_=None, clamp=False):
        n = N('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
        for i, v in enumerate((a, b_)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: K(v, n.inputs[i])
        return n.outputs[0]
    def fam(sock): f = M('FRACT', M('MULTIPLY', sock, 1/pitch)); d = M('ABSOLUTE', M('SUBTRACT', M('MULTIPLY', f, 2), 1)); return M('DIVIDE', d, thick*2)     # 0 on the wire's spine, 1 at its edge
    du, dv = fam(s.outputs[0]), fam(s.outputs[1]); cu = M('SINE', M('MULTIPLY', s.outputs[1], math.pi/pitch)); cv = M('SINE', M('MULTIPLY', s.outputs[0], math.pi/pitch))
    round_ = lambda d: M('SQRT', M('MAXIMUM', M('SUBTRACT', 1, M('MULTIPLY', d, d)), 0)); hu = M('ADD', round_(du), M('MULTIPLY', cu, .45)); hv = M('SUBTRACT', round_(dv), M('MULTIPLY', cv, .45)); near = M('MINIMUM', du, dv)
    hole = N('ShaderNodeMapRange'); hole.interpolation_type = 'SMOOTHSTEP'; hole.inputs[1].default_value = .92; hole.inputs[2].default_value = 1.08; K(near, hole.inputs[0]); H = M('MULTIPLY', M('MAXIMUM', hu, hv), M('SUBTRACT', 1, hole.outputs[0]))
    bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = .9; bp.inputs['Distance'].default_value = pitch*.4; K(H, bp.inputs['Height']); K(bp.outputs[0], b.inputs['Normal'])
    mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; K(hole.outputs[0], mx.inputs['Factor']); mx.inputs[6].default_value = (*lin(wire), 1); mx.inputs[7].default_value = (*lin(foam), 1); K(mx.outputs[2], b.inputs['Base Color']); K(M('SUBTRACT', 1, hole.outputs[0]), b.inputs['Metallic'])
    r = N('ShaderNodeMapRange'); r.inputs[3].default_value = .24; r.inputs[4].default_value = .95; K(hole.outputs[0], r.inputs[0]); K(r.outputs[0], b.inputs['Roughness'])
    if glow: b.inputs['Emission Color'].default_value = (*lin(foam), 1); K(M('MULTIPLY', hole.outputs[0], glow), b.inputs['Emission Strength'])
    m['done'] = 1; return m

def xlr(M, r=.0072, L=.046, parent=None, blue=True):
    """Cable connector, nose along -Z from the origin: steel shell, latch slot, ribbed boot."""
    g = empty('xlr', parent=parent); lathe('sh', [(0, -L), (r*.80, -L), (r*.86, -L+.0006), (r*.86, -L+.0022), (r*.98, -L+.0030), (r, -L+.0042), (r, -.013), (r*.965, -.0125), (r*.965, -.0118), (r, -.0113), (r, -.0045), (r*.92, -.003), (r*.80, -.001), (0, -.001)], M['steel'], 64, parent=g)
    lathe('ring', [(r*1.012, -.0098), (r*1.03, -.0094), (r*1.03, -.0076), (r*1.012, -.0072)], M['blue'] if blue else M['steel'], 64, parent=g)
    prof = [(r*.80, -.0012)]+[(r*(.80-.022*i)-(.0004 if i % 2 else 0), .0010*i) for i in range(1, 13)]+[(r*.46, .0135)]; lathe('boot', prof, M['rubber'], 48, parent=g); return g

# ------------------------------------------------------------------ 2. the microphone
def mic(M, R=.062, cable=.0062, neck=.030, ball_r=.0255):
    """Hung by its own cable: the cable is the hook and the stem, the black body is the gap, the grille is the dot."""
    root = empty('mic'); sp, zc = qspine(R, neck, a0=196); d = arclen(sp); body = cut(sp, .046, d[-1]); cord('cable', body, cable, M['braid'], parent=root)
    t = Vector(body[0]-body[2]).normalized(); c = xlr(M, .0092, .050, root); c.location = body[0]; c.rotation_mode = 'QUATERNION'; c.rotation_quaternion = (-t).to_track_quat('Z', 'Y')
    z = zc; x2 = xlr(M, .0092, .040, root, blue=False); x2.location = (0, 0, z)
    zb = z-.037; lb = .110; zt = zb-lb                                                            # tapered handle, narrow at the cable
    lathe('body', [(0, zb), (.0098, zb), (.0112, zb-.0010), (.0116, zb-.0022), (.0116, zb-.006), (.0112, zb-.0066), (.0112, zb-.0076), (.0117, zb-.0082), (.0125, zb-.02), (.0148, zb-.06), (.0178, zb-.094), (.0184, zb-.100), (.0184, zb-.1035), (.0176, zb-.1050), (.0176, zb-.1062), (.0190, zb-.1075), (.0196, zb-lb), (0, zb-lb)], M['body'], 96, parent=root)
    lathe('trim', [(.0193, zt+.0010), (.0203, zt+.0004), (.0206, zt-.0012), (.0206, zt-.0032), (.0200, zt-.0042), (.0180, zt-.0046)], M['steel'], 96, parent=root)
    sw = rbox('plate', .0088, .0012, .024, .0005, M['steel'], loc=(0, -.0143, zb-.052), parent=root); sw.rotation_euler = (math.radians(4.4), 0, 0); s2 = rbox('slider', .0052, .0030, .0062, .0009, M['blue'], loc=(0, -.0160, zb-.0470), parent=root); s2.rotation_euler = (math.radians(4.4), 0, 0)
    zc_ = zt-.0032-ball_r*.86; V = []; UV = []; seg = 160; rings = 80; r = ball_r                 # grille: two pressed bowls and the band that joins them
    for i in range(rings+1):
        th = math.pi*i/rings; zz = r*.96*math.cos(th); rr = r*math.sin(th)*(1-.035*math.exp(-((th-math.pi/2)/.10)**2)); rho = min(th, math.pi-th)*r
        for k in range(seg): a = 2*math.pi*k/seg; V.append((rr*math.cos(a), rr*math.sin(a), zz)); UV.append((rho*math.cos(a), rho*math.sin(a)))
    g = mesh_obj('grille', V, [(i*seg+k, (i+1)*seg+k, (i+1)*seg+(k+1) % seg, i*seg+(k+1) % seg) for i in range(rings) for k in range(seg)], M['mesh'], parent=root); set_uv(g, UV); g.location = (0, 0, zc_)
    lathe('band', [(r*.984, .0030), (r*1.004, .0026), (r*1.012, .0014), (r*1.012, -.0014), (r*1.004, -.0026), (r*.984, -.0030)], M['steel'], 128, parent=root, loc=(0, 0, zc_))
    return root, zc_, ball_r

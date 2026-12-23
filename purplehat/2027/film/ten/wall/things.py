"""The wall. A plaster facade in life size, front at y = 0, looking towards -y, ground at z = 0; an arch with a deep niche, fluted pilasters, a cornice with dentils, a quiet field above for the title, a second cornice.
Everything is a list of closed solids, so that it can be cut into bricks, blocks and splinters (cells), and every piece keeps its true thickness."""
from ten.kit import *
import bmesh, pickle, os
R_, SILL, SPR = 125., 130., 395.                                                            # the arch: radius, height of the sill, height where the curve begins
CACHE = '/opt/phe/cache/wall6_%s.pkl'
# ------------------------------------------------------------------ solids: (points, faces)
def box_(x0, x1, y0, y1, z0, z1): return [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
def band(x0, x1, prof, back=6.):
    """A moulding that goes round three sides of x0..x1. prof: (how far it stands out, height), from below."""
    V, F = [], []; n = len(prof)
    for p, z in prof: V += [(x0-p, -p, z), (x1+p, -p, z), (x1+p, back, z), (x0-p, back, z)]
    for i in range(n-1): F += [(4*i+a, 4*i+(a+1) % 4, 4*i+4+(a+1) % 4, 4*i+4+a) for a in range(4)]
    return V, F+[(3, 2, 1, 0), tuple(4*(n-1)+a for a in range(4))]
def prism(P, z0, z1):
    n = len(P); return [(x, y, z) for z in (z0, z1) for x, y in P], [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]+[tuple(range(n))[::-1], tuple(range(n, 2*n))]
def arc(c, r, a0, a1, n): return [(c[0]+r*math.cos(a), c[1]+r*math.sin(a)) for a in np.linspace(math.radians(a0), math.radians(a1), n)]
def sweep(prof, z0=SILL):
    """A moulding round the arch: up the left side, over, down the right. prof: closed (distance from the middle, y)."""
    S = [(-1, 0, z0), (-1, 0, SPR)]+[(math.cos(a), math.sin(a), SPR) for a in np.linspace(math.pi, 0, 65)[1:-1]]+[(1, 0, SPR), (1, 0, z0)]; m = len(prof); V, F = [], []
    for c, s, z in S: V += [(r*c, y, z+r*s) for r, y in prof]
    for i in range(len(S)-1): F += [(i*m+j, i*m+(j+1) % m, (i+1)*m+(j+1) % m, (i+1)*m+j) for j in range(m)]
    k = (len(S)-1)*m; return V, F+[tuple(range(m))[::-1], tuple(range(k, k+m))]
def plate(X=760., Z0=-40., Z1=1420., th=30.):
    from mathutils.geometry import delaunay_2d_cdt as cdt
    H = [(-R_, SILL)]+[(-R_*math.cos(a), SPR+R_*math.sin(a)) for a in np.linspace(0, math.pi, 97)]+[(R_, SILL)]; O = [(-X, Z0), (X, Z0), (X, Z1), (-X, Z1)]; L_ = [O, H]; V = [Vector(p) for q in L_ for p in q]
    v, _, f, *_ = cdt(V, [], [tuple(range(4)), tuple(range(4, 4+len(H)))], 3, 1e-5); n = len(v); f = [t for t in f if not (abs(sum(v[i][0] for i in t)/3) < R_+1 and SILL < sum(v[i][1] for i in t)/3 < SPR+R_ and inside(sum(v[i][0] for i in t)/3, sum(v[i][1] for i in t)/3))]
    A2 = lambda t: sum(v[t[i]][0]*v[t[(i+1) % 3]][1]-v[t[(i+1) % 3]][0]*v[t[i]][1] for i in range(3)); f = [tuple(t) if A2(t) > 0 else tuple(t)[::-1] for t in f]; E = {(t[i], t[(i+1) % 3]) for t in f for i in range(3)}
    return [(p[0], 0., p[1]) for p in v]+[(p[0], th, p[1]) for p in v], f+[tuple(i+n for i in t[::-1]) for t in f]+[(j, i, i+n, j+n) for i, j in E if (j, i) not in E]
def inside(x, z): return abs(x) < R_ and SILL < z < SPR or math.hypot(x, z-SPR) < R_ and z >= SPR
def apse(th=16., y0=30., nt=64, nz=5, nf=24):
    G = []
    for R in (R_, R_+th):
        z_ = lambda s: s
        rows = [(R, z) for z in np.linspace(SILL-12, SPR, nz)]+[(R*math.cos(p), SPR+R*math.sin(p)) for p in np.linspace(0, math.pi/2, nf)[1:-1]]
        G.append([[(r*math.cos(t), y0+r*math.sin(t), z) for t in np.linspace(math.pi, 0, nt+1)] for r, z in rows]+[[(0, y0, SPR+R)]])
    V, F = [], []; w = nt+1; n = len(G[0])-1
    for g in G: V += [p for r in g for p in r]
    off = n*w+1; q = lambda s, i, j: s*off+i*w+j
    for i in range(n-1):
        for j in range(nt): F.append((q(0, i, j), q(0, i, j+1), q(0, i+1, j+1), q(0, i+1, j))); F.append((q(1, i, j+1), q(1, i, j), q(1, i+1, j), q(1, i+1, j+1)))
        F += [(q(1, i, 0), q(0, i, 0), q(0, i+1, 0), q(1, i+1, 0)), (q(0, i, nt), q(1, i, nt), q(1, i+1, nt), q(0, i+1, nt))]
    t0, t1 = n*w, off+n*w
    for j in range(nt): F += [(q(0, n-1, j), q(0, n-1, j+1), t0), (q(1, n-1, j+1), q(1, n-1, j), t1), (q(0, 0, j+1), q(0, 0, j), q(1, 0, j), q(1, 0, j+1))]
    return V, F+[(q(1, n-1, 0), q(0, n-1, 0), t0, t1), (q(0, n-1, nt), q(1, n-1, nt), t1, t0)]
CYMA = lambda p0, z0, p1, z1, n=8: [(p0+(p1-p0)*smooth(i/n), z0+(z1-z0)*i/n) for i in range(n+1)]
TORUS = lambda p, z0, z1, d, n=8: [(p+d*math.sin(math.pi*i/n), z0+(z1-z0)*i/n) for i in range(n+1)]
def parts(rust=True):
    P = {}; P['plate'] = plate(); P['apse'] = apse(); a = arc((0, 30.), R_, 180, 0, 49); P['floor'] = prism([(-R_, 2.), (R_, 2.)]+[(x, y) for x, y in arc((0, 30.), R_+.5, 0, 180, 49)], SILL-14, SILL)
    P['arch'] = sweep([(126, 4), (163, 4), (163, -6), (160, -6)]+[(152+5*math.cos(t), -10-5*math.sin(t)) for t in np.linspace(0, math.pi, 9)]+[(146, -8.5), (137, -8.5), (137, -5), (126, -5)])
    P['key'] = ([(-13, -20, 506), (13, -20, 506), (13, 3, 506), (-13, 3, 506), (-20, -25, 594), (20, -25, 594), (20, 3, 594), (-20, 3, 594)], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    P['sill'] = band(-172, 172, [(8, SILL-26), (12, SILL-23)]+CYMA(13, SILL-22, 22, SILL-14)+[(26, SILL-13), (26, SILL-2), (24.5, SILL)], 3.)
    for i, x in enumerate((-140, 140)):
        c = [(3, SILL-90)]+[(-(6+15*smooth(u)), SILL-90+64*u) for u in np.linspace(0, 1, 13)]+[(3, SILL-26)]; n = len(c); P['console%d' % i] = ([(x+s, y, z) for s in (-11, 11) for y, z in c], [tuple(range(n))[::-1], tuple(range(n, 2*n))]+[(j, (j+1) % n, n+(j+1) % n, n+j) for j in range(n)])
    P['plinth'] = band(-760, 760, [(8, -40), (8, 52), (6, 55), (3, 57), (0, 60)])
    for s in (-1, 1):
        x0, x1 = (205., 265.) if s > 0 else (-265., -205.); T = str(s); fl = [(x0, 4), (x0, -14), (x0+4.5, -14)]
        for k in range(5): cx = x0+9.+k*10.5; fl += [(cx-3.9*math.cos(t), -14+3.7*math.sin(t)) for t in np.linspace(0, math.pi, 9)]
        P['shaft'+T] = prism((fl+[(x1-4.5, -14), (x1, -14), (x1, 4)])[::-1], 70, 540); sh = lambda pr: [(p+14, z) for p, z in pr]
        P['base'+T] = band(x0, x1, sh([(9, 0), (9, 58)]+TORUS(6, 60, 72, 5)+[(3, 73), (3, 76)]+TORUS(2, 77, 83, 3)+[(.7, 85)]))
        P['cap'+T] = band(x0, x1, sh([(.7, 528)]+TORUS(.7, 530, 536, 2.4)+[(.7, 537), (.7, 552)]+CYMA(1, 554, 9, 572)+[(11, 573), (11, 588), (9.5, 590)]))
        P['imp'+T] = band(min(s*166, s*204), max(s*166, s*204), [(0, 384)]+CYMA(1, 385, 6, 395)+[(8, 396), (8, 405), (0, 407)], 3.)
        P['up'+T] = band(*sorted((s*214, s*262)), [(0, 700), (9, 700), (9, 1098)]); P['upbase'+T] = band(*sorted((s*214, s*262)), [(14, 700), (14, 722), (12, 725), (9.7, 727)]); P['upcap'+T] = band(*sorted((s*214, s*262)), [(9.7, 1066)]+TORUS(9.7, 1068, 1074, 2)+[(9.7, 1076), (9.7, 1084), (15, 1092), (15, 1101)])
    P['arc'] = band(-270, 270, [(12, 588), (12, 604), (14.5, 604.5), (14.5, 620)]+CYMA(15, 621, 20, 628)+[(20, 631), (13, 632), (13, 652)]+CYMA(14, 653, 19, 659)+[(19, 672), (22, 673), (46, 675), (46, 688)]+CYMA(47, 689, 58, 700)+[(58, 703), (6, 709)])
    P['arc2'] = band(-760, 760, [(0, 652), (4, 653), (4, 664)]+CYMA(5, 666, 22, 688)+[(24, 689), (24, 699), (0, 704)])
    for k in range(33): x = -272+k*17.; P['dent%d' % k] = box_(x-5, x+5, -29, -10, 660, 671.5)
    P['top'] = band(-760, 760, [(6, 1100), (6, 1116), (9, 1117), (9, 1134)]+CYMA(10, 1135, 16, 1143)+[(16, 1160), (18, 1161), (62, 1164), (62, 1180)]+CYMA(63, 1181, 78, 1196)+[(78, 1200), (6, 1208)])
    for k in range(-13, 14): P['mod%d' % k] = box_(k*42-8, k*42+8, -54, -8, 1145, 1162)
    P['attic'] = band(-760, 760, [(0, 1208), (4, 1209), (4, 1226), (0, 1228)])
    if rust:
        for r in range(12):
            z0, z1 = 62+r*49., 62+r*49.+46
            if z1 > 655: break
            for s in (-1, 1):
                x = 282.
                for k in range(6):
                    w = 60. if k == 0 and r % 2 else 116.; x1 = min(x+w, 760.); xs = sorted((s*x, s*x1)); c = 2.; P['rust%d_%d_%d' % (r, s, k)] = ([(xs[0]+(c if j else 0), y, z0+(c if j else 0)) if q == 0 else (xs[1]-(c if j else 0), y, z0+(c if j else 0)) if q == 1 else (xs[1]-(c if j else 0), y, z1-(c if j else 0)) if q == 2 else (xs[0]+(c if j else 0), y, z1-(c if j else 0)) for j, y in ((0, 2.), (0, -3.5), (1, -5.5)) for q in range(4)], [(0, 1, 2, 3)]+[(4*j+q, 4*j+4+q, 4*j+4+(q+1) % 4, 4*j+(q+1) % 4) for j in (0, 1) for q in range(4)]+[(11, 10, 9, 8)])
                    x = x1+3.
                    if x >= 757: break
    return P
# ------------------------------------------------------------------ cutting
def clean(P):
    """Weld, outward normals."""
    bm = bmesh.new(); vs = [bm.verts.new(p) for p in P[0]]
    for f in P[1]:
        try: bm.faces.new([vs[i] for i in f])
        except ValueError: pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return bm
def dump(bm): bm.verts.index_update(); return np.array([v.co[:] for v in bm.verts], np.float32).reshape(-1, 3), [tuple(v.index for v in f.verts) for f in bm.faces], [f.material_index for f in bm.faces]
def solids(rust=True):
    p = CACHE % ('solids%d' % rust)
    if os.path.exists(p): return pickle.load(open(p, 'rb'))
    S = {}
    for k, q in parts(rust).items(): bm = clean(q); v, f, m = dump(bm); S[k] = (v, f, [2 if k in ('apse', 'floor') else 0]*len(f)); bm.free()
    keep(p, S); return S
def keep(p, S): os.makedirs(os.path.dirname(p), exist_ok=True); q = p+str(os.getpid()); pickle.dump(S, open(q, 'wb')); os.replace(q, p)
def cut(S, cells, name=None):
    """Cut the solids by convex columns: cells = [polygon in x, z (counter-clockwise as seen from the front), ...]. Returns one (V, F, material) per cell or None; cut faces get material 1."""
    p = name and CACHE % name
    if p and os.path.exists(p): return pickle.load(open(p, 'rb'))
    B = {k: (q[0].min(0), q[0].max(0)) for k, q in S.items()}; out = []
    for C in cells:
        C = np.asarray(C, float); lo, hi = C.min(0), C.max(0); V, F, M = [], [], []; n = 0; N = np.roll(C, -1, 0)-C; N = np.stack([N[:, 1], -N[:, 0]], 1)
        for k, (v, f, m) in S.items():
            b0, b1 = B[k]
            if b0[0] >= hi[0] or b1[0] <= lo[0] or b0[2] >= hi[1] or b1[2] <= lo[1]: continue
            D = (v[:, None, 0]-C[None, :, 0])*N[None, :, 0]+(v[:, None, 2]-C[None, :, 1])*N[None, :, 1]
            if (D.min(0) > -1e-4).any(): continue
            if D.max() < 1e-4: vv, ff, mm = v, f, m
            else:
                bm = bmesh.new(); vs = [bm.verts.new(q) for q in v]
                for a, i in zip(f, m):
                    try: bm.faces.new([vs[j] for j in a]).material_index = i
                    except ValueError: pass
                for i in range(len(C)):
                    if D[:, i].max() < 1e-4: continue
                    if not bm.verts: break
                    r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], dist=1e-4, plane_co=(C[i, 0], 0, C[i, 1]), plane_no=(N[i, 0], 0, N[i, 1]), clear_outer=True); e = [x for x in r['geom_cut'] if isinstance(x, bmesh.types.BMEdge) and x.is_valid and x.is_boundary]
                    if e:
                        for q in bmesh.ops.holes_fill(bm, edges=e, sides=0)['faces']: q.material_index = 1
                if not bm.faces: bm.free(); continue
                bmesh.ops.recalc_face_normals(bm, faces=bm.faces); vv, ff, mm = dump(bm); bm.free()
            V.append(vv); F += [tuple(i+n for i in a) for a in ff]; M += list(mm); n += len(vv)
        out.append((np.vstack(V), F, M) if V else None)
    if p: keep(p, out)
    return out
def piece(name, q, mats, parent=None):
    o = mesh_obj(name, q[0], q[1], mats, True, parent); me = o.data; me.polygons.foreach_set('material_index', q[2]); me.set_sharp_from_angle(angle=math.radians(28)); return o
def whole(mats, S=None, name='facade'):
    S = S or solids(); V, F, M, n = [], [], [], 0
    for v, f, m in S.values(): V.append(v); F += [tuple(i+n for i in a) for a in f]; M += m; n += len(v)
    return piece(name, (np.vstack(V), F, M), mats)
# ------------------------------------------------------------------ plaster
def skin(n=4096, W=1520.):
    """The surface of the plaster as one picture, worked out once: red clouds, green height, blue hairline cracks. It covers W x W cm and repeats."""
    p = '/opt/phe/cache/wall_skin3.png'
    if os.path.exists(p): return p
    import cv2
    from scipy.spatial import cKDTree
    g = np.random.default_rng(5); fx = np.fft.fftfreq(n)[:, None]*n; fy = np.fft.rfftfreq(n)[None]*n
    def fbm(lo, hi, slope, sx=1., sz=1.):
        """Noise with periods from W/lo to W/hi."""
        k = np.hypot(fx*sz, fy*sx)+1e-6; A = k**-slope*np.exp(-(lo/k)**4)*np.exp(-(k/hi)**4); q = np.fft.irfft2(np.fft.rfft2(g.standard_normal((n, n)).astype(np.float32))*A, s=(n, n)); return (q/q.std()).astype(np.float32)
    big, mid, fine, trow = fbm(2, 60, 1.6), fbm(20, 500, 1.7, 1, .5), fbm(300, 1900, 1.0), fbm(9, 260, 1.9, .45, 1.)
    m = n//2; yy, xx = np.mgrid[0:m, 0:m].astype(np.float32)*(W/m); wx, wz = (cv2.resize(fbm(8, 420, 1.75), (m, m), interpolation=cv2.INTER_AREA)*13 for _ in range(2)); P = g.uniform(0, W, (95, 2)); P = np.vstack([P+[a*W, b*W] for a in (-1, 0, 1) for b in (-1, 0, 1)]); d, _ = cKDTree(P).query(np.stack([xx+wx, yy+wz], -1).reshape(-1, 2), 2, workers=-1); d = (d[:, 1]-d[:, 0]).reshape(m, m); mask = sm_(fbm(3, 14, 1.2)[::2, ::2], .35, 1.1); cr = np.clip(1.25-d/(.5+1.1*mask), 0, 1)*mask; cr = cv2.resize(cr.astype(np.float32), (n, n), interpolation=cv2.INTER_LINEAR)
    c = sm_(.55*big+.45*mid, -1.1, 1.); h = np.clip(.5+.075*mid+.045*trow+.020*fine-.20*cr, 0, 1); q = np.stack([cr, h, c], -1); t = p+'%d.png' % os.getpid(); cv2.imwrite(t, np.uint16(np.clip(q, 0, 1)*65535)); os.replace(t, p); return p
def sm_(x, a, b): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def plaster_(name='w-plaster', hex_='#F6F5F2', low='#E6E8EC', cracks=1., rough=.82, hook=None, spec=.22, up=1.):
    """Lime plaster: trowel marks, soft clouds, a few hairline cracks. hook(k, P, base colour) -> colour lets a scene paint on it."""
    m, k = fresh(name, hex_, rough=rough, spec=spec)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; sp = N('ShaderNodeSeparateXYZ'); K_(P, sp.inputs[0]); cb = N('ShaderNodeCombineXYZ'); K_(M('MULTIPLY', M('ADD', sp.outputs[0], M('MULTIPLY', sp.outputs[1], .83)), 1/1520.), cb.inputs[0]); K_(M('MULTIPLY', M('ADD', sp.outputs[2], M('MULTIPLY', sp.outputs[1], .56)), 1/1520.), cb.inputs[1])
    tx = N('ShaderNodeTexImage'); im = bpy.data.images.get('wall_skin') or bpy.data.images.load(skin()); im.name = 'wall_skin'; im.colorspace_settings.name = 'Non-Color'; tx.image = im; K_(cb.outputs[0], tx.inputs[0]); s3 = N('ShaderNodeSeparateColor'); K_(tx.outputs[0], s3.inputs[0])
    c = mix_(s3.outputs[0], low, hex_)
    if cracks: c = mix_(M('MULTIPLY', s3.outputs[2], .7*cracks), c, '#7486B4')
    if hook: c = hook(k, P, c) or c
    K_(c, b.inputs['Base Color']); bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = .55*up; bp.inputs['Distance'].default_value = 3.6; K_(s3.outputs[1], bp.inputs['Height']); K_(bp.outputs[0], b.inputs['Normal']); return m
def plasters(**k): return [plaster_(**k), plaster_('w-core', '#EFEEEA', '#D8DCE6', 0, up=1.5), plaster_('w-niche', '#1F5BEA', '#1A50D8', .4, spec=.12)]
def ground():
    m, k = fresh('w-ground', '#C9D3EA', rough=.55, spec=.35)
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; K_(mix_(rng(noise(P, .02, 6, .6), .4, .62, 0, 1, True), '#AEBBDA', '#D3DBEE'), b.inputs['Base Color']); K_(bump(noise(P, .7, 5, .6), .2, .3), b.inputs['Normal'])
    return mesh_obj('ground', [(-2500, -3000, 0), (2500, -3000, 0), (2500, 5, 0), (-2500, 5, 0)], [(0, 1, 2, 3)], m, False)
# ------------------------------------------------------------------ the title, as plaster letters on the field above the cornice
TS, TX, TZ, TD = 98., -184., (934., 812.), 20.
def title(mat):
    out = []
    for j, s in enumerate(('Off the', 'wall.')):
        for i, (ch, o, x, w) in enumerate(solid(s, TS/TYPE_K, mat, TD/2, .5)): o.data.resolution_u = 14; out.append((j, i, o, TX+x-w/2, TZ[j], w))
    return out
UP = Matrix.Rotation(math.pi/2, 4, 'X')
def spot(name, loc, at_, power, hex_='#FFFFFF', cone=60., size=3., blend=.35):
    l = bpy.data.lights.new(name, 'SPOT'); l.energy = power; l.color = lin(hex_); l.spot_size = math.radians(cone); l.spot_blend = blend; l.shadow_soft_size = size; o = bpy.data.objects.new(name, l); o.location = loc; aim(o, at_); return link(o)

BLUE_DAY = dict(hex_='#FFF1DC', sky_hex='#2462FF', sky=1.)
def day(az=205, el=38, power=6.6, **k): return daylight(az=az, el=el, power=power, **{**BLUE_DAY, **k})
def vary(o, path, F, fn, idx=0): bake_value(o, path, list(F), [float(fn(f)) for f in F], idx)
def sky_level(F, fn): bg = bpy.context.scene.world.node_tree.nodes['Background']; nt = bpy.context.scene.world.node_tree; bake_value(nt, bg.inputs[1].path_from_id('default_value'), list(F), [float(fn(f)) for f in F])
# where the lens is at the cuts of the film: every shot begins where the last one ended (loc, at, roll, lens)
P75 = ((-300., -330., 640.), (70., 0., 560.), -6., 27.); P150 = ((40., -850., 300.), (0., 0., 400.), 0., 35.); P225 = ((-30., -640., 380.), (0., 0., 400.), 1.5, 35.); P300 = ((0., -900., 420.), (0., 0., 420.), 0., 35.)
def pose(t, p, fs=11.): return (t, p[0], p[1], p[2], p[3], fs)

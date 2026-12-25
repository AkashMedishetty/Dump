"""Things of "2 mm.": a hall like a dojo, with a wooden floor, shoji light and one large blue disc; 300 folding chairs that can bow; a carpenter's string. 1 unit = 1 cm. The chairs look towards -y, at the lens."""
from ten.kit import *
from remember.hero import parts, pose, A0, B0, WA, WB, TR
from remember.things import cast, shape_anim
from reels.kit import flat_mark, link_out
import functools
BIG, SEMI, MED = 'AnekLatin-ExpandedExtraBold', 'AnekLatin-ExpandedSemiBold', 'AnekLatin-ExpandedMedium'
ROWS, COLS, DX, DY, Y1 = 20, 15, 58., 84., 2150.                                         # 300; the end wall
FLIP = Matrix.Rotation(math.pi, 4, 'Z'); FRONT = -float(A0[0])                            # a chair at y = 0 has its front feet at y = FRONT
def paints(): bl = coat('q-blue', '#1C55EE', .30, .06, spec=.45); return [bl, coat('q-white', '#F3F5F9', .30, .06), principled('q-rubber', '#E6EAF4', rough=.55, spec=.35), bl, chrome('q-joint', '#DDE2EC', .12)]
ZH = 50.2; YH = float(A0[0])-ZH*34.5/56.                                                 # the joint at the waist: every back can bend forward there
@functools.lru_cache(1)
def pieces():
    """The chair in four parts, open: legs with the chrome joints, back, hind legs, seat."""
    import bmesh
    (V, F, mi), B, S = parts(); out = []; d = Vector((0, -34.5, 56.)).normalized()
    for low in (True, False):
        me = bpy.data.meshes.new('t'); me.from_pydata([tuple(map(float, v)) for v in V], [], [tuple(int(q) for q in f) for f in F]); me.polygons.foreach_set('material_index', np.asarray(mi, np.int32)); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], dist=1e-5, plane_co=(0, YH, ZH), plane_no=d, clear_outer=low, clear_inner=not low); bm.verts.index_update(); out.append((np.array([v.co[:] for v in bm.verts]), [tuple(v.index for v in f.verts) for f in bm.faces], np.array([f.material_index for f in bm.faces]))); bm.free(); bpy.data.meshes.remove(me)
    from room.kit import ball_part
    V, F, mi = out[0]; V, F, mi = list(V), list(F), list(mi)
    for x in (-WA, WA): v, f = ball_part((0, 0, 0), 1.95, n=14, m=24); b = len(V); V += [np.asarray(q)+np.array([x, YH, ZH]) for q in v]; F += [tuple(q+b for q in t) for t in f]; mi += [4]*len(f)
    M = [np.array(m) for m in pose(0.)]; T = lambda P, m: (np.asarray(P[0]) @ m[:3, :3].T+m[:3, 3], P[1], np.asarray(P[2])); return [T((np.array(V), F, mi), M[0]), T(out[1], M[0]), T(B, M[1]), T(S, M[2])]
def bow(a): h = Matrix.Translation((0, YH, ZH)); return h @ Matrix.Rotation(-a, 4, 'X') @ h.inverted()                      # the back alone, a radians forward
def chairs(FR, rows=range(ROWS), cols=range(COLS), lean=None, skip=(), y0=0., name='row'):
    """Rows of chairs, each row four meshes that all rows share. lean(f, r): how far the backs of row r are bent forward, in radians. skip: chairs (row, column) that are left out."""
    P = pieces(); M = paints(); out = {}; me = {}
    for r in rows:
        key = tuple(c for c in cols if (r, c) not in skip)
        if key not in me:
            me[key] = []
            for V, F, mi in P:
                Q = []
                for c in key: U = V+np.array([-(c-(COLS-1)/2)*DX, 0, 0]); Q += [(U, [f for f, k in zip(F, mi) if k == j], int(j)) for j in np.unique(mi)]
                me[key].append(link_out(merged(name, Q, M, True)))
        R = Matrix.Translation((0, y0+r*DY, 0)) @ FLIP; ob = [link(bpy.data.objects.new(name, m)) for m in me[key]]; out[r] = ob
        for o in ob: o.matrix_world = R
        if lean: bake(ob[1], FR, [R @ bow(lean(f, r)) for f in FR])
    return out
@functools.lru_cache(1)
def fine():
    """The same four parts for a chair that the lens comes close to: its rubber feet are truly round, not made of 28 flat strips."""
    from remember.hero import B0, WB, _da, _db; M = [np.array(m) for m in pose(0.)]; out = []
    for i, (V, F, mi) in enumerate(pieces()):
        if i in (0, 2):
            p, d, w, m = (A0, _da, WA, M[0]) if i == 0 else (B0, _db, WB, M[1]); V, k = [np.asarray(V, float)], np.asarray(mi) != 2; F = [f for f, q in zip(F, k) if q]; mi = [int(q) for q in np.asarray(mi)[k]]; b = len(V[0])
            for x in (-w, w): v, f = tube_mesh([(x, *(p+d*.1)), (x, *(p+d*4.6))], TR*1.42, 128, 32); V.append(np.asarray(v) @ m[:3, :3].T+m[:3, 3]); F += [tuple(int(q)+b for q in t) for t in f]; mi += [2]*len(f); b += len(v)
            V, mi = np.vstack(V), np.array(mi)
        out.append((V, F, mi))
    return out
def one(name='one'):
    """A single chair as four objects under one root (its place on the floor, the middle between its feet)."""
    r = empty(name); M = paints()
    for V, F, mi in fine(): o = mesh_obj(name, V, F, M, True, r); o.data.polygons.foreach_set('material_index', np.asarray(mi, np.int32))
    return r
def boards(name='q-floor'):
    """Dark walnut boards under many coats of lacquer: long grain, every board a little different, a floor that mirrors the disc."""
    m, k = fresh(name, '#3A2015', rough=.17, coat=.55, coat_rough=.05, spec=.4)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; r = N('ShaderNodeObjectInfo').outputs['Random']; g1 = noise(mapping(P, (1., .006, 1.)), .30, 7, .62, 1.2); g2 = noise(mapping(P, (1., .010, 1.)), 2.4, 5, .66, .4); pore = noise(mapping(P, (1., .02, 1.)), 11., 3, .6); hand = noise(P, .02, 6, .62)
    c = mix_(rng(g1, .36, .66, 0, 1, True), '#24120B', '#6B4027'); c = mix_(M('MULTIPLY', rng(g2, .45, .72, 0, 1, True), .5), c, '#7E5133'); c = mix_(M('MULTIPLY', rng(pore, .58, .70, 0, 1, True), .6), c, '#160A05'); c = mix_(M('MULTIPLY', r, .45), c, '#2A150C'); K_(c, b.inputs['Base Color']); K_(rng(hand, .35, .65, .09, .20), b.inputs['Roughness']); K_(rng(hand, .35, .65, .02, .07), b.inputs['Coat Roughness']); K_(bump(M('MULTIPLY', g2, .3), .10, .03), b.inputs['Normal']); return m
def planks(x0=-620, x1=620, y0=-1500, y1=Y1+10, w=24.):
    """Long boards that run towards the disc, each with its own grain."""
    m = boards(); g = np.random.default_rng(5); n = int((x1-x0)/w)
    for i in range(n):
        x = x0+(i+.5)*w; dx, dy = g.uniform(-3000, 3000), g.uniform(-9000, 9000); h = w/2-.10; o = mesh_obj('plank', [(sx*h+dx, y+dy, 0) for y in (y0, y1) for sx in (-1, 1)], [(0, 1, 3, 2)], m, False); o.location = (x-dx, -dy, 0)
    mesh_obj('under', [(x0, y0, -.5), (x1, y0, -.5), (x1, y1, -.5), (x0, y1, -.5)], [(0, 1, 2, 3)], principled('q-under', '#160B06', rough=.9), False)
W_, H_, RD_, ZD_ = 560., 780., 232., 292.
def dojo(sun_=4.9, az=-128., el=34., disc=True, sky=.42, grid=True, night=0.):
    """White walls, dark posts, paper windows on both sides, the blue disc at the end. The sun comes through a paper window's grid."""
    s_ = daylight(az=az, el=el, power=sun_, hex_='#FFEFD6', sky_hex='#A9C2FF', sky=sky, angle=.35); wh = principled('q-wall', '#F2F4F9', rough=.85, spec=.15); planks(); mesh_obj('end', [(-W_, Y1, 0), (W_, Y1, 0), (W_, Y1, H_), (-W_, Y1, H_)], [(0, 1, 2, 3)], wh, False); mesh_obj('ceil', [(-W_, -1500, H_), (-W_, Y1, H_), (W_, Y1, H_), (W_, -1500, H_)], [(0, 1, 2, 3)], wh, False)
    if disc: o = lathe('disc', [(0, 7), (RD_-1.6, 7), (RD_-.4, 6.5), (RD_, 5.4), (RD_, 0)], (emission('q-moon', '#2A66FF', night) if night else coat('q-disc', '#1C55EE', .42, .05, spec=.4)), 256, None, (0, Y1, ZD_)); o.rotation_euler = (math.pi/2, 0, 0)
    po = principled('q-post', '#2A170D', rough=.5, spec=.3, coat=.2); pa = emission('q-paper', '#EAF0FF', .06 if night else 1.15); B = []
    def bx(x0, x1, y0, y1, z0, z1): B.append((x0, x1, y0, y1, z0, z1))
    for sx in (-1, 1):
        x = sx*W_; mesh_obj('paper', [(x+sx*3, -1500, 60), (x+sx*3, Y1, 60), (x+sx*3, Y1, 560), (x+sx*3, -1500, 560)], [(0, 1, 2, 3)], pa, False); mesh_obj('low', [(x, -1500, 0), (x, Y1, 0), (x, Y1, 60), (x, -1500, 60)], [(0, 1, 2, 3)], wh, False); mesh_obj('high', [(x, -1500, 560), (x, Y1, 560), (x, Y1, H_), (x, -1500, H_)], [(0, 1, 2, 3)], wh, False)
        for y in np.arange(-1450, Y1, 200): bx(x-sx*9-4, x-sx*9+4+8, y-7, y+7, 0, H_)
        for y in np.arange(-1450, Y1, 40): bx(x-1.2, x+1.2, y-1.1, y+1.1, 60, 560)
        for z in np.arange(60, 561, 62.5): bx(x-1.4, x+1.4, -1500, Y1, z-1.1, z+1.1)
        for z in (60, 560): bx(x-5, x+5, -1500, Y1, z-5, z+5)
    for y in np.arange(-1450, Y1, 400): bx(-W_, W_, y-8, y+8, H_-26, H_)
    V, F = [], []
    for a, b, c, d, e, f in B: n = len(V); a, b = min(a, b), max(a, b); V += [(x, y, z) for z in (e, f) for y in (c, d) for x in (a, b)]; F += [(n, n+2, n+3, n+1), (n+4, n+5, n+7, n+6), (n, n+1, n+5, n+4), (n+2, n+6, n+7, n+3), (n, n+4, n+6, n+2), (n+1, n+3, n+7, n+5)]
    mesh_obj('lattice', V, F, po, False)
    for o in list(bpy.data.objects):
        if o.name.split('.')[0] in ('paper', 'low', 'high', 'ceil', 'lattice'): o.visible_shadow = False                    # the sun goes through the paper; its grid falls on the floor from a coarser one outside
    if grid: gobo(s_, (0, 500, 60), 900., (34, 20), (150., 170.), 13., 0, 3, 40, (0, 0), 0)
    return s_

# ------------------------------------------------------------------ the string and the feet, seen from a hand's breadth
SR = .12; SZ_ = SR+.02; GAP_ = lambda mm: mm/10.+.09                                      # radius and height of the string: it lies on the floor. GAP_: how far a chair must stand back so that this many millimetres can be seen from above (the string hides the rest)
SY = FRONT+.1*.5245-math.sqrt((TR*1.42)**2-(SZ_-.0851)**2)-SR                                # the string touches the round end of every rubber foot from the front
FEET = lambda c: ((c-(COLS-1)/2)*DX-WA, (c-(COLS-1)/2)*DX+WA)                              # the front feet of chair c
def string(FR, x0, x1, wave=None, y=SY, z=SZ_, r=SR):
    """A carpenter's string: three twisted strands of white cotton. wave(f) -> (sideways, up) of its belly, in cm."""
    w = principled('q-string', '#F7F8FC', rough=.85, spec=.2, sheen=.3); n = int((x1-x0)*14); X = np.linspace(x0, x1, n); V, F = [], []; k = 7; a = np.linspace(0, 2*math.pi, k, endpoint=False)
    for j in range(3): ph = X*2*math.pi/.62+j*2.0944; cy, cz = y+r*.50*np.cos(ph), z+r*.50*np.sin(ph); b = j*n*k; V.append(np.stack([np.repeat(X, k), (cy[:, None]+r*.54*np.cos(a)).ravel(), (cz[:, None]+r*.54*np.sin(a)).ravel()], 1)); F += [(b+i*k+q, b+i*k+(q+1) % k, b+(i+1)*k+(q+1) % k, b+(i+1)*k+q) for i in range(n-1) for q in range(k)]
    V = np.vstack(V); o = mesh_obj('string', V, F, w, True)
    if wave:
        b = np.sin(np.clip((V[:, 0]-x0)/(x1-x0), 0, 1)*math.pi); FR = list(FR); S = []
        for f in FR: dy, dz = wave(f); q = V.copy(); q[:, 1] += dy*b; q[:, 2] += dz*b; S.append(q)
        shape_anim(o, FR, S)
    return o
def ribs(root, side):
    """Rings in the rubber of a front foot of one(): side -1 or 1 as the lens sees it from the front."""
    ru = principled('q-rubber', '#E6EAF4', rough=.55, spec=.35); al = chrome('q-ring', '#DDE2EC', .14); d = Vector((0, -34.5, 56.)).normalized(); q = d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    for s_, r_, t_, m in ((1.55, 1.70, .10, ru), (2.05, 1.70, .10, ru), (2.55, 1.70, .10, ru), (6.25, 1.22, .20, al)): o = lathe('rib', [(r_-.12, -t_-.05), (r_-.03, -t_), (r_, -t_*.5), (r_, t_*.5), (r_-.03, t_), (r_-.12, t_+.05)], m, 72, root); o.matrix_local = Matrix.Translation(Vector((-side*WA, float(A0[0]), 0))+d*s_) @ q
def seat(o, c, dy=0., row=0): o.matrix_world = Matrix.Translation(((c-(COLS-1)/2)*DX, row*DY+dy, 0)) @ FLIP; return o

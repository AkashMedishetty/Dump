"""300-352: the lamps go out, two plates stay. Trainer and office shoe stand across from each other, and a line of light draws itself from the one to the other.
352-528: the lens goes up; plate after plate comes on, and from above the floor is the mark, with everybody looking at it. Then they go out one by one, and the lens falls back to the last one: the first frame."""
from ten.floor.scene import *
from ten.floor import f01_step
from ten.film import END
from reels.kit import flat_mark
BOUNCES = (4, 2); A, B = START['f04_meet'], START['f05_mark']; ME, YOU = (-50, -50), (0, 50); CX, CY, MW = 0., 100., 216.          # the middle of the mark on the floor, its width
UP = (356, 392); DOWN = (492, 528); BLUE_ = np.array((.012, .115, .86))
X, Y = range(-9, 10), range(-8, 12)
def day(f): return mix(1., .16, smooth(ramp(f, 298, 304))) if f < 400 else mix(.16, 1., smooth(ramp(f, 498, 526)))
SHOW = [(i, j) for i in range(-4, 5) for j in range(-5, 9)]
def order(): D = {(i, j): min(math.hypot(i+1, j+1), math.hypot(i-1, j-1))*1.0+.9*hash1(i*7+j, 3) for i, j in SHOW}; m = max(D.values()); return {k: 358+34*(v/m)**.9 for k, v in D.items()}
def leave(): K = [k for k in SHOW if k != (0, 0)]; K.sort(key=lambda k: -math.hypot(*k)-1.6*hash1(k[0]*5+k[1], 9)); return {k: 488+27*(n/len(K))**.85 for n, k in enumerate(K)}
ON, OFF = order(), leave()
def state(i, j, f): return ramp(f, ON[i, j]-1, ON[i, j]+1)*(1+.55*math.exp(-max(f-ON[i, j], 0)/3.))*(1-smooth(ramp(f, OFF[i, j], OFF[i, j]+4))) if (i, j) in OFF else (ramp(f, ON[i, j]-1, ON[i, j]+1)*(1+.55*math.exp(-max(f-ON[i, j], 0)/3.)) if (i, j) in ON else 0.)
def col(i, j, f):
    c = SLEEP*1.; k = tile(*ME), tile(*YOU)
    if (i, j) in k and f < 380: p = 1+.5*math.exp(-abs(f-340)/3.)*(f >= 340); c = np.maximum(c, WAKE*.8*p*(1-smooth(ramp(f, 356, 372))))
    s = state(i, j, f)
    if s: c = np.maximum(c, BLUE_*s*(1+.13*math.sin(f*.13-math.hypot(i, j-2)*1.1)*ramp(f, 396, 410)))
    if j == -3 and -2 <= i <= 2 and 395 < f < 506: a = 404+2.2*(i+2); c = mix(c, SLEEP if i in (-1, 1) else WAKE*.62, smooth(ramp(f, a, a+2))*(1-smooth(ramp(f, 494+1.3*(i+2), 499+1.3*(i+2)))))*(1+.3*math.exp(-max(f-a, 0)/3.)*(f >= a))
    if (i, j) == (0, 0) and f > 505: c = mix(c, np.array((.30, .72, 1.7)), smooth(ramp(f, 508, 524)))
    return tuple(c)
def mark_tiles(FR):
    """The mark, cut along the joints: every plate carries its own piece and shows it when it is lit."""
    import bmesh
    m = bpy.data.materials.new('f-mark'); m.use_nodes = True; m.cycles.emission_sampling = 'NONE'; nt = m.node_tree; nt.nodes.clear(); N, K = nt.nodes.new, nt.links.new; e, t, x, o, oi, sp = [N('ShaderNode'+n) for n in ('Emission', 'BsdfTransparent', 'MixShader', 'OutputMaterial', 'ObjectInfo', 'SeparateColor')]; K(oi.outputs['Color'], sp.inputs[0]); e.inputs[0].default_value = (.93, .97, 1., 1); mu = N('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = 1.6; K(sp.outputs[0], mu.inputs[0]); K(mu.outputs[0], e.inputs[1]); K(sp.outputs[1], x.inputs[0]); K(t.outputs[0], x.inputs[1]); K(e.outputs[0], x.inputs[2]); K(x.outputs[0], o.inputs[0]); P = {}
    for V, F, kind in flat_mark(MW, CX, CY):
        bm = bmesh.new(); vs = [bm.verts.new((*v, 0)) for v in V]
        for f in F: bm.faces.new([vs[i] for i in f])
        for ax in (0, 1):
            for n in range(-9, 13):
                for d in (-.3, .3): bmesh.ops.bisect_plane(bm, geom=list(bm.verts)+list(bm.edges)+list(bm.faces), plane_co=[(T*(n+.5)+d) if a == ax else 0 for a in range(3)], plane_no=[float(a == ax) for a in range(3)])
        for f in bm.faces:
            c = f.calc_center_median(); k = tile(c.x, c.y)
            if abs(c.x-T*k[0]) > T/2-.3 or abs(c.y-T*k[1]) > T/2-.3: continue
            q = P.setdefault(k, ([], [])); b = len(q[0]); q[0].extend([(v.co.x, v.co.y, .06) for v in f.verts]); q[1].append(tuple(range(b, b+len(f.verts))))
        bm.free()
    for (i, j), (V, F) in P.items():
        o = mesh_obj('piece', V, F, m, False); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; s = [state(i, j, f) for f in FR]; o.color = (s[0], min(1, s[0]), 0, 1); [bake_value(o, 'color', FR, v, c) for c, v in ((0, s), (1, [min(1., q) for q in s]))]
def line_mat(FR): return words_mat('f-line', FR, lambda f: ramp(f, 311, 313)*(1+.6*math.exp(-abs(f-336)/3.)*(f >= 336))*(1-ramp(f, 362, 372)))
LINE_ = [(300, (-31, -31)), (336, (31, 31))]
def rows():
    """How the five pairs come to stand below the mark, their toes towards it."""
    out = {}
    for n, k in enumerate(('sandal', 'trainer', 'boot', 'pump', 'oxford')):
        x = (n-2)*50.; g = SPEC[k]['gap']; y1 = -145.+(-3 if k == 'boot' else 0)
        for i, sx in enumerate((1, -1)):                                                     # right, left; they come from below, and go again
            t = Track(x+sx*g, y1-190, 90-sx*6); w = 384+2.2*n+5*i
            for s_, y in ((0, -128), (10, -62), (20, 0)): t.step(w+s_, x+sx*g, y1+y, air=7, rise=3, lift=6, off=44, strike=-16)
            t.toe(426+3*n+2*i, 432+3*n+2*i, 14).heel(456+i, 462+i, 14)
            w = 494+1.3*n+4*i; t.step(w, x+sx*g, y1-70, 90-sx*6, air=6, rise=2, lift=6, off=20, strike=20); t.step(w+9, x+sx*g, y1-190, 90-sx*6, air=7, rise=2, lift=6, off=20, strike=20); out[k, i] = t
    return out
def low_pose(f): return path_cam([(297, (12, -174, 34), (-37, -6, 2.), 0., 33, 14.), (330, (3, -176, 38), (-37, -6, 2.), 0., 33, 14.), (360, (-4, -180, 43), (-36, -4, 2.), 0., 33, 14.)])(f)
def top_pose(f): return dict(loc=(CX+3.5*math.sin((f-392)*.02), CY-47-1.2, 552-22*ramp(f, 392, 492)), at=(CX, CY-47, 0), lens=36, fstop=22., roll=0.)
def far(k): f = k['focus']; return f if isinstance(f, (int, float)) else (Vector(f)-Vector(k['loc'])).length
def orient(k): M = cam_matrix(k); return M.translation.copy(), M.to_quaternion()
def pose(f):
    """Up along a curve, turning to look straight down; later the same way back, faster."""
    def between(a, b, u, bow):
        (p, q), (r, s) = orient(a), orient(b); e = u; l = p.lerp(r, e); l = l+Vector(bow)*math.sin(math.pi*e); w = q.slerp(s, smooth(e)); d = w @ Vector((0, 0, -1)); fd = clamp((l.z-4.)/max(-d.z, .04), 100., 900.); fd = mix(far(a), fd, smooth(e*12)); fd = mix(fd, far(b), smooth((e-.9)*10)); return dict(loc=tuple(l), at=tuple(l+d*100), up=tuple(w @ Vector((0, 1, 0))), roll=0., lens=mix(a['lens'], b['lens'], e), fstop=mix(a['fstop'], b['fstop'], e), focus=float(max(fd*1., 60)))
    top_ = lambda f: dict(top_pose(f), up=(0, 1, 0), focus=float(top_pose(f)['loc'][2]))
    if f <= UP[0]: k = low_pose(f); k['focus'] = (-30, -20, 4); return k
    if f < UP[1]: return between(dict(low_pose(f), focus=(-30, -20, 4)), top_(f), quint(ramp(f, *UP))*.6+smooth(ramp(f, *UP))*.4, (0, -60, 0))
    if f <= DOWN[0]: return dict(top_(f), focus=float(top_pose(f)['loc'][2]))
    u = ramp(f, *DOWN); e = smooth(u)*.45+(1-(1-u)**2.6)*.55*smooth(ramp(u, 0, .35)); g = f01_step.pose(f-END); return between(top_(f), dict(g, focus=(g['at'][0], -6, 5)), min(1, e), (0, -70, 0)) if f < END else dict(g, focus=(g['at'][0], -6, 5))
def build(F):
    FR = list(F); m = FR[len(FR)//2]; lit = [tile(*ME), tile(*YOU), (0, 0)]+[(i, j) for i in range(-3, 4) for j in (-3, -4)]; cam = set_up(FR, col, lit, X, Y, day, 40., .36 if min(FR) > 480 else .75, 8); early = min(FR) < 380
    if early:
        dg = math.degrees(math.atan2(YOU[1]-ME[1], YOU[0]-ME[0])); n = np.array((-math.sin(math.radians(dg)), math.cos(math.radians(dg))))
        for k, c, a, s in (('trainer', ME, dg, 1), ('oxford', YOU, dg+180, -1)):
            for i in (0, 1):
                p = np.array(c)-n*s*(1 if i == 0 else -1)*SPEC[k]['gap']; t = Track(*p, a+(-4 if i == 0 else 4)); vis = [f < 372 for f in FR]
                if i == 0: t.toe(334 if k == 'trainer' else 340, 342 if k == 'trainer' else 348, 18, 1.)
                Shoe(k, t, FR, 300, left=i == 1, q=1. if m < 356 else .7, vis=None if all(vis) else vis)
        di = (np.array(YOU, float)-ME)/math.hypot(YOU[0]-ME[0], YOU[1]-ME[1]); a, b = np.array(ME)+di*13, np.array(YOU)-di*13; Line('line', np.array([[*a, .09], [*b, .09]]), .85, line_mat(FR), FR, lambda f: math.hypot(*(b-a))*smooth(ramp(f, 312, 336)), None, .06, step=.8); k = dict(low_pose(330)); lines_(k, [('People,', 1316, 306), ('place,', 1316, 318), ('answer.', 1420, 336)], FR, 357, 92, move=lambda f: np.array(low_pose(min(f, 360))['loc'])*[1, 1, 0]-np.array(k['loc'])*[1, 1, 0])
    if max(FR) > 356: mark_tiles(FR)
    if max(FR) > 376 and min(FR) < 520: [Shoe(k, t, FR, 376, left=i == 1, q=.6) for (k, i), t in rows().items()]
    if max(FR) > 508: q = f01_step.tracks()[0]; w = Track(0, 0); w.pose = lambda f: q.pose(f-END); Shoe('trainer', w, FR, 496, q=1., vis=[f > 508 for f in FR])
    kk = area('moon', (-160, -150, 210), (0, 0, 0), 120, 1., '#BFD4FF'); bake_value(kk.data, 'energy', FR, [4.2e5*(1-day(f)) for f in FR]); kk.visible_glossy = False
    if max(FR) > 380: q = area('above', (90, -330, 420), (0, -120, 0), 90, 1., '#FFE6C4'); bake_value(q.data, 'energy', FR, [1.5e6*smooth(ramp(f, 376, 392))*(1-smooth(ramp(f, 494, 510))) for f in FR]); q.visible_glossy = False
    Cam(cam, pose, FR); return None, lambda f: dict(bloom=.08, vig=.13, contrast=1.10, sat=1.02)

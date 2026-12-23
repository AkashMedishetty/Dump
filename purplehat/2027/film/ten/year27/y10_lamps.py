"""492-540 October. Hundreds of small clay lamps on a dark-blue polished floor. A flame runs through them: the digits."""
from ten.year27.things import *
A = START['y10_lamps']; K_ = .185; EL = 54.; TREE = True; BOUNCES = (4, 2)
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(50); e = math.radians(EL); L = Lens(K_, 50, (0, -math.cos(e), math.sin(e)), at=(0, 0, 3.), fstop=9., size=.85); world('#1B46C8', None, .10); g = np.random.default_rng(12)
    fl, k = fresh('y-night', '#0A1E8C', rough=.13, spec=.6); b, N, K__, M_, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; K__(rng(noise(P, .06, 6, .65), .35, .65, .07, .22), b.inputs['Roughness']); mesh_obj('floor', [(-900, -900, 0), (900, -900, 0), (900, 900, 0), (-900, 900, 0)], [(0, 1, 2, 3)], fl, False)
    clay = principled('y-clay', '#C4683A', rough=.7, spec=.25); oil = principled('y-oil', '#D9962E', rough=.08, spec=.6); wick = principled('y-wick', '#F4E8CF', rough=.9)
    seg = 28; prof = [(0, 0), (1.7, 0), (1.9, .15), (2.9, 1.2), (3.25, 1.95), (3.18, 2.12), (3.0, 2.02), (2.6, 1.35), (2.3, 1.2), (0, 1.2)]; V, F_ = [], []; m = len(prof)
    for i in range(seg):
        a = 2*math.pi*i/seg; pin = math.exp(-(((a-math.pi*1.5+math.pi) % (2*math.pi)-math.pi)/.42)**2)              # the lip is pressed to a spout towards the lens
        for r, z in prof: q = 1+.30*pin*smooth(ramp(r, 1.5, 3.2))*(z > .1); V.append((r*q*math.cos(a), r*q*math.sin(a), z+.25*pin*(r > 2.5)))
    F_ = [(i*m+j, ((i+1) % seg)*m+j, ((i+1) % seg)*m+j+1, i*m+j+1) for i in range(seg) for j in range(m-1)]; od = [(2.62*math.cos(a), 2.62*math.sin(a), 1.42) for a in np.linspace(0, 2*math.pi, 24, endpoint=False)]; v2, f2 = tube_part((0, -1.4, 1.42), (0, -3.6, 2.45), .24, 8); lamp = link_out(merged('lamp', [(V, F_, 0), (od, [tuple(range(24))], 1), (v2, f2, 2)], [clay, oil, wick], True))
    fm = bpy.data.materials.new('y-flame'); fm.use_nodes = True; nt = fm.node_tree; nt.nodes.clear(); Nn, Kk = nt.nodes.new, nt.links.new; tc, sp, cr, em, out = [Nn('ShaderNode'+q) for q in ('TexCoord', 'SeparateXYZ', 'ValToRGB', 'Emission', 'OutputMaterial')]; mr = Nn('ShaderNodeMapRange'); Kk(tc.outputs['Object'], sp.inputs[0]); Kk(sp.outputs[2], mr.inputs[0]); mr.inputs[1].default_value, mr.inputs[2].default_value = 0., 3.9; Kk(mr.outputs[0], cr.inputs[0]); E = cr.color_ramp.elements; E[0].color = (*lin('#FF9A2E'), 1); E[1].color = (*lin('#FF8A1E'), 1); x = E.new(.35); x.color = (*lin('#FFE9B0'), 1); Kk(cr.outputs[0], em.inputs[0]); em.inputs[1].default_value = 34.; Kk(em.outputs[0], out.inputs[0])
    pf = [(0, 0), (.32, .15), (.52, .6), (.55, 1.05), (.42, 1.8), (.24, 2.6), (.09, 3.3), (0, 3.9)]; flame = link_out(lathe('flame', pf, fm, 14))
    C = field(33., (-460, 460), (-460, 460), True, .02, 2); C = C[dist(C) > 13]; E_ = np.vstack([along(np.vstack([P, P[:1]]), 31.)[0][:-1] for P in level(17.)]); keep = []
    for p in E_:
        if all((p[0]-q[0])**2+(p[1]-q[1])**2 > 28.**2 for q in keep): keep.append(p)
    from scipy.spatial import cKDTree; E_ = np.array(keep); C = np.vstack([E_, C[cKDTree(E_).query(C)[0] > 28.]]); W = L.ground(C, 2.5); print('lamps', len(C))
    B = field(43., (-900, 900), (-1560, 1300), True, .02, 5); B = B[dist(B) < -24]; no = len(C); C = np.vstack([C, B]); W = np.vstack([W, L.ground(B, 2.5)])          # the rest of the floor is laid with lamps that wait
    for i, (p, q) in enumerate(zip(C, W)):
        r = empty('l', (q[0], q[1], .05)); rz = g.normal(0, .35); r.rotation_euler = (0, 0, rz); link(bpy.data.objects.new('lamp', lamp), r); 
        if i >= no: continue
        fo = link(bpy.data.objects.new('fl', flame), r); t0 = -13+17*((p[0]+430)*.5+(430-p[1])*.5)/860+g.uniform(-1., 1.); ph = g.uniform(0, 6); M, vis = [], []
        for f in FR: t = T_(f); u = ramp(t, t0, t0+3); s = max(.02, back(u, 3.))*(1+.10*math.sin(t*1.3+ph)+.06*math.sin(t*2.9+ph*2)); M.append(Matrix.Translation((0, -3.55, 2.45)) @ Matrix.Rotation(-rz, 4, 'Z') @ Matrix.Rotation(.10*math.sin(t*.5+p[0]*.01)+.05*math.sin(t*1.7+ph), 4, 'Y') @ Matrix.Diagonal((1.15*min(s, 1.1), 1.15*min(s, 1.1), s, 1))); vis.append(u > 0)
        bake(fo, FR, M, None if all(vis) else vis)
    o = area('moon', (-220, 160, 260), (0, 0, 0), 120, 1500000., '#3F74FF'); o.visible_glossy = False; area('front', (60, -260, 200), (0, 0, 0), 120, 320000., '#3F7BFF'); L.go(cam, FR); return None, lambda f: dict(bloom=.16, vig=.14, contrast=1.06, sat=1.04)

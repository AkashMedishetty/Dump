"""270-310. skyline. One upright tube of light strikes, then its neighbours, on the beat, outward: a city made only of vertical lines, over black water. The lens pulls back past somebody standing in front of it: it is a stage."""
from line.kit import *
from phe3d.stage import person
A = START['l07_sky']; TREE = False; BOUNCES = (3, 1)
G_ = 1.6; PIT = 5.4*G_; RT = 1.05*G_; S_ = 2.5*G_                                                              # from tube to tube, radius, cm per pixel of the drawing
def drawing():
    """The skyline as a picture: white is light. 400 x 170 pixels, ground at the bottom. In the middle the Charminar."""
    k = 4; W_, H_ = 400*k, 170*k; im = Image.new('L', (W_, H_), 0); d = ImageDraw.Draw(im); R = lambda x0, x1, h, h0=0, v=255: d.rectangle([x0*k, H_-h*k, x1*k-1, H_-h0*k-1], fill=v); P = lambda pts, v=255: d.polygon([(x*k, H_-y*k) for x, y in pts], fill=v); E_ = lambda x, y, r, v=255, s=1.: d.ellipse([(x-r)*k, H_-(y+r*s)*k, (x+r)*k, H_-(y-r*s)*k], fill=v)
    for x0, x1, h in ((6, 24, 52), (28, 40, 88), (42, 58, 66), (62, 70, 112), (72, 92, 78), (96, 112, 58), (116, 128, 96), (131, 146, 44), (258, 272, 50), (275, 290, 104), (293, 304, 72), (308, 326, 128), (330, 344, 84), (348, 366, 60), (370, 380, 98), (384, 396, 46)): R(x0, x1, h)
    P([(28, 88), (34, 100), (40, 88)]); P([(62, 112), (66, 140), (70, 112)]); P([(275, 104), (290, 118), (290, 104)]); P([(308, 128), (317, 136), (326, 128)]); R(316, 318, 152); P([(116, 96), (128, 106), (128, 96)])
    c = 202; w = 34; R(c-w, c+w, 74); R(c-w-3, c+w+3, 62, 58); P([(c-w, 74), (c-w, 80), (c+w, 80), (c+w, 74)])                                              # Charminar: block, gallery, four towers, arch
    for x in (c-w, c+w): R(x-5, x+5, 128); E_(x, 131, 6.5, s=1.2); R(x-.9, x+.9, 150); [R(x-7.5, x+7.5, h+2.4, h) for h in (72, 92, 112)]
    for x in (c-w+13, c+w-13): R(x-2.4, x+2.4, 100); E_(x, 102, 4.); R(x-.7, x+.7, 113)
    P([(c-19, -1), (c-19, 30), (c-13, 43), (c, 53), (c+13, 43), (c+19, 30), (c+19, -1)], 0); [E_(c-24+i*12, 68, 2.6, 0, 1.6) for i in range(5)]
    return np.asarray(im.resize((400, 170), Image.BOX), float)/255
def tubes():
    a = drawing(); out = []; n = int(400*S_/PIT)
    for i in range(n):
        x = (i+.5)*PIT; col = a[::-1, min(399, int(x/S_))] > .5; z = np.r_[False, col, False]; up_, dn = np.nonzero(~z[:-1] & z[1:])[0], np.nonzero(z[:-1] & ~z[1:])[0]
        for p, q in zip(up_, dn):
            if q-p >= 2: out.append((x-202*S_, p*S_+2.5*G_, q*S_-1.0*G_))
    return out
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(35); world('#050A24', '#02040E', .5); g = np.random.default_rng(5); fl, k = fresh('l-water', '#02030A', rough=.045, spec=.62)
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeNewGeometry').outputs['Position']; K_(bump(M('ADD', M('MULTIPLY', noise(P, .022, 3, .5), 1.), M('MULTIPLY', noise(mapping(P, (1, .4, 1)), .10, 3, .5), .22)), .34, 1.44), b.inputs['Normal'])
    mesh_obj('water', [(-3000, -3000, 0), (3000, -3000, 0), (3000, 4200, 0), (-3000, 4200, 0)], [(0, 1, 2, 3)], fl, False); TB = tubes(); a = 2*math.pi*np.arange(10)/10; blk = principled('l-cap', '#0B0C12', rough=.4)
    layers = [(TB, 0., 0., 1., 0)]; back = [(x*1.25+g.normal(0, 1.6), z0, z0+(z1-z0)*g.uniform(.35, .9)) for x, z0, z1 in TB[::2]]; layers.append((back, 190.*G_, 40.*G_, .35, 7)); front = [(x*G_, 2.5*G_, (12.5+abs(g.normal(0, 26)))*G_) for x in np.arange(-560, 560, 21.6) if abs(x) > 130]; layers.append((front, -120.*G_, 0., .8, 9))
    groups = {}
    for L_, y, dz, dim_, sd in layers:
        for x, z0, z1 in L_: hue = 1 if hash1(round(x/27/G_), sd) > .80 else 0; t = 1.5+2.5*round((abs(x-6*G_)/(34.*G_)+hash1(x, 3+sd)*1.6+(3 if sd else 0))); t = 0. if abs(x-6*G_) < PIT*.6 and sd == 0 else min(t, 27); groups.setdefault((t, hue, dim_), []).append((x, y, z0, z1))
    for (t, hue, dim_), B in groups.items():
        V, Q = [], []
        for x, y, z0, z1 in B: b = len(V); V += [(x+RT*math.cos(e), y+RT*math.sin(e), z) for z in (z0, z1) for e in a]; Q += [(b+j, b+(j+1) % 10, b+10+(j+1) % 10, b+10+j) for j in range(10)]+[tuple(range(b+10, b+20))]
        m = emission('l-t%g-%d-%g' % (t, hue, dim_), '#2D6BFF' if hue else '#DCE8FF', 1.); e = next(q for q in m.node_tree.nodes if q.type == 'EMISSION'); pw = (15. if hue else 6.5)*dim_; on = lambda f, t=t: 0. if T_(f) < t else (1.7 if T_(f) < t+1 else .35 if T_(f) < t+2 else 1.) if t > 0 else 1.; bake_value(m.node_tree, e.inputs[1].path_from_id('default_value'), FR, [pw*on(f) for f in FR]); o = mesh_obj('tubes', V, Q, m, True); o.visible_diffuse = False
    dk = principled('l-dark', '#020308', rough=.7); p = person(4, 'stand', dk, .011); p.scale = (100, 100, 100) if max(p.dimensions) < 4 else (1, 1, 1); p.location = (3, 34, 0); p.rotation_euler = (0, 0, .12)                     # a visitor, in the gate
    gm = bpy.data.materials.new('l-gate'); gm.use_nodes = True; nt = gm.node_tree; nt.nodes.clear(); N, K_ = nt.nodes.new, nt.links.new; ge, sp, rm, em, o_ = N('ShaderNodeNewGeometry'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeValToRGB'), N('ShaderNodeEmission'), N('ShaderNodeOutputMaterial'); mr = N('ShaderNodeMapRange'); mr.inputs[2].default_value = 230.; K_(ge.outputs['Position'], sp.inputs[0]); K_(sp.outputs[2], mr.inputs[0]); K_(mr.outputs[0], rm.inputs[0]); e = rm.color_ramp.elements; e[0].color = (*lin('#5E93FF'), 1); e[1].color = (*lin('#123FD0'), 1); e.new(.42).color = (*lin('#2563EB'), 1); K_(rm.outputs[0], em.inputs[0]); K_(em.outputs[0], o_.inputs[0]); bake_value(nt, em.inputs[1].path_from_id('default_value'), FR, [2.6*smooth(ramp(T_(f), 13, 23)) for f in FR]); q = mesh_obj('gate', [(-74, 120, 0), (74, 120, 0), (74, 120, 226), (-74, 120, 226)], [(0, 1, 2, 3)], gm, False); q.visible_diffuse = False
    K = [(-3, (6, -150, 150), (6, 0, 138), 0., 34, 4., (6, 0, 138)), (3, (8, -200, 120), (6, 0, 130), 0., 31, 4., (6, 0, 130)), (12, (30, -400, 60), (4, 0, 100), -5., 28, 4., (4, 0, 100)), (22, (52, -790, 96), (0, 0, 70), -2., 27, 4., (0, 0, 100)), (32, (30, -1010, 118), (0, 0, 40), 0., 28, 4., (0, 0, 100)), (43, (20, -1060, 126), (0, 0, 60), 0., 29, 4., (0, 0, 100))]; pc = path_cam([(k[0], tuple(v*G_ for v in k[1]), tuple(v*G_ for v in k[2]), *k[3:6], tuple(v*G_ for v in k[6])) for k in K])
    def fn(f): t = T_(f); k = dict(pc(t)); k['roll'] += 90*in3(ramp(t, 33.5, 42)); return k
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.30, thr=.9, halo=.03, vig=.22, contrast=1.05, ink=.03)

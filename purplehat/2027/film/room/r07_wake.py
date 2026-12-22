"""318-378. A wall of 14,900 blue rods. Something leans on it from behind: a hand, half as big again as yours, comes out of the wall and opens. It lets go, a ring runs outward, and the words stand where the hand was.
The taller a rod stands, the brighter its tip. The hand is the MIT-licensed generic hand of the WebXR input profiles, posed and turned into a relief here."""
from room.kit import *
from mathutils.bvhtree import BVHTree
A = START['r07_wake']; PI_ = .455; RP = .205; D0 = 74.
def build(F):
    FR = list(F); T_ = lambda f: f-A; at_ = (60., 170., 170.); w = World('blue', (), ring=False, lit=lit_for((at_[0]+6, at_[1], 176)), win=(330, 46, 560), pitch=440., bars=(0, 0), fill=1.1, wall_h=720.); P = Place(at_, 196.); k0 = frame((0, 0, 0), 90., 0., D0, .47, lens=50)
    nx, nz = 98, 152; X, Z = np.meshgrid((np.arange(nx)-nx/2+.5)*PI_, (np.arange(nz)-nz/2+.5)*PI_*.866); X[1::2] += PI_/2; C_ = np.stack([X.ravel(), Z.ravel()], 1); n = len(C_)
    l, m_, f_ = eye(k0); px = np.stack([.5+f_*C_[:, 0]/D0/1080, .5-f_*(C_[:, 1]-l[2])/D0/1920], 1); im = np.asarray(Image.fromarray((ink_mask(['We', 'wake', 'it.'], 262, .375, lead=.92)*255).astype(np.uint8)).resize((270, 480), Image.BOX), float)/255; ix = np.clip((px*[270, 480]).astype(int), 0, [269, 479]); word = np.clip(im[ix[:, 1], ix[:, 0]]*1.5-.2, 0, 1); inside = (px > .0).all(1) & (px < 1.).all(1); word = word*inside
    q = np.load(os.path.join(os.path.dirname(__file__), 'hand.npz')); HO, HC, HF = q['open'].astype(float), q['curl'].astype(float), [tuple(map(int, f)) for f in q['faces']]; r = np.hypot(C_[:, 0], C_[:, 1]+1.); wv = np.random.default_rng(1).uniform(.96, 1.04, n)
    def hand(t):
        if t < 0 or t > 29: return np.zeros(n)
        o = smooth(ramp(t, 6, 15)); V = HC+(HO-HC)*o; V = V-[0., 1.5, 0.]; s = 1.36; ti = math.radians(31-9*o+3*math.sin(t*.35)); ro = math.radians(-9+7*o); V = V*s; y, z = V[:, 1].copy(), V[:, 2].copy(); V[:, 1], V[:, 2] = y*math.cos(ti)-z*math.sin(ti)*.0, z*math.cos(ti)+y*math.sin(ti); x, y = V[:, 0].copy(), V[:, 1].copy(); V[:, 0], V[:, 1] = x*math.cos(ro)-y*math.sin(ro), x*math.sin(ro)+y*math.cos(ro)
        dz = -26+31.*back(ramp(t, 0, 12), 1.1) if t < 12 else 5.+1.2*math.sin((t-12)*.3)-34*in2(ramp(t, 21, 28)); V[:, 2] += dz; tr = BVHTree.FromPolygons(V.tolist(), HF); h = np.zeros(n); lo, hi = V[:, :2].min(0)-1, V[:, :2].max(0)+1
        for i in np.nonzero(((C_ > lo) & (C_ < hi)).all(1))[0]:
            c = tr.ray_cast(Vector((C_[i, 0], C_[i, 1], 60)), Vector((0, 0, -1)))
            if c[0] is not None: h[i] = max(c[0].z, 0)
        return h
    def high(t):
        h = hand(t); R_ = (t-24)*2.05
        if t > 24: h = np.maximum(h, 2.7*np.exp(-((r-R_)/1.7)**2)*math.exp(-(t-24)/26)); g = np.clip((R_-r)/3.2, 0, 1); ov = 1+.35*np.exp(-np.maximum(R_-r, 0)/5.)*np.sin(np.maximum(R_-r, 0)*.55); h = np.maximum(h, 5.2*word*wv*g*g*(3-2*g)*ov)
        for b in (36, 48):
            if t > b: rr = (t-b)*2.6; h = h+.55*np.exp(-((r-rr)/2.2)**2)*math.exp(-(t-b)/9)
        return h
    a = 2*math.pi*np.arange(14)/14; ring = np.stack([np.cos(a), np.sin(a)], 1); S = np.concatenate([np.c_[ring*RP, np.full(14, -9.)], np.c_[ring*RP, np.full(14, -.045)], np.c_[ring*(RP-.045), np.zeros(14)]]); m = 42; j = np.arange(14); k = (j+1) % 14; side = np.concatenate([np.stack([j, k, 14+k, 14+j], 1), np.stack([14+j, 14+k, 28+k, 28+j], 1)])
    base = np.repeat(np.c_[C_, np.zeros(n)], m, 0)+np.tile(S, (n, 1)); up = np.arange(n).repeat(m); V = lambda t: np.stack([base[:, 0], -(base[:, 2]+high(t)[up]), base[:, 1]], 1)
    I = (side[None]+m*np.arange(n)[:, None, None]).reshape(-1, 4); tops = (np.arange(28, 42)[None]+m*np.arange(n)[:, None]); me = bpy.data.meshes.new('rods'); v0 = V(T_(FR[0])); me.from_pydata(v0.tolist(), [], I.tolist()+tops.tolist()); me.update(); fl = np.r_[np.ones(len(I), bool), np.zeros(n, bool)]; me.polygons.foreach_set('use_smooth', fl); me.polygons.foreach_set('material_index', np.r_[np.zeros(len(I), int), np.ones(n, int)])
    mt, kk = fresh('r-rod', '#1450E0', rough=.42, spec=.4); mt2, k2 = fresh('r-rodtip', '#1450E0', rough=.4, spec=.4)
    for q_, top in ((kk, 0), (k2, 1)):
        b, N, K_, M, rng, noise, mix_, mapping, attr, *_ = q_; sp = N('ShaderNodeSeparateXYZ'); K_(N('ShaderNodeTexCoord').outputs['Object'], sp.inputs[0]); hgt = M('MULTIPLY', sp.outputs[1], -1.); c = N('ShaderNodeValToRGB'); K_(rng(hgt, 0., 8., 0., 1.), c.inputs[0]); e = c.color_ramp.elements; e[0].position, e[0].color = .0, (*lin('#1246CC' if top else '#0D35A8'), 1); e[1].position, e[1].color = 1., (*lin('#FFFFFF' if top else '#2E6BFF'), 1); x = c.color_ramp.elements.new(.05 if top else .3); x.color = (*lin('#2563EB'), 1); x = c.color_ramp.elements.new(.27 if top else .6); x.color = (*lin('#8DB4FF' if top else '#2563EB'), 1); K_(c.outputs[0], b.inputs['Base Color'])
        if top: K_(c.outputs[0], b.inputs['Emission Color']); K_(rng(hgt, .15, 2.2, 0., 1.05, True), b.inputs['Emission Strength'])
    me.materials.append(mt); me.materials.append(mt2); o = link(bpy.data.objects.new('rods', me), P.root); shape_anim(o, FR, [V(T_(f)) for f in FR]); pl = rbox('plate', 80, 1., 100, .2, principled('r-plate', '#07103F', rough=.7), loc=(0, .9, 0), parent=P.root)
    def cam(f):
        t = T_(f); e = smooth(ramp(t, 22, 36)); a_ = 1-out3(ramp(t, -3, 12)); s = ramp(t, 30, 60); k = frame((-1.6*(1-e), 0, 0), 90.+(17+10*a_-1.0*t*.35)*(1-e), 7.*(1-e)+6*a_, D0-(9+10*a_)*(1-e)-2.5*s, .47, lens=50); return P.cam(dict(k, roll=-6*(1-e)-5*a_, fstop=mix(.42, .9, e), focus=(0, -2.5-4.*(1-e), 0)))
    w.camera(cam, F); return None, grade(w)

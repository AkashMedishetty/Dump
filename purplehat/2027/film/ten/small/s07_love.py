"""600-708, two scenes in one move. Two rocking chairs in the desert, and everything flowers; two people, hand in hand, seen from behind. The lens glides past a tree. On its other side it is winter, and one of the chairs is empty; the hand lies where the other hand was."""
from ten.small.people import *
from ten.small.stuff import *
from ten.small.hair import silver, silver_long
A0, A1, E1 = START['s07_love'], START['s08_loss'], START['s09_panic']; BOUNCES = (5, 3, 3, 3, 10); SPP = 1.1; STILL = True; GAP = .50; HERO = lambda n: n.startswith('dead_quiver_trunk'); R_ = 3.75
def through(m, k=.38):
    """Petals and leaves let the light through."""
    if m.get('thin'): return m
    m['thin'] = 1; nt = m.node_tree; out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL' and n.inputs[0].links); src = out.inputs[0].links[0].from_socket; b = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if b is None: return m
    t = nt.nodes.new('ShaderNodeBsdfTranslucent'); c = b.inputs['Base Color']; (nt.links.new(c.links[0].from_socket, t.inputs[0]) if c.links else setattr(t.inputs[0], 'default_value', c.default_value)); x = nt.nodes.new('ShaderNodeMixShader'); x.inputs[0].default_value = k; nt.links.new(src, x.inputs[1]); a = b.inputs['Alpha']
    if a.links: tr = nt.nodes.new('ShaderNodeBsdfTransparent'); y = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(a.links[0].from_socket, y.inputs[0]); nt.links.new(tr.outputs[0], y.inputs[1]); nt.links.new(t.outputs[0], y.inputs[2]); nt.links.new(y.outputs[0], x.inputs[2])
    else: nt.links.new(t.outputs[0], x.inputs[2])
    nt.links.new(x.outputs[0], out.inputs[0]); return m
def hill(x, y): r = np.hypot(x, y); return .10*np.sin(x*.21+1.)*np.cos(y*.17)*ss(r, 3, 9)+.05*np.sin(x*.53+y*.31)*ss(r, 3, 9)+3.2*np.clip((r-60)/240, 0, 1)**2*(1+np.sin(x*.017+2)*np.cos(y*.011))
def ground(kind):
    r = np.r_[np.linspace(0, 9, 300), 9*np.exp(np.linspace(0, 4.6, 240))[1:]]; a = np.linspace(0, 2*math.pi, 720); R, T = np.meshgrid(r, a, indexing='ij'); X, Y = R*np.cos(T), R*np.sin(T); Z = hill(X, Y); P = np.stack([X, Y, 0*X], -1).reshape(-1, 3)
    if kind == 'snow': Z = Z+((.045*vnoise(P, .9, 3)+.018*vnoise(P*[1., 2.6, 1], 2.6, 4)+.007*vnoise(P*[1., 3., 1], 9., 5)).reshape(X.shape))*ss(R, .2, 1.4)+.02
    else: Z = Z+(.020*vnoise(P, 1.6, 6)+.010*vnoise(P, 7., 7)).reshape(X.shape)
    i = np.arange(X.size).reshape(X.shape); V = np.stack([X, Y, Z], -1).reshape(-1, 3); Q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    if kind == 'snow': m = pbr('snow', 'snow_02', '2k', 1.7, .8); nt, b, N, K = nodes_of(m); b.inputs['Base Color'].links and nt.links.remove(b.inputs['Base Color'].links[0]); b.inputs['Base Color'].default_value = (.82, .85, .90, 1); b.inputs['Subsurface Weight'].default_value = .25; b.inputs['Subsurface Radius'].default_value = (.02, .03, .05); b.inputs['Subsurface Scale'].default_value = .5
    else: m = pbr('mud', 'mud_cracked_dry_03', '2k' if not os.path.exists(PH+'tex/mud_cracked_dry_03/Diffuse_4k.jpg') else '4k', 2.6, 1.2, tint=(.492, .82, .46))
    return np_mesh('ground', V, Q, m, V[Q.ravel(), :2], smooth=True)
def sit(who, anim, fr, x, hand, tw, tilt=0., tint=None, side='R'):
    """Someone in a rocking chair, looking away from us, one hand held out to the side."""
    r = empty('seat', (x, 0, 0)); r.rotation_euler = (0, 0, math.pi); y = -1 if side == 'R' else 1
    def fn(a): bend(a, 'Bip01 Spine', (1, 0, 0), -7); bend(a, 'Bip01 Neck', (0, 0, 1), tw*.45); bend(a, 'Bip01 Head', (0, 0, 1), tw*.55); bend(a, 'Bip01 Head', (0, 1, 0), tilt); p = boneat(a, 'Bip01 Pelvis').to_translation(); T = Vector((hand[0], hand[1]+p.y-.02, hand[2]+p.z-.555)); hold_(a, side, T, (y*.6, .6, -.9), (y*.75, -.6, -.25))
    k = '-sit%+.2f%+.2f' % (hand[0], tw); o = person(who, anim, fr, key=k, fn=fn, ground=False); z = freeze(who, anim, fr, k)['P'][0]['Bip01 Pelvis']; o.parent = r; o.location = (-z[0], -z[1]+.02, .555-z[2]); return r
def hold_(a, side, p, pole, d): reach(a, 'Bip01 %s UpperArm' % side, 'Bip01 %s Forearm' % side, 'Bip01 %s Hand' % side, p, pole); aim_bone(a, 'Bip01 %s Hand' % side, 'Bip01 %s Finger2' % side, d)
def grey(who, k=.75, v=2.4):
    """Hair that has seen a few winters: whatever is dark on the head picture goes grey."""
    for m in bpy.data.materials:
        if m.name.startswith(who+'-head'): nt, b, N, K = nodes_of(m); s = b.inputs['Base Color'].links[0].from_socket; bw, mr, mx = N('ShaderNodeRGBToBW'), N('ShaderNodeMapRange'), N('ShaderNodeMix'); mx.data_type = 'RGBA'; K(s, bw.inputs[0]); K(bw.outputs[0], mr.inputs[0]); [setattr(mr.inputs[i+1], 'default_value', q) for i, q in enumerate((.02, .16, k, 0.))]; K(mr.outputs[0], mx.inputs['Factor']); K(s, mx.inputs[6]); mx.inputs[7].default_value = (.36*v/2.4, .37*v/2.4, .39*v/2.4, 1); K(mx.outputs[2], b.inputs['Base Color'])
def flowers(g):
    by = {}; col = bpy.context.scene.collection.objects
    for i, size in (('flower_ursinia', .36), ('flower_gazania', .30), ('flower_empodium', .24)): by[i] = [(ob.data, size/max(ob.dimensions)) for n, ob in model(i, lambda n: 'LOD1' in n).items()]; [through(m) for me, _ in by[i] for m in me.materials]
    n = 60000; a = g.uniform(0, 2*math.pi, n); r = np.where(g.random(n) < .55, .3+9.5*g.random(n)**.62, 9+80*g.random(n)**1.7); x, y = r*np.cos(a), r*np.sin(a); path = np.abs(np.hypot(x, y)-R_) < .30; clear = (np.abs(x) < 1.0) & (y > -.42) & (y < .50); keep = ~(path & (y < 1.) & (g.random(n) < .80)) & ~(clear & (g.random(n) < .85)) & (np.cos(np.arctan2(y, x)-math.pi/2) > -.96); x, y, r = x[keep], y[keep], r[keep]; z = hill(x, y); kind = g.choice(3, len(x), p=(.60, .34, .06)); K = tuple(by); u = g.random((len(x), 6)); pat = vnoise(np.stack([x, y, 0*x], 1), .35, 2); kind = np.where(pat > .46, 2, kind); kind = np.where(pat < -.30, 1, kind)
    for i in range(len(x)): L = by[K[kind[i]]]; me, q = L[int(u[i, 0]*len(L))]; q *= (.70+.65*u[i, 1])*(1. if r[i] < 14 else 1.0+min(1.9, (r[i]-14)*.035))*(.72 if r[i] < 1.3 else 1.); ob = bpy.data.objects.new('fl%05d' % i, me); col.link(ob); ob.location = (x[i], y[i], z[i]-.006); ob.rotation_euler = ((u[i, 2]-.5)*.35, (u[i, 3]-.5)*.35, u[i, 4]*6.283); ob.scale = (q, q, q*(.95+.4*u[i, 5]))
def chair(x, FR, amp, ph, per=66., rot=0.):
    r = empty('rock', (x, 0, 0)); o = list(model('Rockingchair_01').values())[0]; o = o.copy() if o.parent else o; o.name = 'chair%+.1f' % x; (o.name in bpy.context.scene.collection.objects) or bpy.context.scene.collection.objects.link(o); o.parent = r; o.location = (0, 0, -.098); o.rotation_euler = (0, 0, math.pi+rot)
    return r
def place(season, FR):
    g = np.random.default_rng(8); cam = begin(34); cam.data.clip_start = .02; cam.data.clip_end = 5000; W = season == 'loss'; HD = 'snowy_field' if W else 'goegap'; lv = level(HD); _, _, w0 = sun_in(HD, '4k', 0.); az = 158.; el = 15. if W else 34.; hdri(HD, '4k', w0[1]-az, (.30 if W else .26)/lv); print('sun there', w0); sun('key', -Vector((math.cos(math.radians(az))*math.cos(math.radians(el)), math.sin(math.radians(az))*math.cos(math.radians(el)), math.sin(math.radians(el)))), 4.4 if W else 6.2, '#FFF3E2', .5); ground('snow' if W else 'mud'); a, b = chair(-GAP, FR, 1, 0), chair(GAP, FR, 1, 1)
    m = sit('Male_Adult_03', 'm_sit_chair_idle_relaxed_01', 20, -GAP, (-.655 if W else -.485, -.08, .735 if W else .665), -46 if W else -34, 0.); silver('Male_Adult_03'); S = [(a, m)]
    if not W: f = sit('Female_Adult_09', 'f_sit_chair_idle_neutral_01', 20, GAP, (.485, -.10, .650), 30, -8., side='L'); silver_long('Female_Adult_09'); S.append((b, f)); flowers(g)
    else: S.append((b, None))
    for (c, p), (amp, ph) in zip(S, ((1.3, 0.), (3.4 if W else 1.3, .8))):
        for f in FR: q = math.radians(amp*math.sin((f-A0)*2*math.pi/62.+ph)); [(setattr(o, 'rotation_euler', (q, 0, 0) if o is c else (-q, 0, math.pi)), setattr(o, 'location', (o.location.x, -q*.9 if 0 else 0, 0)), o.keyframe_insert('rotation_euler', frame=f)) for o in (c, p) if o]
    # the tree in front of the lens: on this side summer, on that side winter
    t = list(model('dead_quiver_trunk').values()); t.sort(key=lambda q: -len(q.data.vertices)); q = link(t[0]); d = max(q.dimensions); L = [q]; an = math.radians(-90+4.1); q.location = ((R_-.78)*math.cos(an), (R_-.78)*math.sin(an), -.15); q.scale = (6.2/d,)*3
    for m in q.data.materials:                                                               # so close to the lens the bleached wood would be a white wall: dark, dry bark
        nt, b_, N, K = nodes_of(m); sk = b_.inputs['Base Color']; v = N('ShaderNodeVectorMath', operation='SCALE'); (K(sk.links[0].from_socket, v.inputs[0]) if sk.links else setattr(v.inputs[0], 'default_value', tuple(sk.default_value)[:3])); v.inputs['Scale'].default_value = .16; h_ = N('ShaderNodeVectorMath', operation='MULTIPLY'); K(v.outputs[0], h_.inputs[0]); h_.inputs[1].default_value = (1.12, .90, .72); K(h_.outputs[0], sk); b_.inputs['Specular IOR Level'].default_value = .15
    if W:
        n = 5200; X = np.stack([g.uniform(-5, 5, n), g.uniform(-5, 8, n), g.uniform(0, 4.5, n)], 1); rr = np.abs(np.hypot(X[:, 0], X[:, 1])-R_); X = X[(rr > .9) | (X[:, 1] > .5)]; s = drops(X, .0020+.0032*g.random(len(X))**2, principled('flake', '#F4F8FC', rough=.6), 'flakes', 2, .3)
        for f in FR: s.location = (.010*(f-A1), -.004*(f-A1), -.016*(f-A1)); s.keyframe_insert('location', frame=f)
        n = 240; x, y = g.uniform(-4, 4, n), g.uniform(-3, 9, n); [tube('stalk', [(x[i], y[i], -.02), (x[i]+g.normal(0, .02), y[i]+g.normal(0, .02), .10+.10*g.random()), (x[i]+g.normal(0, .06), y[i]+g.normal(0, .06), .18+.16*g.random())], .0016, principled('stalk', '#4A3322', rough=.8), 5, 1) for i in range(n) if math.hypot(x[i], y[i]) > 1.2 and abs(math.hypot(x[i], y[i])-R_) > .4]
        dr = np.meshgrid(np.linspace(-.25, .25, 40), np.linspace(-.24, .24, 40), indexing='ij'); h = .035*(1-np.abs(dr[0]/.25)**4)*(1-np.abs(dr[1]/.24)**4)+.006*vnoise(np.stack([dr[0].ravel(), dr[1].ravel(), 0*dr[0].ravel()], 1), 14., 3).reshape(40, 40); i = np.arange(1600).reshape(40, 40); s = np_mesh('seatsnow', np.stack([dr[0], dr[1]+.02, .455+h], -1).reshape(-1, 3), np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4), bpy.data.materials['snow'], smooth=True); s.parent = b
    def fn(f): u = (f-A0)/(E1-A0); an = math.radians(-90-37+74*u); return dict(loc=(R_*math.cos(an), R_*math.sin(an), 1.34-.10*u), at=(.05, .15, .93), lens=37, fstop=8., focus=(0, 0, .9), roll=0.)
    Cam(cam, fn, FR); return None, lambda f: dict(HARD, ev=(.10 if W else .12), contrast=1.2)
def build(F): return place('love', list(F))

"""768-828. The snap. Everything the year put in the way stands on a white plain like monuments, and all of it turns to dust: the football, the duck with the galleon on its head, the watch, the empty chair, the phone. In the middle, back to back, the people who got through it. The lens goes round them."""
from ten.small.crew import *
from ten.small.gale import wet
from ten.small.edit import CUTS
A = START['s10_snap']; T_ = lambda f: f-A; BOUNCES = (4, 2, 2, 2, 12); HERO = lambda n: n.startswith(('plain', 'sheet')) or n in {w[0] for w in CREW} or n.split('.')[0] in {w[0] for w in CREW}; SPP = 1.1
def fading(ob, front, cell=6., hot='#FF9A3C', k=5.):
    """The part of the thing the front has passed is gone. Returns the function that moves the front on."""
    W = world_of(ob); F_ = np.float32(front(W)); at = ob.data.attributes.new('go', 'FLOAT', 'POINT'); dissolve_mat(ob, cell, hot, k); return lambda T: (at.data.foreach_set('value', F_-np.float32(T)), ob.data.update())
def world_of(ob): V = np.zeros(len(ob.data.vertices)*3, np.float32); ob.data.vertices.foreach_get('co', V); M = ob.matrix_world; return V.reshape(-1, 3)@np.array(M.to_3x3()).T+np.array(M.translation)
def dissolve_mat(ob, cell, hot, k):
    for i, m in enumerate(ob.data.materials):
        if m is None: continue
        if m.get('gone'): continue
        m['gone'] = 1; nt = m.node_tree; out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL' and n.inputs[0].links); src = out.inputs[0].links[0].from_socket; N = lambda t, **a: (lambda n: ([setattr(n, x, v) for x, v in a.items()], n)[1])(nt.nodes.new(t)); K = nt.links.new; a = N('ShaderNodeAttribute', attribute_name='go'); g = N('ShaderNodeNewGeometry'); z = N('ShaderNodeTexNoise'); z.inputs['Scale'].default_value = 1/cell; z.inputs['Detail'].default_value = 7; z.inputs['Roughness'].default_value = .78; K(g.outputs['Position'], z.inputs['Vector']); s = N('ShaderNodeMath', operation='MULTIPLY_ADD'); K(z.outputs[0], s.inputs[0]); s.inputs[1].default_value = 1.1; s.inputs[2].default_value = -.55; d = N('ShaderNodeMath', operation='ADD'); K(a.outputs['Fac'], d.inputs[0]); K(s.outputs[0], d.inputs[1]); gt = N('ShaderNodeMath', operation='GREATER_THAN'); K(d.outputs[0], gt.inputs[0]); gt.inputs[1].default_value = 0.; r = N('ShaderNodeMapRange', clamp=True); K(d.outputs[0], r.inputs[0]); [setattr(r.inputs[j+1], 'default_value', x) for j, x in enumerate((0., .045, 1., 0.))]; em = N('ShaderNodeEmission'); em.inputs[0].default_value = (*lin(hot), 1); em.inputs[1].default_value = k; mx = N('ShaderNodeMixShader'); K(r.outputs[0], mx.inputs[0]); K(src, mx.inputs[1]); K(em.outputs[0], mx.inputs[2]); tr = N('ShaderNodeBsdfTransparent'); y = N('ShaderNodeMixShader'); K(gt.outputs[0], y.inputs[0]); K(tr.outputs[0], y.inputs[1]); K(mx.outputs[0], y.inputs[2]); K(y.outputs[0], out.inputs[0])
class Dust:
    """What a thing becomes: every grain knows when it lets go, where from, and what the wind will do with it."""
    def __init__(s): s.L = []
    def add(s, ob, front, n, seed, tint=None, size=1.):
        import hashlib; key = CACHE+'grains-%s.npz' % hashlib.md5(repr((ob.name, [round(x, 3) for r in ob.matrix_world for x in r], len(ob.data.vertices), n, seed, tint, size)).encode()).hexdigest()[:14]
        if not os.path.exists(key): X, N, c, _ = grains(ob, ob.matrix_world, n, seed); c = c if tint is None else np.broadcast_to(np.float32(lin(tint)), c.shape).copy(); g = np.random.default_rng(seed+50); np.savez(key, *[np.float32(q) for q in (X, N, c, front(X)+g.normal(0, .012, n), g.uniform(.5, 1.4, n), curl(X, .016, 21), curl(X+[40, 0, 25], .05, 22), g.normal(0, 1, (n, 3)), size*(.10+.42*g.random(n)**3), g.random(n))])
        z = np.load(key); s.L.append([z['arr_%d' % i] for i in range(10)])
    def pack(s): s.X, s.N, s.C, s.F, s.S, s.W, s.V, s.J, s.R, s.U = (np.concatenate([q[i] for q in s.L]) for i in range(10)); s.o = cloud('dust', s.X, s.R*0, s.C*.9+.04, np.zeros(len(s.X))); return s
    def lay(s, T, wind, span):
        a = np.maximum(T-s.F, 0)*span; on = (T > s.F-.004) & (s.U < 1.15-.10*a); P = s.X+s.N*(1.6*np.minimum(a, 1.))[:, None]+wind[None]*((a**1.7)*s.S)[:, None]+s.W*(95*a**1.35)[:, None]+s.V*(34*a**1.1)[:, None]+s.J*(.7+2.2*a)[:, None]*np.minimum(a*3, 1)[:, None]; s.o.data.attributes['position'].data.foreach_set('vector', np.float32(P).ravel()); s.o.data.attributes['radius'].data.foreach_set('value', np.float32(s.R*on*np.clip(1.1-.12*a, .3, 1))); s.o.data.attributes['own'].data.foreach_set('value', np.float32(3.2*np.exp(-a*7)*on)); s.o.data.update_tag()
CREW = (('Construction_Male_08', 'm_idle_neutral_03', 20), ('Medical_Male_04', 'm_idle_neutral_01', 30), ('Chef_Female_01', 'f_idle_neutral_02', 25), ('Delivery_Male_01', 'm_idle_neutral_05', 12), ('Business_Female_01', 'f_idle_neutral_04', 18), ('Fire_Male_01', 'm_idle_neutral_02', 40), ('Male_Adult_15', 'm_idle_neutral_06', 22), ('Medical_Female_03', 'f_idle_neutral_01', 15), ('Gardener_Male_01', 'm_idle_neutral_04', 16), ('Female_Adult_06', 'f_idle_neutral_03', 28), ('Male_Adult_03', 'm_idle_neutral_07', 14))
def group():
    n = len(CREW)
    for i, w in enumerate(CREW):
        a = 2*math.pi*i/n; r = 1.02+.10*(i % 2); up = -7-3*(i % 3); person(*w, (r*math.cos(a), r*math.sin(a), 0), math.degrees(a)+90+(-9, 7, 0, 12, -6)[i % 5], .1, key='-proud%d' % up, fn=lambda b, q=up: (bend(b, 'Bip01 Neck', (1, 0, 0), q*.5), bend(b, 'Bip01 Head', (1, 0, 0), q*.6), bend(b, 'Bip01 Spine1', (1, 0, 0), -3)))
def put(root, az, dist, z=0.): a = math.radians(az); root.location = (dist*math.cos(a), dist*math.sin(a), z); return root
def build(F):
    FR = list(F); g = np.random.default_rng(9); cam = begin(26); cam.data.clip_end = 9000; HD = 'goegap'; lv = level(HD); _, _, w0 = sun_in(HD, '4k', 0.); az = 128.; el = 25.; hdri(HD, '4k', w0[1]-az, .26/lv); bg = bpy.context.scene.world.node_tree.nodes['Background']; k0 = bg.inputs[1].default_value; sl = sun('key', -Vector((math.cos(math.radians(az))*math.cos(math.radians(el)), math.sin(math.radians(az))*math.cos(math.radians(el)), math.sin(math.radians(el)))), 6., '#FFF1DE', .5)
    for f in FR: d = 1-.62*smooth(ramp(T_(f), 26, 60)); bg.inputs[1].default_value = k0*d; bg.inputs[1].keyframe_insert('default_value', frame=f); sl.data.energy = 6.*(1-.35*smooth(ramp(T_(f), 34, 60))); sl.data.keyframe_insert('energy', frame=f)
    white = salt(); np_mesh('plain', [[-4000, -4000, 0], [4000, -4000, 0], [4000, 4000, 0], [-4000, 4000, 0]], [[0, 1, 2, 3]], white, uv=[[-4000, -4000], [4000, -4000], [4000, 4000], [-4000, 4000]]); group(); D = Dust(); J = []; E = lambda q: Matrix.Rotation(math.radians(q), 4, 'Z')
    def mon(objs, M, az, n, seed, tint=None, size=1., when=0.):
        """A monument: put it there, let it go from one side to the other between its own two moments."""
        [link(o) for o in objs if not o.users_collection]; bake_all(); bpy.context.view_layer.update()
        for o in objs: o.matrix_world = M @ o.matrix_world
        bpy.context.view_layer.update(); W = np.concatenate([world_of(o) for o in objs]); d = np.array([-math.sin(math.radians(az)), math.cos(math.radians(az)), -.55]); d /= np.linalg.norm(d); lo, hi = (W@d).min(), (W@d).max(); fr = lambda P: when+.62*((np.asarray(P, float)@d-lo)/(hi-lo))+.16*(vnoise(np.asarray(P, float), .055, 3+seed)-.5)*2+.05*(vnoise(np.asarray(P, float), .22, 5+seed)-.5)*2; tot = sum(len(o.data.polygons) for o in objs)
        for i, o in enumerate(objs): D.add(o, fr, int(n*max(.12, len(o.data.polygons)/tot)), seed*10+i, tint if not isinstance(tint, dict) else tint.get(o.name.split('.')[0]), size); J.append(fading(o, fr))
    at = lambda az, dist, z, turn, s, tilt=(0, 0): Matrix.Translation((dist*math.cos(math.radians(az)), dist*math.sin(math.radians(az)), z)) @ E(turn) @ Matrix.Rotation(math.radians(tilt[0]), 4, 'X') @ Matrix.Rotation(math.radians(tilt[1]), 4, 'Y') @ Matrix.Scale(s, 4)
    b = leather_ball(n=120); mon([b], at(38, 150, 50, 0, 262, (20, 30)), 38, 70000, 1, '#C9CDD2', .8, -.10)
    k = list(model('rubber_duck_toy').values())[0]; k.modifiers.clear(); wet(k.data.materials[0], .5, .2); mon([k], at(84, 225, -8, 84-90+8, 800, (3, 0)), 84, 170000, 2, '#F0A010', 1., .0); S = [o for o in model('dutch_ship_large_01').values()]; V = world_of(k); top = V[V[:, 2].argmax()]; mon(S, Matrix.Translation(Vector(top)+Vector((0, 0, -6))) @ E(84+30) @ Matrix.Scale(3.0, 4), 84, 70000, 3, None, .7, -.05)
    w = [o for o in model('vintage_pocket_watch').values()]; mon(w, at(160, 132, 27, 160-90+22, 900, (-14, 9)), 160, 100000, 4, '#A98A52', .7, .42)
    c = [list(model('Rockingchair_01').values())[0]]; mon(c, at(202, 122, -6, 202+90+28, 64, (0, 0)), 202, 80000, 5, '#5A3420', .7, .66); p, _ = __import__('ten.small.s09_panic', fromlist=['handy']).handy(); bpy.context.view_layer.update(); q = list(p.children)
    for o in q: m_ = o.matrix_world.copy(); o.parent = None; o.matrix_world = m_
    for o in q:                                                                              # few big faces: the front needs points to travel along
        s_ = o.modifiers.new('t', 'TRIANGULATE'); r_ = o.modifiers.new('r', 'SUBSURF'); r_.subdivision_type = 'SIMPLE'; r_.levels = 5; dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me
    print('phone'); mon(q, at(240, 125, 46, 240+90-12, 620, (82, 0)), 240, 80000, 6, '#1A1D24', .7, .86); D.pack(); print(len(D.X), 'grains', flush=True)
    P = paper(26, ((-6, 6), (-6, 6), (.6, 5.2)), 5); V0 = [(Vector(q.location), g.normal(0, 1, 3), g.uniform(-.09, .09, 3)) for q in P]
    for q, (l, v, r_) in zip(P, V0):
        if math.hypot(l.x, l.y) < 1.9: l.x, l.y = l.x*3.2/max(.5, math.hypot(l.x, l.y)), l.y*3.2/max(.5, math.hypot(l.x, l.y))
        r0 = np.array(q.rotation_euler)
        for f in FR: t = T_(f); q.location = l+Vector((-.035*t+v[0]*.006*t, .02*t+v[1]*.006*t, .022*t)); q.rotation_euler = r0+r_*t; q.keyframe_insert('location', frame=f); q.keyframe_insert('rotation_euler', frame=f)
    wind = np.array([-120., -46., 175.])
    def each(f): T = float(os.environ.get('SNAPT', -.02+1.16*ramp(T_(f), 1, 60))); [j(T) for j in J]; D.lay(T, wind, 2.6)
    def fn(f): t = T_(f); u = float(spline(t, [(-3, -.04), (6, .10), (30, .50), (54, .92), (63, 1.03)])); an = math.radians(-138+196*u); r = 3.55-.25*math.sin(math.pi*min(1, max(0, u))); up_ = smooth(ramp(t, 44, 62)); return dict(loc=(r*math.cos(an), r*math.sin(an), .86-.22*u), at=(0, 0, 1.62+.62*up_), lens=25-1.5*up_, fstop=11., focus=(1.0*math.cos(an), 1.0*math.sin(an), 1.5), roll=-4+8*u)
    Cam(cam, fn, FR); return each, lambda f: dict(HARD, ev=.08, contrast=1.2)

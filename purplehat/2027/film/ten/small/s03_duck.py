"""180-300. The ship has gone under. Foam closes over it, bubbles, silence. Then a rubber duck as big as a mountain shoots out of the sea, with the galleon on its head like a hat. Lightning, and time stops: drops and rain hang in the air, and the lens flies once all the way round. Then into its black eye."""
from ten.small.gale import *
A = A3; BOUNCES = (5, 2, 3, 6, 40); HERO = lambda n: n.startswith(('sea', 'rubber_duck', 'dutch_ship', 'splash')); C0 = np.array([12., 262., 62.]); ORB = (FREEZE+2, FREEZE+63); LIFT = 11.
def pose(f, E=[None]):
    if E[0] is None:
        e = eye(); r = rest(FREEZE) @ Matrix.Scale(SZ, 4); W = [(r @ Vector(p), (r.to_3x3() @ Vector(n)).normalized()) for p, n in e]; E[0] = max(W, key=lambda q: -q[1].y*1.+.3*q[1].x)
    t = f-A; u = float(spline(f, [(ORB[0]-4, 0.), (ORB[0]+4, .012), (ORB[0]+16, .20), (ORB[0]+44, .82), (ORB[1]-3, .985), (ORB[1]+6, 1.)])); an = math.radians(-92.65)+u*2*math.pi; R = 259.2; z0 = H1(0., 3., min(f, FREEZE))+3.4
    L = Vector((C0[0]+R*math.cos(an), C0[1]+R*math.sin(an), z0+LIFT*(1-smooth(ramp(f, POP-14, POP+6)))+74*math.sin(math.pi*u)**1.2)); w = smooth(ramp(f, POP-1, POP+12)); a = Vector((-6., 128., 9.)).lerp(Vector((10., 240., 121.)), w); lens = mix(26., 16.6, w)+4.5*math.sin(math.pi*u)*0; roll = 5.*(1-u)-7*math.sin(2*math.pi*u); foc = Vector((*SHIP, 8.)).lerp(Vector((*DUCK, 90.)), w); d = in3(ramp(f, ORB[1]-1, A+119))
    if d > 0: p, n = E[0]; T = p+n*1.6; L = L.lerp(T, d); a = a.lerp(p, min(1, d*2.2+.25)); roll += 30*d; foc = p
    return dict(loc=tuple(L), at=tuple(a), lens=lens, roll=roll, fstop=5.6, focus=tuple(foc))
def dim(k=float(__import__('os').environ.get('DIM', .85))):
    """The sea is a mirror: so near a duck as big as a mountain it would be all brown. In mirrors the duck is there only a little, the rest is sky."""
    for m in {m for o in bpy.data.objects if o.name.startswith('rubber_duck') for m in o.data.materials if m and m.use_nodes}:
        nt = m.node_tree; out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); src = out.inputs[0].links[0].from_socket; N = nt.nodes.new; lp, q, mx, tr = N('ShaderNodeLightPath'), N('ShaderNodeMath'), N('ShaderNodeMixShader'), N('ShaderNodeBsdfTransparent'); q.operation = 'MULTIPLY'; q.inputs[1].default_value = k; K = nt.links.new; K(lp.outputs['Is Glossy Ray'], q.inputs[0]); K(q.outputs[0], mx.inputs[0]); K(src, mx.inputs[1]); K(tr.outputs[0], mx.inputs[2]); K(mx.outputs[0], out.inputs[0])
def build(F):
    FR = list(F); cam = begin(22); cam.data.clip_end = 9000; duck(FR); dim(); sinking(FR, A, POP-6); lights(FR); w, r, sp = Water(), Rain(7000, (30., 30., 24.)), Splash(); matt(w.o); Cam(cam, pose, FR); g = np.random.default_rng(3); B = bolt((-190., 720., 420.), (-130., 690., 0.), g, .8)+bolt((470., 130., 400.), (430., 100., 0.), g, .7)+bolt((-420., 160., 400.), (-380., 120., 0.), g, .7)
    for f in FR: v = f < FREEZE; [(setattr(o, 'hide_render', v), o.keyframe_insert('hide_render', frame=f)) for o in B]
    def each(f): M = cam.matrix_world; sp.lay(f, M.translation); w.lay(f, M.translation, heading(M)); r.lay(f, M.translation, M.to_3x3() @ Vector((1, 0, 0)))
    return each, grade

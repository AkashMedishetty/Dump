"""The storm, for two scenes: the ship on its wave, and what comes up behind it."""
from ten.small.ocean import *
from ten.small.spray import veil
from ten.small.edit import FREEZE, POP
A2, A3 = START['s02_storm'], START['s03_duck']; SHIP = np.array([-15., 128.]); DUCK = np.array([20., 300.]); AIR, D = '#1C2E38', 330.; SZ = 840.; TURN = 36.                # the duck is seen half from the side when it comes up: beak, eye and body at once
SEA = Sea(); T_ = lambda f: f-A2
def clock(f): return 6.+min(f, FREEZE)*1/24.*1.25                                            # the sea's own time; at midnight minus a second it stands still
def up(f):
    """A rubber duck does not stay under water: it shoots up, too high, and there time stops."""
    return float(spline(f, [(POP-60, 0.), (POP-10, 0.), (POP-3, .06), (POP+5, .62), (POP+12, 1.02), (POP+17, 1.10), (FREEZE, 1.12), (FREEZE+300, 1.12)]))
def swell(x, y, f): p = (min(f, FREEZE)-FREEZE)*.0125; return 6.5*np.sin((y*.93+x*.25)*2*math.pi/118.+1.715+p*2.2)+4.2*np.sin((y*.55-x*.60)*2*math.pi/83.+1.843+p*2.9)
def height(x, y, f):
    S = SEA.at(clock(f)); hz = S.look(S.Z, x, y); h2 = S.look(S.Z, x*4.1+7, y*4.1+3); u = up(f); r = np.hypot((x-DUCK[0])/92., (y-DUCK[1])/118.); u = min(u, 1.); ring = (15.+20.*math.sin(math.pi*u))*u**.6*np.exp(-((r-1.06-.25*(1-u))/.17)**2)*(1+.35*np.sin(np.arctan2(y-DUCK[1], x-DUCK[0])*9))+26.*u*(1-u)*np.exp(-(r/.9)**2)*3.; return swell(x, y, f)+S.amp*hz+S.small*h2+ring, hz, r
def H1(x, y, f): return float(height(np.array([x*1.]), np.array([y*1.]), f)[0][0])
class Water:
    fn = None
    """The skin, laid out anew in front of the lens for every frame."""
    def __init__(s, wide=62., rough=.09): s.R, s.A, Q = fan(wide=wide); s.o = np_mesh('sea', np.zeros((s.R.size, 3)), Q, haze(water('storm', '#010709', '#06303A', '#1F8088', .035, scale=2.6, foam_hex=(.46, .52, .56)), AIR, D, 25., .95), smooth=True); s.a = {k: s.o.data.attributes.new(k, 'FLOAT', 'POINT') for k in ('foam', 'crest')}; next(n for n in s.o.data.materials[0].node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Roughness'].default_value = rough        # the ripples nobody can see from here
    def lay(s, f, loc, head):
        X, Y = loc[0]+s.R*np.cos(head+s.A), loc[1]+s.R*np.sin(head+s.A); H, hz, r = (s.fn or height)(X, Y, f); S = SEA; k = np.clip(1.6-s.R/900., 0, 1); P = np.stack([X+S.look(S.DX, X, Y)*k, Y+S.look(S.DY, X, Y)*k, H], -1); put_at(s.o, P.reshape(-1, 3)); q = np.hypot((X-SHIP[0])/15., (Y-SHIP[1])/22.) if s.fn is None else np.full_like(X, 9.); foam = np.clip((.66-S.look(S.J, X, Y))*1.7, 0, 1)+np.exp(-((r-1.02-.25*(1-up(f)))/.14)**2)*1.2*min(1., up(f)*3)+1.0*np.exp(-(q/.9)**2)*(1-ss(np.full_like(X, f), POP-22, POP-6))
        foam = foam+s.more(X, Y, f) if s.fn else foam*(.10+.90*ss(s.R, 30., 110.))                               # so close to the lens foam would be one blurred white patch
        s.a['foam'].data.foreach_set('value', np.float32(np.clip(foam, 0, 1.25)).ravel()); s.a['crest'].data.foreach_set('value', np.float32(np.clip(hz*.33+.45, 0, 1)).ravel())
def sky():
    HD = 'overcast_soil_puresky'; lv = level(HD); hdri(HD, '4k', 40., .055/lv); nt = bpy.context.scene.world.node_tree; bg = nt.nodes['Background']; e = bg.inputs[0].links[0].from_socket; mx, mn = nt.nodes.new('ShaderNodeMix'), nt.nodes.new('ShaderNodeMix')
    for m, k in ((mx, 'MULTIPLY'), (mn, 'DARKEN')): m.data_type = 'RGBA'; m.blend_type = k; m.inputs['Factor'].default_value = 1.
    nt.links.new(e, mx.inputs[6]); mx.inputs[7].default_value = (*lin('#7FB4C4'), 1); mn.inputs[7].default_value = (lv*1.7,)*3+(1,); nt.links.new(mx.outputs[2], mn.inputs[6]); nt.links.new(mn.outputs[2], bg.inputs[0]); return bg, .055/lv
def ship(FR):
    r = empty('ship'); r.scale = (1.5,)*3; [link(o, r) for o in model('dutch_ship_large_01').values()]; [haze(m, AIR, D*1.6, 25., .93) for o in r.children for m in o.data.materials if m]
    def M(f): x, y = SHIP; e = 11.; z = H1(x, y, f); a = math.atan2(H1(x+e, y+4, f)-H1(x-e, y-4, f), 2*e); b = math.atan2(H1(x, y+7, f)-H1(x, y-7, f), 14.); return Matrix.Translation((x, y, z-2.2)) @ Matrix.Rotation(math.radians(118), 4, 'Z') @ Matrix.Rotation(math.radians(-9)+.55*b+.04*math.sin(min(f, FREEZE)*.21), 4, 'X') @ Matrix.Rotation(math.radians(13)-.6*a, 4, 'Y')
    for f in FR: k = Matrix(M(f)); r.matrix_world = k @ Matrix.Diagonal((1.5, 1.5, 1.5, 1)); r.keyframe_insert('location', frame=f); r.keyframe_insert('rotation_euler', frame=f)
    return r
def sinking(FR, a, b):
    """The last of the ship: its masts, leaning, going down between frame a and b."""
    r = empty('wreck'); [link(o, r) for o in model('dutch_ship_large_01').values()]; [haze(m, AIR, D*3., 25., .93) for o in r.children for m in o.data.materials if m]
    for f in FR:
        x, y = SHIP; u = max(0., (f-a)/(b-a)); M = Matrix.Translation((x, y, H1(x, y, f)-9.-52.*u**1.15)) @ Matrix.Rotation(math.radians(118), 4, 'Z') @ Matrix.Rotation(math.radians(-9-10*u), 4, 'X') @ Matrix.Rotation(math.radians(12+10*u), 4, 'Y'); r.matrix_world = M @ Matrix.Diagonal((2.1, 2.1, 2.1, 1)); [r.keyframe_insert(k, frame=f) for k in ('location', 'rotation_euler', 'scale')]
        for q in r.children_recursive: q.hide_render = u > 1; q.keyframe_insert('hide_render', frame=f)
def wet(m, k=.7, r=.16):
    b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if b: b.inputs['Coat Weight'].default_value = k; b.inputs['Coat Roughness'].default_value = r
def rest(f): u = up(f); return Matrix.Translation((*DUCK, -30.-232.*(1-u))) @ Matrix.Rotation(math.radians(TURN), 4, 'Z') @ Matrix.Rotation(math.radians(4+5*math.sin(min(f, FREEZE)*.16)*(1.15-min(u, 1.1))), 4, 'Y') @ Matrix.Rotation(math.radians(9-34*(1-min(u, 1.))-9*max(0, u-1)*5), 4, 'X')
def duck(FR):
    """The duck, and on its head, like a hat, the galleon that has just gone under."""
    r = empty('duck'); o = list(model('rubber_duck_toy').values())[0]; o.modifiers.clear(); link(o, r); o.location = (0, 0, 0); sb = o.modifiers.new('s', 'SUBSURF'); sb.levels = sb.render_levels = 1; [(wet(m), haze(m, AIR, D, 25., .93)) for m in o.data.materials if m]; V = np.zeros(len(o.data.vertices)*3, np.float32); o.data.vertices.foreach_get('co', V); V = V.reshape(-1, 3); top = V[V[:, 2].argmax()]; h = empty('hat'); [link(q, h) for q in model('dutch_ship_large_01').values()]; [haze(m, AIR, D*4., 25., .93) for q in h.children for m in q.data.materials if m]; from ten.late.flock import rig; [rig(q, 3., .12) for q in h.children if 'rigging' in q.name]
    for f in FR:
        M = rest(f); gone = up(f) < .02
        for q in [r, h]+list(r.children_recursive)+list(h.children_recursive): q.hide_render = gone; q.keyframe_insert('hide_render', frame=f)
        r.matrix_world = M @ Matrix.Diagonal((SZ, SZ, SZ, 1)); H = M @ Matrix.Translation(Vector(top)*SZ+Vector((0, -10., -15.))) @ Matrix.Rotation(math.radians(128), 4, 'Z') @ Matrix.Rotation(math.radians(12), 4, 'X') @ Matrix.Rotation(math.radians(-12), 4, 'Y'); h.matrix_world = H @ Matrix.Diagonal((5.6, 5.6, 5.6, 1)); [q.keyframe_insert(k, frame=f) for q in (r, h) for k in ('location', 'rotation_euler', 'scale')]
    return r
class Splash:
    """The water it throws up: a crown. Jets like fingers, torn sheets between them, every thread a string of drops; mist at its foot. When time stops it all hangs in the air."""
    def __init__(s, n=3000, m=60, jets=58, puffs=520):
        g = np.random.default_rng(21); J = g.random(n) < .50; ja = (np.arange(jets)+g.uniform(-.34, .34, jets))*2*math.pi/jets; jk = g.random(jets); j = g.integers(0, jets, n); s.a = np.where(J, ja[j]+g.normal(0, .013, n), g.uniform(0, 2*math.pi, n)); lob = .5+.5*np.cos(s.a*11+2*np.sin(s.a*3)); s.t0 = POP-1.5+g.random(n)**1.5*13.
        s.v = np.where(J, (34.+36.*jk[j])*(.50+.55*g.random(n)**.7), 17.+36.*g.random(n)**.9*(.45+.55*lob)); s.o = np.where(J, (11.+20.*jk[j])*(.8+.3*g.random(n)), 7.+20.*g.random(n)*(.5+.5*lob)); s.r0 = g.uniform(.90, 1.04, n); s.dt = g.normal(0, .080, (n, m)); s.e = g.normal(size=(n, m, 4)); s.s = np.minimum(.17*np.exp(g.normal(0, .82, (n, m))), 1.3); s.k = puffs; s.p = g.random((puffs, 3))
        s.c = cloud('splash', np.zeros((n*m, 3)), np.full(n*m, .01), np.full((n*m, 3), .84), None, .25); q = s.c.data.materials[0]; haze(q, AIR, D*1.2, 25., .9); b = next(q_ for q_ in q.node_tree.nodes if q_.type == 'BSDF_PRINCIPLED'); b.inputs['Coat Weight'].default_value = .8; b.inputs['Coat Roughness'].default_value = .05; s.c.data.attributes.new('velocity', 'FLOAT_VECTOR', 'POINT')
        s.f = cloud('mist', np.zeros((puffs, 3)), np.zeros(puffs), np.full((puffs, 3), .9)); s.f.data.materials.clear(); s.f.data.materials.append(veil())
        for o in (s.c, s.f): o.visible_shadow = o.visible_diffuse = False
        s.f.visible_glossy = False
    def lay(s, f, eye):
        F = min(f, FREEZE); t = np.maximum(F-s.t0, 0)/24.*2.4; a = np.maximum(t[:, None]+s.dt*np.minimum(1, t*4)[:, None], 0)*(t > 0)[:, None]; vz = s.v[:, None]*(1+.050*s.e[..., 0])+1.0*s.e[..., 1]; out = s.o[:, None]*(1+.07*s.e[..., 2])+.9*s.e[..., 1]; c, d = np.cos(s.a)[:, None], np.sin(s.a)[:, None]; w = 1.5*s.e[..., 3]*a; G = 9.81*1.15
        R = np.stack([DUCK[0]+(92*s.r0[:, None]+out*a)*c-w*d, DUCK[1]+(118*s.r0[:, None]+out*a)*d+w*c, -4.+vz*a-G*a*a], -1).reshape(-1, 3); far = np.linalg.norm(R-np.asarray(eye), axis=1); k = (a.ravel() > 0) & (R[:, 2] > -12); V = np.stack([out*c, out*d, vz-2*G*a], -1).reshape(-1, 3)*(2.4 if f < FREEZE else 0.); A = s.c.data.attributes
        A['position'].data.foreach_set('vector', np.float32(R).ravel()); A['radius'].data.foreach_set('value', np.float32(np.minimum((s.s*np.clip(1.25-.10*t, .4, 1.2)[:, None]).ravel(), .0034*far)*k)); A['velocity'].data.foreach_set('vector', np.float32(V).ravel()); s.c.data.update_tag()
        n = s.k; u = np.clip(t[:n]/1.9, 0, 1); a = t[:n]*(.35+.5*s.p[:, 0]); z = np.stack([DUCK[0]+(92*s.r0[:n]+s.o[:n]*a*1.2)*np.cos(s.a[:n]), DUCK[1]+(118*s.r0[:n]+s.o[:n]*a*1.2)*np.sin(s.a[:n]), -3.+s.v[:n]*.62*a-G*a*a*.75], 1); r = (4.+15.*u)*(.6+.8*s.p[:, 1]); far = np.linalg.norm(z-np.asarray(eye), axis=1); o = .30*np.minimum(1, u*5)*(1-.55*u)*(.4+.6*s.p[:, 2])*np.clip((far-r)/40., 0, 1); A = s.f.data.attributes
        A['position'].data.foreach_set('vector', np.float32(z).ravel()); A['radius'].data.foreach_set('value', np.float32(np.where(o > .004, r, 0))); A['own'].data.foreach_set('value', np.float32(o)); s.f.data.update_tag()
def bolt(at_, to, g, w=.42, d=1, k=60.):
    P = [np.array(at_, float), np.array(to, float)]; O = []
    for _ in range(6): P = [x for i in range(len(P)-1) for x in (P[i], (P[i]+P[i+1])/2+g.normal(0, .10, 3)*np.linalg.norm(P[i+1]-P[i])*np.array([1, .5, .5]))]+[P[-1]]
    m = bpy.data.materials.get('bolt') or emission('bolt', '#DDF0FF', k); O.append(tube('bolt', [tuple(x) for x in P], w, m, 6)); O[-1].visible_glossy = False                    # mirrored in the waves it was nothing but white patches
    if d: O += [q for i in g.choice(np.arange(8, len(P)-8), 4) for q in bolt(P[i], P[i]+np.array([g.choice([-1, 1])*g.uniform(18, 56), g.uniform(-20, 20), -g.uniform(26, 72)]), g, w*.5, d-1, k)]
    return O
class Rain:
    """Rain that falls in a box round the lens; when time stops, every drop hangs where it is and the lens flies through them."""
    def __init__(s, n=5200, box=(26., 26., 22.), seed=5):
        g = np.random.default_rng(seed); s.B = np.array(box); s.P = g.random((n, 3))*s.B; s.L = g.uniform(.35, 1.0, n); s.d = np.array([.30, .10, -1.]); s.d /= np.linalg.norm(s.d); m = emission('rain', '#BFE0EA', .30); s.o = np_mesh('rain', np.zeros((n*4, 3)), np.arange(n*4).reshape(-1, 4), m)
        th = np.linspace(0, math.pi, 7)[1:-1]; ph = np.arange(8)*math.pi/4; s.b = np.array([[0, 0, 1.45]]+[[math.sin(a)*math.cos(b), math.sin(a)*math.sin(b), math.cos(a)*(1.25 if a < 1.57 else 1.)] for a in th for b in ph]+[[0, 0, -1.]]); q = [(0, 1+i, 1+(i+1) % 8) for i in range(8)]+[t for j in range(4) for i in range(8) for t in ((1+j*8+i, 1+(j+1)*8+i, 1+(j+1)*8+(i+1) % 8), (1+j*8+i, 1+(j+1)*8+(i+1) % 8, 1+j*8+(i+1) % 8))]+[(33+(i+1) % 8, 33+i, 41) for i in range(8)]; s.nd = min(n, 3200); q = np.array(q); dm = principled('drop', '#DCEBF2', rough=.03, spec=1., metal=.0, coat=1.); dm = pane(dm, '#F4FAFF', .01); s.q = np_mesh('drops', np.zeros((s.nd*42, 3)), (q[None]+np.arange(s.nd)[:, None, None]*42).reshape(-1, 3), dm, smooth=True); s.r = .012+.034*g.random(s.nd)**2
        for o in (s.o, s.q): o.visible_diffuse = o.visible_glossy = o.visible_shadow = False
    def lay(s, f, loc, right):
        t = min(f, FREEZE)/24.; P = s.P+s.d*t*21.; c = np.asarray(loc); P = c+((P-c+s.B/2) % s.B)-s.B/2; far = np.linalg.norm(P-c, axis=1); k = ss(f, FREEZE-1, FREEZE+5); near_ = ss(far, 1.6, 3.4); w = (.0016+.0010*far*.35)*(1-k)*near_; L = s.L*(1-k)+.02; o = np.asarray(right); b = P+s.d*L[:, None]; put_at(s.o, np.stack([P-o*w[:, None], P+o*w[:, None], b+o*w[:, None], b-o*w[:, None]], 1)); r = s.r*k*(far[:s.nd] > .9); put_at(s.q, P[:s.nd, None]+s.b[None]*r[:, None, None])

def flash(f):
    """How bright the sky's own light is: a glimmer, a double stroke on the beat, and the one that stays."""
    v = .13
    for a, k in ((150, 1.), (154, .55), (184, .50), (POP+1, .75)): v += k*math.exp(-(f-a)/2.1) if f >= a else 0.
    return v+(1. if f >= FREEZE else .42 if f >= POP else 0.)
def lights(FR):
    bg, k = sky(); fl, rm = sun('flash', Vector((.70, .52, -.46)), 1., '#E2F0FF', 3.), sun('rim', Vector((-.80, -.30, -.42)), 1., '#A9D4FF', 5.)
    for q in (fl, rm): q.data.specular_factor = .18
    for f in FR: v = flash(f); fl.data.energy = 4.6*v; rm.data.energy = .55+3.9*v; bg.inputs[1].default_value = k*(.55+.75*v); fl.data.keyframe_insert('energy', frame=f); rm.data.keyframe_insert('energy', frame=f); bg.inputs[1].keyframe_insert('default_value', frame=f)
def matt(sea):
    """The two suns light the sea and its foam, but do not stand in it as white patches: for the sea they have twins without a mirror image."""
    for n in ('flash', 'rim'):
        for o in [q for q in bpy.data.objects if q.type == 'LIGHT' and q.name == n]:
            w = o.copy(); w.data = o.data; w.name = n+'-sea'; bpy.context.scene.collection.objects.link(w); w.visible_glossy = False; a = bpy.data.collections.new(n+'-all'); a.objects.link(sea); a.collection_objects[0].light_linking.link_state = 'EXCLUDE'; o.light_linking.receiver_collection = a; b = bpy.data.collections.new(n+'-only'); b.objects.link(sea); w.light_linking.receiver_collection = b
def eye():
    """Where the duck's two black eyes are, on the toy itself."""
    o = list(model('rubber_duck_toy').values())[0]; X, N, c, _ = grains(o, Matrix.Identity(4), 200000, 1); k = (c.max(1) < .02) & (X[:, 2] > X[:, 2].min()+.55*np.ptp(X[:, 2])); X, N = X[k], N[k]; m = X[:, 0].mean(); return [(X[s].mean(0), N[s].mean(0)/np.linalg.norm(N[s].mean(0))) for s in (X[:, 0] < m, X[:, 0] >= m)]
def grade(f): return dict(HARD, ev=.35, contrast=1.26)
def heading(M): d = M.to_3x3() @ Vector((0, 0, -1)); return math.atan2(d.y, d.x)

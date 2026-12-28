"""The front door of number 27, two minutes to midnight. Seen from very low, from where somebody small stands on the mat. Brick, brass, blue paint, one hard lamp, snow. 0, 0, 0 is the middle of the sill; the street is towards -y; metres."""
from ten.small.people import *
from ten.late.flock import *
from ten.small.stuff import cyl
from ten.small.hair import silver
import subprocess
NEED = ('tex:dark_brick_wall:2k', 'tex:snow_02:2k', 'tex:pavement_03:2k', 'model:industrial_wall_lamp:2k', 'model:Rockingchair_01:2k', 'tex:old_wood_floor:2k'); DW, DH, HALL = .98, 2.12, '#FFD9A8'
def need():
    """Whatever is not in the cache yet is fetched (Poly Haven, CC0)."""
    miss = [n for n in NEED if not os.path.exists(PH+('tex/{0}/Diffuse_2k.jpg' if n[:3] == 'tex' else 'model/{0}/{0}.blend').format(n.split(':')[1]))]
    miss and subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'small', 'ph.py'), *miss], check=True)
def quad(n, P, m, uv): return np_mesh(n, P, [[0, 1, 2, 3]], m, uv=uv)
def soft(name, X, Y, Z, m, k=.35):
    """A skin from a grid of heights, with picture coordinates in metres."""
    n, w = X.shape; i = np.arange(n*w).reshape(n, w); Q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); uv = np.stack([X, Y], -1).reshape(-1, 2)*k; return np_mesh(name, np.stack([X, Y, Z], -1).reshape(-1, 3), Q, m, uv=uv[Q].reshape(-1, 2), smooth=True)
def snowy(tint='#EEF3FB'):
    m = pbr('snow', 'snow_02', '2k', 1.4, 1.5); nt, b, N, K = nodes_of(m); b.inputs['Subsurface Weight'].default_value = .25; b.inputs['Subsurface Radius'].default_value = (.02, .025, .03); return m
def bank(name, x0, x1, y0, y1, z, h, seed, m, n=70, lap=.05):
    """Snow that has settled on an edge: thick in the middle, thin at the rim, never the same twice."""
    X, Y = np.meshgrid(np.linspace(x0, x1, max(8, int(n*(x1-x0)/max(x1-x0, y1-y0)))), np.linspace(y0, y1, max(8, int(n*(y1-y0)/max(x1-x0, y1-y0)))), indexing='ij'); P = np.stack([X.ravel(), Y.ravel(), np.zeros(X.size)], 1); r = ss(X, x0, x0+lap)*(1-ss(X, x1-lap, x1))*ss(Y, y0, y0+lap)*(1-ss(Y, y1-lap, y1)); return soft(name, X, Y, z-.012+r**.5*(h*(.75+.25*vnoise(P, 5., seed).reshape(X.shape))+.012*vnoise(P, 17., seed+1).reshape(X.shape)), m, .7)
class House:
    """Everything that stands still, and what moves: leaf(degrees), the lamp, the flakes."""
    def __init__(s, inside=True, near=True, act=('m_gestic_listen_neutral_01', 20, 1.)):
        need(); g = np.random.default_rng(27); br = pbr('brick', 'dark_brick_wall', '2k', 2.1, 1.6, tint=(.62, .60, .66)); st = pbr('stone', 'pavement_03', '2k', 1.6, 1.0, tint=(.52, .54, .60)); sn = snowy(); s.sn = sn
        paint = principled('paint', '#0B2C9C', rough=.20, coat=1., coat_rough=.06, bump=(60, .05, .0012)); white = principled('trim', '#C9CFD8', rough=.45, coat=.3, bump=(40, .06, .001)); brass = principled('brass', '#C99A45', rough=.20, metal=1.); dark = principled('gap', '#050608', rough=.9)
        W = DW/2+.10; z0, z1, x1 = (-.16, 6.2, 5.2) if near else (-.16, 45., 60.)                                                    # the wall round the opening, in four pieces
        for P in ([[-x1, 0, z0], [-W, 0, z0], [-W, 0, z1], [-x1, 0, z1]], [[W, 0, z0], [x1, 0, z0], [x1, 0, z1], [W, 0, z1]], [[-W, 0, DH+.10], [W, 0, DH+.10], [W, 0, z1], [-W, 0, z1]]): quad('wall', P, br, [[p[0], p[2]] for p in P])
        for sx in (-1, 1): P = [[sx*W, 0, z0], [sx*W, .16, z0], [sx*W, .16, DH+.1], [sx*W, 0, DH+.1]]; quad('reveal', P, br, [[p[1], p[2]] for p in P])
        [rbox('jamb', .10, .10, DH+.10, .006, white, 3, (sx*(DW/2+.05), .10, (DH+.10)/2)) for sx in (-1, 1)]; rbox('head', DW+.2, .10, .10, .006, white, 3, (0, .10, DH+.05)); quad('reveal', [[-W, 0, DH+.1], [W, 0, DH+.1], [W, .30, DH+.1], [-W, .30, DH+.1]], br, [[-W, 0], [W, 0], [W, .3], [-W, .3]]); rbox('block', 2*W+.4, .10, .50, .004, dark, 1, (0, .215, DH+.35)); rbox('lintel', DW+.72, .10, .20, .010, st, 3, (0, -.02, DH+.22)); rbox('sill', DW+.24, .30, .05, .008, st, 3, (0, .05, -.026))
        rbox('step', 2.2, 1.16, .17, .014, st, 3, (0, -.56, -.140)); rbox('mat', .80, .50, .020, .006, principled('coir', '#5A3D22', rough=1., bump=(900, .9, .02)), 3, (0, -.40, -.046)); s.top = -.036; text('wipe your feet', .088, principled('coir2', '#C9A46C', rough=1., bump=(900, .9, .02)), (0, -.196, -.0352), (0, 0, math.pi), 'AnekLatin-ExpandedSemiBold')
        # the leaf: six fields with a moulding, knob, knocker, letter plate, 27
        h = empty('hinge', (-DW/2, .10, 0)); s.h = h; rbox('leaf', DW-.006, .046, DH-.008, .004, paint, 3, (DW/2, 0, DH/2), h)
        for cx in (.265, DW-.265):
            for cz, hh in ((.40, .52), (1.10, .62), (1.79, .46)): [rbox('mould', a, .020, b, .008, paint, 4, (cx+x, -.026, cz+z), h) for a, b, x, z in ((.34, .034, 0, hh/2), (.34, .034, 0, -hh/2), (.034, hh, -.153, 0), (.034, hh, .153, 0))]; rbox('field', .235, .018, hh-.11, .009, paint, 4, (cx, -.024, cz), h)
        ball('knob', .036, brass, (DW-.085, -.075, 1.02), 48, h); turned_('rose', [(0, 0), (.040, 0), (.040, .006), (.016, .012), (.013, .05), (0, .05)], brass, 40, h, (DW-.085, -.024, 1.02), 'y').rotation_euler = (math.pi/2, 0, 0)
        rbox('slot', .27, .010, .070, .004, brass, 3, (DW/2, -.030, .755), h); rbox('flap', .235, .008, .042, .003, brass, 3, (DW/2, -.036, .755), h); num = principled('numbers', '#E2B25A', rough=.38, metal=1.); [text('27', .205, num, (DW/2, -.034, 1.44), (math.pi/2, 0, 0), 'AnekLatin-ExpandedSemiBold', .006, parent=h, bevel=.0016)]
        s.kn = empty('knocker', (DW/2, -.046, 1.235), h); turned_('kb', [(0, 0), (.026, 0), (.024, .010), (0, .014)], brass, 32, h, (DW/2, -.026, 1.235), 'y').rotation_euler = (math.pi/2, 0, 0); a = np.linspace(0, 2*math.pi, 40); tube('ring', [(.052*math.sin(q), -.006, -.052+.052*math.cos(q)) for q in a], .0066, brass, 16, 4, s.kn); ball('drop', .0135, brass, (0, -.006, -.104), 24, s.kn)
        # the lamp on the right: a real one, and its light
        R = empty('lamp', (.93, -.012, 1.72)); L = list(model('industrial_wall_lamp').values()); [link(o, R) for o in L]; s.L = L; s.R = R
        bpy.context.view_layer.update(); B = np.array([tuple(o.matrix_world @ Vector(c)) for o in L for c in o.bound_box]); s.box = (B.min(0), B.max(0))
        l = bpy.data.lights.new('lamp', 'POINT'); l.color = lin('#FFD9A6')[:3]; l.shadow_soft_size = .022; s.lamp = l; s.lo = link(bpy.data.objects.new('lamp', l))
        # the street under snow, with a small path trodden into it
        n = 150 if near else 90; X, Y = np.meshgrid(np.linspace(-6, 6, n), -1.12-np.linspace(0, 1, n*2)**2.2*(16 if near else 90), indexing='ij'); P = np.stack([X.ravel(), Y.ravel(), np.zeros(X.size)], 1); path = np.exp(-(X/.42)**4); s.gz = lambda x, y: float(-.150+.05*vnoise(np.array([[x, y, 0.]]), .9, 5)[0]+.012*vnoise(np.array([[x, y, 0.]]), 6., 6)[0]-.055*math.exp(-(x/.42)**4)); Z = -.150+.05*vnoise(P, .9, 5).reshape(X.shape)+.012*vnoise(P, 6., 6).reshape(X.shape)-.055*path+.006*path*vnoise(P, 24., 7).reshape(X.shape); soft('street', X, Y, Z, sn, .7)
        for sx in (-1, 1): bank('heap', *sorted((sx*.52, sx*1.12)), -1.16, .0, -.055, .075, 11+sx, sn, 60, .10)
        bank('edge', -.60, .60, -1.16, -.86, -.055, .016, 15, sn, 60, .06); bank('onlintel', -.86, .86, -.075, .0, DH+.32, .045, 21, sn, 80, .02); bank('onlamp', .88, .98, -.26, -.10, 1.905, .010, 23, sn, 20, .03)
        if inside: s.hall(act)
    def hall(s, act):
        """What can be seen when the door opens: a warm wall, a string of lamps, somebody who has waited: the old man of the two chairs."""
        w = principled('plaster', '#CDB48E', rough=.85, bump=(30, .06, .002)); fl = pbr('oak', 'old_wood_floor', '2k', 1.7, 1.0, tint=(.78, .70, .62)); b = fl.node_tree.nodes['Principled BSDF'].inputs; b['Coat Weight'].default_value = .3; b['Coat Roughness'].default_value = .24; wd = principled('oakrail', '#5A3A22', rough=.45, coat=.3); quad('hallfloor', [[-1.4, .15, -.004], [1.4, .15, -.004], [1.4, 5, -.004], [-1.4, 5, -.004]], fl, [[.15, -1.4], [.15, 1.4], [5, 1.4], [5, -1.4]])
        for P in ([[-1.4, .17, 0], [-1.4, 5, 0], [-1.4, 5, 2.7], [-1.4, .17, 2.7]], [[1.4, .17, 0], [1.4, 5, 0], [1.4, 5, 2.7], [1.4, .17, 2.7]], [[-1.4, 5, 0], [1.4, 5, 0], [1.4, 5, 2.7], [-1.4, 5, 2.7]], [[-1.4, .17, 2.7], [1.4, .17, 2.7], [1.4, 5, 2.7], [-1.4, 5, 2.7]]): quad('hallwall', P, w, [[0, 0], [1, 0], [1, 1], [0, 1]])
        g = np.random.default_rng(3); bu = emission('bulb', '#FFD9A0', 34.); wi = principled('wire', '#17120E', rough=.6)
        for k in range(4): y = 1.3+k*.95; q = [(-1.38+2.76*i/14, y+.10*math.sin(i*1.3+k), 2.60-.34*math.sin(math.pi*i/14)-.03*(i % 2)) for i in range(15)]; tube('wire', q, .0035, wi, 6, 2); [ball('bulb', .021, bu, (a, b, c-.03), 16) for a, b, c in q[1:-1]]
        tr = principled('cornice', '#D9CDB8', rough=.5, coat=.2); br = principled('hook', '#C99A45', rough=.25, metal=1.); [rbox('cornice', .075, 4.8, .10, .012, tr, 3, (sx*1.3625, 2.6, 2.65)) for sx in (-1, 1)]; [rbox('bead', .024, 4.8, .022, .008, tr, 3, (sx*1.388, 2.6, 2.575)) for sx in (-1, 1)]; rbox('cornice', 2.8, .075, .10, .012, tr, 3, (0, 4.9625, 2.65)); [ball('hook', .013, br, (sx*1.387, 1.3+k*.95+.10*math.sin((0 if sx < 0 else 14)*1.3+k), 2.598), 16) for k in range(4) for sx in (-1, 1)]
        [rbox('skirt', .02, 4.8, .16, .005, wd, 2, (sx*1.39, 2.6, .08)) for sx in (-1, 1)]; rbox('skirt', 2.8, .02, .16, .005, wd, 2, (0, 4.99, .08)); rbox('rug', 1.15, 2.3, .012, .004, principled('rug', '#17308A', rough=1., bump=(500, .6, .004)), 2, (-.05, 2.7, .004))
        for x, a in ((-.62, 158), (.50, 204)): c = empty('chair', (x, 4.15, .004)); c.rotation_euler = (0, 0, math.radians(a)); [link(o, c) for o in model('Rockingchair_01').values()]          # the two chairs from the field
        ph = bpy.data.materials.new('photo'); ph.use_nodes = True; nt, b, N, K = nodes_of(ph); t = N('ShaderNodeTexImage'); t.image = img(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'look', 'photo.jpg')); uv = N('ShaderNodeUVMap'); K(uv.outputs[0], t.inputs[0]); K(t.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .3; quad('photo', [[-.40, 4.955, 1.38], [.30, 4.955, 1.38], [.30, 4.955, 2.10], [-.40, 4.955, 2.10]], ph, [[0, 0], [1, 0], [1, 1], [0, 1]]); [rbox('fr', a, .03, b, .006, wd, 2, (x, 4.96, z)) for a, b, x, z in ((.78, .04, -.05, 1.36), (.78, .04, -.05, 2.12), (.04, .80, -.42, 1.74), (.04, .80, .32, 1.74))]; rbox('kons', .34, .62, .035, .006, wd, 2, (-1.22, 3.5, .80)); [rbox('leg', .03, .03, .78, .004, wd, 2, (-1.08, y, .39)) for y in (3.23, 3.77)]; ball('lampe', .085, emission('lampe', '#FFE3B8', 14.), (-1.22, 3.5, 1.02), 32); cyl('fuss', .02, .12, wd, (-1.22, 3.5, .82))
        s.warm = area('hall', (.25, 2.2, 2.45), (-.05, .1, .6), .40, 80., HALL); s.back = area('hallback', (.3, 4.6, 1.5), (.0, .3, 1.1), 1.6, 120., '#FFB66B'); [setattr(q, k, False) for q in (s.warm, s.back) for k in ('visible_camera', 'visible_glossy')]
        s.crowd = Alive(); s.host = s.crowd.add('Male_Adult_03', act[0], act[1], 44, 0., 2048, act[2]); s.host.location = (.49, .70, 0); s.host.rotation_euler = (0, 0, math.radians(-3)); silver('Male_Adult_03')          # behind the edge of the door, where it does not touch him when it opens
        fc = area('face', (.05, -.95, .55), (.49, .70, 1.55), .5, 8., '#FFD9A6'); fc.visible_camera = False; c = bpy.data.collections.new('host only'); c.objects.link(s.host); fc.light_linking.receiver_collection = c          # the lamp's light comes back from the snow into his face
    def swing(s, FR, fn): bake(s.h, FR, [Matrix.Translation((-DW/2, .10, 0)) @ Matrix.Rotation(math.radians(fn(f)), 4, 'Z') for f in FR])
    def knock(s, FR, H):
        def a(f): return sum(34.*math.sin(math.pi*clamp((f-h+5)/5.))*(1 if h-5 <= f <= h else 0) for h in H)
        bake(s.kn, FR, [Matrix.Translation((DW/2, -.046, 1.235)) @ Matrix.Rotation(math.radians(-a(f)), 4, 'X') for f in FR])
class Snowfall:
    """Flakes round the lens, each a loose clump with its own size and sway; they fall as long as the film runs, and draw a short line as they fall."""
    def __init__(s, n=5200, box=(5., 6., 5.), seed=9, size=(.0026, .0068), hex_='#F3F7FF', m=6):
        g = np.random.default_rng(seed); s.B = np.array(box); s.P = g.random((n, 3))*s.B; s.v = g.uniform(.55, 1.05, n); s.ph = g.uniform(0, 6.28, (n, 2)); s.r = size[0]+(size[1]-size[0])*g.random(n)**2.5; s.m = m
        g = np.random.default_rng(seed+100); one = lambda *k: (lambda x: x/np.linalg.norm(x, axis=2, keepdims=True))(g.normal(size=(*k, 3))); O = one(n, m)*g.uniform(.5, 1., (n, m, 1)); a = one(n, 1); O -= .7*a*(O*a).sum(2, keepdims=True); O[:, 0] *= .15; s.O = O*s.r[:, None, None]; s.q = g.uniform(.30, .56, (n, m)); s.q[:, 0] = .60
        s.c = cloud('flakes', np.zeros((n*m, 3)), np.repeat(s.r, m), np.full((n*m, 3), .92), None, .7); s.c.visible_shadow = False; s.c.data.attributes.new('velocity', 'FLOAT_VECTOR', 'POINT')
    def lay(s, f, c, near=.42, way=1):
        t = f/24.; P = s.P+np.array([.16, .05, 0])*t; P[:, 2] -= s.v*t; P[:, 0] += .05*np.sin(t*1.7+s.ph[:, 0]); P[:, 1] += .05*np.sin(t*1.3+s.ph[:, 1]); V = np.stack([.16+.085*np.cos(t*1.7+s.ph[:, 0]), .05+.065*np.cos(t*1.3+s.ph[:, 1]), -s.v], 1); o = np.asarray(c, float); c = o+np.array([0, way*s.B[1]*.42, s.B[2]*.22]); P = c+((P-c+s.B/2) % s.B)-s.B/2; far = np.linalg.norm(P-o, axis=1); k = (far > near) & (P[:, 1] < -.02) & ~((np.abs(P[:, 0]) < .60) & (P[:, 1] > -.10))
        a = s.c.data.attributes; a['position'].data.foreach_set('vector', np.float32(P[:, None]+s.O).ravel()); a['radius'].data.foreach_set('value', np.float32((s.r*k)[:, None]*s.q).ravel()); a['velocity'].data.foreach_set('vector', np.float32(np.repeat(V, s.m, 0)).ravel()); s.c.data.update_tag()
class Shaken:
    """Every knock shakes snow off the ledge over the door: lumps that fall like stones, and a fine powder that takes its time. It comes down on whoever stands at the door."""
    def __init__(s, hits, n=(260, 5200), seed=4, k=(1., .8, 1.25)):
        g = np.random.default_rng(seed); s.h = hits; Q = []
        for i, h in enumerate(hits):
            for j, m in enumerate(n):
                m = int(m*k[i % len(k)]); a = g.normal(g.uniform(-.25, .25), .42, m).clip(-.84, .84); b = -.080+g.uniform(0, .05, m); r = (np.minimum(.0092, .0038*np.exp(g.normal(0, .48, m))) if j == 0 else .0013*np.exp(g.normal(0, .42, m))); vt = 9.*np.sqrt(np.minimum(1., r/.006)) if j == 0 else .75+1.5*g.random(m)**1.6; lo = np.minimum(3.2, g.exponential(.9 if j == 0 else 2.2, m)); v = np.stack([g.normal(0, .16 if j == 0 else .26, m), -np.abs(g.normal(.34 if j == 0 else .42, .22, m)), g.normal(.05, .22, m)], 1); Q.append((np.stack([a, b, DH+.325+g.uniform(0, .035, m)], 1), v, r, vt, h+lo, g.uniform(0, 6.28, (m, 2))))
        s.P, s.V, s.r, s.vt, s.t0, s.ph = (np.concatenate([q[i] for q in Q]) for i in range(6)); n = len(s.P); m = principled('flake', '#F3F7FF', rough=.7); b = nodes_of(m)[1]; b.inputs['Subsurface Weight'].default_value = .3; s.c = cloud('shaken', s.P*0, s.r*0, np.full((n, 3), .92), None, .8); s.c.data.attributes.new('velocity', 'FLOAT_VECTOR', 'POINT')
    def at(s, f):
        """Air slows them down: each has its own last speed. Powder also drifts."""
        t = np.maximum(0, (f-s.t0)/24.)[:, None]; tau = (s.vt/9.81)[:, None]; e = 1-np.exp(-t/tau); d = tau*np.array([[2.2, 2.2, 1.]]); eh = 1-np.exp(-t/d); P = s.P+s.V*d*eh; P[:, 2] -= (s.vt[:, None]*(t-tau*e))[:, 0]; w = np.exp(-s.vt/2.)*np.minimum(1, t[:, 0]*2); P[:, 0] += .09*w*np.sin(t[:, 0]*3.1+s.ph[:, 0])*1.; P[:, 1] += .06*w*np.sin(t[:, 0]*2.3+s.ph[:, 1]); return P
    def lay(s, f, c, near=.24):
        P = s.at(f); v = (s.at(f+.5)-s.at(f-.5))*24.; far = np.linalg.norm(P-np.asarray(c, float), axis=1); k = (f > s.t0) & (P[:, 2] > -.03) & (far > near) & (P[:, 1] < -.03); a = s.c.data.attributes; a['position'].data.foreach_set('vector', np.float32(P).ravel()); a['radius'].data.foreach_set('value', np.float32(s.r*k)); a['velocity'].data.foreach_set('vector', np.float32(v).ravel()); s.c.data.update_tag()

"""One take, one stair without an end. Steps of white terrazzo stick out of a blue wall like keys; every contact pushes its step down a little. The lens falls with the balls: low in front of them,
across from the side, over their heads, and then into the line of the sun, where the shadows are the mark."""
from ten.kit import *
from ten.dot1 import stairs as s
BOUNCES = (5, 3); LOOP = range(-2, 4)
def terrazzo(name='d-terrazzo'):
    """White cement with chips of marble, a few of them blue. A step's pattern depends on its number in the loop, so the step 19 further down is the same."""
    m, k = fresh(name, '#F5F5F2', rough=.34, spec=.45, coat=.25, coat_rough=.12)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; oi = N('ShaderNodeObjectInfo').outputs['Object Index']; mv = N('ShaderNodeVectorMath'); mv.operation = 'ADD'; cb = N('ShaderNodeCombineXYZ'); K_(M('MULTIPLY', oi, 37.3), cb.inputs[0]); K_(M('MULTIPLY', oi, 71.9), cb.inputs[1]); K_(P, mv.inputs[0]); K_(cb.outputs[0], mv.inputs[1]); Q = mv.outputs[0]
    c = None
    for size, share, seed in ((.95, .34, 0.), (.42, .26, 50.)):                              # small and large chips: whole cells, broken stone has corners
        mp = N('ShaderNodeVectorMath'); mp.operation = 'ADD'; mp.inputs[1].default_value = (seed, seed*.7, seed*.3); K_(Q, mp.inputs[0]); V = []
        for ft in ('F1', 'DISTANCE_TO_EDGE'): v = N('ShaderNodeTexVoronoi'); v.feature = ft; v.inputs['Scale'].default_value = size; v.inputs['Randomness'].default_value = .95; K_(mp.outputs[0], v.inputs['Vector']); V.append(v)
        sc = N('ShaderNodeSeparateColor'); K_(V[0].outputs['Color'], sc.inputs[0]); r, g_, bl = sc.outputs; there = M('MULTIPLY', M('LESS_THAN', r, share), rng(V[1].outputs['Distance'], .05, .09, 0, 1)); hue = N('ShaderNodeValToRGB'); e = hue.color_ramp; e.interpolation = 'CONSTANT'; e.elements[0].position = 0.; e.elements[0].color = (*lin('#EFF1F3'), 1); e.elements[1].position = .38; e.elements[1].color = (*lin('#E4E8EE'), 1)
        for at_, h in ((.64, '#FFFFFF'), (.86, '#D3DEF5'), (.965, '#9DB8F1')): q = e.elements.new(at_); q.color = (*lin(h), 1)
        K_(g_, hue.inputs[0]); c = mix_(there, c or '#F5F5F2', hue.outputs[0])
    K_(c, b.inputs['Base Color']); K_(rng(noise(Q, .35, 5, .6), .35, .65, .26, .44), b.inputs['Roughness']); return m
def pane(path):
    """The slide between sun and stair: it is only there for the sun."""
    m = bpy.data.materials.new('slide'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial'); t = nt.nodes.new('ShaderNodeBsdfTransparent'); i = nt.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(path); i.image.colorspace_settings.name = 'Non-Color'; i.extension = 'EXTEND'; nt.links.new(i.outputs[0], t.inputs[0]); nt.links.new(t.outputs[0], o.inputs[0]); return m
def sky_():
    """What the lens sees behind everything: a bright morning. The light in the shade stays as it is."""
    nt = bpy.context.scene.world.node_tree; o = next(n for n in nt.nodes if n.type == 'OUTPUT_WORLD'); old = o.inputs[0].links[0].from_socket; N = nt.nodes.new; b, mx, lp, g, sp, r = N('ShaderNodeBackground'), N('ShaderNodeMixShader'), N('ShaderNodeLightPath'), N('ShaderNodeTexCoord'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeValToRGB'); K_ = nt.links.new
    r.color_ramp.elements[0].position, r.color_ramp.elements[0].color = .46, (*lin('#DCE8FF'), 1); r.color_ramp.elements[1].position, r.color_ramp.elements[1].color = .74, (*lin('#2F6DFA'), 1); m = N('ShaderNodeMath'); m.operation = 'MULTIPLY_ADD'; m.inputs[1].default_value = m.inputs[2].default_value = .5
    K_(g.outputs['Generated'], sp.inputs[0]); K_(sp.outputs[2], m.inputs[0]); K_(m.outputs[0], r.inputs[0]); K_(r.outputs[0], b.inputs[0]); b.inputs[1].default_value = 1.; K_(lp.outputs['Is Camera Ray'], mx.inputs[0]); K_(old, mx.inputs[1]); K_(b.outputs[0], mx.inputs[2]); K_(mx.outputs[0], o.inputs[0])
def steps_done(f):
    """How many steps the three have come down by frame f, evenly: what the lens follows."""
    q = lambda f: float(np.interp(f % 288, (0, 190, 248, 288), (.33, 16.1, 16.1, 19.33)))+19*math.floor(f/288)
    w = np.exp(-(np.arange(-18, 19)/8.)**2/2); return float(sum(q(f+d)*v for d, v in zip(range(-18, 19), w))/w.sum())
def centre(f): k = steps_done(f); return np.array([s.GO*(k+.5), 8., -s.UP*k-2.])
def sph(az, el, D): a, e = math.radians(az), math.radians(el); return D*np.array([math.cos(e)*math.cos(a), math.cos(e)*math.sin(a), math.sin(e)])
Z = np.array([0, 0, 1.])
def keys():
    """(frame, lens from the middle of the three, point it looks at from there, up, focal length, f-stop, distance of focus)"""
    c = centre(215); R_ = lambda k: (s.LOC_H-s.FWD*s.D_H*(k-1)-c, s.AT_H-c); near = s.UPV; up_stair = np.array([-.87, 0, .49]); mix_up = lambda q: near*q+Z*(1-q); f_ = lambda a, b: float(np.linalg.norm(np.asarray(a)-np.asarray(b)))
    K = [(0, sph(-14, 7, 84), (0, 2, 22), Z, 24., 4.), (34, sph(-42, 26, 112), (4, 0, 4), Z, 26., 5.6), (72, sph(-50, 74, 150), (10, 0, -4), up_stair, 28., 6.3), (106, sph(-78, 66, 160), (16, -4, -8), up_stair*.7+Z*.3, 26., 6.3), (134, sph(-108, 40, 164), (14, -4, 4), Z, 25., 6.3), (166, sph(-88, 50, 380), (8, 0, 2), mix_up(.45), 34., 9.)]
    K += [(f, *R_(k), near, s.LENS_H, 11.) for f, k in ((203, 1.02), (220, 1.), (236, .985))]+[(262, sph(-36, 24, 190), (0, 0, 8), mix_up(.3), 28., 6.3)]; return K
def track_():
    from scipy.interpolate import CubicSpline, PchipInterpolator
    K = keys(); t = [k[0] for k in K]+[288]; per = lambda A: CubicSpline(t, np.array(A+[A[0]]), bc_type='periodic'); mono = lambda A: PchipInterpolator([x-288 for x in t[:-1]]+t+[x+288 for x in t[1:]], np.array(A[:-0 or None]*3+[A[0]])) if False else per(A)
    P = [per([np.asarray(k[i], float) for k in K]) for i in (1, 2, 3)]; q = [mono([float(k[i]) for k in K]) for i in (4, 5)]; return P, q
def pose(f, tr=None):
    P, q = tr or track_(); u = f % 288; c = centre(f); l, a, up = (np.array(p(u)) for p in P); up /= np.linalg.norm(up); d = a-l; d /= np.linalg.norm(d); up = up-d*(up @ d); near = min(np.linalg.norm(s.ball_at(i, f)-(c+l)) for i in range(3)); return dict(loc=tuple(c+l), at=tuple(c+a), up=tuple(up/np.linalg.norm(up)), lens=float(q[0](u)), fstop=float(q[1](u)), focus=float(near))
def build(F):
    global WHERE; FR = list(F); cam = begin(35); bpy.context.scene.render.motion_blur_shutter = .3; s_ = daylight(az=math.degrees(s.AZ), el=math.degrees(s.EL), power=4.6, hex_='#FFF1DC', sky_hex='#3F7BFF', sky=.27, angle=.34); sky_(); mid = steps_done(FR[len(FR)//2]); K = range(int(mid)-78, int(mid)+64)
    tz = terrazzo(); w = s.WALL-s.LEFT; br = brass('d-brass'); gold = principled('d-gold', '#E9B45A', metal=.55, rough=.42, spec=.6)
    for k in K:
        o = rbox('step', s.GO-.35, w, s.TH, .75, tz, 4); o.pass_index = k % 19+1; near = abs(k-mid) < 24; fr = FR if near else FR[:1]; dz = [s.dip(k, f) for f in fr]; M = [Matrix.Translation((s.GO*(k+.5), (s.WALL+s.LEFT)/2, s.step_top(k)-s.TH/2+z)) for z in dz]; bake(o, fr, M)
        e = rbox('edge', 1.1, w-3., .5, .12, gold, 2); bake(e, fr, [Matrix.Translation((s.GO*(k+1)-2.8, (s.WALL+s.LEFT)/2, s.step_top(k)-.17+z)) for z in dz])                 # a strip of brass let into every edge: seen from above they are the lines of a staff
    pl = paper('d-plaster', '#1F5BEA', '#1A50D6', scale=.22); pw = 19*s.GO/4; sl = -s.UP/s.GO                    # the wall: four tall panels to a loop
    for j in range(int(mid*s.GO/pw)-34, int(mid*s.GO/pw)+20): o = rbox('panel', pw-.5, 6., 1500., .5, pl, 3, (pw*(j+.5), s.WALL+3., sl*pw*(j+.5))); o.pass_index = j % 4
    a, b_ = (mid-140)*s.GO, (mid+140)*s.GO; mesh_obj('ground', [(a, -9000, sl*a-420), (b_, -9000, sl*b_-420), (b_, s.WALL, sl*b_-420), (a, s.WALL, sl*a-420)], [(0, 1, 2, 3)], paper('d-ground', '#1F5BEA', '#1D57E2', scale=.05), False)                     # far below, on the open side: blue as well
    mesh_obj('behind', [(a, s.WALL+5.8, sl*a-1500), (b_, s.WALL+5.8, sl*b_-1500), (b_, s.WALL+5.8, sl*b_+1500), (a, s.WALL+5.8, sl*a+1500)], [(0, 1, 2, 3)], principled('d-joint', '#0B2B8F', rough=.8), False)
    a, b_ = (mid-150)*s.GO, (mid+90)*s.GO; hr = 92.; tube('rail', [(a, s.WALL-7.5, sl*a+hr), (b_, s.WALL-7.5, sl*b_+hr)], 1.9, br, 32, 6)
    for j in range(int(mid*s.GO/pw)-11, int(mid*s.GO/pw)+15): x = pw*(j+.5); turned_('rose', [(0, 0), (3.4, 0), (3.4, .7), (2.9, 1.), (0, 1.)], br, 40, None, (x, s.WALL, sl*x+hr-9), 'y').rotation_euler = (math.pi/2, 0, 0); tube('arm', [(x, s.WALL, sl*x+hr-9), (x, s.WALL-5.5, sl*x+hr-9), (x, s.WALL-7.5, sl*x+hr-6), (x, s.WALL-7.5, sl*x+hr-1.)], .75, br, 20, 4)
    mt = [pane(p) for p in s.slide()]
    for n, q_ in ((n, q_) for n in LOOP for q_ in (0, 1)):
        c = np.array(s.MID)+(300+4*q_)*s.S+n*s.V; c = c-(c @ s.EU)*s.EU-(c @ s.EV)*s.EV; q = [c+u*s.EU+(s.V0+v+n*s.LEN)*s.EV for u, v in ((s.U0, 0), (s.U1, 0), (s.U1, s.LEN), (s.U0, s.LEN))]; o = mesh_obj('slide', q, [(0, 1, 2, 3)], mt[q_], False); uvs(o, [(0, 1), (1, 1), (1, 0), (0, 0)]); shade_only(o); o.visible_shadow = True
        if q_ == 0: bake(o, FR, [Matrix.Translation(tuple(u*s.EU+v*s.EV)) for u, v in map(s.sway, FR)])
    la = principled('d-lacquer', '#1C55EE', rough=.10, coat=1., coat_rough=.03, spec=.55); B = []
    for i in range(3): o = ball('ball', s.R, la, seg=128); bake(o, FR, [Matrix.Translation(tuple(s.ball_at(i, f))) for f in FR]); B.append(o)
    tr = track_(); Cam(cam, lambda f: pose(f, tr), FR); WHERE = dict(P=(B[0], (0, 0, 0)), h=(B[1], (0, 0, 0)), E=(B[2], (0, 0, 0))); return None, lambda f: dict(bloom=.07, vig=.12, contrast=1.10, sat=1.03)

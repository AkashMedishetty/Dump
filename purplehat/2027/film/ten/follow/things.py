"""The two actors of "Follow your dot.": a white cabin suitcase on four wheels, and a dot of light. Also stone, glass and boxes for the house they are in. 1 unit = 1 cm."""
from ten.kit import *
from room.kit import oak, merged, tube_part
from kill_the_lights.plate import node_kit
BLUE_, IND = '#1C55EE', '#24107A'
def boxes(B, mat, name='boxes', parent=None):
    V, F = [], []
    for x0, x1, y0, y1, z0, z1 in B: b = len(V); V += [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]; F += [tuple(b+i for i in q) for q in ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
    return mesh_obj(name, V, F, mat, False, parent)
def quad(x0, x1, y0, y1, z, mat, name='quad', parent=None): return mesh_obj(name, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(0, 1, 2, 3)], mat, False, parent)
def terrazzo(name='o-terr', hex_='#EDF0F6', low='#DCE3F0', chip='#8FAEEA', rough=.10, slab_=300.):
    """Polished stone in large slabs: small chips, thin joints, a gloss that is never quite even."""
    m, k = fresh(name, hex_, rough=rough, spec=.5, coat=.25, coat_rough=.04)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeNewGeometry').outputs['Position']; sp = N('ShaderNodeSeparateXYZ'); K_(P, sp.inputs[0]); v = N('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = .55; K_(P, v.inputs['Vector']); chips = M('MULTIPLY', M('LESS_THAN', v.outputs['Distance'], .34), M('GREATER_THAN', noise(P, .55, 2, .5), .52)); fr = lambda u: M('ABSOLUTE', M('SUBTRACT', M('FRACT', M('DIVIDE', u, slab_)), .5)); jt = M('MAXIMUM', M('GREATER_THAN', fr(sp.outputs[0]), .4988), M('GREATER_THAN', fr(sp.outputs[1]), .4988))
    c = mix_(rng(noise(P, .008, 4, .55), .3, .7, 0, 1, True), hex_, low); c = mix_(M('MULTIPLY', chips, .55), c, mix_(rng(noise(P, .9, 1, .5), .45, .55, 0, 1), chip, '#FFFFFF')); K_(mix_(M('MULTIPLY', jt, .55), c, '#93A3C2'), b.inputs['Base Color']); K_(rng(noise(P, .018, 5, .62), .3, .7, rough*.6, rough*1.9), b.inputs['Roughness']); return m
def skies(d, k=.95, fill=.62):
    from ten.way.things import sky
    sky(((-.5, '#CFE0FF'), (0, '#DCE8FF'), (.25, '#8DB6FF'), (.8, '#2B66EE')), d, k, fill, '#FFF1D8', (4., 40.), (.2, 2.))
# ------------------------------------------------------------------ the suitcase
W_, D_, H0, H1 = 37., 23., 6.6, 55.; TAG = (-6.7, -12.4, 54.6)                                                        # wide, deep, from, to
def shell(w=W_, d=D_, z0=H0, z1=H1, r=5.2, n=176, ribs=6):
    """A moulded shell: rounded all over, upright grooves on its broad sides."""
    a = np.linspace(0, 2*math.pi, 13)[:-1]; P = []; hx, hy = w/2-r, d/2-r
    def outline(ins):
        """Points and normals round the case, evenly enough, ins: drawn in by."""
        Q, Nn = [], []; m = n//4
        for (sx, sy), t0 in (((1, 1), 0), ((-1, 1), .5*math.pi), ((-1, -1), math.pi), ((1, -1), 1.5*math.pi)):
            for t in np.linspace(t0, t0+math.pi/2, 9): c, s = math.cos(t), math.sin(t); Q.append((sx*hx+(r-ins)*c, sy*hy+(r-ins)*s)); Nn.append((c, s))
            if sy == sx:                                                                   # the long sides: many points for the grooves
                x0, x1 = Q[-1][0], None; g = np.linspace(1, -1, m)[1:-1]
                for u in g: Q.append((u*sy*hx, sy*(hy+r-ins))); Nn.append((0, sy))
        return np.array(Q), np.array(Nn)
    zs = np.r_[z0+r*(1-np.cos(np.linspace(0, math.pi/2, 9))), np.linspace(z0+r, z1-r, 12)[1:-1], z1-r+r*np.sin(np.linspace(0, math.pi/2, 9))]; V = []
    for z in zs:
        e = max(z0+r-z, z-(z1-r), 0.)/r; ins = (r-.3)*(1-math.sqrt(max(0., 1-e*e))); Q, Nn = outline(ins); g = np.zeros(len(Q)); side = np.abs(Nn[:, 1]) > .999; p = hx*2/ribs; u = (Q[:, 0]+hx) % p; dd = np.minimum(np.abs(u-p/2), p); g[side] = -.62*np.exp(-(dd[side]/.62)**4)*smooth(1.35-e*1.35 if e else 1); V += [(q[0]+g_*k[0], q[1]+g_*k[1], z) for q, k, g_ in zip(Q, Nn, g)]
    m = len(Q); F = [(i*m+j, i*m+(j+1) % m, (i+1)*m+(j+1) % m, (i+1)*m+j) for i in range(len(zs)-1) for j in range(m)]+[tuple(range(m))[::-1], tuple(range((len(zs)-1)*m, len(zs)*m))]; return np.array(V), F
def lacquer(name, hex_):
    """Polycarbonate with a satin gloss: a fine grain, a few marks of travel."""
    m, k = fresh(name, hex_, rough=.24, spec=.5, coat=.5, coat_rough=.08)
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; K_(rng(noise(mapping(P, (1, 1, .3)), .5, 6, .7), .35, .7, .17, .36), b.inputs['Roughness']); K_(bump(noise(P, 7., 2, .5), .05, .03), b.inputs['Normal'])
    return m
class Case:
    """bake(FR, fn): fn(f) -> dict(x, y, z, yaw (degrees, 0: broad side towards -y, it goes towards +y), lean (forward), side, slope). The castors turn into the way by themselves."""
    WH = [(sx*13.2, sy*7.2) for sx in (-1, 1) for sy in (-1, 1)]
    def __init__(s, col='#F7F8FB', accent=BLUE_, tag=True, name='case', handle=1.):
        s.root = empty(name); s.body = empty(name+'-b', (0, 0, 0), s.root); m = lacquer('o-sh'+col, col); V, F = shell(); o = mesh_obj('shell', V, F, m, True, s.body); dk = principled('o-dark', '#15104A', rough=.45, spec=.4); al = alu('o-alu', '#D3D8E2', .24, 2, .4); ac = coat('o-ac'+accent, accent, .32, .05, spec=.45); br = brass()
        P = [(x*1., 0, z+H0+.0) for x, z in rounded(W_+.5, H1-H0+.5, 5.4, 12)]; P = [(x, 0, z-.25) for x, _, z in P]; tube('zip', P+[P[0], P[1]], .52, dk, 10, 1, s.body); rbox('puller', .9, .5, 3., .2, br, loc=(W_/2+.7, 0, 43), parent=s.body); [rbox('stop', 1.4, 1.5, 2., .3, br, loc=(W_/2+.35, 0, z), parent=s.body) for z in (45.2,)]
        rbox('lock', 3.2, 2.6, 7., .7, dk, loc=(W_/2-.6, 0, 33), parent=s.body); [tube('hs', bez((x*7.2, 0, H1-.6), (x*6.9, 0, H1+2.0), (x*5.2, 0, H1+2.7), (0, 0, H1+2.8), n=8), .95, ac, 14, 4, s.body) for x in (-1, 1)]; h = 43.*handle
        for x in (-1, 1): tube('pole', [(x*8.2, 6.2, H1-2), (x*8.2, 6.2, H1+h-1)], .62, al, 18, 3, s.body); rbox('collar', 3., 2.6, 1.6, .5, dk, loc=(x*8.2, 6.2, H1+.3), parent=s.body)
        rbox('grip', 20.5, 3.1, 3.4, 1.4, dk, loc=(0, 6.2, H1+h), parent=s.body); rbox('knob', 4.2, 1.6, 1., .4, ac, loc=(0, 6.2, H1+h+1.6), parent=s.body); [rbox('foot', 9.5, 7.6, 3.4, 1.5, dk, loc=(x, y, H0-.4), parent=s.body) for x, y in s.WH]
        s.cast = []; rb = rubber('o-rub', '#1A1540', .55); pr = 2.55
        for x, y in s.WH:
            c = empty('castor', (x, y, 0), s.root); turned_('swivel', [(0, 6.8), (1.7, 6.8), (1.7, 5.6), (1.2, 5.0), (0, 5.0)], al, 24, c); rbox('fork', 1.0, 3.2, 4.4, .45, ac, loc=(0, -.7, 3.9), parent=c); a = empty('axle', (0, -1.2, pr), c)
            for sx in (-1, 1): turned_('tyre', [(0, -.75), (1.5, -.75), (pr-.35, -.75), (pr, -.4), (pr, .4), (pr-.35, .75), (1.5, .75), (0, .75)], rb, 36, a, (sx*1.45, 0, 0), 'x'); turned_('hub', [(0, -.86), (1.45, -.86), (1.55, -.7), (1.55, .7), (1.45, .86), (0, .86)], ac, 28, a, (sx*1.45, 0, 0), 'x'); rbox('spoke', .3, .5, 2.4, .1, al, loc=(sx*2.35, 0, 0), parent=a)
            s.cast.append((c, a))
        s.tag = None
        if tag:                                                                              # a blue tag on a loop, with the mark on it
            s.tag = empty('tag', TAG, s.body); tube('strap', bez((-6.9, 0, H1+1.7), (-6.8, -4., H1+1.6), (-6.7, -9., H1+1.2), TAG, n=8), .20, dk, 8, 2, s.body); wm = principled('o-white', '#FFFFFF', rough=.5); tube('loop', bez((0, 0, 0), (.9, -.7, -1.6), (.2, -1.2, -3.4), (-.8, -.9, -1.9), (0, 0, 0), n=8), .16, dk, 8, 2, s.tag); ob = empty('t', (0, -1.25, -3.2), s.tag); T = [(x, z-7.6) for x, z in rounded(5.4, 8.4, .9, 8)]; cut_sheet('tag', np.array(T)+[0, 0], [np.array([(x, y-.9) for x, y in rounded(.9, .9, .44, 6)])[::-1]], .30, [ac, ac], 1, ob)
            for V2, F2, kind in flat_mark(4.1, 0, -4.4): mesh_obj('m', [(x, -.03, y) for x, y in V2], [tuple(q) for q in F2], wm, False, ob)
    def bake(s, FR, fn, vis=None):
        F = list(FR); K = [fn(f) for f in F]; p = lambda k: np.array([k['x'], k['y'], k.get('z', 0.)]); M, B = [], []
        for f, k in zip(F, K):
            Rz = Matrix.Rotation(math.radians(k['yaw']), 4, 'Z'); M.append(Matrix.Translation(Vector(p(k))) @ Rz @ Matrix.Rotation(math.radians(k.get('slope', 0.)), 4, 'X')); B.append(Matrix.Translation((0, 0, 4.)) @ Matrix.Rotation(math.radians(-k.get('lean', 0.)), 4, 'X') @ Matrix.Rotation(math.radians(k.get('side', 0.)), 4, 'Y') @ Matrix.Translation((0, 0, -4.+k.get('hop', 0.))))
        bake(s.root, F, M); bake(s.body, F, B)
        if vis is not None and not all(vis): [bake_vis(o, F, vis) for o in s.root.children_recursive if o.type != 'EMPTY']
        for i, (x, y) in enumerate(s.WH):                                                    # every castor looks along its own way, a little late
            at_ = lambda k: (lambda a: np.array([k['x']+x*math.cos(a)-y*math.sin(a), k['y']+x*math.sin(a)+y*math.cos(a)]))(math.radians(k['yaw'])); pre = fn(F[0]-1); q = at_(pre); h = math.radians(fn(F[0])['yaw'])+.3*(i-1.5); roll = 0.
            for b in range(12, 0, -1):                                                       # what happened before the first frame
                u0, u1 = at_(fn(F[0]-b-1)), at_(fn(F[0]-b)); v = u1-u0; w = np.hypot(*v)
                if w > .05: g = math.atan2(-v[0], v[1]); h += ((g-h+math.pi) % (2*math.pi)-math.pi)*min(1, w/3.); 
            C, A = [], []
            for f, k in zip(F, K):
                c = at_(k); v = c-q; w = np.hypot(*v); q = c
                if w > .05: g = math.atan2(-v[0], v[1]); h += ((g-h+math.pi) % (2*math.pi)-math.pi)*min(1, w/3.)
                roll += w/2.55; C.append(Matrix.Translation((x, y, 0)) @ Matrix.Rotation(h-math.radians(k['yaw']), 4, 'Z')); A.append(Matrix.Translation((0, -1.2, 2.55)) @ Matrix.Rotation(-roll, 4, 'X'))
            bake(s.cast[i][0], F, C); bake(s.cast[i][1], F, A)
        if s.tag:                                                                            # the tag swings behind every push
            a = b = va = vb = 0.; T = []; P_ = [p(fn(F[0]-3)), p(fn(F[0]-2))]
            Q = [fn(g) for g in range(F[0]-24, F[0])]+K; J = [p(k) for k in Q]
            for j in range(2, len(Q)):
                ac_ = J[j]-2*J[j-1]+J[j-2]; y_ = math.radians(Q[j]['yaw']); fw = -ac_[0]*math.sin(y_)+ac_[1]*math.cos(y_); sd = ac_[0]*math.cos(y_)+ac_[1]*math.sin(y_); dy = Q[j]['yaw']-Q[j-1]['yaw']; va += -.22*a-.13*va+fw*2.2; vb += -.22*b-.13*vb-sd*2.2-.25*dy; a = float(np.clip(a+va, -70, 20)); b = float(np.clip(b+vb, -50, 50))
                if j >= 24: T.append(Matrix.Translation(TAG) @ Matrix.Rotation(math.radians(b), 4, 'Y') @ Matrix.Rotation(math.radians(min(a, 2)), 4, 'X'))
            bake(s.tag, F, T[:len(F)])
# ------------------------------------------------------------------ the dot of light
def light_mat(name, hex_=BLUE_, k=1.35, halo=.42, F=None, fn=None):
    """Light thrown on a surface: an even disc with a quick soft edge, a faint glow round it. Object coordinates: radius 1 is the edge."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); kk = node_kit(m); N, K_, M, rng = kk[0], kk[1], kk[2], kk[3]; tc = N('ShaderNodeTexCoord'); ln = N('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; K_(tc.outputs['Object'], ln.inputs[0]); r = ln.outputs['Value']; core = rng(r, .955, 1.02, 1, 0, True); gl = M('MULTIPLY', M('POWER', rng(r, 1., 2.6, 1, 0), 2.2), halo); a = M('MAXIMUM', core, gl); rim = M('ADD', 1., M('MULTIPLY', rng(r, .70, .97, 0, 1, True), .16)); st = N('ShaderNodeValue'); st.outputs[0].default_value = 1.
    if fn: bake_value(nt, st.outputs[0].path_from_id('default_value'), list(F), [float(fn(f)) for f in F])
    e, t, x, o = N('ShaderNodeEmission'), N('ShaderNodeBsdfTransparent'), N('ShaderNodeMixShader'), N('ShaderNodeOutputMaterial'); e.inputs[0].default_value = (*lin(hex_), 1); K_(M('MULTIPLY', rim, k), e.inputs[1]); K_(M('MULTIPLY', a, st.outputs[0]), x.inputs[0]); K_(t.outputs[0], x.inputs[1]); K_(e.outputs[0], x.inputs[2]); K_(x.outputs[0], o.inputs[0]); return m
class Dot:
    """bake(FR, fn): fn(f) -> dict(p=(x, y, z), r, on, sx, sy, dir (degrees), nrm=(0, 0, 1)). sx, sy: squash across and along its way."""
    def __init__(s, FR, on=None, r=13., mat=None, lamp=True, name='dot'):
        s.r = r; s.root = empty(name); s.o = mesh_obj('disc', [(2.6*math.cos(a), 2.6*math.sin(a), 0) for a in np.linspace(0, 2*math.pi, 49)[:-1]], [tuple(range(48))], mat or light_mat('light-'+name, F=FR, fn=on), False, s.root); s.o.visible_shadow = s.o.visible_diffuse = False; s.lamp = None
        if lamp: s.lamp = area('dotlamp', (0, 0, 1.2), (0, 0, 60), r*1.7, 1., BLUE_, None, 150); s.lamp.visible_glossy = False; s.on = on
    def bake(s, FR, fn, vis=None):
        F = list(FR); M, L_ = [], []
        for f in F:
            k = fn(f); n = Vector(k.get('nrm', (0, 0, 1))).normalized(); q = n.to_track_quat('Z', 'Y').to_matrix().to_4x4() if abs(n.z) < .999 else Matrix.Identity(4); r = k.get('r', 1.)*s.r; M.append(Matrix.Translation(Vector(k['p'])+n*.35) @ q @ Matrix.Rotation(math.radians(k.get('dir', 0.)), 4, 'Z') @ Matrix.Diagonal((max(r*k.get('sx', 1.), 1e-3), max(r*k.get('sy', 1.), 1e-3), max(r, 1e-3), 1))); L_.append(Matrix.Translation(Vector(k['p'])+n*1.6) @ q @ Matrix.Rotation(math.pi, 4, 'X'))
        bake(s.root, F, M)
        if vis is not None and not all(vis): bake_vis(s.o, F, vis)
        if s.lamp: bake(s.lamp, F, L_); bake_value(s.lamp.data, 'energy', F, [max(1., 5200.*fn(f).get('r', 1.)*(s.on(f) if s.on else 1.)) for f in F])
# ------------------------------------------------------------------ ways
class Way:
    """A smooth way on the floor through points; at(s) -> (x, y), yaw in degrees."""
    def __init__(s, *P): Q = bez(*[(x, y, 0) for x, y in P], n=50)[:, :2]; s.P, s.u = along(Q, 2.); s.L = s.u[-1]; T = np.gradient(s.P, axis=0); s.a = np.unwrap(np.arctan2(T[:, 1], T[:, 0]))
    def at(s, d):
        c = min(max(d, 0.), s.L); x = np.array([np.interp(c, s.u, s.P[:, i]) for i in (0, 1)]); a = float(np.interp(c, s.u, s.a)); return x+(d-c)*np.array([math.cos(a), math.sin(a)]), math.degrees(a)-90
def go(t, K): return float(spline(t, K))
def ring_(t, t0, a, w=.9, d=5.): return a*math.exp(-(t-t0)/d)*math.sin((t-t0)*w) if t > t0 else 0.
def hops(t, T, d=7.):
    """Size of a dot that hops at the frames T: small in the air, wide when it lands."""
    r = 1.
    for h in T:
        if h-d < t < h: r *= 1-.42*math.sin(math.pi*(t-h+d)/d)
        elif t >= h: r *= 1+.24*math.exp(-(t-h)/2.4)*math.cos((t-h)*1.3)
    return r
def dot_on(way, s, t, r=1., z=0., k=.011, side=0.):
    """A dot that runs along a way: drawn long by its speed. s(t): how far it is."""
    (x, y), yaw = way.at(s(t)); v = s(t+.5)-s(t-.5); e = min(abs(v)*k, .55); a = math.radians(yaw); return dict(p=(x+side*math.cos(a), y+side*math.sin(a), z), r=r, sy=1+e, sx=1/(1+.7*e), dir=yaw)
def arrow(loc, h, turn, mat, rot=-math.pi/2, name='arrow'):
    """A flat arrow on a wall, h: half its length; turn 0 points up. rot: which way the wall looks (0: towards -y, -90 degrees: towards -x)."""
    k = h/160.; e = empty(name, loc); e.rotation_euler = (0, math.radians(0), rot); g = empty('g', (0, 0, 0), e); g.rotation_euler = (0, math.radians(turn), 0); return mesh_obj('ar', [(x*k, 0, y*k) for x, y in ((-26, -165), (26, -165), (26, 60), (108, -22), (145, 15), (0, 160), (-145, 15), (-108, -22), (-26, 60))], [(0, 1, 2, 8), (2, 3, 4, 5), (2, 5, 8), (8, 5, 6, 7)], mat, False, g)
def wiper(FR, lens, mid, side=1, col=BLUE_, k=1.55, floor=0., depth=62.):
    """A big case that rushes past right in front of the lens: at the frame mid it covers everything. That is where one place becomes the next."""
    if min(abs(f-mid) for f in FR) > 9: return None
    c = Case(col, '#FFFFFF' if col != '#F7F8FB' else BLUE_, tag=False, name='wiper', handle=.02); r = empty('big'); c.root.parent = r; K = {}
    def at_(f):
        q = lens(f); l, a = Vector(q['loc']), Vector(q['at']); d = Vector((a.x-l.x, a.y-l.y, 0)).normalized(); rt = Vector((d.y, -d.x, 0)); u = f-mid; return l+d*depth+rt*(-side*(15.*u+1.9*u**3)), math.degrees(math.atan2(d.y, d.x))-90
    M = []
    for f in FR: p, y = at_(f); M.append(Matrix.Translation((p.x, p.y, floor)) @ Matrix.Rotation(math.radians(y+3), 4, 'Z') @ Matrix.Scale(k, 4))
    bake(r, FR, M); s = dict(x=0, y=0, yaw=0.); c.bake(FR, lambda f: s, [abs(f-mid) < 9 for f in FR]); return r
def glass_mat(name='o-glass', tint=(.86, .93, 1.)):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K = nt.nodes.new, nt.links.new; t, g, x, f, o = N('ShaderNodeBsdfTransparent'), N('ShaderNodeBsdfGlossy'), N('ShaderNodeMixShader'), N('ShaderNodeFresnel'), N('ShaderNodeOutputMaterial'); t.inputs[0].default_value = (*tint, 1); g.inputs['Roughness'].default_value = .02; f.inputs[0].default_value = 1.5; K(f.outputs[0], x.inputs[0]); K(t.outputs[0], x.inputs[1]); K(g.outputs[0], x.inputs[2]); K(x.outputs[0], o.inputs[0]); return m
def roof(x0, x1, y0, y1, H, mat, dx=310., dy=460.): return boxes([(x-15, x+15, y0, y1, H, H+64) for x in np.arange(x0, x1+1, dx)]+[(x0, x1, y-12, y+12, H+50, H+84) for y in np.arange(y0, y1+1, dy)], mat, 'roof')

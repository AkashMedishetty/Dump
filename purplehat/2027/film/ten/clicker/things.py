"""Things of "The clicker.": jelly with something in it, plate, remote, microphone, badge printer, spoon, and the corner where everybody is interviewed. 1 unit = 1 cm."""
from ten.kit import *
from remember.things import cast
from reels.kit import flat_mark, link_out
BIG, SEMI, MED = 'AnekLatin-ExpandedExtraBold', 'AnekLatin-ExpandedSemiBold', 'AnekLatin-ExpandedMedium'
def clear_bounces(n=10): c = bpy.context.scene.cycles; c.transmission_bounces = n; c.transparent_max_bounces = 14; c.volume_bounces = 0; c.max_bounces = max(c.max_bounces, n); c.caustics_reflective = c.caustics_refractive = False

# ------------------------------------------------------------------ jelly
def jelly_mat(name='k-jelly', col=(.10, .42, 1.), density=.15, rough=.025, shade=(.72, .85, 1.), milk=.10, milk_hex='#4C8AFF'):
    """Clear gelatine: bends light, swallows red and green on the way, lets the sun through (tinted) and has a little cloud in it."""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N = t.nodes.new; L_ = t.links.new; o = N('ShaderNodeOutputMaterial'); p = N('ShaderNodeBsdfPrincipled'); i = p.inputs
    i['Base Color'].default_value = (1, 1, 1, 1); i['Transmission Weight'].default_value = 1.; i['IOR'].default_value = 1.35; i['Roughness'].default_value = rough; i['Coat Weight'].default_value = .6; i['Coat Roughness'].default_value = .02
    d = N('ShaderNodeBsdfTranslucent'); d.inputs[0].default_value = (*lin(milk_hex), 1); mk = N('ShaderNodeMixShader'); mk.inputs[0].default_value = milk; L_(p.outputs[0], mk.inputs[1]); L_(d.outputs[0], mk.inputs[2])
    lp, tr, mx = N('ShaderNodeLightPath'), N('ShaderNodeBsdfTransparent'), N('ShaderNodeMixShader'); tr.inputs[0].default_value = (*shade, 1); L_(lp.outputs['Is Shadow Ray'], mx.inputs[0]); L_(mk.outputs[0], mx.inputs[1]); L_(tr.outputs[0], mx.inputs[2]); L_(mx.outputs[0], o.inputs['Surface'])
    v = N('ShaderNodeVolumeAbsorption'); v.inputs[0].default_value = (*col, 1); v.inputs[1].default_value = density; L_(v.outputs[0], o.inputs['Volume']); return m
class Wob:
    """A jelly that was knocked: [(frame, how hard, direction in degrees), ...]. Its top swings, a wave runs up through it, it twists a little."""
    def __init__(s, hits, H=11., tau=13., hz=4.1): s.hits, s.H, s.tau, s.w = hits, H, tau, 2*math.pi*hz/24
    def move(s, P, f):
        P = np.array(P, float); z = np.clip(P[:, 2]/s.H, 0, 1.1); k = z**1.35; dx = np.zeros(len(P)); dy = dx.copy(); tw = dx.copy(); q = 0.
        for i, (h, a, d) in enumerate(s.hits):
            u = f-h
            if u <= 0: continue
            e = a*math.exp(-u/s.tau); g = math.radians(d); w = np.sin(s.w*u-1.1*z); c = .32*np.sin(s.w*1.83*u-2.2*z); dx += e*math.cos(g)*(w+c); dy += e*math.sin(g)*(w-c); tw += .05*e*np.sin(s.w*1.27*u-.8*z+.5); q += .022*e*math.sin(s.w*2.02*u)
        P[:, 0] += dx*k; P[:, 1] += dy*k; x, y = P[:, 0].copy(), P[:, 1].copy(); c, n = np.cos(tw*k), np.sin(tw*k); r = 1-.5*q*np.sin(np.pi*np.clip(z, 0, 1)); P[:, 0] = (x*c-y*n)*r; P[:, 1] = (x*n+y*c)*r; P[:, 2] *= 1+q; return P
    def frame(s, c, f):
        """Pose of something that swims at the point c of the jelly."""
        e = 1.; Q = s.move([c, (c[0], c[1], c[2]+e), (c[0]+e, c[1], c[2])], f); o = Vector(Q[0]); up = (Vector(Q[1])-o).normalized(); x = (Vector(Q[2])-o).normalized(); y = up.cross(x).normalized(); x = y.cross(up).normalized(); return Matrix.Translation(o) @ Matrix((x, y, up)).transposed().to_4x4()
TOWER = dict(prof=[(0, 0), (6.6, 0), (7.5, .22), (7.95, .9), (7.9, 2.2), (7.55, 3.7), (6.95, 4.45), (6.55, 4.85), (6.45, 5.5), (6.25, 7.3), (5.75, 8.4), (5.1, 8.85), (4.8, 9.3), (4.65, 10.2), (4.1, 11.1), (2.9, 11.5), (1.4, 11.45), (0, 11.4)], n=16, amp=.050, ex=2., ry=1.)
BLOCK = dict(prof=[(0, 0), (7.3, 0), (8.2, .25), (8.6, 1.0), (8.5, 2.4), (8.25, 3.0), (8.15, 3.6), (7.95, 7.4), (7.7, 9.3), (7.0, 10.6), (5.8, 11.2), (3.4, 11.4), (0, 11.4)], n=26, amp=.030, ex=2.7, ry=.74)
def mould(prof, n, amp, ex, ry, seg=208, rings=64):
    """The shape of a jelly mould as a closed skin: rings from the middle of the bottom to the middle of the top."""
    P = bez(*[(r, z, 0) for r, z in prof], n=14)[:, :2]; P[:, 0] = np.maximum(P[:, 0], 0); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; q = np.linspace(0, d[-1], rings); R, Z = np.interp(q, d, P[:, 0]), np.maximum(np.interp(q, d, P[:, 1]), 0); a = np.linspace(0, 2*math.pi, seg, endpoint=False); fp = (np.abs(np.cos(a))**ex+np.abs(np.sin(a)/1.)**ex)**(-1./ex); zt = prof[-1][1]; w = np.clip(R/3.2, 0, 1)**2*(np.clip((3.1-Z)/.9, 0, 1) if ex > 2.2 else 1-.55*np.clip(Z/zt, 0, 1)); V = []
    for r, z, k in zip(R, Z, w): f = r*fp*(1+k*amp*np.cos(n*a)); V.append(np.stack([f*np.cos(a), f*np.sin(a)*ry, np.full(seg, z)], 1))
    V = np.concatenate(V); F = [(i*seg+j, i*seg+(j+1) % seg, (i+1)*seg+(j+1) % seg, (i+1)*seg+j) for i in range(rings-1) for j in range(seg)]; return V, F
def jelly(FR, shape, wob, mat, base=Matrix(), name='jelly'):
    V, F = mould(**shape); FR = list(FR); S = [wob.move(V, f) for f in FR]; o = mesh_obj(name, S[0], F, mat, True); shape_anim(o, FR, S) if len(FR) > 1 and max(np.abs(s-S[0]).max() for s in S) > 1e-5 else None; o.matrix_world = base; return o
def plate(R=13.2, base=Matrix(), name='plate'):
    """White porcelain with one thin blue line."""
    w = principled('k-china', '#F7F8FA', rough=.16, coat=.8, coat_rough=.03, spec=.5); b = principled('k-line', '#1C55EE', rough=.2, coat=.8, coat_rough=.03); r = empty(name)
    lathe('dish', [(0, .55), (R*.62, .55), (R*.70, .66), (R*.80, 1.05), (R*.97, 1.62), (R*.995, 1.66), (R, 1.58), (R*.985, 1.44), (R*.80, .82), (R*.66, .22), (R*.60, 0), (0, 0)], w, 128, r); lathe('line', [(R*.905, 1.425), (R*.935, 1.525), (R*.937, 1.55), (R*.903, 1.45)], b, 128, r); r.matrix_world = base; return r

# ------------------------------------------------------------------ the witnesses
def remote(F, led, name='remote', body='#F4F6FB', key_='#1C55EE', arrow_='#FFFFFF', small='#10183A', down=None):
    """A presenter's remote, 11.4 long along y, on its back, nose at +y (the one of "First paper.", in white). down(f): how far the big key is pressed (cm)."""
    root = empty(name); b = principled('k-body-'+name, body, rough=.36, coat=.5, coat_rough=.10, spec=.45); k = principled('k-key-'+name, key_, rough=.34, coat=.4, spec=.45); rb = principled('k-rub-'+name, small, rough=.5); n, m = 40, 44; V = []; a = np.linspace(0, 2*math.pi, m, endpoint=False)
    for i in range(n): u = i/(n-1); y = mix(-6.6, 4.8, u); e = (1-abs(2*u-1)**6)**(1/2.6) if 0 < u < 1 else 0.; w = (1.86+.22*math.cos(math.pi*(u-.25)*1.6))*e; h = (.88-.16*u)*e; V += [(w*np.sign(math.cos(t))*abs(math.cos(t))**.72, y, .92+h*np.sign(math.sin(t))*abs(math.sin(t))**.80) for t in a]
    mesh_obj('shell', V, [(i*m+j, i*m+(j+1) % m, (i+1)*m+(j+1) % m, (i+1)*m+j) for i in range(n-1) for j in range(m)], b, True, root); key = empty('key', (0, 0, 1.62), root); lathe('cap', [(0, .20), (.72, .17), (.94, .13), (1.02, .03), (1.02, -.2)], k, 56, key); lathe('well', [(1.03, 1.72), (1.10, 1.76), (1.20, 1.72)], chrome('k-ring', '#C9D2E6', .16), 64, root); mesh_obj('arrow', [(-.26, -.30, .225), (.36, 0, .225), (-.26, .30, .225)], [(0, 1, 2)], principled('k-arrow', arrow_, rough=.4), False, key)
    for y in (-2.0, -3.5): lathe('small', [(0, .12), (.40, .09), (.50, .0), (.50, -.2)], rb, 40, root, (0, y, 1.74))
    q = glow('k-led-'+name, '#4F8BFF', F, led); lathe('led', [(0, .06), (.17, .04), (.21, -.04)], q, 28, root, (0, 2.5, 1.62)); rbox('nose', 1.0, .14, .30, .06, q, loc=(0, 4.76, .88), parent=root)
    if down: bake(key, F, [Matrix.Translation((0, 0, 1.62-down(f))) for f in F])
    return root, key
SWIM = Matrix.Rotation(math.radians(90), 4, 'X') @ Matrix.Translation((0, .9, -.92))          # the remote upright, its keys towards the lens, turning about its middle
def swimming(F, root, wob, c, tilt, base=Matrix(), yaw=0.): bake(root, F, [base @ wob.frame(c, f) @ Matrix.Rotation(math.radians(yaw), 4, 'Z') @ Matrix.Rotation(math.radians(tilt), 4, 'Y') @ SWIM for f in F])
def grille(R=2.62, rows=30, cols=44, t=.055, squash=.96):
    """The woven basket of a stage microphone: diamonds of round wire over dark foam."""
    V, F = [], []; lat = np.linspace(-.92, 1.45, rows)
    for i, p in enumerate(lat): r = R*math.cos(p); V += [(r*math.cos(2*math.pi*(j+.5*(i % 2))/cols), r*math.sin(2*math.pi*(j+.5*(i % 2))/cols), R*squash*math.sin(p)) for j in range(cols)]
    v = lambda i, j: i*cols+j % cols
    for i in range(rows-2):
        for j in range(cols): s = i % 2; F.append((v(i, j), v(i+1, j+s), v(i+2, j), v(i+1, j-1+s)))
    return V, F, t
def stage_mic(F, led, name='mic'):
    """A vocal microphone. Origin: the middle of its head; the handle runs down along -z."""
    root = empty(name); st = anodised('k-steel', '#D6DBE6', rough=.24, wear=.10, scale=.5, metal=1., streak=(1, 1, 1), bump=.01); bd = principled('k-mbody', '#10183A', rough=.34, coat=.45, coat_rough=.16, spec=.5); fo = rubber('k-mfoam', '#070A18', .95); V, G, t = grille(); o = mesh_obj('basket', V, G, st, True, root); w = o.modifiers.new('w', 'WIREFRAME'); w.thickness = t*2; w.use_replace = True; w.use_even_offset = False
    lathe('foam', [(0, 2.36), (1.2, 2.05), (2.05, 1.2), (2.42, 0), (2.2, -1.0), (1.7, -1.75), (0, -1.8)], fo, 64, root); lathe('band', [(2.60, -.30), (2.74, -.26), (2.80, -.12), (2.80, .22), (2.74, .36), (2.60, .40)], st, 96, root); lathe('cap', [(0, 2.50), (.30, 2.50), (.36, 2.46)], st, 48, root)
    lathe('collar', [(1.62, -2.0), (1.92, -2.05), (2.02, -2.2), (1.98, -2.75), (1.80, -3.0), (1.72, -3.02)], st, 80, root); lathe('handle', [(1.70, -3.0), (1.74, -3.2), (1.66, -5.2), (1.42, -9.5), (1.22, -14.), (1.16, -16.6), (1.10, -17.0), (.9, -17.1), (0, -17.1)], bd, 80, root); ring = principled('k-mring', '#1C55EE', rough=.25, coat=.6); lathe('ring', [(1.70, -3.55), (1.76, -3.6), (1.76, -3.95), (1.70, -4.0)], ring, 80, root)
    rbox('switch', .62, .20, 1.5, .09, st, loc=(0, -1.63, -5.7), parent=root); rbox('slider', .40, .22, .50, .08, principled('k-slide', '#F4F6FB', rough=.4), loc=(0, -1.74, -5.36), parent=root); q = glow('k-mled', '#4F8BFF', F, led); lathe('led', [(0, .09), (.16, .05), (.20, -.05)], q, 28, root, (0, -1.60, -7.2)).rotation_euler = (math.pi/2, 0, 0); return root
def table_stand(h=13.):
    """Round foot, stem, clip."""
    st = anodised('k-steel', '#D6DBE6', rough=.24, wear=.10, scale=.5, metal=1., streak=(1, 1, 1), bump=.01); bk = principled('k-foot', '#F4F6FB', rough=.36, coat=.4, coat_rough=.12); lathe('foot', [(0, 1.25), (1.2, 1.22), (1.5, 1.05), (5.4, .85), (6.0, .60), (6.1, .28), (6.0, 0), (0, 0)], bk, 112); lathe('stem', [(.48, .8), (.48, h)], st, 48)
class Printer:
    """The badge printer of the front desk: a white box with one blue eye, and a slot on top. A badge comes out of it, face forward."""
    W, D, H = 21., 13., 12.5
    def __init__(s, F, eye, out, shake=None):
        s.root = r = empty('printer'); w = principled('k-pwhite', '#F4F6FB', rough=.32, coat=.5, coat_rough=.14, spec=.45); dk = principled('k-pdark', '#0B1030', rough=.30, coat=.7, coat_rough=.05); bl = principled('k-pblue', '#1C55EE', rough=.28, coat=.6, coat_rough=.08); W, D, H = s.W, s.D, s.H
        rbox('box', W, D, H-.5, 1.7, w, 8, loc=(0, 0, .5+(H-.5)/2), parent=r); rbox('foot', W-2.4, D-2.4, .8, .2, dk, loc=(0, 0, .4), parent=r); rbox('slot', 14.2, 1.5, .5, .2, dk, loc=(0, .4, H-.12), parent=r); rbox('lip', 15.4, 2.6, .34, .16, bl, loc=(0, .4, H-.02), parent=r); rbox('slot2', 14.0, 1.1, .5, .2, dk, loc=(0, .4, H+.02), parent=r); rbox('face', 14.4, .3, 4.6, .14, dk, loc=(0, -D/2-.02, H*.56), parent=r)
        q = glow('k-peye', '#4F8BFF', F, eye); s.eyes = [rbox('eye', 1.25, .16, 1.9, .07, q, 5, loc=(x, -D/2-.16, H*.56), parent=r) for x in (-2.7, 2.7)]; lathe('knob', [(0, .22), (.62, .20), (.80, .08), (.80, -.3)], bl, 48, r, (W/2-2.6, -D/2-.02, 2.6)).rotation_euler = (math.pi/2, 0, 0); s.badge = b = empty('badge', (0, .4, 0), r)
        cw, ch = 12.6, 15.4; P = rounded(cw, ch, 1.2, 14); c = principled('k-card', '#FAFAF7', rough=.36, coat=.5, coat_rough=.12, spec=.4); ink = principled('k-cink', '#1B0A55', rough=.6, spec=.1); n = len(P); mesh_obj('card', [(x, -.05, z) for x, z in P]+[(x, .05, z) for x, z in P], [tuple(range(n)), tuple(range(n, 2*n))[::-1]]+[(i, n+i, n+(i+1) % n, (i+1) % n) for i in range(n)][::1], c, False, b); hd = [(-cw/2+.01, ch-3.6), (cw/2-.01, ch-3.6)]+[p for p in rounded(cw-.02, ch-.01, 1.2, 14) if p[1] >= ch-3.6]; mesh_obj('head', [(x, -.062, z) for x, z in hd], [tuple(range(len(hd)))], bl, False, b)
        up = (math.pi/2, 0, 0); text('Hello, my name is', 1.10, principled('k-cwhite', '#FFFFFF', rough=.5), (0, -.08, ch-2.4), up, MED, 0., 'CENTER', b); text('No', 3.9, ink, (-cw/2+1.0, -.075, ch-7.4), up, BIG, 0., 'LEFT', b); text('comment', 2.42, ink, (-cw/2+1.0, -.075, ch-10.2), up, BIG, 0., 'LEFT', b); text('Witness', 1.15, ink, (-cw/2+1.05, -.075, ch-12.3), up, MED, 0., 'LEFT', b)
        bake(b, F, [Matrix.Translation((0, .4, H-ch+.35+out(f)*(ch-1.2))) for f in F]); s.ch = ch
def spoon(name='spoon'):
    """A small steel spoon, 13 long along x, bowl at +x, lying on z = 0."""
    st = anodised('k-spoon', '#E2E6EE', rough=.12, wear=.06, scale=.5, metal=1., streak=(1, 1, 1), bump=.006); r = empty(name); P = bez((-8, 0, .55), (-4, 0, .75), (0, 0, .95), (2.6, 0, .70), (3.6, 0, .55), n=16); n = len(P); V, F = [], []
    for i, p in enumerate(P): u = i/(n-1); w = mix(.62, .26, smooth(u*1.4)); V += [(p[0], -w, p[2]), (p[0], w, p[2]), (p[0], w, p[2]-.16), (p[0], -w, p[2]-.16)]
    for i in range(n-1): F += [(i*4+j, i*4+(j+1) % 4, (i+1)*4+(j+1) % 4, (i+1)*4+j) for j in range(4)]
    o = mesh_obj('handle', V, F+[(3, 2, 1, 0), (n*4-4, n*4-3, n*4-2, n*4-1)], st, True, r); b = o.modifiers.new('b', 'BEVEL'); b.width = .05; b.segments = 3; a = np.linspace(0, 2*math.pi, 48, endpoint=False); V, F = [], []
    for k in range(10): q = k/9; V += [(5.3+q*1.95*math.cos(t)*(1.05 if math.cos(t) > 0 else .98), q*1.32*math.sin(t), .10+.62*q**2.2) for t in a]
    F = [(k*48+j, k*48+(j+1) % 48, (k+1)*48+(j+1) % 48, (k+1)*48+j) for k in range(9) for j in range(48)]; o = mesh_obj('bowl', V, F, st, True, r); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = .10; m.offset = 0; return r

# ------------------------------------------------------------------ the corner of the interviews, and the lens on somebody's shoulder
def corner(S, floor=False, seed=1, sun_=5.2, az=-142., el=30., win=(.42, 3.2)):
    """Blue wall, a window with a blind half shut on the right, sun through another blind on the left. Everything grows with S, the size of the one who talks, so that all of them sit in the same picture."""
    s_ = daylight(az=az, el=el, power=sun_, hex_='#FFE7C2', sky_hex='#5E93FF', sky=.40, angle=.6); Y = 4.4*S; wl = principled('k-wall', '#1F5CF2', rough=.85, spec=.12); mesh_obj('wall', [(-14*S, Y, -3*S), (14*S, Y, -3*S), (14*S, Y, 9*S), (-14*S, Y, 9*S)], [(0, 1, 2, 3)], wl, False); x0, x1 = win[0]*S, win[1]*S; z0, z1 = .30*S, 4.6*S; wt = principled('k-frame', '#F4F6FB', rough=.5, spec=.3)
    for a in (dict(sx=(x1-x0)+.24*S, sy=.12*S, sz=.12*S, loc=((x0+x1)/2, Y-.05*S, z0-.05*S)), dict(sx=.12*S, sy=.12*S, sz=z1-z0+.2*S, loc=(x0-.05*S, Y-.05*S, (z0+z1)/2))): rbox('frame', a['sx'], a['sy'], a['sz'], .02*S, wt, loc=a['loc'])
    pane = mesh_obj('day', [(x0, Y-.02*S, z0), (x1, Y-.02*S, z0), (x1, Y-.02*S, z1), (x0, Y-.02*S, z1)], [(0, 1, 2, 3)], emission('k-day', '#CFE0FF', 1.9), False); h = .115*S; V, F = [], []; n = int((z1-z0)/h); a = math.radians(38)
    for i in range(n): z = z0+(i+.5)*h; b = len(V); c, q = .062*S*math.cos(a), .062*S*math.sin(a); V += [(x0+.02*S, Y-.10*S-c, z-q), (x1, Y-.10*S-c, z-q), (x1, Y-.10*S, z+.006*S), (x0+.02*S, Y-.10*S, z+.006*S), (x1, Y-.10*S+c, z+q), (x0+.02*S, Y-.10*S+c, z+q)]; F += [(b, b+1, b+2, b+3), (b+3, b+2, b+4, b+5)]
    mesh_obj('blind', V, F, principled('k-slat', '#F6F8FC', rough=.42, spec=.4), True); g = np.random.default_rng(seed)
    if floor: mesh_obj('floor', [(-14*S, -8*S, 0), (14*S, -8*S, 0), (14*S, Y, 0), (-14*S, Y, 0)], [(0, 1, 2, 3)], principled('k-floor', '#E9EDF6', rough=.42, spec=.35), False); rbox('skirt', 28*S, .06*S, .14*S, .01*S, wt, loc=(0, Y-.04*S, .07*S))
    else: rbox('table', 9*S, 3.0*S, .16*S, .03*S, principled('k-table', '#F3F5FA', rough=.34, coat=.3, coat_rough=.12, spec=.4), loc=(0, .55*S, -.08*S))
    d = Vector(s_['dir']); q = d.to_track_quat('-Z', 'Y').to_matrix().to_4x4(); M = Matrix.Translation(Vector((-.1*S, .8*S, .9*S))-d*5.2*S) @ q; V, F = [], []                     # the other blind, never seen: bars of light over wall and witness
    for i in range(-17, 18): z = i*.205*S; b = len(V); V += [(-4*S, z-.048*S, 0), (4*S, z-.048*S, 0), (4*S, z+.048*S, 0), (-4*S, z+.048*S, 0)]; F.append((b, b+1, b+2, b+3))
    for x in (-1.9, .15): b = len(V); V += [(x*S-.04*S, -4*S, 0), (x*S+.04*S, -4*S, 0), (x*S+.04*S, 4*S, 0), (x*S-.04*S, 4*S, 0)]; F.append((b, b+1, b+2, b+3))
    o = mesh_obj('bars', V, F, principled('gobo', '#000000'), False); o.matrix_world = M; shade_only(o); area('face', (-2.4*S, -3.0*S, 2.2*S), (0, 0, .45*S), 1.6*S, 26.*S*S, '#EAF1FF'); area('hair', (1.8*S, 2.4*S, 2.6*S), (0, 0, .5*S), .9*S, 26.*S*S, '#FFFFFF'); return s_
def snap(t, t0, n=5): u = t-t0; return 0. if u <= 0 else out3(ramp(t, t0, t0+n))+(.12*math.exp(-(u-n)/2.6)*math.sin((u-n)*.95) if u > n else 0)
def shoulder(cam, FR, A, S, mid=.5, size=2.45, side=9., x=.5, y=.42, lens=70., snaps=(), fstop=3.2, seed=1., sway=1., up=.10, to=None, focus=0.):
    """A documentary lens: hand-held, a little late, and it pulls in when somebody lies. mid: height of the point it looks at (in S); size: height of the picture there (in S); x, y: where in the picture that point lies (0..1); snaps: (frame, how much closer, dx, dz of the new point in S)."""
    D = size*S*lens/36; a = math.radians(side); n = lambda f, k, *w: sum(m*math.sin(2*math.pi*h*f/24.+seed*5.3+k*2.1+i*1.7) for i, (m, h) in enumerate(w)); W_ = ((.55, .21), (.30, .47), (.13, 1.15), (.05, 2.7))
    def fn(f):
        t = f-A; z = 1.; dx = dz = 0.; miss = [0., 0.]
        for t0, k, ax, az in snaps: s = snap(t, t0); z *= 1+(k-1)*s; dx += ax*s; dz += az*s; e = math.exp(-max(0, t-t0-4)/3.2)*(t > t0); miss[0] += .035*e*math.sin((t-t0)*.55); miss[1] -= .045*e*math.sin((t-t0)*.5+.3)
        h = size*S/2/z; tx = dx*S+(.5-x)*2*h*9/16*(1 if z < 1.02 else 1); tz = mid*S+dz*S+(y-.5)*2*h; w = D*.0062*sway; at_ = (tx+n(f, 1, *W_)*w+miss[0]*2*h, 0, tz+n(f, 2, *W_)*w+miss[1]*2*h); b = to(t) if to else 0.; loc = (D*math.sin(a+b)+n(f, 3, *W_)*w*.7, -D*math.cos(a+b), mid*S+up*D+n(f, 4, *W_)*w*.6); return dict(loc=loc, at=at_, lens=lens*z, fstop=fstop*25/S*1., focus=(0, focus, mid*S), roll=n(f, 5, *W_)*.55*sway)
    return Cam(cam, fn, FR)

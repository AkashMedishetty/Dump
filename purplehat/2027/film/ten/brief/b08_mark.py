"""352-540: the card slides into its envelope, the flap shuts, the envelope turns over: a blue stamp with the mark on it, and a hand stamp comes down on that. It lies in the sun while it is read. Then it goes through the slot of a blue letterbox, and the lens goes after it."""
from ten.brief.things import *
A = START['b08_mark']; BOUNCES = (4, 2); S = STAMP['b08_mark']; EW, EH = 14.6, 19.6; SW, SH = 5.5, 4.58; SC = (0., 3.2); IN0, IN1, FLAP, TURN, GO = 4, 15, 21, 30, 170; BOX = 40.
def sheet_(name, P, th, mats, uv=None, parent=None):
    """A cut sheet from an outline, top at z = 0; mats: (face, edge and back)."""
    n = len(P); V = [(x, y, 0.) for x, y in P]+[(x, y, -th) for x, y in P]; o = mesh_obj(name, V, [tuple(range(n)), tuple(range(2*n-1, n-1, -1))]+[(i, i+n, (i+1) % n+n, (i+1) % n) for i in range(n)], list(mats), False, parent); o.data.polygons.foreach_set('material_index', [0]+[len(mats)-1]*(n+1))
    if uv: u = o.data.uv_layers.new(name='uv'); u.data.foreach_set('uv', np.array([uv(*o.data.vertices[l.vertex_index].co[:2]) for l in o.data.loops], np.float32).ravel())
    return o
def perforated(w, h, p=.305, r=.085):
    """The outline of a stamp: teeth all round."""
    out = []; C = [(-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2)]
    for i in range(4):
        a, b = np.array(C[i]), np.array(C[(i+1) % 4]); L = np.linalg.norm(b-a); d = (b-a)/L; n_ = np.array([-d[1], d[0]]); n = int(round(L/p)); out.append(tuple(a))
        for j in range(n): c = a+d*L*(j+.5)/n; out += [tuple(c+r*(-math.cos(t)*d+math.sin(t)*n_)) for t in np.linspace(0, math.pi, 7)]
    return out
def art_(name, image, ink=None):
    if ink is None: m, k = fresh(name, '#FFFFFF', rough=.55, spec=.3); b, N, K_, *_ = k; t = N('ShaderNodeTexImage'); t.image = bpy.data.images.load(UIP+image); t.interpolation = 'Cubic'; K_(t.outputs[0], b.inputs['Base Color']); return m
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nodes(m); N, K_ = nt.nodes.new, nt.links.new; t = N('ShaderNodeTexImage'); t.image = bpy.data.images.load(UIP+image); t.image.colorspace_settings.name = 'Non-Color'; t.extension = 'CLIP'; b.inputs['Base Color'].default_value = (*lin(ink), 1); b.inputs['Roughness'].default_value = .5; tr, mx = N('ShaderNodeBsdfTransparent'), N('ShaderNodeMixShader'); o = next(q for q in nt.nodes if q.type == 'OUTPUT_MATERIAL'); K_(t.outputs[0], mx.inputs[0]); K_(tr.outputs[0], mx.inputs[1]); K_(b.outputs[0], mx.inputs[2]); K_(mx.outputs[0], o.inputs[0]); return m
def turn(t): return 180*smooth(ramp(t, TURN, TURN+9))
def fly(t):
    """The envelope on its way to the slot."""
    u = in2(ramp(t, GO, GO+18)); return TR(0, mix(0, BOX+9., u**1.15), mix(0, 9.2, smooth(ramp(t, GO, GO+9)))) @ RX(-10*math.sin(math.pi*ramp(t, GO, GO+10)))
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(40); light(az=152, el=27, at_=(0, 3, 0), power=4.8, shift=(2, 1), pitch=(19., 21.), leaves=26, seed=9); glints((0, 2, 2), .8); table(); ppr = paper('b-env', '#FCFBF8', '#F4F2EC', scale=1.1, rough=.9); lin_ = paper('b-lin', '#1C55EE', '#1647D2', scale=.8); early = FR[0]-A < TURN+12
    env = empty('env'); h = .16; w, e = EW/2, EH/2                                        # built with its front up, middle at the origin, z = 0 the table; the mouth is at the lower edge
    front = sheet_('front', [(-w, -e), (w, -e), (w, e), (-w, e)], .03, (ppr, lin_), None, env); front.location = (0, 0, h*2+CT); back_ = sheet_('back', [(-w, -e+.0), (w, -e+.0), (w, e), (-w, e)], .03, (lin_, ppr), None, env); back_.location = (0, 0, .03)
    for x in (-w, w): mesh_obj('side', [(x, -e, 0), (x, e, 0), (x, e, h*2+CT), (x, -e, h*2+CT)], [(0, 1, 2, 3)], ppr, False, env)
    mesh_obj('foot', [(-w, e, 0), (w, e, 0), (w, e, h*2+CT), (-w, e, h*2+CT)], [(0, 1, 2, 3)], ppr, False, env)
    fl = empty('flap', (0, -e, 0), env); fp = sheet_('flap', [(-w, 0), (-w+1.6, -7.2), (-w+2.6, -7.9), (w-2.6, -7.9), (w-1.6, -7.2), (w, 0)][::-1], .035, (ppr, lin_), None, fl)
    # the stamp and the mark of the post office are on the front, which looks down until the envelope is turned
    fr = empty('face', (0, 0, h*2+CT+.004)); st = sheet_('stamp', perforated(SW, SH), .035, (art_('b-stamp', 'stamp.png'), principled('b-edge', '#F6F5F1', rough=.8)), lambda x, y: (x/SW+.5, y/SH+.5), fr); st.location = (SC[0], SC[1], .045); st.rotation_euler = (0, 0, math.radians(1.2))
    R = 1.72; pm = mesh_obj('postmark', [(-R, -R, 0), (3*R, -R, 0), (3*R, R, 0), (-R, R, 0)], [(0, 1, 2, 3)], art_('b-post', 'post.png', '#1B0A55'), False, fr); pm.data.uv_layers.new(name='uv').data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1]); pm.location = (3.55, 4.55, .052); pm.rotation_euler = (0, 0, math.radians(-9)); pm.visible_shadow = False; bake_vis(pm, FR, [T_(f) >= S for f in FR])
    H0 = h*2+CT
    def M_env(f):                                                                           # before the turn its back is up
        t = T_(f); a = turn(t)
        if t >= GO: return fly(t)
        return TR(0, 0, H0/2+5.2*math.sin(math.radians(a))) @ RY(180-a) @ TR(0, 0, -H0/2)
    put_(env, FR, M_env); fr.parent = env
    put_(fl, FR, lambda f: TR(0, -e, -.02) @ RX(3+171*back(ramp(T_(f), FLAP, FLAP+6), .5)))
    c = card_(5, None, 1 if early else 4); y0 = -EH-1.5
    put_(c, FR, lambda f: (TR(0, mix(y0, -.4, smooth(ramp(T_(f), IN0, IN1))), H0/2+CT/2+.5*math.sin(math.pi*ramp(T_(f), 0, IN1)))) if T_(f) < TURN-1 else None)
    # the hand stamp
    hs = empty('hand'); sl = steel(); wn = walnut('b-walnut', axis=2); turned_('ring', [(0, 0), (1.66, 0), (1.72, .05), (1.72, 1.4), (1.5, 1.6), (.7, 1.75), (.7, 2.4), (0, 2.4)], sl, 96, hs); turned_('ferrule', [(0, 2.3), (.86, 2.3), (.92, 2.4), (.92, 3.1), (.86, 3.2), (0, 3.2)], brs(), 64, hs); lathe('grip', [(0, 3.1), (.66, 3.1), (.74, 4.2), (1.02, 5.4), (1.22, 6.6), (1.12, 7.7), (.70, 8.4), (0, 8.6)], wn, 80, hs)
    def hand(f):
        t = T_(f)
        if t < S-9 or t > S+16: return None
        z = 24*(1-in2(ramp(t, S-6, S))) if t < S else 0 if t < S+3 else 26*in2(ramp(t, S+3, S+12)); return TR(3.55, 4.55, H0+.06+z) @ RX(-10*ramp(z, 0, 14)) @ RY(6*ramp(z, 0, 14))
    put_(hs, FR, hand)
    if FR[-1]-A > GO-30:                                                                    # the letterbox
        ir, ch = bed_iron(), chrome(); y, z = BOX, 9.4; hw, hh = 8.6, 1.0; [rbox('box', *s, 3., .3, ir, loc=p) if False else rbox('box', s[0], 5., s[1], .35, ir, loc=(p[0], y+2.5, p[1])) for s, p in (((60, 40), (0, z+hh+20)), ((60, 12), (0, z-hh-6)), ((30, 2*hh+.8), (hw+15, z)), ((30, 2*hh+.8), (-hw-15, z)))]
        for s, p in (((2*hw+2.4, .9), (0, z+hh+.45)), ((2*hw+2.4, .9), (0, z-hh-.45)), ((.9, 2*hh+2.4), (hw+.6, z)), ((.9, 2*hh+2.4), (-hw-.6, z))): rbox('lip', s[0], .8, s[1], .28, ch, loc=(p[0], y-.1, p[1]))
        for s, p in (((60, .3), (0, z+hh+3)), ): pass
        text('Letters', 3.0/TYPE_K, principled('b-white', '#FFFFFF', rough=.4), (0, y-.02, z+hh+5.2), (math.pi/2, 0, 0), FACE_, .12, 'CENTER')
    k_ = lambda dy=0.: dict(loc=(.3, 1.5+dy, 14.4), at=(0., 2.2+dy, H0), lens=33.9, fstop=11., roll=0., focus=(0., 3., H0))
    rd = dict(loc=(1.7, -15.6, 20.), at=(0., -2.6, 0), lens=34, fstop=10., roll=-1.)
    pc = path_cam([K(-3, dict(rd, loc=(.6, -13., 20.4), at=(0, -9., 0), lens=36)), K(4, dict(rd, loc=(2.4, -20., 17.), at=(0, -8., 0), lens=34)), K(14, dict(loc=(3.4, -18., 16.), at=(0., -2.4, .4), lens=33, fstop=10., roll=2.)), K(26, dict(loc=(2., -17., 17.), at=(0., -1.6, 1.), lens=33, fstop=10., roll=0.)), K(38, dict(loc=(-1.6, -10., 17.), at=(.6, 1.6, 1.), lens=33, fstop=10., roll=-3.)), K(S, dict(loc=(-1.8, -8., 13.), at=(1.6, 3.2, 1.6), lens=34, fstop=10., roll=-3., focus=(1.6, 3.6, H0))), K(S+5, dict(loc=(-1.4, -6.8, 14.), at=(1.3, 3.2, 1.2), lens=34, fstop=10., roll=-2., focus=(1.6, 3.6, H0))), K(S+16, k_()), K(GO-60, dict(k_(), loc=(.0, 1.4, 14.1))), K(GO-3, dict(k_(), loc=(-.25, 1.3, 13.8))), K(GO+6, dict(loc=(-1., -9., 20.), at=(0, 12., 6.), lens=30, fstop=8., roll=2., focus=(0, 9., 8.))), K(GO+13, dict(loc=(0., 12., 11.6), at=(0, 40., 9.4), lens=28, fstop=7., roll=0., focus=(0, 38, 9.4))), K(GO+21, dict(loc=(0., 44., 9.5), at=(0, 70., 9.0), lens=26, fstop=7., roll=0., focus=(0, 60, 9.4)))])
    def fn(f): k = pc(T_(f)); d = (Vector(k['at'])-Vector(k['loc'])).normalized(); u = Vector((0, 1, 0)); k['up'] = tuple((u-d*u.dot(d)).normalized()); return k
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.07, vig=.13, contrast=1.08, sat=1.03)

"""140-190. online. The printed dots are pixels now: the same poster, on a phone, in front of a blue wall in hard morning sun. It comes apart in mid-air: a name is typed, a button gives way, a ticket spins out, a seat, a map. The line runs through all of it and leaves over the edge of the wall, into the sky."""
from line.props import *
A = START['l04_on']; BOUNCES = (4, 2); DOT_ = (1.13, 4.1); WALL, TOP, POWER = 9.5, 21., 5.2
def face_mat(name, pic, k=.62):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nodes(m); t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(UI+pic); t.interpolation = 'Cubic'; nt.links.new(t.outputs[0], b.inputs['Base Color']); nt.links.new(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = k; b.inputs['Roughness'].default_value = .42; b.inputs['Coat Weight'].default_value = .5; b.inputs['Coat Roughness'].default_value = .06; return m
def ui_card(name, pics, w, r=.34, th=.13, edge='#F4F7FF'):
    """A plate of the interface, w cm wide, face towards -y. Several pictures lie on each other and are switched per frame."""
    root = empty(name); i0 = Image.open(UI+pics[0]); h = w*i0.height/i0.width; P = np.array([(x, y-h/2) for x, y in rounded(w, h, r, 10)]); body = empty('b', (0, 0, 0), root); body.rotation_euler = (math.pi/2, 0, 0); slab(P, -th, 0, .03, coat('l-card'+edge, edge, .35, .04), 'plate', body); fs = []
    for i, p in enumerate(pics): q = mesh_obj('face', [(x*.992, y*.992, .004+.0005*i) for x, y in P], [tuple(range(len(P)))], face_mat(name+str(i), p), False, body); uvs(q, np.array([(x/w+.5, y/h+.5) for x, y in P])); fs.append(q)
    return root, fs, h
def sky_(low, mid, high, k, fill):
    """Electric blue below the horizon (the words stand there), pale in the middle, blue again above."""
    w = bpy.context.scene.world or bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); g, sp, r, bg, o = (nt.nodes.new(n) for n in ('ShaderNodeTexCoord', 'ShaderNodeSeparateXYZ', 'ShaderNodeValToRGB', 'ShaderNodeBackground', 'ShaderNodeOutputWorld')); mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value, mr.inputs[2].default_value = -.5, 1.; nt.links.new(g.outputs['Generated'], sp.inputs[0]); nt.links.new(sp.outputs[2], mr.inputs[0]); nt.links.new(mr.outputs[0], r.inputs[0]); e = r.color_ramp; e.interpolation = 'B_SPLINE'; P = [(.16, low), (.27, low), (.36, mid), (.50, mid), (.72, high)]
    while len(e.elements) < len(P): e.elements.new(.5)
    for q, (x, c) in zip(e.elements, P): q.position = x; q.color = (*lin(c), 1)
    lp, mx = nt.nodes.new('ShaderNodeLightPath'), nt.nodes.new('ShaderNodeMapRange'); mx.inputs[3].default_value, mx.inputs[4].default_value = fill, k; nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); nt.links.new(mx.outputs[0], bg.inputs[1])          # seen: k; as light in the shade: fill
    nt.links.new(r.outputs[0], bg.inputs[0]); nt.links.new(bg.outputs[0], o.inputs[0])
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(40)
    # a wall of blue card in hard morning sun, a window and a branch between them; above its edge there is only sky
    s_ = daylight(az=236, el=33, power=POWER, hex_='#FFE9CC', angle=.55); gobo(s_, (1.5, WALL, -2.), 90, (2, 3), (19., 21.), 1.2, 26, 5, 14, (3, 2), 300); sky_('#2563EB', '#E9F2FF', '#3F86F6', 1.35, .42)
    mesh_obj('wall', [(x, y, z) for y in (WALL, WALL+1.2) for x, z in ((-220, -220), (220, -220), (220, TOP), (-220, TOP))], [(0, 1, 2, 3), (3, 2, 6, 7), (5, 4, 7, 6)], paper('l-bluecard', '#1F5BEA', '#1A50D6', scale=.35), False)
    ph, _ = phone(UI+'home.npy'); fl = lambda t: math.sin(t*.11)*.12; bake(ph, FR, [Matrix.Translation((0, .82, fl(T_(f)))) @ Matrix.Rotation(math.radians(2.5*math.sin(T_(f)*.09)), 4, 'Z') @ Matrix.Rotation(math.pi/2, 4, 'X') for f in FR])
    def lift(o, t0, a, b, ra=0., rb=0., d=8., spin=0., extra=None):
        """From the screen (a) out to its place (b); ra, rb: turn about the upright axis."""
        M_ = []
        for f in FR:
            t = T_(f); u = ramp(t, t0, t0+d); e = back(u, 1.5); s = smooth(ramp(t, t0-1, t0+3)); p = Vector(a).lerp(Vector(b), e)+Vector((0, 0, .16*math.sin(t*.13+a[0]*3+t0)*u)); r = mix(ra, rb, e)+spin*(1-out3(u)); x = extra(t) if extra else 0.; M_.append(Matrix.Translation(p+Vector((0, x, 0))) @ Matrix.Rotation(math.radians(r+2.*math.sin(t*.10+t0)), 4, 'Z') @ Matrix.Rotation(math.radians(1.5*math.sin(t*.12+t0*2)), 4, 'X') @ Matrix.Scale(max(.001, s), 4))
        bake(o, FR, M_, [T_(f) >= t0-1 for f in FR])
    fo_, ff, hf = ui_card('form', ['form0.png', 'form1.png', 'form2.png', 'form3.png', 'form.png'], 6.4); lift(fo_, 9, (0, -.1, 1.), (-1.9, -5.4, 4.3), 0, -9); [bake_vis(q, FR, [(T_(f) < 14+1.6*(i+1) if i < 4 else True) and (T_(f) >= 14+1.6*i if i else True) for f in FR]) for i, q in enumerate(ff)]
    press = lambda t: .85*math.exp(-abs(t-22)/1.1)*(t < 26); bt, _, _ = ui_card('btn', ['btn.png'], 6.0, .7, .34, '#2563EB'); lift(bt, 12, (0, -.1, -5.), (.9, -3.6, -4.4), 0, 5, extra=press)
    tk, _, _ = ui_card('ticket', ['ticket.png'], 5.9, .4); lift(tk, 22, (.9, -3.2, -4.0), (2.5, -8.4, -.3), 0, -16, 11., spin=-540.); st, _, _ = ui_card('seat', ['seat.png'], 5.6); lift(st, 17, (0, .4, -2), (-4.0, -2.2, -2.0), 0, -14)
    mp, _, _ = ui_card('map', ['map.png'], 8.6, .4); MPOS = Vector((3.3, 3.2, 8.1)); MR = 12.; lift(mp, 25, (0, 2., 3.), tuple(MPOS), 0, MR)
    # the line: from under the name, round the phone, over the map and away
    X = Matrix.Rotation(math.radians(MR), 3, 'Z'); on_map = lambda u, v, y=-.12: MPOS+X @ Vector((u*8.6, y, v*8.6*860/1100)); un = Vector((-1.9, -5.4, 4.3))
    P = bez(tuple(un+Vector((-2.8, -.16, -.95))), tuple(un+Vector((0, -.16, -.95))), tuple(un+Vector((2.7, -.30, -.95))), (4.6, -5.6, 1.8), (6.0, -1.0, .2), (3.4, 3.6, -1.6), (-3.2, 4.2, -1.0), (-5.8, .4, 1.8), (-3.4, -1.9, 5.6), tuple(on_map(-.42, .16, -.7)), tuple(on_map(-.36, .20)), tuple(on_map(-.12, .02, -.5)), tuple(on_map(.10, -.05, -1.0)), tuple(on_map(.33, -.16, -.5)), (9., -1., 9.6), (12., 3., 16.), (12., 14., 30.), (6., 40., 58.), n=40)
    bl = ink_blue('l-line4', '#1C55EE', .18, .9); nodes(bl).inputs['Emission Color'].default_value = (*lin('#1C55EE'), 1); nodes(bl).inputs['Emission Strength'].default_value = .4; L0 = along(P, .1)[1][-1]; Line('line', P, .115, bl, FR, lambda f: float(spline(T_(f), [(9, 0.), (15, 3.6), (20, 5.6), (27, 17.), (34, 32.), (40, 43.), (46, 62.), (52, L0)])), step=.10, seg=14)
    pin = principled('l-pin', '#170A52', rough=.35); [ball('pin', .26, pin, tuple(on_map(u, v, -.18)), 32) for u, v in ()]
    area('gold', (42, -14, 12), (0, 0, 0), 12, 9000., '#FFB55E'); area('low', (10, -40, -50), (0, 0, 0), 40, 2600., '#6F9BFF'); area('strip', (-40, -10, 0), (0, 0, 0), 4, 3600., '#FFFFFF', 70)
    D_ = (DOT_[0], -.02, DOT_[1]); PH_ = (0, -1., 0.)                                        # K: when, from where, at what, roll, lens, stop, what is sharp. The phone hangs high: the words have the blue below it to themselves
    K = [(-3, (DOT_[0], -2.2, DOT_[1]), D_, -22.5, 46, 6.3, D_), (3, (DOT_[0]-.1, -6.4, DOT_[1]-.3), (DOT_[0]-.2, -.02, DOT_[1]-.5), -16., 44, 6.3, D_), (10, (-3., -35., 1.2), (0, -.5, -2.6), -4., 40, 5.6, PH_), (17, (-19., -30., 3.2), (-.8, -2., -2.4), 6., 39, 5.6, (-1.9, -5.4, 3.4)), (24, (-6., -36., -4.), (0., -2.6, -3.0), 1., 39, 5.6, (.9, -3.6, -2.4)), (31, (15., -34., -1.5), (.6, -2.4, -2.6), -6., 39, 5.6, (2.5, -8.4, 0.)), (37, (17., -31., 2.4), (2.6, -.5, 1.4), -5., 37, 5.6, (2.8, -4., 2.)), (44, (19., -23., 6.), (9., 6., 15.), 5., 29, 5.6, (6., 4., 9.)), (52, (20., -9., 14.), (8., 34., 48.), 11., 25, 5.6, (10., 12., 28.))]; pc = path_cam(K); Cam(cam, lambda f: pc(T_(f)), FR)
    return None, lambda f: dict(bloom=.10, thr=1.4, vig=.14, contrast=1.08, sat=1.02)

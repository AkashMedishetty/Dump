"""96-192: the third row. Two older hands with thin bangles hold up a phone. It has been filming the empty stage for four minutes. The lens goes through its screen."""
from ten.firstpaper.things import *
A = START['p02_row']; BOUNCES = (4, 2); T_ = lambda f: f-A
def still(): return os.environ.get('STAGE', os.path.join(os.path.dirname(__file__), 'stage.jpg'))
def face(t, w=1080, h=2340):
    """What the phone shows: the empty stage, tiny and sharp, and how long it has been filming."""
    im = Image.new('RGB', (w, h), (4, 6, 14)); S = Image.open(still()).convert('RGB').resize((1080, 1920), Image.LANCZOS); im.paste(S, (0, 190)); d = ImageDraw.Draw(im); F_ = lambda n, s: ImageFont.truetype(TTF % n, s)
    s = '04:%02d' % (12+int(max(0, t)/24)); q = F_('SemiBold', 58); L = d.textlength(s, font=q); d.rounded_rectangle([540-L/2-62, 84, 540+L/2+34, 166], 41, fill=(37, 99, 235)); on = (t % 24) < 15; d.ellipse([540-L/2-38, 111, 540-L/2-10, 139], fill=(255, 255, 255) if on else (120, 160, 250)); d.text((540-L/2+6, 145), s, (255, 255, 255), font=q, anchor='ls')
    d.ellipse([540-66, 2205-66, 540+66, 2205+66], outline=(255, 255, 255), width=8); d.rounded_rectangle([540-26, 2205-26, 540+26, 2205+26], 9, fill=(37, 99, 235)); d.rounded_rectangle([120, 2170, 190, 2240], 14, outline=(150, 170, 220), width=5); d.ellipse([890, 2170, 960, 2240], outline=(150, 170, 220), width=5); return np.asarray(im, np.float32)/255
def bangles(root, n, side, seed, mats, y=-3.0):
    g = np.random.default_rng(seed)
    for i in range(n): a = np.linspace(0, 2*math.pi, 81)[:-1]; r = 3.62+g.uniform(-.05, .1); P = [(side*r*math.cos(t), .0, .93*r*math.sin(t)) for t in a]; o = tube('bangle', P+[P[0]], .095 if i % 3 else .15, mats[i % len(mats)], 14, 1, root); o.location = (0, y-.42*i, -.55+g.uniform(-.10, .05)); o.rotation_euler = (g.uniform(-.13, .13), 0, g.uniform(-.1, .1)); 
def build(F):
    FR = list(F); cam = begin(50); world('#16308C', '#050A2C', .22); root, mt = phone(np.zeros((4, 4, 3)) if 0 else bpy.data.images.new('ui', 1080, 2340, alpha=False, float_buffer=True, is_data=True), k=1.); im = next(n for n in mt.node_tree.nodes if n.type == 'TEX_IMAGE').image
    # the phone stands upright, its screen to -y; the origin is its middle
    up = Matrix.Rotation(math.pi/2, 4, 'X'); hold = empty('hold'); root.parent = hold; root.matrix_basis = up @ Matrix.Translation((0, 0, -.41)); gold = brass('f-gold', '#F0B95A', .16); gold2 = brass('f-gold2', '#E6A94A', .24)
    X = 7.32/2; hands = []
    for sd in (1, -1):          # solved as a right hand at +x; the left one is its mirror image
        dz = 0. if sd > 0 else -.55; goals = dict(thumb=((X-.62, -.43, -3.1+dz), (.15, 1, -.1)), index=((X-1.0, .43, -2.0+dz), (.1, -1, 0)), middle=((X-1.3, .43, -3.9+dz), (.1, -1, 0)), ring=((X-1.0, .43, -5.7+dz), (.1, -1, 0)), pinky=((X-.5, .43, -7.2+dz), (.2, -1, .2)))
        nat = dict(thumb=(10, 5, 15, 20), index=(4, 30, 40, 20), middle=(0, 34, 44, 22), ring=(0, 38, 46, 22), pinky=(2, 40, 44, 22)); pose, M = grip(goals, way((-.55, .22, .80), (.80, .30, .5), (X+4.6, -1.2, -11.5)), nat, keep=(.02, .3)); q = Hand('mother%d' % (sd > 0), FR, lambda f, p=pose: p, None, side=sd, look=OLD, age=1., nail='#B87A5A', long=.04); q.root.parent = hold; q.root.matrix_basis = M if sd > 0 else mirrored(M); hands.append(q); bangles(q.root, 5 if sd > 0 else 4, sd, 3+sd, (gold, gold2)); sleeve('blouse', cotton('f-blouse', '#1C49C8', '#12329A', tint='#8FB2FF'), (4.4, 4.0), (6.2, 5.6), y0=-7.2, parent=q.root, side=sd, seed=5+sd)
    w = 2*math.pi/24.; bake(hold, FR, [Matrix.Translation((.05*math.sin(.7*w*T_(f)), 0, .07*math.sin(.45*w*T_(f)+1))) @ Matrix.Rotation(math.radians(.5*math.sin(.6*w*T_(f)+.5)), 4, 'Y') @ Matrix.Rotation(math.radians(-4), 4, 'X') for f in FR])
    # the hall behind: only light and dark, out of focus
    wl = bpy.data.materials.new('f-far'); wl.use_nodes = True; nt = wl.node_tree; nt.nodes.clear(); tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = bpy.data.images.load(still()); e = nt.nodes.new('ShaderNodeEmission'); o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(tx.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], o.inputs[0]); e.inputs[1].default_value = .8; tx.extension = 'EXTEND'
    D, hw = 300., 118.; far = mesh_obj('far', [(-hw, D, -hw*16/9), (hw, D, -hw*16/9), (hw, D, hw*16/9), (-hw, D, hw*16/9)], [(0, 1, 2, 3)], wl, False); uvs(far, np.array([(0, 0), (1, 0), (1, 1), (0, 1)], float))
    area('key', (-34, -10, 34), (0, 0, -5), 14, 26000., '#FFD9A8', 14); area('glow', (0, -16, 0), (0, 0, -3), 12, 700., '#BFD3FF', 16).visible_glossy = False; r = area('rim', (34, 40, 16), (0, 0, -6), 24, 26000., '#7FA6FF'); r2 = area('rim2', (-36, 40, 4), (0, 0, -8), 18, 14000., '#A9C4FF')
    def each(f): a = np.ones((2340, 1080, 4), np.float32); p = face(T_(f)); a[..., :3] = (np.where(p <= .04045, p/12.92, ((p+.055)/1.055)**2.4)*1.05)[::-1]; im.pixels.foreach_set(a.ravel()); im.update()
    zc = (1170-(190+960))/PXC                                                                  # the middle of the picture on the screen
    pc = path_cam([(-3, (10., -36., 5.), (.4, 0, -4.4), 4., 40, 5.), (0, (9.4, -35.5, 4.8), (.4, 0, -4.4), 4., 40, 5.), (40, (5., -34., 2.8), (.3, 0, -4.0), 1.5, 42, 5.), (66, (2.0, -29., .8), (.1, 0, -1.6), 0., 45, 5.6), (84, (.15, -15.4, zc+.1), (0, 0, zc), 0., 48, 9.), (96, (0, -11.85, zc), (0, 0, zc), 0., 48, 11.), (99, (0, -11.5, zc), (0, 0, zc), 0., 48, 11.)])
    Cam(cam, lambda f: pc(T_(f)), FR); return each, lambda f: dict(bloom=.10, vig=.18*(1-ramp(T_(f), 80, 94)), contrast=1.06, ev=.35*(1-ramp(T_(f), 80, 94)))

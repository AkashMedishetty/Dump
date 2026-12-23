"""The hall of "First paper.": a wall of light eight metres wide, a stage with a lectern, rows of folding seats, people as soft dark shapes from behind. 1 unit = 1 cm. The lens looks along +y to the stage."""
from ten.firstpaper.things import *
from room.night import chords, shaft
YSTG, YLED, ZD, WL, HL = 1000., 1330., 70., 800., 600.; ZL = ZD+60.; LX_, LY_ = 255., YSTG+75.          # stage edge, wall, stage height, wall size and foot; lectern
PW, PH_ = 960, 720; B0, W1 = np.array([.0546, .097, .9623], np.float32), np.array([1.35, 1.35, 1.35], np.float32)
def F_(n, s): return ImageFont.truetype(TTF % n, int(s))
@functools.lru_cache(8)
def title(wide=1., blur=0.):
    """The title slide as light (0 blue, 1 white). wide: the letters pulled apart, as with a wrong setting."""
    S = 2; im = Image.new('L', (PW*S, PH_*S), 0); d = ImageDraw.Draw(im); X = 'ExpandedExtraBold'; d.text((62*S, 268*S), 'Sleep and', 255, font=F_(X, 130*S), anchor='ls'); d.text((62*S, 402*S), 'recovery:', 255, font=F_(X, 130*S), anchor='ls'); d.text((64*S, 492*S), '48 patients', 255, font=F_('ExpandedMedium', 62*S), anchor='ls'); d.rectangle([64*S, 548*S, 360*S, 553*S], fill=255); d.text((64*S, 616*S), 'Dr. Keerthi', 255, font=F_('ExpandedSemiBold', 42*S), anchor='ls')
    if abs(wide-1) > 1e-3: w = int(PW*S*wide); im = im.resize((w, PH_*S), Image.BICUBIC).crop((int(62*S*(wide-1)*.82), 0, int(62*S*(wide-1)*.82)+PW*S, PH_*S))
    a = np.asarray(im.resize((PW, PH_), Image.BOX), np.float32)/255; return cv2_blur(a, blur) if blur > .2 else a
def cv2_blur(a, s): import cv2; return cv2.GaussianBlur(a, (0, 0), s)
@functools.lru_cache(4)
def chart():
    """The next slide: a calm curve that goes up night by night."""
    S = 2; im = Image.new('L', (PW*S, PH_*S), 0); d = ImageDraw.Draw(im); d.text((62*S, 166*S), 'Better sleep,', 255, font=F_('ExpandedExtraBold', 86*S), anchor='ls'); d.text((62*S, 262*S), 'better healing.', 255, font=F_('ExpandedExtraBold', 86*S), anchor='ls'); g = np.random.default_rng(3)
    for i in range(12): h = (44+232*smooth(i/11.)+g.uniform(-12, 12))*S; x = (66+i*70)*S; d.rounded_rectangle([x, 632*S-h, x+48*S, 632*S], 9*S, fill=255 if i > 7 else 140)
    d.rectangle([62*S, 644*S, 890*S, 648*S], fill=200); return np.asarray(im.resize((PW, PH_), Image.BOX), np.float32)/255
@functools.lru_cache(4)
def thanks(): S = 2; im = Image.new('L', (PW*S, PH_*S), 0); d = ImageDraw.Draw(im); d.text((480*S, 404*S), 'Thank you.', 255, font=F_('ExpandedExtraBold', 138*S), anchor='ms'); return np.asarray(im.resize((PW, PH_), Image.BOX), np.float32)/255
def led_wall(FR, show, k=1.):
    """The wall; show(f) -> picture (0..1). Returns the function that has to be called before every frame."""
    im = bpy.data.images.new('led', PW, PH_, alpha=False, float_buffer=True, is_data=True); m = bpy.data.materials.new('f-led'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K_ = nt.nodes.new, nt.links.new; tx = N('ShaderNodeTexImage'); tx.image = im; e = N('ShaderNodeEmission'); o = N('ShaderNodeOutputMaterial'); K_(tx.outputs[0], e.inputs[0]); K_(e.outputs[0], o.inputs[0]); e.inputs[1].default_value = k; w = mesh_obj('led', [(-WL/2, YLED, ZL), (WL/2, YLED, ZL), (WL/2, YLED, ZL+HL), (-WL/2, YLED, ZL+HL)], [(0, 1, 2, 3)], m, False); uvs(w, np.array([(0, 0), (1, 0), (1, 1), (0, 1)], float)); w.visible_diffuse = False
    rbox('frame', WL+14, 9, HL+14, 1., principled('f-ledf', '#05060F', rough=.5), loc=(0, YLED+6, ZL+HL/2))
    def each(f): a = np.asarray(show(f))[::-1, :, None]; q = np.ones((PH_, PW, 4), np.float32); q[..., :3] = B0*(1-a)+W1*a; im.pixels.foreach_set(q.ravel()); im.update()
    return each
def drape(y=YLED+40, k=1., w=1300., h=900.):
    """Behind the wall a curtain, lit from below in blue: pleats of light that fade towards the top."""
    m = bpy.data.materials.new('f-drape'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K_ = nt.nodes.new, nt.links.new; u = N('ShaderNodeSeparateXYZ'); K_(N('ShaderNodeTexCoord').outputs['Object'], u.inputs[0])
    def M(op, a, b=None): q = N('ShaderNodeMath'); q.operation = op; [K_(v, q.inputs[i]) if hasattr(v, 'links') else setattr(q.inputs[i], 'default_value', v) for i, v in enumerate((a, b)) if v is not None]; return q.outputs[0]
    up = M('EXPONENT', M('MULTIPLY', u.outputs[2], -1/230.)); pl = M('ADD', .62, M('MULTIPLY', .38, M('SINE', M('ADD', M('MULTIPLY', u.outputs[0], .21), M('MULTIPLY', 1.3, M('SINE', M('MULTIPLY', u.outputs[0], .043))))))); lamp = M('ADD', .55, M('MULTIPLY', .45, M('COSINE', M('MULTIPLY', u.outputs[0], 2*math.pi/190.)))); e = N('ShaderNodeEmission'); e.inputs[0].default_value = (*lin('#1F55F0'), 1); K_(M('ADD', M('MULTIPLY', M('MULTIPLY', up, pl), M('MULTIPLY', lamp, .95*k)), .018), e.inputs[1]); o = N('ShaderNodeOutputMaterial'); K_(e.outputs[0], o.inputs[0]); d = mesh_obj('drape', [(-w, y, 0), (w, y, 0), (w, y, h), (-w, y, h)], [(0, 1, 2, 3)], m, False); d.visible_diffuse = False; return d
def stage(FR, level=1., lit=True):
    """Deck, lectern with its laptop, truss with a few lamps, two warm beams on the lectern."""
    dk = principled('f-deck', '#0B1C7C', rough=.12, coat=.7, coat_rough=.05); rbox('deck', 1500, YLED-YSTG+90, ZD, 1., dk, loc=(0, (YSTG+YLED+90)/2, ZD/2)); em = emission('f-edge', '#2F6BFF', 7.); rbox('edge', 1500, 1.2, 2.4, .3, em, loc=(0, YSTG-.6, ZD-5)); mesh_obj('floor', [(-2500, -1800, 0), (2500, -1800, 0), (2500, 1600, 0), (-2500, 1600, 0)], [(0, 1, 2, 3)], principled('f-floor', '#0A1448', rough=.28, spec=.5), False); drape()
    o = oak('f-oak2', '#B98F62', '#83603C', 2, .42); L = empty('lectern', (LX_, LY_, ZD)); rbox('post', 34, 26, 104, 1.2, o, loc=(0, 0, 52), parent=L); t = rbox('top', 64, 46, 4, .8, o, loc=(0, 0, 108), parent=L); t.rotation_euler = (math.radians(10), 0, 0); al = anodised('f-lap', '#B9C2D6', rough=.36, wear=.10, scale=.6, metal=1., streak=(1, 1, 1), bump=.02); s = rbox('lid', 33, 1., 21, .4, al, loc=(0, 12, 122), parent=L); s.rotation_euler = (math.radians(14), 0, 0); mk = principled('f-lmark', '#FFFFFF', rough=.5, emit=.6)
    tr = chords((-900, YLED-90, 700), (900, YLED-90, 700), 34, 2.6, 1.2, 36)+chords((-900, 640, 760), (900, 640, 760), 34, 2.6, 1.2, 36); merged('truss', tr, [alu('f-truss', '#C9CFDC', .28, 2, .5)])
    for i, (x, y, z, tx_, ty) in enumerate(((60, 640, 742, LX_, LY_), (470, 640, 742, LX_, LY_))): k = shaft((x, y, z), (tx_, ty, ZD+60), 6, 44, 'f-shaft%d' % i, '#FFDDAA'); k.default_value = .9*level
    for i, x in enumerate((-620, -380, -140, 60, 470, 700)): q = lathe('lens', [(0, 0), (9, 0)], emission('f-lens%d' % i, '#FFE3B8' if i in (3, 4) else '#9DBEFF', 12.), 24); q.location = (x, 634, 736); d = Vector((LX_-x, LY_-634, -640)) if i in (3, 4) else Vector((x*.1, -500, -500)); q.rotation_mode = 'QUATERNION'; q.rotation_quaternion = d.to_track_quat('-Z', 'Y')
    w = area('warm', (120, 640, 740), (LX_, LY_, ZD+90), 40, 9e5*level, '#FFD3A0', spread=24); w.visible_glossy = False; g = area('wallglow', (0, YLED-20, ZL+HL/2), (0, 200, 60), WL, 2.6e6*level, '#4F86FF', HL); g.visible_glossy = False; h = area('hair', (0, -700, 900), (0, 200, 60), 500, 1.3e6*level, '#6F9CFF', 200); h.visible_glossy = False; return L
def seat_parts():
    """One folding seat facing +y, 54 wide: what stands still, and the seat that folds, about its hinge at the origin of its own space (it lies towards +y, its top up)."""
    from phe3d.core import mesh_obj as mo
    def soft(w, d, h, r, n=6): P = np.array(rounded(w, d, r, 6)); V, F = plate(P, h, min(r*.5, h*.45)); return np.asarray(V, float), F
    return soft
HINGE = np.array([0., -4., 43.])
def seat_mesh(cl, wh, leg):
    """Meshes (back, pan) to scatter. Back: upholstered, white shell behind. Pan: blue cushion above, white shell below; it lies along +y from the hinge."""
    b = empty('tmp'); o1 = rbox('b1', 47, 9, 62, 4., cl, 6); V1 = np.array([v.co[:] for v in o1.data.vertices]); a = math.radians(12); R = lambda V: np.c_[V[:, 0], V[:, 1]*math.cos(a)-V[:, 2]*math.sin(a), V[:, 1]*math.sin(a)+V[:, 2]*math.cos(a)]; F1 = [tuple(p.vertices) for p in o1.data.polygons]; o2 = rbox('b2', 49, 3., 66, 1.4, wh, 4); V2 = np.array([v.co[:] for v in o2.data.vertices]); F2 = [tuple(p.vertices) for p in o2.data.polygons]; P = [(R(V1)+[0, -11, 76], F1, 0), (R(V2)+[0, -17.6, 74], F2, 1)]
    lp = [(x, -4.75, y-27) for x, y in rounded(40, 54, 6, 7)]; tq = tube('pipe', lp+[lp[0]], .34, cl, 8, 1); P.append((R(np.array([v.co[:] for v in tq.data.vertices])*[1, -1, 1])+[0, -11, 76], [tuple(p.vertices) for p in tq.data.polygons], 0)); bpy.data.objects.remove(tq)
    for sx in (-1, 1): q = rbox('arm', 4.6, 36, 4., 1.6, leg, 4); P.append((np.array([v.co[:] for v in q.data.vertices])+[sx*27, 6, 63], [tuple(p.vertices) for p in q.data.polygons], 2)); w = rbox('leg', 3.6, 13, 62, 1.2, leg, 3); P.append((np.array([v.co[:] for v in w.data.vertices])+[sx*27, -4, 31], [tuple(p.vertices) for p in w.data.polygons], 2)); bpy.data.objects.remove(q); bpy.data.objects.remove(w)
    m = merged('back', P, [cl, wh, leg]); [bpy.data.objects.remove(o) for o in (o1, o2, b)]; c = rbox('c', 46, 42, 8.5, 3.6, cl, 6); s = rbox('s', 47.5, 43.5, 2.6, 1.2, wh, 4); Q = [(np.array([v.co[:] for v in c.data.vertices])+[0, 22.5, 1.4], [tuple(p.vertices) for p in c.data.polygons], 0), (np.array([v.co[:] for v in s.data.vertices])+[0, 22.5, -3.4], [tuple(p.vertices) for p in s.data.polygons], 1)]; pn = merged('pan', Q, [cl, wh]); [bpy.data.objects.remove(o) for o in (c, s)]; return link_out(m), link_out(pn)
def plush(name='f-plush', hex_='#1C4FE0', light='#7FA6FF'): return cotton(name, hex_, '#1438B0', .35, rough=.8, sheen=.6, tint=light)
def seats_mats(): return plush(), principled('f-shell', '#F4F6FB', rough=.38, coat=.3, coat_rough=.2, spec=.45), principled('f-leg', '#0E1A5A', rough=.45, spec=.5)
def swing(t, amp=1.):
    """0 down, 1 up: the seat's spring throws it up, it knocks at the stop and settles."""
    if t <= 0: return 0.
    T = 4.2; u = t/T; return (u*u if u < 1 else 1-.085*amp*abs(math.sin((t-T)*1.05))*math.exp(-(t-T)/3.2))
def pan_matrix(p, a, turn=0.): return Matrix.Translation(tuple(np.asarray(p)+HINGE)) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Rotation(math.radians(80*a-3), 4, 'X')
def audience(rows, seed=7, skip=(), xs=(-7, 7), y0=0., pitch=92., rake=0.):
    """People from behind, sitting; row 0 is the first one. Nothing but shoulders, hair and a rim of light."""
    from line.crowd import bodies; principled('l-collar', '#31459A', rough=.8); g = np.random.default_rng(seed); me = bodies(((1, 'rest'), (3, 'rest'), (5, 'rest'), (7, 'rest'), (8, 'rest'), (11, 'rest')), ('#1B2B8A', '#2440B4', '#141F66', '#33509F', '#24306E', '#40508E'))
    for r in rows:
        for c in range(*xs):
            x = (c+.5)*56+(28 if r % 2 else 0)
            if (r, c) in skip or g.random() < .04: continue
            o = link(bpy.data.objects.new('p', me[int(g.integers(len(me)))])); o.location = (x+g.normal(0, 3), y0-r*pitch+g.normal(0, 2), -46+rake*r+g.normal(0, 2.5)); o.scale = (100*g.uniform(.95, 1.03),)*3; o.rotation_euler = (0, 0, -math.atan2(x*.5, 1300-(y0-r*pitch))+g.normal(0, .08))
def row_seats(rows, xs=(-8, 8), y0=0., pitch=92., rake=0., skip=()):
    B, Pn = seat_mesh(*seats_mats()); out = {}
    for r in rows:
        for c in range(*xs):
            x = (c+.5)*56+(28 if r % 2 else 0); p = (x, y0-r*pitch, rake*r)
            if (r, c) in skip: continue
            b = link(bpy.data.objects.new('back', B)); b.location = p; q = link(bpy.data.objects.new('pan', Pn)); q.matrix_basis = pan_matrix(p, 0.); out[r, c] = (b, q)
    return out

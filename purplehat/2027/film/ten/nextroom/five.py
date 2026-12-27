"""Five places where somebody is awake at midnight, and thinks of the same person: an auto, the night desk of a hospital, a tea stall, a truck, a train. In each of them the telephone stands at the origin and looks at the lens (towards -y); 1 unit = 1 cm. Close sets: a few true things, one hard light. On autos and trucks "mother's blessing" is painted; that is no invention."""
from ten.nextroom.flat import *
from ten.nextroom import ui
from room.kit import rubber, fresh
def pl(n, h, r=.45, c=.2): return principled('v-'+n, h, rough=r, coat=c, coat_rough=.12)
def spot(R, loc, at, energy, hex_, r=2., name='key'):
    l = bpy.data.lights.new(name, 'POINT'); l.color = lin(hex_); l.energy = energy; l.shadow_soft_size = r; o = bpy.data.objects.new(name, l); bpy.context.collection.objects.link(o); o.parent = R; o.location = loc; o.visible_camera = False; return o
def slide(o, FR, fn): bake(o, FR, [Matrix.Translation(tuple(fn(f))) for f in FR]); return o
def ground(R, z, hex_='#0C0F17', y0=60, y1=9000, x=3000, rough=.45): m = pl('road%d' % abs(z), hex_, rough, .3); mesh_obj('road', [(-x, y0, z), (x, y0, z), (x, y1, z), (-x, y1, z)], [(0, 1, 2, 3)], m, False, R)
def dots_(R, P, r, hex_, k, name='dots'): return merged(name, [(*ball_part(tuple(p), rr, (1, 1, 1), 6, 10), 0) for p, rr in zip(P, np.broadcast_to(r, (len(P),)))], [emission('v-em'+hex_[1:]+str(int(k)), hex_, k)], True, R)
def painted(name, words, font, w, h, back, front, size, line=None):
    """A sign painter's work as a picture."""
    from PIL import Image, ImageDraw
    p = CACHE+'sign-%s.png' % name
    if not os.path.exists(p):
        im = Image.new('RGB', (w, h), back); d = ImageDraw.Draw(im); f = ui.script(font, size, 800) if font else ui.F('ExpandedExtraBold', size)
        if line: d.rounded_rectangle((14, 14, w-14, h-14), 26, outline=line, width=9)
        d.text((w/2+5, h/2+7), words, fill='#00000055' if False else tuple(int(c*.55) for c in Image.new('RGB', (1, 1), back).getpixel((0, 0))), font=f, anchor='mm'); d.text((w/2, h/2), words, fill=front, font=f, anchor='mm'); im.save(p)
    return p
def sign(R, pic, w, h, loc, rot=(90, 0, 0), k=0., rough=.45):
    o = mesh_obj('sign', [(-w/2, -h/2, 0), (w/2, -h/2, 0), (w/2, h/2, 0), (-w/2, h/2, 0)], [(0, 1, 2, 3)], None, False, R); m, kk = fresh('v-sg-'+os.path.basename(pic)[:-4], '#FFFFFF', rough=rough, spec=.4, coat=.3)
    if kk: b, N, K_ = kk[:3]; t = N('ShaderNodeTexImage'); t.image = bpy.data.images.load(pic); K_(N('ShaderNodeUVMap').outputs[0], t.inputs[0]); K_(t.outputs[0], b.inputs['Base Color']); K_(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = k
    o.data.materials.append(m); uvs(o, [(0, 0), (1, 0), (1, 1), (0, 1)]); o.location = loc; o.rotation_euler = tuple(math.radians(v) for v in rot); return o
def marigolds(R, a, b, sag, n=30, r=1.55, seed=1):
    """A string of marigolds: every flower is a ball of many small petals."""
    g = np.random.default_rng(seed); a, b = np.array(a, float), np.array(b, float); parts = [[], []]
    for i in range(n):
        u = i/(n-1); c = a+(b-a)*u-np.array([0, 0, sag*4*u*(1-u)]); m = 80; k = np.arange(m)+.5; z = 1-2*k/m; o = math.pi*(1+5**.5)*k; D = np.stack([np.sqrt(1-z*z)*np.cos(o), np.sqrt(1-z*z)*np.sin(o), z*.82], -1); rr = r*g.uniform(.85, 1.1)
        for d in D:
            d = d+g.normal(0, .12, 3); d /= np.linalg.norm(d); s = np.cross(d, (0, 0, 1.) if abs(d[2]) < .9 else (1., 0, 0)); s /= np.linalg.norm(s); q = np.cross(d, s); e = rr*.30; p = c+d*rr*.62; parts[i % 2].append(([p-s*e*.5, p+s*e*.5, p+d*rr*.38+s*e*.95+q*e*.5, p+d*rr*.46+q*e*.15, p+d*rr*.38-s*e*.95+q*e*.5], [(0, 1, 2, 3, 4)], 0))
    for q, h in zip(parts, ('#F07C00', '#FFBE0A')): merged('marigold', q, [principled('v-mg'+h[1:], h, rough=.7, spec=.2, sss=.2, sss_radius=(1., .4, .1))], False, R)
SEG = {'0': 'abcdef', '1': 'bc', '2': 'abdeg', '3': 'abcdg', '4': 'bcfg', '5': 'acdfg', '6': 'acdefg', '7': 'abc', '8': 'abcdefg', '9': 'abcdfg'}
def digits(R, s, h, mat, loc):
    """Figures of seven bars, as in every meter. loc: lower left corner; they look towards -y."""
    x, y, z = loc; w = h*.54; t = h*.135; g = h*.03; P = []
    def bar(x0, z0, x1, z1): d = np.array([x1-x0, z1-z0], float); l = np.hypot(*d); d /= l; q = np.array([-d[1], d[0]])*t/2; a, b = np.array([x0, z0])+d*g, np.array([x1, z1])-d*g; L = [a, a+d*t/2+q, b-d*t/2+q, b, b-d*t/2-q, a+d*t/2-q]; P.append(([(u, y, v) for u, v in L], [(0, 1, 2, 3, 4, 5)], 0))
    for c in s:
        if c == '.': P.append(([(x-t*.3, y, z-t/2), (x+t*.7, y, z-t/2), (x+t*.7, y, z+t/2), (x-t*.3, y, z+t/2)], [(0, 1, 2, 3)], 0)); x += t*1.3; continue
        E = dict(a=(0, h, w, h), b=(w, h, w, h/2), c=(w, h/2, w, 0), d=(0, 0, w, 0), e=(0, h/2, 0, 0), f=(0, h, 0, h/2), g=(0, h/2, w, h/2)); [bar(x+E[k][0]+.10*(E[k][1]-h/2), z+E[k][1], x+E[k][2]+.10*(E[k][3]-h/2), z+E[k][3]) for k in SEG[c]]; x += w+h*.30
    return merged('digits', P, [mat], False, R)
def auto(R, FR, T_):
    yel, blk, ch = pl('yel', '#F4B400', .30, .7), rubber('v-rub'), steel('v-chrome', .10); rbox('dash', 70, 12, 20, 3., yel, loc=(0, 24, -20), parent=R); rbox('pad', 70, 15, 2.6, 1.2, blk, loc=(0, 22, -9.4), parent=R); tube('bar', bez((-36, 10, -4), (-20, 9, -9), (-8, 8, -11.4), (8, 8, -11.4), (20, 9, -9), (36, 10, -4)), 1.25, ch, 24, 6, R); rbox('clamp', 10, 5, 3, 1., blk, loc=(0, 5, -10.4), parent=R); [rbox('jaw', 1.1, 2.4, 3.6, .4, blk, loc=(s*4.2, .6, z), parent=R) for s in (-1, 1) for z in (-4.5, 3.5)]
    rbox('meter', 11, 7, 8, .9, pl('met', '#15181F', .4), loc=(-9.6, 17, 6.5), parent=R); red = emission('v-red', '#FF2B18', 9.); digits(R, '43.00', 3.1, red, (-13.9, 13.42, 6.2)); text('FARE', 1.5, emission('v-wh', '#DDE6FF', 1.2), (-12.6, 13.4, 9.1), (math.pi/2, 0, 0), 'AnekLatin-SemiBold', 0., 'CENTER', R); turned('key', [(0, 0), (1.5, 0), (1.6, .8), (0, .9)], ch, 40, 1, parent=R).location = (9, 15.6, -8)
    tube('rim', [(-60, 36, 26.5), (60, 36, 26.5)], 1.2, blk, 16, 4, R); sign(R, painted('auto', 'అమ్మ దీవెన', 'anek-telugu', 1600, 330, '#F4B400', '#B3140F', 210, '#1B2A66'), 52, 10.8, (0, 34.5, 32.6), k=.02); marigolds(R, (-24, 33, 26), (24, 33, 26), 5.5, 34)
    ground(R, -120); mv_ = empty('street', (0, 0, 0), R); P = [(s*620, 900+1500*i+(700 if s > 0 else 0), 560) for i in range(7) for s in (-1, 1)]; dots_(mv_, P, 17., '#FFD8A0', 60.); g = np.random.default_rng(5); cols = ('#FFE2B0', '#CFE0FF', '#FFFFFF', '#5C8CFF', '#FFB860')
    for s in (-1, 1):
        y = 700.
        while y < 8000: w = g.uniform(180, 420); h = g.uniform(110, 230); mesh_obj('shop', [(s*760, y, -40), (s*760, y+w, -40), (s*760, y+w, -40+h), (s*760, y, -40+h)], [(0, 1, 2, 3)], emission('v-shop%d' % g.integers(5), cols[int(g.integers(5))], 1.6), False, mv_); mesh_obj('board', [(s*750, y+20, 20+h), (s*750, y+w-20, 20+h), (s*750, y+w-20, 75+h), (s*750, y+20, 75+h)], [(0, 1, 2, 3)], emission('v-brd%d' % g.integers(4), ('#FF5A3C', '#2F6BFF', '#FFD060', '#EAF1FF')[int(g.integers(4))], 5.), False, mv_); y += w+g.uniform(30, 300)
    slide(mv_, FR, lambda f: (0, -42.*T_(f), 0)); k = spot(R, (0, 0, 0), None, 1900000, '#FFEBCF', 3.); slide(k, FR, lambda f: (74, 96-24*((T_(f)+4) % 14), 150)); spot(R, (-48, -52, 44), None, 60000, '#8FB0FF', 2.)
def ecg():
    from PIL import Image, ImageDraw
    p = CACHE+'ecg.png'
    if not os.path.exists(p):
        S = 2; im = Image.new('RGB', (900*S, 680*S), '#04070C'); d = ImageDraw.Draw(im); beat = [(0, 0), (.30, 0), (.36, .10), (.42, 0), (.47, -.08), (.50, 1.), (.54, -.28), (.58, 0), (.70, .20), (.80, 0), (1., 0)]
        for y, h, c, n in ((150, 105, '#35F07A', 3), (340, 60, '#49B6FF', 3), (520, 44, '#FFD34A', 2)): L = [((k+u)*(640/n)*S, (y-v*h)*S) for k in range(n) for u, v in (beat if n == 3 and h > 80 else [(i/20, .5+.5*math.sin(i/20*2*math.pi-1.5)) for i in range(21)])]; d.line(L, fill=c, width=5*S, joint='curve')
        for y, s, c in ((150, '72', '#35F07A'), (340, '98', '#49B6FF'), (520, '16', '#FFD34A')): d.text((770*S, y*S), s, fill=c, font=ui.F('ExpandedSemiBold', 120*S), anchor='mm')
        im.save(p)
    return p
def hospital(R, FR, T_):
    box(-90, 90, -22, 62, -10.6, -8.4, pl('lam', '#C9D3CF', .35), 'desk').parent = R; w = plaster('v-hw', '#B9CDD0'); o = mesh_obj('wall', [(-200, 96, -60), (200, 96, -60), (200, 96, 160), (-200, 96, 160)], [(0, 1, 2, 3)], w, False, R); box(-200, 200, 95, 96, 12, 14, pl('rail', '#5E7F8C'), 'rail').parent = R; ck = empty('clock', (17, 94, 44), R); ck.rotation_euler = (math.pi/2, 0, 0); turned('case', [(0, 0), (11.6, 0), (12.6, .6), (12.8, 2.4), (12.2, 3.), (11.4, 2.4), (11.3, 1.2), (0, 1.2)], pl('ckc', '#23304E', .35), 96, 1, parent=ck); turned('dial', [(0, 1.3), (11.2, 1.3)], pl('ckd', '#F4F6F8', .6), 64, 1, parent=ck); kb = pl('ckh', '#11151F'); [rbox('tick', .5, 1.6, .1, .04, kb, loc=(9.6*math.sin(a), 9.6*math.cos(a), 1.45), parent=ck).__setattr__('rotation_euler', (0, 0, -a)) for a in np.arange(12)*math.pi/6]; rbox('h', .9, 6.4, .14, .05, kb, loc=(0, 3., 1.7), parent=ck); rbox('m', .6, 9.4, .14, .05, kb, loc=(0, 4.4, 1.95), parent=ck)
    g = np.random.default_rng(3); z = -8.4
    for i, h in enumerate(('#D8B98A', '#E9A7A0', '#8FB3D9', '#D8B98A', '#A9C79B', '#D8B98A')): t = g.uniform(1.2, 2.2); r_ = empty('file', (-9.5+g.normal(0, .8), 17+g.normal(0, .8), z+t/2), R); r_.rotation_euler = (0, 0, g.normal(0, .06)); rbox('pages', 21, 28, t-.3, .1, pl('pap', '#EFEBDD', .9, 0), loc=(.4, 0, 0), parent=r_); [rbox('cover', 23, 30, .18, .08, pl('fl'+h[1:], h, .7, 0), loc=(0, 0, s*(t/2-.1)), parent=r_) for s in (-1, 1)]; z += t
    m_ = empty('mon', (12.5, 40, 7), R); rbox('bez', 32, 7, 25, 1.4, pl('mon', '#DCE2E6', .4), loc=(0, 0, 0), parent=m_); sign(m_, ecg(), 28, 21.2, (0, -3.62, .6), k=1.6, rough=.2); rbox('foot', 14, 10, 4, .8, pl('mon', '#DCE2E6'), loc=(0, 0, -14), parent=m_)
    bl = pl('steth', '#1C3FB4', .38, .3); tube('steth', bez((22, 26, -7.9), (15, 12, -7.9), (7.5, 6, -7.9), (9, -6, -7.9), (17, -5, -7.9), (12.5, 1.5, -7.6), (8.2, -1.4, -7.7), n=16), .52, bl, 16, 4, R); c = turned('chest', [(0, 0), (2.2, 0), (2.5, .3), (2.5, .9), (1.6, 1.3), (.8, 1.5), (.7, 2.4), (0, 2.5)], steel('v-chrome', .10), 64, 2, parent=R); c.location = (7.6, -2.2, -8.4); tube('pen', [(-12, -7, -7.9), (-4.5, -9.5, -7.9)], .42, pl('pen', '#1B49C8'), 16, 4, R); bt = principled('v-san', '#BFE4FF', rough=.05, trans=.85, ior=1.4); turned('san', [(0, 0), (3., 0), (3.2, .4), (3.2, 11), (2.6, 12.6), (1.2, 13.2), (1.2, 14.2), (0, 14.2)], bt, 64, 1, parent=R).location = (-15, 2, -8.4); turned('pump', [(0, 14.2), (1.5, 14.2), (1.5, 15.6), (.5, 15.8), (.5, 17.5), (1.3, 17.7), (1.3, 18.4), (0, 18.4)], pl('pump', '#F2F5F8'), 40, 1, parent=R).location = (-15, 2, -8.4)
    spot(R, (-46, -16, 58), None, 330000, '#F2F7FF', 2.2)
def sachets():
    """Strips of small sachets as they hang in every tea stall: four invented kinds, with their crimped edges and highlights."""
    from PIL import Image, ImageDraw, ImageFilter
    p = CACHE+'sachets.png'
    if not os.path.exists(p):
        W_, H_ = 1200, 1740; im = Image.new('RGB', (W_, H_), '#10131C'); d = ImageDraw.Draw(im)
        for c, (a, b, ink, w) in enumerate((('#1C4FC4', '#EAF1FF', '#1C4FC4', 'ELAICHI'), ('#B4181D', '#FFD84A', '#B4181D', 'MASALA'), ('#E8ECF2', '#1D7F48', '#FFFFFF', 'SAUNF'), ('#0F2F80', '#F2C230', '#0F2F80', 'KADAK'))):
            for r_ in range(5):
                x, y = c*300, r_*348; d.rectangle((x+4, y+4, x+296, y+344), fill=a); [d.line((x+8+k*9, y+6, x+8+k*9, y+34), fill='#C9D2E4', width=3) for k in range(32)]; [d.line((x+8+k*9, y+314, x+8+k*9, y+342), fill='#C9D2E4', width=3) for k in range(32)]; d.ellipse((x+28, y+74, x+272, y+250), fill=b); d.text((x+150, y+162), w, fill=ink, font=ui.F('ExpandedExtraBold', 44), anchor='mm'); d.text((x+150, y+284), 'Rs 5', fill=b, font=ui.F('ExpandedSemiBold', 38), anchor='mm'); d.polygon([(x+30, y+40), (x+78, y+40), (x+46, y+310), (x+18, y+310)], fill=tuple(min(255, v+46) for v in im.getpixel((x+12, y+60))))
        im.save(p)
    return p
def tea(R, FR, T_):
    box(-80, 80, -24, 48, -10.4, -8.4, steel('v-sheet', .30, '#B9BEC6', False), 'top').parent = R; mesh_obj('wall', [(-200, 78, -60), (200, 78, -60), (200, 78, 160), (-200, 78, 160)], [(0, 1, 2, 3)], plaster('v-tw', '#2C63B8'), False, R); sign(R, painted('tea', 'चाय ₹10', 'anek-devanagari', 1300, 460, '#2C63B8', '#FFF3D0', 330), 40, 14, (-4, 77.4, 43), k=.0, rough=.9)
    gl = principled('v-glass', '#FFFFFF', rough=.02, trans=1., ior=1.45); ti = principled('v-tea', '#B8692C', rough=.25, spec=.4, coat=.5, sss=.35, sss_radius=(1., .5, .2), emit=.05, emit_hex='#C87430'); lid, bis = pl('lid', '#C8201C', .3), pl('bis', '#C98C46', .85, 0); st = steel('v-chrome', .10)
    def chai(x, y): q = empty('chai', (x, y, -8.4), R); turned('g', [(0, 0), (2.1, 0), (2.25, .25), (2.9, 7.4), (2.95, 7.6), (2.75, 7.6), (2.1, .9), (0, .8)], gl, 48, 1, parent=q); turned('t', [(0, .85), (2.05, .9), (2.62, 6.3), (2.5, 6.42), (0, 6.42)], ti, 48, 1, parent=q)
    [chai(x, y) for x, y in ((-8.4, 1.5), (-11.6, 8.2), (-6.6, 9.6))]; wr = empty('carrier', (11.5, 13, -8.4), R); [chai(11.5+dx, 13+dy) for dx in (-3.6, 3.6) for dy in (-6.6, 0, 6.6)]; [tube('w', [(a*7.3, b*10.4, z), (-a*7.3 if c else a*7.3, b*10.4 if c else -b*10.4, z)], .2, st, 10, 3, wr) for z in (.3, 4.6) for a, b, c in ((1, 1, 1), (1, -1, 1), (1, 1, 0), (-1, 1, 0))]; tube('hd', bez((0, -10.4, 4.6), (0, -8, 13), (0, 0, 17), (0, 8, 13), (0, 10.4, 4.6), n=12), .28, st, 12, 3, wr)
    for x in (-17.5, 17): j = empty('jar', (x, 34, -8.4), R); turned('jar', [(0, 0), (6.3, 0), (6.8, .5), (6.8, 17), (5.6, 19), (5.6, 20), (5.35, 20), (5.35, 18.8), (6.5, 16.8), (6.5, .8), (0, .7)], gl, 72, 1, parent=j); turned('lid', [(0, 22.6), (5.6, 22.4), (6.2, 21.8), (6.2, 19.4), (5.7, 19.3)], lid, 72, 1, parent=j); g = np.random.default_rng(int(x)+40); [turned('b', [(0, 0), (2.5, 0), (2.75, .3), (2.5, .7), (0, .75)], bis, 32, 1, parent=j).__setattr__('matrix_basis', Matrix.Translation((3.2*math.cos(a+i*.4), 3.2*math.sin(a+i*.4), 1+.95*i)) @ Matrix.Rotation(g.normal(0, .12), 4, 'X')) for i in range(13) for a in (0, 2.1, 4.2)]
    k = empty('kettle', (-1, 52, -8.4), R); al = steel('v-alu', .28, '#C6C9CE'); turned('body', [(0, 0), (12, 0), (13.6, 1.2), (14.2, 6), (12.6, 14), (8, 19), (6.6, 20), (6.6, 21), (0, 21)], al, 96, 2, parent=k); turned('kl', [(7, 21), (6.4, 22.4), (2, 24), (1.2, 24.6), (1.6, 26), (0, 26.6)], al, 72, 1, parent=k); tube('ks', bez((12, 0, 7), (18, 0, 11), (20, 0, 19), (23, 0, 22), n=8), 1.8, al, 24, 2, k); tube('kh', bez((-8, 0, 18), (-12, 0, 32), (0, 0, 37), (12, 0, 32), (8, 0, 18), n=10), .7, al, 14, 3, k)
    pic = sachets()
    for i, x in enumerate(np.arange(-26, 28, 5.2)): sign(R, pic, 4.7, 27.2, (x+.25*math.sin(i*2.1), 38+.5*math.sin(i*1.7), 24.5+1.2*math.sin(i*3.3)), (90, 1.2*math.sin(i*2.7), 0), rough=.16); q = bpy.context.collection.objects[-1]; u = [(c+(i*3) % 4)/4. for c in (0, 1, 1, 0)]; l = q.data.uv_layers[0].data; idx = [lp.vertex_index for lp in q.data.loops]; l.foreach_set('uv', np.array([(u[k], (0, 0, 1, 1)[k]) for k in idx], np.float32).ravel())
    tube('wire', [(7.5, 22, 60), (7.5, 22, 27)], .22, rubber('v-rub'), 10, 2, R); b = turned('bulb', [(0, -3.4), (1.6, -3.), (2.8, -1.), (2.9, .6), (2.0, 2.8), (1.3, 4.4), (1.3, 6.), (0, 6.2)], emission('v-bulb', '#FFE2B8', 40.), 48, 2, parent=R); b.location = (7.5, 22, 22.5); b.visible_shadow = False; spot(R, (7.5, 22, 22.5), None, 52000, '#FFDDB0', 1.6); spot(R, (-60, -50, 70), None, 170000, '#DCE8FF', 2.)
def truckart():
    from PIL import Image, ImageDraw
    p = CACHE+'truckart.png'
    if not os.path.exists(p):
        w, h = 2400, 520; im = Image.new('RGB', (w, h), '#B3161A'); d = ImageDraw.Draw(im); d.rectangle((0, 0, w, 54), fill='#F5C518'); d.rectangle((0, h-54, w, h), fill='#F5C518')
        for i in range(0, w, 60): d.polygon([(i, 54), (i+30, 14), (i+60, 54)], fill='#1546C8'); d.polygon([(i, h-54), (i+30, h-14), (i+60, h-54)], fill='#1546C8')
        for k, cx in enumerate(range(200, w, 400)):
            for r, c, n in ((150, '#F5C518', 12), (118, '#FFFFFF', 12), (92, '#1546C8', 8), (58, '#F5C518', 8)):
                for a in np.arange(n)*2*math.pi/n+(.13 if n == 8 else 0): x, y = cx+r*.62*math.cos(a), h/2+r*.62*math.sin(a); q = r*.36; d.ellipse((x-q, y-q, x+q, y+q), fill=c)
            d.ellipse((cx-26, h/2-26, cx+26, h/2+26), fill='#B3161A'); [d.polygon([(cx+200+s*34, h/2), (cx+200, h/2-90), (cx+200-s*34, h/2), (cx+200, h/2+90)], fill='#17A05A') for s in (1,)]
        im.save(p)
    return p
def truck(R, FR, T_):
    blk, ch = rubber('v-rub'), steel('v-chrome', .10); rbox('dash', 140, 26, 17, 3., pl('td', '#6E1013', .4), loc=(0, 37, -17.4), parent=R); sign(R, truckart(), 64, 13.9, (0, 23.9, -17.6), k=.02); rbox('shelf', 140, 30, 1.6, .7, pl('tds', '#14161C', .5), loc=(0, 38, -8.2), parent=R); rbox('hold', 9, 4, 2.2, .8, blk, loc=(0, 3.6, -8.2), parent=R); tube('arm', bez((0, 4, -8.5), (0, 12, -9), (0, 24, -7.6), n=8), .8, blk, 14, 3, R)
    w = empty('wheel', (0, 13, -21), R); w.rotation_euler = (math.radians(58), 0, 0); a = np.linspace(0, 2*math.pi, 121); tube('ring', [(25*math.cos(q), 25*math.sin(q), 0) for q in a], 1.35, blk, 24, 3, w); [tube('spoke', bez((25*math.cos(q), 25*math.sin(q), 0), (12*math.cos(q), 12*math.sin(q), -2.5), (4*math.cos(q), 4*math.sin(q), -3.), n=8), .8, ch, 16, 3, w) for q in (math.pi/2+.0, math.pi*7/6, math.pi*11/6)]; turned('horn', [(0, -1.2), (4.4, -1.4), (5.4, -2.4), (5.4, -4), (0, -4)], pl('horn', '#14161C', .3), 64, 1, parent=w)
    tube('top', [(-80, 52, 38), (80, 52, 38)], 1.6, blk, 16, 4, R); sign(R, painted('truck', 'ਮਾਂ ਦਾ ਅਸ਼ੀਰਵਾਦ', 'anek-gurmukhi', 1800, 300, '#1546C8', '#FFE9A8', 210, '#F5C518'), 58, 9.7, (0, 50, 44.6), k=.03); g = np.random.default_rng(2); cl = [principled('v-ts%d' % i, h, rough=.8, sheen=.4) for i, h in enumerate(('#E0201B', '#FFC20A', '#1FA055', '#2F6BFF'))]
    for i, x in enumerate(np.arange(-34, 35, 2.6)): m = cl[i % 4]; turned('knot', [(0, 1.2), (.7, 1.), (.9, .2), (.6, -.6), (0, -.7)], m, 20, 1, parent=R).location = (x, 49.5, 35.2); merged('fringe', [(*tube_part((x+g.normal(0, .3), 49.5+g.normal(0, .3), 34.8), (x+g.normal(0, .75), 49.5+g.normal(0, .6), 28.8+g.normal(0, .5)), .11, 5), 0) for _ in range(16)], [m], True, R)
    n = empty('nimbu', (-9.8, 30, 33), R); tube('thr', [(0, 0, 4), (0, 0, -19)], .10, blk, 8, 2, n); lm = turned('lemon', [(0, 2.9), (.5, 2.5), (1.9, 1.5), (2.3, 0), (1.9, -1.5), (.5, -2.5), (0, -2.8)], principled('v-lem', '#F6D21C', rough=.4, coat=.3), 48, 2, parent=n); lm.location = (0, 0, -19.5); gr = principled('v-chl', '#2E8B2B', rough=.25, coat=.6); [tube('chilli', bez((0, 0, z), (s*1.8, .4, z-.4), (s*3.8, .2, z-1.8), (s*5.2, 0, z-4.2), n=8), .48, gr, 14, 4, n) for z, s in ((-15.2, 1), (-14, -1), (-12.2, 1), (-11, -1), (-9.2, 1), (-8, -1))]
    ground(R, -230, '#0B0D13', 90, 30000, 9000); mv_ = empty('road', (0, 0, 0), R); lp = emission('v-line', '#E9EEF7', .8); [mesh_obj('dash_', [(-12, y, -229), (12, y, -229), (12, y+320, -229), (-12, y+320, -229)], [(0, 1, 2, 3)], lp, False, mv_) for y in range(0, 24000, 900)]; slide(mv_, FR, lambda f: (150, -(95.*T_(f)) % 900-900, 0)); cat = empty('cat', (0, 0, 0), R); dots_(cat, [(s, y, -160) for y in range(1200, 26000, 700) for s in (-520, 640)], 5., '#FFB43C', 14.); slide(cat, FR, lambda f: (0, -(95.*T_(f)) % 700, 0))
    hd = empty('car', (0, 0, 0), R); dots_(hd, [(-62, 0, 0), (62, 0, 0)], 13., '#F4F8FF', 160.); slide(hd, FR, lambda f: (-330, 5200-330*((T_(f)-34) % 14), -130)); k = spot(R, (0, 0, 0), None, 2600000, '#F4F7FF', 3.); slide(k, FR, lambda f: (-150+14*((T_(f)-34) % 14), 250-16*((T_(f)-34) % 14), 60)); spot(R, (58, -52, 62), None, 260000, '#FFE2BC', 2.)
def train(R, FR, T_):
    cr = pl('cream', '#D9CDB0', .45); bl = pl('rex', '#1F49B8', .38, .3); st = steel('v-bars', .22, '#C3C8D0', False)
    for x0, x1, z0, z1 in ((-120, -24, -60, 120), (24, 120, -60, 120), (-24, 24, -60, -4), (-24, 24, 34, 120)): o = box(x0, x1, 34, 37, z0, z1, cr, 'panel'); o.parent = R
    for x0, x1, z0, z1 in ((-25.5, -23.5, -5, 35), (23.5, 25.5, -5, 35), (-25.5, 25.5, -5.5, -3.5), (-25.5, 25.5, 33.5, 35.5)): o = box(x0, x1, 32.6, 34.4, z0, z1, st, 'fr'); o.parent = R
    [tube('bar', [(-24.5, 35.4, z), (24.5, 35.4, z)], .75, st, 18, 3, R) for z in (1.6, 7.4, 13.2, 19., 24.8, 30.)]; rbox('table', 40, 27, 1.7, .6, pl('tab', '#8E9DB0', .4), loc=(0, 11, -9.2), parent=R); tube('edge', [(-20, -2.6, -9.2), (20, -2.6, -9.2)], .95, st, 16, 3, R); rbox('berth', 150, 60, 13, 3., bl, loc=(0, 2, -44), parent=R); [tube('seam', [(-75, y, -37.4), (75, y, -37.4)], .35, pl('rexs', '#173A98'), 10, 2, R) for y in (-12, 14)]
    q = empty('tiffin', (10.4, 13, -8.35), R); sl = steel(); [turned('box', [(0, 0), (5.2, 0), (5.6, .4), (5.6, 4.6), (5.9, 4.8), (5.9, 5.3), (5.5, 5.4), (0, 5.4)], sl, 96, 1, parent=q).__setattr__('location', (0, 0, 5.4*i)) for i in range(3)]; turned('lid', [(0, 18.2), (3, 18.1), (5.2, 17.4), (5.9, 16.6), (5.9, 16.1)], sl, 96, 1, parent=q); [tube('clip', bez((s*6.5, 0, .4), (s*6.7, 0, 9), (s*6.5, 0, 17), (s*3., 0, 20.4), (0, 0, 21), n=8), .34, sl, 12, 3, q) for s in (-1, 1)]
    b = empty('bottle', (-9.6, 13, -8.35), R); pt = principled('v-pet', '#EAF4FF', rough=.04, trans=.95, ior=1.33); turned('pet', [(0, 0), (3.3, 0), (3.6, .6), (3.6, 7), (3.4, 7.6), (3.6, 8.2), (3.6, 17), (2.6, 20.6), (1.4, 22.4), (1.4, 23.4), (0, 23.4)], pt, 64, 1, parent=b); turned('cap', [(0, 25.4), (1.6, 25.3), (1.7, 24.9), (1.7, 23.2), (0, 23.1)], pl('cap', '#2563EB', .35), 40, 1, parent=b); turned('lab', [(3.64, 9), (3.68, 9.1), (3.68, 15.9), (3.64, 16)], pl('lab', '#2F6BFF', .4), 64, 1, parent=b); sign(R, painted('chain', 'PULL CHAIN TO STOP TRAIN', None, 1500, 210, '#C4181C', '#FFFFFF', 78, '#FFFFFF'), 34, 4.8, (4, 33.7, 40.4), k=.02)
    out = empty('out', (0, 0, 0), R); g = np.random.default_rng(9); dots_(out, [(x, 700+g.uniform(0, 900), g.uniform(120, 240)) for x in range(-9000, 9000, 420)], 11., '#EAF1FF', 90.); dots_(out, [(g.uniform(-9000, 9000), 3000+g.uniform(0, 2500), g.uniform(-120, 260)) for _ in range(260)], 9., '#FFC873', 26.); slide(out, FR, lambda f: (-(88.*T_(f)) % 420, 0, 0)); ground(R, -190, '#0A0D14', 60, 9000, 9000); k = spot(R, (0, 0, 0), None, 4200000, '#F4F7FF', 3.); slide(k, FR, lambda f: (150-50*((T_(f)-46) % 7), 210, 130)); spot(R, (-52, -56, 62), None, 240000, '#FFE6C4', 2.)

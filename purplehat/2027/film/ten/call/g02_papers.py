"""78-156: call for papers. They come out of the telephone: abstracts, one after another, rolled up like letters in a tube, and open as they fly. Then from above: three stacks, and a stamp."""
from ten.call.things import *
A = START['g02_papers']; BOUNCES = (4, 2); CUT = 34; STAMP = 52; W_, H__ = 21., 29.7                                                              # frame of the change of view; the stamp comes down
def sheet_tex():
    """An abstract: title, authors, two columns of lines."""
    import cv2; h, w = 594, 420; I = np.full((h, w, 3), 252, np.uint8); ink = (110, 13, 42)[::-1]; rng = np.random.default_rng(4); from PIL import Image, ImageDraw, ImageFont
    im = Image.fromarray(I); d = ImageDraw.Draw(im); f = lambda n, s: ImageFont.truetype('/opt/phe/ttf/AnekLatin-%s.ttf' % n, s); d.text((36, 30), 'Abstract', font=f('ExpandedExtraBold', 44), fill=(42, 13, 110)); d.rectangle((36, 92, 150, 98), fill=(37, 99, 235))
    for c in range(2):
        x0 = 36+c*180; y = 124
        while y < h-60:
            if rng.random() < .12: y += 10; d.rectangle((x0, y, x0+90, y+7), fill=(42, 13, 110)); y += 18; continue
            d.rectangle((x0, y, x0+(166 if rng.random() > .2 else 60+int(rng.random()*80)), y+4), fill=(150, 146, 176)); y += 12
    d.rectangle((216, 300, 382, 400), fill=(226, 234, 252)); [d.rectangle((232+i*24, 390-q, 248+i*24, 390), fill=(37, 99, 235)) for i, q in enumerate((30, 52, 40, 70, 62, 82))]; p = '/tmp/abstract.png'; im.save(p); return p
def page_mat():
    m = principled('g-page', '#FCFCFB', rough=.75, spec=.2); nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(sheet_tex()); t.extension = 'EXTEND'; nt.links.new(t.outputs[0], b.inputs['Base Color']); return m
NX, NY = 14, 16
def bent(roll, wave, ph):
    """A sheet as points (NX x NY), middle at 0, rolled about its long axis: roll 1 = a tube, 0 = flat."""
    u = np.linspace(-.5, .5, NX); v = np.linspace(-.5, .5, NY); U, V = np.meshgrid(u, v, indexing='ij'); a = max(roll, .002)*2*math.pi*1.12; x = W_*np.sin(U*a)/a; z = W_*(1-np.cos(U*a))/a; z = z+wave*np.sin(V*5+ph)*(1-roll)+wave*.6*np.sin(U*6+ph*1.3)*(1-roll); return np.stack([x, V*H__, z], -1).reshape(-1, 3)
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(32); pm = page_mat(); fq = [(i*NY+j, (i+1)*NY+j, (i+1)*NY+j+1, i*NY+j+1) for i in range(NX-1) for j in range(NY-1)]; UV = np.stack(np.meshgrid(np.linspace(0, 1, NX), np.linspace(0, 1, NY), indexing='ij'), -1).reshape(-1, 2); near = [f for f in FR if T_(f) < CUT]; first = T_(FR[len(FR)//2]) < CUT
    if first:                                                                                                                                     # out of the earpiece
        s_ = daylight(az=236, el=40, power=5.2, hex_='#FFF0DC', angle=.5); mesh_obj('wall', [(-900, 46, -500), (900, 46, -500), (900, 46, 700), (-900, 46, 700)], [(0, 1, 2, 3)], paper('l-bluecard', '#1F5BEA', '#1A50D6', scale=.2), False); hd, cups = handset(blue(), principled('g-hole', '#0A0830', rough=.6)); hd.matrix_world = Matrix.Translation((3, 0, -4)) @ Matrix.Rotation(math.radians(-24), 4, 'Y') @ Matrix.Rotation(math.radians(-104), 4, 'X') @ Matrix.Translation((8.55, 0, 0)) @ Matrix.Scale(1., 4); bpy.context.view_layer.update(); ear = cups[0].matrix_world @ Vector((0, 0, -2.7)); out = (cups[0].matrix_world.to_3x3() @ Vector((0, 0, -1))).normalized()
        q = out.to_track_quat('Y', 'Z').to_matrix().to_4x4()
        for n in [q_ for q_ in range(30) if q_ not in (8, 14, 16)]:                                                                                   # these three crossed the lower half between others: the picture would flash
            t0 = -9+n*1.42; r = lambda k: hash1(n, k)-.5; dirx = Vector((r(1)*2.3, -.9-.4*hash1(n, 2), r(3)*1.7+.10)).normalized(); o = mesh_obj('page', bent(1., 0, 0), fq, pm, True); uvs(o, UV); Sh, M = [], []
            for f in FR:
                u = T_(f)-t0; a = clamp(u/9.); e = smooth(ramp(u, 3, 13)); Sh.append(bent(1-e, 1.8*e, u*.35+n)); sc_ = .16+.84*smooth(ramp(u, 0, 8)); d = 1.7*u+.26*u*u; p = ear+out*(-4+min(d, 14.))+dirx*max(0, d-14.)*1.0; tw = Matrix.Rotation(math.radians(r(4)*300*e+u*r(5)*9), 4, 'Y') @ Matrix.Rotation(math.radians(r(6)*150*e+u*r(7)*10), 4, 'X'); M.append(Matrix.Translation(p) @ q @ tw @ Matrix.Scale(sc_, 4))
            if len(FR) > 1: shape_anim(o, FR, Sh)
            bake(o, FR, M, [T_(f) > t0 for f in FR])
        area('strip', (-60, -50, 50), (0, 0, 0), 16, 26000., '#FFFFFF', 120); area('gold', (60, 20, 40), (0, 0, 0), 26, 16000., '#FFC27A')
        pc = path_cam([(-3, tuple(ear+out*13+Vector((-3, 0, 2))), tuple(ear), -16., 40, 6.3), (5, tuple(ear+out*22+Vector((-6, 0, 4))), tuple(ear+Vector((1, 0, -1))), -9., 34, 6.3), (18, tuple(ear+out*46+Vector((-12, 0, 8))), tuple(ear+Vector((1, 0, -7))), 2., 28, 6.3), (CUT+3, tuple(ear+out*72+Vector((4, 0, 22))), tuple(ear+Vector((3, -8, -10))), 12., 26, 6.3)])
        Cam(cam, lambda f: pc(T_(f)), FR); return None, lambda f: dict(bloom=.08, vig=.15, contrast=1.08, sat=1.02)
    # from above: three stacks, and the stamp
    s_ = daylight(az=150, el=42, power=5.0, hex_='#FFF1DE', angle=.5); gobo(s_, (0, 0, 0), 240, (2, 3), (70., 80.), 4., 40, 8, 44, (10, 6), 800); mesh_obj('table', [(-600, -600, 0), (600, -600, 0), (600, 600, 0), (-600, 600, 0)], [(0, 1, 2, 3)], paper('l-bluecard2', '#1F5BEA', '#1A50D6', scale=.25), False)
    flat = mesh_obj('sheet', bent(0., .12, .4), fq, pm, True); uvs(flat, UV); me = flat.data; flat.hide_render = True; k = 0
    for c, x in enumerate((-27., 0., 27.)):
        for n in range(26):
            t0 = -30+n*2.9+c*.95; r = lambda q: hash1(n+40*c, q)-.5; o = link(bpy.data.objects.new('sheet', me)); z = .12+n*.11; M = []
            for f in FR: u = clamp((t0-T_(f))/9.); w = u*u; M.append(Matrix.Translation((x+r(1)*1.6+(r(2)*90)*w, 6+r(3)*1.6-(60+r(8)*40)*w, z+95*w)) @ Matrix.Rotation(math.radians(r(4)*5+r(5)*160*w), 4, 'Z') @ Matrix.Rotation(math.radians(r(6)*90*w), 4, 'X') @ Matrix.Rotation(math.radians(r(7)*80*w), 4, 'Y'))
            bake(o, FR, M, [t0-T_(f) < 9 for f in FR])
    zt = lambda t: .16+.11*min(25, max(0, (t+30-.95)/2.9)); st = empty('stamp'); wd = principled('g-stampw', '#1C55EE', rough=.18, coat=1., coat_rough=.04); rb = principled('g-rub', '#0E0A5E', rough=.7); br = brass()
    turned_('grip', [(0, 2.2), (1.4, 2.2), (1.7, 3.2), (1.25, 5.2), (1.5, 7.6), (2.5, 9.6), (2.4, 11.6), (1.2, 12.6), (0, 12.7)], wd, 72, st); turned_('collar', [(1.75, 1.9), (1.95, 1.9), (1.95, 2.5), (1.75, 2.5)], br, 72, st); rbox('base', 15.5, 6.2, 1.5, .5, wd, loc=(0, 0, 1.35), parent=st); rbox('rubber', 14.6, 5.4, .6, .1, rb, loc=(0, 0, .3), parent=st)
    def hgt(t): return 60*(1-smooth(ramp(t, STAMP-13, STAMP-5)))+9*(1-in3(ramp(t, STAMP-5, STAMP)))+46*in2(ramp(t, STAMP+3, STAMP+14))+1.2*math.sin(math.pi*ramp(t, STAMP, STAMP+3))
    bake(st, FR, [Matrix.Translation((0+20*in2(ramp(T_(f), STAMP+4, STAMP+15)), 4+18*in2(ramp(T_(f), STAMP+4, STAMP+15)), 26*.11+.18+max(0, hgt(T_(f))))) @ Matrix.Rotation(math.radians(12-40*in2(ramp(T_(f), STAMP+3, STAMP+15))), 4, 'Z') @ Matrix.Rotation(math.radians(-24*in2(ramp(T_(f), STAMP+2, STAMP+12))), 4, 'Y') for f in FR])
    bi = principled('g-stampink', '#1546E0', rough=.35, spec=.4); pr = empty('print', (0, 4, 26*.11+.19)); pr.rotation_euler = (0, 0, math.radians(12)); P = [(x, y-2.6, 0) for x, y in rounded(14.2, 5.2, .7, 8)]; Q = [(x, y-2.25, 0) for x, y in rounded(13.5, 4.5, .45, 8)]; n = len(P); mesh_obj('frame', P+Q, [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)], bi, False, pr); text('Accepted', 2.05/TYPE_K, bi, (0, 0, .002), (0, 0, 0), 'AnekLatin-ExpandedExtraBold', 0., 'CENTER', pr)
    for o in [q for q in bpy.data.objects if q.parent == pr]: bake_vis(o, FR, [T_(f) >= STAMP for f in FR])
    area('strip', (-60, 60, 90), (0, 0, 0), 20, 30000., '#FFFFFF', 140)
    pc = path_cam([(CUT-3, (-40, -120, 64), (0, 4, 6), -16., 28, 6.3), (CUT+6, (-22, -84, 112), (0, 1, 3), -8., 30, 6.3), (STAMP-2, (-4, -30, 118), (0, -6., 3.), -2., 36, 6.3), (STAMP+10, (2, -22, 104), (0, -5.0, 3.), 2., 38, 6.3), (81, (8, -10, 60), (0, 3.0, 3.), 10., 38, 6.3)])
    def fn(f): k = pc(T_(f)); d = (Vector(k['at'])-Vector(k['loc'])).normalized(); u = Vector((0, 1, 0)); k['up'] = tuple((u-d*u.dot(d)).normalized()); return k
    Cam(cam, fn, FR); lift(cam, FR, lambda f: .06+.06*smooth(ramp(T_(f), CUT, 78))); return None, lambda f: dict(bloom=.08, vig=.15, contrast=1.08, sat=1.02)

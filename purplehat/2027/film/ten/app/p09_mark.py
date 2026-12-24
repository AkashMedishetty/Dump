"""594-762: they all stop at once, turned to one side: the wall of tiles is the mark, white on blue. One late clap at 756, and they turn over again."""
from ten.app.things import *
A = START['p09_mark']; BOUNCES = (4, 2); P_ = 15.1; NX, NY = 11, 19; CLAP = 162.; MWID = 79.; MY = 22.8
def sheet():
    """The mark, white on blue, as a picture (from the kit's own geometry). Returns the image and the width it covers, in cm."""
    import cv2
    W_, H_ = NX*P_, NY*P_; k = 26; im = np.zeros((int(H_*k), int(W_*k)), np.uint8); S = 16
    for V, Fc, kind in flat_mark(MWID, 0, MY):
        for f in Fc: q = np.array([V[i] for i in f]); cv2.fillPoly(im, [np.int32(np.round(np.c_[(q[:, 0]+W_/2)*k, (H_/2-q[:, 1])*k]*S))], 255, cv2.LINE_AA, 4)
    a = im.astype(np.float32)/255; a = np.maximum(a, cv2.morphologyEx(a, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))); h, w = a.shape; r = np.ones((h, w, 4), np.float32); b, c = np.array(lin(MB)), np.array((.97, .97, .96)); r[..., :3] = b+(c-b)*a[..., None]; img = bpy.data.images.new('mark', w, h, alpha=False, float_buffer=True, is_data=True); img.pixels.foreach_set(r[::-1].ravel()); img.update(); return img
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(50); s_ = daylight(az=236, el=40, power=5.2, hex_='#FFECD2', angle=.5); gobo(s_, (0, 0, 10), 330, (2, 3), (92., 92.), 4.6, 40, 5, 70, (10, 0), 0); W_, H_ = NX*P_, NY*P_
    mesh_obj('wall', [(-600, 4.5, -600), (600, 4.5, -600), (600, 4.5, 600), (-600, 4.5, 600)], [(0, 1, 2, 3)], floor_blue('a-under', '#1B4FD6', .6), False)
    m = blue_('a-pic', MB, .24); nt = m.node_tree; t = nt.nodes.new('ShaderNodeTexImage'); t.image = sheet(); t.interpolation = 'Cubic'; nt.links.new(t.outputs[0], nodes(m).inputs['Base Color']); q = sq(15.05, r=.55, n=5); body = mesh_obj('b', *slab_part(q, -.9, .9, .16, 3), blue_('a-body', MB, .2), True).data; bodyw = body.copy(); bodyw.materials.clear(); bodyw.materials.append(white_()); bpy.data.objects.remove(bpy.data.objects['b']); fq = inset(q, .13); g = np.random.default_rng(6)
    up = Matrix.Rotation(math.pi/2, 4, 'X')
    for i in range(-3, NX+3):
        for j in range(-2, NY+2):
            cx, cy = (i-(NX-1)/2)*P_, (j-(NY-1)/2)*P_; o = link(bpy.data.objects.new('t', body)); white = g.random() < .28; inn = 0 <= i < NX and 0 <= j < NY
            if inn:                                                                             # the side with its piece of the mark looks backwards until the tile turns
                fc = mesh_obj('f', [(-x, y, -.905) for x, y in fq], [tuple(range(len(fq)))], m, False, o); u = fc.data.uv_layers.new(name='uv'); idx = [l.vertex_index for l in fc.data.loops]; u.data.foreach_set('uv', np.array([((fq[k][0]+cx+W_/2)/W_, (fq[k][1]+cy+H_/2)/H_) for k in idx], np.float32).ravel())
            else: fc = None
            if white: w = mesh_obj('w', [(x, y, .905) for x, y in fq], [tuple(range(len(fq)))], white_(), False, o)
            t0 = 1.+math.hypot(cx+50, (cy-60)*.8)*.075+1.2*g.random(); t1 = CLAP-.5+math.hypot(cx, cy-MY)*.035; M = []
            for f in FR:
                T = T_(f); a = 180*back(ramp(T, t0, t0+10), 1.5); a2 = 180*smooth(ramp(T, t1, t1+7)); pre = 16*math.sin(T*.7+cx*.05+cy*.08)*(1-ramp(T, t0-1, t0+6)); lift = 5.*math.sin(math.pi*ramp(T, t0, t0+10))+3.*math.sin(math.pi*ramp(T, t1, t1+7)); M.append(Matrix.Translation((cx, -lift, cy)) @ Matrix.Rotation(math.radians(a+a2+pre), 4, 'Z') @ up)
            bake(o, FR, M)
    global WHERE; WHERE = dict(m=(bpy.data.objects['wall'], (0, 0, 0)))
    area('strip', (-140, -130, 60), (0, 0, 20), 16, 2.6e5, '#FFFFFF', 260); area('front', (60, -260, -40), (0, 0, 0), 120, 1.6e5, '#BFD2FF').visible_glossy = False; D = 268.
    pc = path_cam([(-4, (-46., -62., 60.), (8., 0., 22.), 12., 30, 8.), (10, (-58., -120., 10.), (4., 0., 18.), 8., 32, 8.), (18, (-30., -232., -12.), (0., 0., 6.), 2.5, 44, 8.), (28, (-4., -D, -2.), (0, 0, 0.), 0., 50, 8.), (160, (4., -D+12, 2.), (0, 0, 0.6), 0., 50, 8.), (171, (0., -D+50, 40.), (0, 0, 0.), 0., 50, 8.)])
    Cam(cam, lambda f: pc(T_(f)), FR); return None, lambda f: dict(bloom=.07, vig=.12, contrast=1.08, sat=1.02)

"""552-648: a tablet comes sliding down the whole table, the lens right behind it. It turns once and stops with a small bump against a glass. Everything on it is counted."""
from ten.committee.things import *
from ten.committee.c07_door import dawn, opened
from PIL import Image, ImageDraw, ImageFont
BOUNCES = (4, 2); STOP = 598; TW, TH, TT = 19.6, 27.4, .72; REST_ = Vector((1.5, 62., 0.)); WORK = '/opt/phe/work/ten/committee/'
ROWS = (('Veg', '412'), ('Non-veg', '268'), ('Jain', '37'), ('Diabetic', '24'))
def picture(path, words=True):
    """What is on the tablet."""
    if os.path.exists(path): return path
    W_, H_ = 1200, 1680; im = Image.new('RGB', (W_, H_), '#1C55EE'); d = ImageDraw.Draw(im); F_ = lambda n, s: ImageFont.truetype('/opt/phe/ttf/AnekLatin-%s.ttf' % n, s)
    if words:
        d.text((90, 178), 'Lunch', '#FFFFFF', F_('ExpandedSemiBold', 92), 'ls'); d.text((W_-90, 178), 'Day 1', '#FFFFFF', F_('ExpandedMedium', 64), 'rs')
        for k, (a, b) in enumerate(ROWS): y = 262+k*344; d.rounded_rectangle((50, y, W_-50, y+318), 56, '#FFFFFF' if k % 2 == 0 else '#2F69FF'); c = '#1B0850' if k % 2 == 0 else '#FFFFFF'; d.text((104, y+206), a, c, F_('ExpandedSemiBold', 104), 'ls'); d.text((W_-100, y+234), b, '#1C55EE' if k % 2 == 0 else '#FFFFFF', F_('ExpandedExtraBold', 200), 'rs')
    q = path+'.%d.png' % os.getpid(); os.makedirs(WORK, exist_ok=True); im.save(q); os.replace(q, path); return path
def tablet(FR, blank=None):
    """blank(f): 0 the numbers .. 1 plain electric blue."""
    g = empty('tablet'); al = alu('c-alu', '#D5DAE4', .26, 0); o = np.array(rounded(TW, TH, 1.3, 14)); o[:, 1] -= TH/2; slab(o, 0, TT, .16, al, 'frame', g); q = np.array(rounded(TW-.5, TH-.5, 1.1, 14)); q[:, 1] -= (TH-.5)/2; mesh_obj('glass', [(x, y, TT+.004) for x, y in q], [tuple(range(len(q)))], principled('l-glass', '#020308', rough=.05, spec=.5), False, g)
    w, h = TW-1.7, (TW-1.7)*1.4; m = screen(picture(WORK+'tablet.png'), 1.05, 'c-screen'); nt = m.node_tree; s = mesh_obj('screen', [(-w/2, -h/2, TT+.010), (w/2, -h/2, TT+.010), (w/2, h/2, TT+.010), (-w/2, h/2, TT+.010)], [(0, 1, 2, 3)], m, False, g); u = s.data.uv_layers.new(name='uv'); u.data.foreach_set('uv', np.array([(0, 0), (1, 0), (1, 1), (0, 1)], np.float32).ravel())
    if blank:
        b = nodes(m); t = nt.nodes[m['tex']]; x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.inputs[7].default_value = (*lin('#1C55EE'), 1); nt.links.new(t.outputs[0], x.inputs[6]); nt.links.new(x.outputs[2], b.inputs['Emission Color']); bake_value(nt, x.inputs[0].path_from_id('default_value'), FR, [blank(f) for f in FR])
    return g
def slide(f):
    """Where the tablet is, and how far it is turned (radians)."""
    if f >= STOP: d = f-STOP; return REST_+Vector((.0, 1.1*(1-math.exp(-d/2.2)), 0)), math.pi+math.radians(-5+3.5*math.exp(-d/3.)*math.cos(d*1.1))
    u = ramp(f, 549, STOP); y = 262-(262-REST_.y)*(1-(1-u)**1.75); return Vector((REST_.x+7*math.sin(u*math.pi)*(1-u), y, 0)), math.pi+math.radians(-1.5-360*smooth(ramp(f, 566, 597)))
def on_table(FR, blank=None):
    """The tablet, and the glass it bumps into."""
    g = tablet(FR, blank); bake(g, FR, [Matrix.Translation(slide(f)[0]+Vector((0, 0, .06))) @ Matrix.Rotation(slide(f)[1], 4, 'Z') for f in FR]); return g
def build(F):
    FR = list(F); cam = begin(30); room(FR, door=opened, fill=.9, warm=1.); stand_(FR); on_table(FR); dawn(FR, .55)
    def fn(f):
        p, a = slide(f); e = smooth(ramp(f, 600, 622)); u = ramp(f, 548, 584); back1 = Vector((p.x*.5+3., p.y+mix(33., 46., u), mix(10., 23., u))); at1 = Vector((p.x*.6, p.y-14+5*u, mix(4., 2., u))); b2 = Vector((REST_.x+1.5, REST_.y+31.-2*ramp(f, 622, 650), 50.)); at2 = Vector((REST_.x, REST_.y+8., 1.)); l = back1.lerp(b2, e); t = at1.lerp(at2, e)
        return dict(loc=tuple(l), at=tuple(t), roll=mix(5*math.sin((f-552)*.14), 0, e), lens=mix(25., 30., e), fstop=mix(8., 11., e), focus=(p.x, p.y, .7))
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.10, vig=.15, contrast=1.08, sat=1.03)

"""Seven bars of oiled walnut and one of brass on white cords, their brass tubes, and three balls. Everything repeats every PY cm towards us and PZ cm down."""
from ten.kit import *
from PIL import Image, ImageDraw, ImageFont, ImageFilter
G_ = 980.; RB = 4.5; PIT, DROP = 16.6, 6.; PY, PZ = 8*PIT, 8*DROP; BW, BT = 12.2, 2.6; LANE = 20.5; CORD = 17.; F0 = 24
WORDS = ('Conferences', 'MICE', 'Corporate events', 'Event management', 'Branding', 'Websites & apps', 'Experiential tech')
LEN = (62., 63.5, 65., 66.5, 68., 69.5, 71., 60.); TUBE = (24., 27., 30., 34., 38., 42., 47., 18.)
def bar_at(m): return np.array([0., -PIT*m, -DROP*m])                                                      # top of bar m; m % 8 == 7 is the brass one
def hit_at(m, j): return 12*m+18*j-F0
def heart(f): return bar_at((f+F0-18)/12.)                                                                 # the ball in the middle, without its bounces
def spot(m, j): return bar_at(m)+[LANE+(-2.6, .6, 2.9)[j]+1.2*(hash1(m % 24, j)-.5), (hash1(m % 24, j+5)-.5)*2.6, 0]
def give(m, f):
    """How a struck bar moves on its cords: down (cm) and its tilt (degrees)."""
    z = t = 0.
    for j in range(3):
        d = f-hit_at(m, j)
        if 0 <= d < 26: k = math.exp(-d/5.5)*math.cos(d*1.05); z -= .34*k; t += .75*k
    return z, t
def ball_at(f, j):
    u = (f+F0-18*j)/12.; m = math.floor(u+1e-9); a, b = spot(m, j), spot(m+1, j); T = .5; t = (u-m)*T; p = a+(b-a)*t/T; p[2] = a[2]+((b[2]-a[2])/T+G_*T/2)*t-G_*t*t/2+RB-.34; return p
# ------------------------------------------------------------------ the burnt words
PXC = 44; IW, IH = 48., 10.                                                                              # pixels to a cm; size of the picture in cm
def burnt(k):
    """The word as ink (0..1), h x w."""
    w, h = int(IW*PXC), int(IH*PXC); im = Image.new('L', (w, h), 0); d = ImageDraw.Draw(im)
    if k < 7: f = ImageFont.truetype('/opt/phe/ttf/AnekLatin-ExpandedExtraBold.ttf', int(SIZE*PXC)); d.text((1.*PXC, h/2+SIZE*.33*PXC), WORDS[k], 255, font=f, anchor='ls')
    else:
        from phe3d.core import LOGO
        q = 7.*PXC/LOGO['height']; ox, oy = 1.*PXC, h/2-LOGO['height']*q/2; W = LOGO['w']*q
        for s in LOGO['strokes']:
            P = [(ox+x*q, oy+y*q) for x, y in s['pts']]; d.line(P, 255, int(round(W)), joint='curve'); [d.ellipse((x-W/2, y-W/2, x+W/2, y+W/2), 255) for x, y in (P[0], P[-1])]
        for e in LOGO['dots']: x, y, r = ox+e['x']*q, oy+e['y']*q, LOGO['rd']*q; d.ellipse((x-r, y-r, x+r, y+r), 255)
    return im
SIZE = 3.9
def bar_mat(k):
    im = burnt(k); A = np.asarray(im.filter(ImageFilter.GaussianBlur(1.6)), np.float32)/255; H = np.asarray(im.filter(ImageFilter.GaussianBlur(9)), np.float32)/255
    if k == 7: m = principled('v-brass-bar', '#E6B65E', rough=.2, metal=1.)
    else: m = walnut('v-walnut%d' % k, '#A2683A', '#5E371C', axis=0, rough=.30, s=.75)
    nt = m.node_tree; b = nodes(m); N, K_ = nt.nodes.new, nt.links.new; tc, mp = N('ShaderNodeTexCoord'), N('ShaderNodeMapping'); K_(tc.outputs['Object'], mp.inputs[0]); mp.inputs['Scale'].default_value = (1/IW, 1/IH, 1); mp.inputs['Location'].default_value = ((LEN[k]/2-3.)/IW, .5, 0)
    def tex(a, n): t = N('ShaderNodeTexImage'); t.image = picture('v-%s%d' % (n, k), a); t.extension = 'CLIP'; K_(mp.outputs[0], t.inputs[0]); return t.outputs[0]
    sp = N('ShaderNodeSeparateXYZ'); K_(tc.outputs['Object'], sp.inputs[0]); up_ = N('ShaderNodeMath'); up_.operation = 'GREATER_THAN'; K_(sp.outputs[2], up_.inputs[0]); up_.inputs[1].default_value = -.4
    def on(o): x = N('ShaderNodeMath'); x.operation = 'MULTIPLY'; K_(o, x.inputs[0]); K_(up_.outputs[0], x.inputs[1]); return x.outputs[0]
    ink, halo = on(tex(A, 'ink')), on(tex(H, 'halo')); base = b.inputs['Base Color'].links[0].from_socket if b.inputs['Base Color'].links else None
    def mixc(fac, a, hex_):
        x = N('ShaderNodeMix'); x.data_type = 'RGBA'; K_(fac, x.inputs['Factor']); K_(a, x.inputs[6]) if a is not None else setattr(x.inputs[6], 'default_value', (*lin('#E6B65E'), 1)); x.inputs[7].default_value = (*lin(hex_), 1); return x.outputs[2]
    if k < 7: c = mixc(ink, mixc(halo, base, '#5A2E14'), '#150A05')
    else: c = mixc(ink, None, '#2A1606')
    K_(c, b.inputs['Base Color']); bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = .9; bp.inputs['Distance'].default_value = .10; bp.invert = True; K_(ink, bp.inputs['Height']); old = b.inputs['Normal'].links[0].from_socket if b.inputs['Normal'].links else None
    if old: K_(old, bp.inputs['Normal'])
    K_(bp.outputs[0], b.inputs['Normal']); return m
def bar_mesh(L, n=56):
    """A sound bar: eased edges, a flat top at z = 0, hollowed out below the middle."""
    r = .42; P = []
    for cy, cz, a0 in ((BW/2-r, -r, 0), (-BW/2+r, -r, 90), (-BW/2+r, -BT+r, 180), (BW/2-r, -BT+r, 270)): P += [(cy+r*math.cos(math.radians(a0+90*i/5)), cz+r*math.sin(math.radians(a0+90*i/5))) for i in range(6)]
    P = np.array(P); X = np.r_[-L/2, -L/2+.12, -L/2+.42, np.linspace(-L/2+1.4, L/2-1.4, n), L/2-.42, L/2-.12, L/2]; ins = np.r_[.42, .12, 0, np.zeros(n), 0, .12, .42]; V = []; m = len(P)
    for x, e in zip(X, ins):
        y, z = P[:, 0], P[:, 1]; y = np.sign(y)*np.maximum(np.abs(y)-e, 0); z = np.clip(z, -BT+e, -e); h = 1.25*math.exp(-(x/(L*.2))**4); z = np.where(z < -BT/2, z+h*np.clip((-BT/2-z)/(BT/2), 0, 1), z); V.append(np.stack([np.full(m, x), y, z], 1))
    F = [(i*m+j, (i+1)*m+j, (i+1)*m+(j+1) % m, i*m+(j+1) % m) for i in range(len(X)-1) for j in range(m)]+[tuple(range(m)), tuple(range((len(X)-1)*m, len(X)*m))[::-1]]; return np.vstack(V), F

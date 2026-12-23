"""288-384: night. They float out on black-blue water, a small lamp on each; the reflections are long and slow."""
from ten.bathukamma.things import *
A = START['b04_water']; BOUNCES = (4, 2); TREE = True
def build(F):
    FR = list(F); cam = begin(40); world('#1E4FE0', '#0C2C9A', .34); K = kinds(); fm = flame('b-flame', 30.); br = brass('b-brass', '#E8B04A', .22); T = []
    for i in range(3):
        c = tower('float%d' % i, K, 11+i*3); b = tray(31., br); bpy.context.scene.collection.objects.unlink(b); c.objects.link(b)
        for j in range(3): a = 2*math.pi*j/3+.5; diya(c, 1.35, (29.6*math.cos(a), 29.6*math.sin(a), 1.2), (br, fm))
        diya(c, 1.3, (0, 0, 36.2), (br, fm)); T.append(c)
    water('b-water', FR); g = np.random.default_rng(8); P = [(-20, 40, 1.0), (52, 118, .92), (-74, 150, .85), (14, 232, 1.05), (104, 262, .9), (-128, 292, 1.), (-36, 372, .85), (72, 412, 1.), (178, 440, .95), (-190, 470, .9), (-92, 540, 1.), (24, 600, .9), (140, 640, 1.), (-250, 700, .9), (260, 730, 1.), (-30, 800, .9), (90, 900, 1.), (-160, 930, .95), (300, 980, .9), (-340, 1040, 1.), (0, 1120, .9), (190, 1180, 1.), (-220, 1260, .9), (420, 1300, 1.), (-60, 1400, 1.), (110, 1520, .9), (-420, 1500, 1.), (330, 1640, .95), (-250, 1720, 1.), (40, 1850, 1.)]
    for i, (x, y, s) in enumerate(P):
        ph = g.uniform(0, 6.28); sp = .30+.12*g.random(); e = empty('boat'); turn = g.uniform(-1, 1)*.004
        def M(f, x=x, y=y, s=s, ph=ph, sp=sp, turn=turn): t = f-A; return Matrix.Translation((x+4*math.sin(t*.021+ph), y+sp*t, -1.6+.7*math.sin(t*.075+ph))) @ Matrix.Rotation(ph+turn*t, 4, 'Z') @ Matrix.Rotation(.022*math.sin(t*.06+ph*2), 4, 'X') @ Matrix.Rotation(.02*math.sin(t*.07+ph), 4, 'Y')
        bake(e, FR, [M(f) for f in FR]); drop_in(T[i % 3], Matrix.Scale(s, 4), e)
        l = bpy.data.lights.new('glow', 'POINT'); l.energy = 26000.*s; l.color = lin('#FFA64E'); l.shadow_soft_size = 2.5; o = link(bpy.data.objects.new('glow', l), e); o.location = (0, 0, 48*s); o.visible_glossy = False
        for j in range(2 if y < 500 else 0): a = -1.9+.75*j-ph; l2 = bpy.data.lights.new('foot', 'POINT'); l2.energy = 7000.; l2.color = lin('#FFA64E'); l2.shadow_soft_size = 1.5; o = link(bpy.data.objects.new('foot', l2), e); o.location = (37*s*math.cos(a), 37*s*math.sin(a), 8.); o.visible_glossy = False
    m = area('moon', (-700, 900, 700), (0, 200, 0), 260, 9.0e6, '#7FA6FF'); m.visible_glossy = False
    pc = path_cam([(-3, (34, -112, 34), (-4, 60, 17), -2., 34, 5.6, (-20, 28, 20)), (0, (33, -110, 34), (-4, 60, 17), -2., 34, 5.6, (-20, 28, 20)), (48, (8, -84, 44), (0, 90, 14), 0., 34, 5.6, (0, 70, 20)), (96, (-14, -52, 82), (0, 150, 8), 1.5, 34, 6.3, (0, 130, 20)), (99, (-15, -50, 85), (0, 154, 8), 1.5, 34, 6.3, (0, 130, 20))])
    Cam(cam, lambda f: pc(f-A), FR); return None, lambda f: dict(bloom=.20, vig=.12, contrast=1.02, sat=1.05, ev=.25)

"""434-518: outside in the pouring rain stands one chair. Nothing happens. It looks left, it looks right. Then it understands, and turns round."""
from ten.planb.things import *
A = START['p05_one']; BOUNCES = (6, 2)
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(40); deep_rays(6, 5); s = golden(az=207.); storm(s, FR, lambda f: 1.); garden(FR, front=False, keep=lambda x, y: abs(x) < 460 and y > -470); op = lambda f: .62*smooth(ramp(T_(f), 60, 72)); glasshouse(FR, pane=clear('g-pane', '#F2F7FF', 1., mist=(FR, lambda f: .17, '#FFAE4C')), door=lambda f: (0., op(f))); warm(FR, p=1.5); spill(); dinner(FR, tm=lambda f: float(f))
    for n in ('g-step', 'g-plinth', 'g-white'): bpy.data.materials.get(n) and wet(bpy.data.materials[n])
    K = chair_set(); wet(bpy.data.materials['g-chairblue']); vs = bpy.data.materials['c-seat']; b = nodes(vs); b.inputs['Sheen Weight'].default_value = .2; [b.id_data.links.remove(l) for l in list(b.inputs['Sheen Weight'].links)]; wet(vs, rough=.12); P0 = HEAD+Vector((0, 0, 0)); M = []
    for f in FR:
        t = T_(f); yaw = 180-34*(back(ramp(t, 32, 38), 1.2)-back(ramp(t, 42, 50), 1.1)*1.9)-34*.9*0; yaw = 180-34*back(ramp(t, 32, 38), 1.2)+62*back(ramp(t, 41, 48), 1.2)-28*smooth(ramp(t, 50, 53)); yaw = yaw-180*back(ramp(t, 53, 62), 1.1); sh = 0; u = max(0., (t-61.32)/14.); n, z, p = hopped(min(u, 1.999), 12.); hop = 3.*sum(math.sin(math.pi*ramp(t, a, b_)) for a, b_ in ((32, 38), (41, 48), (53, 62)))
        M.append(Matrix.Translation(P0+Vector((0, 60*n, z+hop))) @ Matrix.Rotation(math.radians(yaw), 4, 'Z') @ Matrix.Rotation(math.radians(-p*(t > 61.4)-2.5*(1-ramp(t, 53, 62))), 4, 'X'))
    r_ = chair_at(K, FR, M); y0 = P0.y
    rain(FR, (-330, 330, -390, 700, 0, 520), 10000, w=.15); rain(FR, (-40, 40, -418, -380, 10, 150), 60, w=.045, seed=5, name='near')
    at = lambda f: M[FR.index(f)].translation if f in FR else P0; g = np.random.default_rng(7)
    S1 = Splashes(lambda g, n: (lambda a, r: np.c_[r*np.cos(a), r*np.sin(a), np.full(n, 50.6-1.6*(r/19)**2)])(g.uniform(0, 6.28, n), 18.5*np.sqrt(g.uniform(0, 1, n))), 13, 3, r=.20, up=7., out=3.4, drops=9); S1.ob.parent = r_
    def rim_(g, n): a = np.linspace(0, 1, 400); H_ = bez((-18, -21, 70), (-13, -23.5, 86), (0, -24.6, 90), (13, -23.5, 86), (18, -21, 70), n=100); return H_[g.integers(0, len(H_), n)]+[0, 0, 1.4]
    S2 = Splashes(rim_, 5, 5, r=.15, up=4.5, out=2.2, drops=7, name='s2'); S2.ob.parent = r_; S3 = Splashes(lambda g, n: np.c_[g.uniform(-160, 160, n), g.uniform(-400, 160, n), np.full(n, 7.)], 340, 6, r=.17, up=4.5, out=1.8, name='s3'); S4 = Splashes(lambda g, n: np.c_[g.uniform(-165, 165, n), g.uniform(GY-82, GY-14, n), np.full(n, 24.)], 120, 8, r=.5, up=8., out=3., name='s4')
    wm = water_mat('g-drip'); D = []                                                         # drops that gather below the seat and fall
    for i in range(14):
        a = i*2*math.pi/14+.2; o = ball('drip', .42, wm, seg=16); o.visible_shadow = False; o.parent = r_; per = 13+int(9*hash1(i, 2)); ph = int(per*hash1(i, 5)); Q = []
        for f in FR: q = (f+ph) % per; h = 0 if q < per-7 else .55*(q-per+7)**2*1.4; Q.append(Matrix.Translation((20.6*math.cos(a), 20.6*math.sin(a), 42.4-h)) @ Matrix.Scale(min(1, .3+q/(per-7.)), 4))
        bake(o, FR, Q)
    o = area('rimlight', (120, 60, 230), tuple(P0+Vector((0, 0, 50))), 90, 420000., '#FFBE66'); o.visible_camera = False; area('sky', (-160, -520, 260), tuple(P0+Vector((0, 0, 40))), 200, 150000., '#7FA9FF')
    def each(f): [q(f) for q in (S1, S2, S3, S4)]
    pc = path_cam([(-3, (-32, -488, 64), (2, 120, 82), 0., 34, .07, (0, y0-10, 60)), (34, (-27, -470, 62), (2, 120, 82), 0., 35, .07, (0, y0-10, 60)), (60, (-24, -462, 62), (2, 120, 84), 0., 35, .07, (0, y0, 60)), (87, (-22, -456, 64), (2, 160, 88), 0., 35, .07, (0, y0+60, 60))])
    global WHERE; WHERE = dict(seat=(r_, (0, 0, 46)))
    Cam(cam, lambda f: pc(T_(f)), FR); return each, lambda f: dict(bloom=.20, vig=.15, contrast=1.10, sat=1.04, ev=.35)

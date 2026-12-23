"""240-350: everyone looks up. The cut kite rocks down through the sunlight in wide slow arcs, past roofs and balconies; from every roof hands reach for it. Just above them the wind takes it again."""
from ten.lookup.things import *
from ten.lookup.u2_straight import AZ, EL
A = START['u6_down']; BOUNCES = (4, 2); ZR = 1395.; HT = ZR+205.; GUST = 100.
def drop(t):
    """Where the kite is: place, how it leans, how it pitches."""
    p = 2*math.pi*t/46.+.5; a = float(spline(t, [(0, 150), (30, 170), (60, 92), (84, 62), (100, 30), (112, 20)])); z = float(spline(t, [(-4, 3250), (0, 3050), (16, 2420), (30, 2090), (42, HT+330), (56, HT+190), (72, HT+105), (88, HT+76), (97, HT+62), (101, HT+58), (106, HT+88), (111, HT+190), (116, HT+350)])); x = a*math.sin(p); return np.array([x, 300+30*math.sin(p*.5), z+a*.30*(math.cos(2*p))*.5]), .75*math.cos(p)*(a/160.)**.7, .35*math.sin(p)*(a/160.)
def lens(t):
    k, _, _ = drop(t); s = lambda *K: float(spline(t, K)); dz = s((-4, 50), (0, 40), (22, -8), (42, -34), (58, -72), (68, -118), (78, -126), (88, -112), (97, -94), (104, -98), (111, -150)); D = s((0, 230), (28, 200), (46, 225), (62, 190), (84, 160), (99, 128), (111, 120)); L = np.array([k[0]*.42+s((0, 60), (35, -50), (70, 40), (100, 0)), 300-D, max(k[2]+dz, HT-40)]); up_ = s((0, -26), (30, -8), (40, -6), (72, -6), (99, 4), (111, 14)); return dict(loc=tuple(L), at=(k[0]*.80+L[0]*.20, k[1], k[2]+up_), roll=s((0, -9), (26, 8), (52, -7), (78, 4), (111, -5)), lens=s((0, 30), (40, 27), (72, 24), (111, 26)), fstop=s((0, 6.3), (60, 9), (111, 9)), focus=tuple(k))
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(28); s_ = heaven(AZ, EL, 6.0, amb=.62); H = city(AZ, EL, seed=9, half=22, far=17000., trees=.30, cell=(1400., 1600.), keep=lambda x, y: y > -3000 and not (abs(x) < 950 and -800 < y < 1300)); g = np.random.default_rng(3); mt = house_mats(AZ, EL)
    B, w, d, H0 = house(np.random.default_rng(4), Box(), False); o = B.mesh('home', mt); o.location = (0, 300, ZR-H0); o.rotation_euler = (0, 0, math.pi)
    P = papers(); r, _ = ours('our', FR, P, n=100, seed=2, amp=1.5); M = []
    for f in FR: k, ro, pi_ = drop(T_(f)); go = smooth(ramp(T_(f), GUST-1, GUST+8)); M.append(pose(k, (math.sin(ro*1.15), .30*(1-go)-.1, math.cos(ro*1.15)), (.30*math.sin(ro)+.1, 1, .10+pi_+.55*go)))
    bake(r, FR, M); tl = lambda f: (lambda u, q, t: np.array(q)+np.stack([-30*u*math.cos(t*.14)+6*np.sin(5*u+t*.35), 14*u, -190*u**.9+26*np.sin(u*7-t*.33)*u], 1))(np.linspace(0, 1, 60), M[FR.index(f)] @ Vector((0, 0, -20)), T_(f)); String('tail', tl(FR[0]), .10, cotton('t-blue', pitch=.12), FR, lambda f: lens(T_(f))['loc'], .0016, moving=tl)
    # hands on this roof
    AM = arms(AZ, EL); sp, st = [], []
    for i in range(900):
        x, y = g.uniform(-330, 330), g.uniform(195, 720)
        if any((x-a[0])**2+(y-a[1])**2 < 22**2 for a in sp) or len(sp) > 135 or (abs(x) < 64 and y < 330): continue
        up = 26*math.exp(-((x)**2+(y-300)**2)/150.**2); sp.append((x, y, HT-10+up+g.uniform(-16, 8)-.02*y, g.uniform(-.7, .7)+(math.pi if g.random() < .5 else 0), g.choice([.74, .84, .95, 1.03, 1.1]))) ; st.append(g.uniform(30, 52)+.010*y)
    def reach(f, i): t = T_(f); return -190*(1-out3(ramp(t, st[i], st[i]+16)))+12*smooth(ramp(t, 70, 98))-6*smooth(ramp(t, 101, 109))
    raise_(FR, sp, AM, 2, reach)
    # everybody on the other roofs: two arms, a head of hair, shoulders, all behind their parapet
    hr = air(principled('p-hair', '#15101A', rough=.5), AZ, EL); cr = []
    for i in range(7):
        parts = []; a1, a2 = AM[i % 6], AM[(i*2+1) % 6]
        for me, sx, tw in ((a1, -23, .3), (a2, 23, -.4)): V = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3); R_ = np.array(Matrix.Rotation(tw*.4, 3, 'Y') @ Matrix.Rotation(g.uniform(0, 6), 3, 'Z')); V = V @ R_.T+[sx*1.5, 0, g.uniform(-10, 10)]; parts.append((V, [tuple(p.vertices) for p in me.polygons], [3 if p.material_index == 2 else p.material_index for p in me.polygons]))
        from room.kit import ball_part
        b1, b2 = ball_part((0, 0, -44), 10.5, (1, 1, 1.25)), ball_part((0, 0, -92), 26., (1, .55, .9)); V = np.vstack([p[0] for p in parts]+[b1[0], b2[0]]); Fc, mi, n = [], [], 0
        for v, fc, m in parts+[(b1[0], b1[1], [2]*len(b1[1])), (b2[0], b2[1], [1]*len(b2[1]))]: Fc += [tuple(int(q)+n for q in t) for t in fc]; mi += list(m); n += len(v)
        o = mesh_obj('person', V, Fc, [AM[0].materials[0], AM[0].materials[1], hr, AM[0].materials[2]], True); o.data.polygons.foreach_set('material_index', mi); cr.append(o.data); bpy.data.objects.remove(o)
    ps, q0 = [], []
    for x, y, w_, d_, z, a in H:
        far = math.hypot(x, y)
        if y < 700 or far > 14000 or abs(x) > .75*y+900: continue
        n = int(np.clip(30-far/600., 6, 26))
        for i in range(n): u = g.uniform(-w_/2+60, w_/2-60) if i % 3 else g.choice([-1, 1])*(w_/2-60); v = -d_/2+55+g.uniform(0, 90) if i % 3 else g.uniform(-d_/2+60, d_/2-60); s_y = -1 if math.cos(a) < 0 else 1; ps.append((x+u, y+v, z+196+g.uniform(-14, 12), g.uniform(-.8, .8), g.uniform(.92, 1.06))); q0.append(g.uniform(-4, 34))
    raise_(FR, ps, cr, 6, lambda f, i: -200*(1-out3(ramp(T_(f), q0[i], q0[i]+14)))); print(len(sp), 'hands here,', len(ps), 'people there')
    it = [(g.normal(0, 2600), g.uniform(2600, 9000), g.uniform(2600, 7000), 1.1, i % 3 == 0) for i in range(26)]; flock(FR, it, P); area('front', (-160, -240, HT+60), (0, 300, HT), 260, 480000., '#D6E4FF').visible_glossy = False; Cam(cam, lambda f: lens(T_(f)), FR)
    return None, lambda f: dict( bloom=.10, vig=.14, contrast=1.10, sat=1.06)

"""972-1032. All of them at once: they burst past the lens into broad daylight, once round everybody who made it, and put themselves together: 2027."""
from ten.small.swarm import *
from ten.small.people import *
from ten.small import s12_black as DK
A = START['s13_bang']; T_ = lambda f: f-A; BOUNCES = (4, 2, 2, 1, 14); SPP = 1.1; NB = DK.NB; HERO = lambda n: n.startswith('sw_') or n.split('.')[0] in {w[0] for w in CREW}
CREW = (('Construction_Male_08', 'm_cheer_04', 30), ('Medical_Male_04', 'm_cheer_01', 24), ('Chef_Female_01', 'f_cheer_02', 28), ('Delivery_Male_01', 'm_cheer_03', 20), ('Business_Female_01', 'f_cheer_01', 34), ('Fire_Male_01', 'm_cheer_05', 26), ('Male_Adult_15', 'm_cheer_04', 44), ('Medical_Female_03', 'f_cheer_04', 22), ('Gardener_Male_01', 'm_cheer_01', 40), ('Female_Adult_06', 'f_cheer_05', 30), ('Male_Adult_03', 'm_claphands_01', 18), ('Male_Adult_12', 'm_cheer_03', 36), ('Female_Adult_09', 'f_claphands_01', 20), ('Business_Male_04', 'm_cheer_05', 40), ('Female_Adult_02', 'f_cheer_03', 26))
TX = Vector((0, 10.4, 4.75))                                                                 # the middle of the number
def plain(el=30., u=.86, k=.26):
    HD = 'goegap'; lv = level(HD); _, _, w0 = sun_in(HD, '4k', 0.); az = 360*u-90+w0[1]; hdri(HD, '4k', w0[1]-az, k/lv, k/lv*.36); az = -128.; sun('key', -Vector((math.cos(math.radians(az))*math.cos(math.radians(el)), math.sin(math.radians(az))*math.cos(math.radians(el)), math.sin(math.radians(el)))), 6., '#FFF3E4', .5); m = salt(); np_mesh('plain', [[-4000, -4000, 0], [4000, -4000, 0], [4000, 4000, 0], [-4000, 4000, 0]], [[0, 1, 2, 3]], m, uv=[[-4000, -4000], [4000, -4000], [4000, 4000], [-4000, 4000]])
def build(F):
    FR = list(F); g = np.random.default_rng(8); cam = begin(26); cam.data.clip_start = .02; cam.data.clip_end = 9000; plain(); X = []
    while len(X) < len(CREW):
        q = (g.uniform(-2.7, 2.7), g.uniform(5.0, 8.4))
        if all(math.hypot(q[0]-p[0], q[1]-p[1]) > .74 for p in X): X.append(q)
    for w, (x, y) in zip(CREW, X): person(*w, (x, y, 0), 180+g.normal(0, 16), .1, px=1024)
    P0, _ = DK.where(np.random.default_rng(5)); fr, ph, dr, sz = DK.flight(np.random.default_rng(6)); nl = 3700; L, h = spots_on('2027', nl, 7.0); T = np.stack([TX.x+L[:, 0], TX.y+g.normal(0, .035, nl), TX.z+L[:, 1]], 1); no = NB-nl; a = g.uniform(0, 6.28, no); rr = g.uniform(3.4, 7.5, no); T = np.concatenate([T, np.stack([rr*np.cos(a), 9.+rr*.8*np.sin(a), TX.z+g.normal(0, 1.7, no)], 1)]); d1 = g.uniform(0, 9, NB); d2 = 17+13*g.random(NB)**.8; C0 = np.array([0, 7.2, 3.3]); S0 = np.stack([g.normal(0, 1.1, NB), -2.2-3.2*g.random(NB), 1.3+g.normal(0, .9, NB)], 1); u1, u2 = g.uniform(-1, 1, NB), g.uniform(-1, 1, NB); sw = Swarm(NB); st = {}
    def pos(t):
        """From behind the lens, in a wide whirl round the people, home to the letters."""
        k = np.clip((t+2.2-d1*.45)/d2, 0, 1); e = 1-(1-k)**2.3; w = np.sin(np.pi*np.clip(k, 0, 1)); an = (1-e)**1.1*4.6+u1*.25*w; B = S0*(1-e)[:, None]+T*e[:, None]; v = B-C0; c, s = np.cos(an*(w > 0)*np.minimum(1, k*4)), np.sin(an*np.minimum(1, k*4)); rad = 1+.55*w+.25*u2*w; Q = np.stack([(v[:, 0]*c-v[:, 1]*s)*rad, (v[:, 0]*s+v[:, 1]*c)*rad*.9, v[:, 2]+(1.1*u2+.8)*w], 1)+C0; Q[:, 2] = np.maximum(Q[:, 2], .12); j = np.arange(NB) >= nl
        if j.any(): b = t*.020*np.sign(u1[j]); q = Q[j]-[0, 9., 0]; Q[j] = np.stack([q[:, 0]*np.cos(b)-q[:, 1]*np.sin(b), q[:, 0]*np.sin(b)+q[:, 1]*np.cos(b), q[:, 2]+.15*np.sin(t*.12+ph[j]*6)], 1)+[0, 9., 0]
        return Q, k
    def each(f):
        t = T_(f); P, k = pos(t); V = P-pos(t-1.)[0]; home = ss(k, .90, 1.)*(np.arange(NB) < nl); sp = np.linalg.norm(V, axis=1); Fw = V/np.maximum(sp, 1e-4)[:, None]*(1-home)[:, None]+np.stack([.55*dr[:, 0], -.10+.2*dr[:, 1], .9+.3*dr[:, 2]], 1)*home[:, None]; Up = np.stack([.25*dr[:, 1], .1*dr[:, 0], np.ones(NB)], 1)*(1-home)[:, None]+np.stack([.25*dr[:, 2], -np.ones(NB), .25+.2*dr[:, 1]], 1)*home[:, None]; an = (30+48*np.sin(2*np.pi*(t*fr*1.5+ph)))*(1-home)+(16+14*np.sin(2*np.pi*(t*fr*.33+ph)))*home; sw.lay(P, Fw, Up, .096*sz*(1.+.12*home), an)
    def fn(f): t = T_(f); u = smooth(ramp(t, -2, 40)); s = ramp(t, 0, 60); return dict(loc=(mix(-.9, .25, u), mix(.4, -.55, u)+.3*s, mix(.95, 1.35, u)), at=tuple(Vector((.1, 7.5, 1.9)).lerp(Vector((0, 10.2, 3.05)), u)), lens=mix(21, 25.5, u), fstop=11., focus=(0, 8.5, 3.), roll=mix(-11, 0, u))
    Cam(cam, fn, FR); return each, lambda f: dict(HARD, ev=.06)

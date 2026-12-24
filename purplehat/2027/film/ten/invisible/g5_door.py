"""The entrance. In front: glass doors on a perfect evening, not a drop of rain. A few steps further back it pours, and six umbrellas on microphone stands hold the roof up. The last one drips into a paper cup."""
from ten.invisible.things import *
from ten import film as _film
_film.START.setdefault('h02_rain', 0)                                                          # the umbrella of "Handled." asks for its own place in a film
from ten.handled import h02_rain as U
from room.kit import ball_part
BOUNCES = (4, 2); ZU = 236.
UMB = ((-62, -470, 0, 0), (62, -468, 4, 1), (-66, -580, -4, 1), (60, -584, 3, 0), (-60, -694, 2, 0), (66, -690, -8, 1))          # x, y, tilt, colour; the last one drips
DROPS = [4.5+9*i for i in range(9)]
def umbrella(x, y, tilt, col, st, dark):
    r = empty('umb', (x, y, 0)); k = .98; o = 1.; q = [(p*U.NA*U.NS+j*U.NS+i, p*U.NA*U.NS+j*U.NS+i+1, ((p*U.NA+j+1) % (U.NR*U.NA))*U.NS+i+1, ((p*U.NA+j+1) % (U.NR*U.NA))*U.NS+i) for p in range(U.NR) for j in range(U.NA) for i in range(U.NS-1)]; ms = [U.cloth_('u-blue%d' % col, '#1C55EE', '#2F72FF'), U.cloth_('u-white%d' % col, '#FFFFFF', '#FFFFFF', .66)]; hd = empty('hd', (0, 0, ZU-U.H_), r); hd.rotation_euler = (math.radians(tilt), math.radians(tilt*.6), .3*col)
    c = mesh_obj('canopy', U.canopy(o), q, ms, True, hd); c.data.polygons.foreach_set('material_index', [((i//(U.NA*(U.NS-1))) % 2 if col else 0) for i in range(len(q))]); c.rotation_euler = (math.pi/2, 0, 0); V, Q = U.frame_(o); f = mesh_obj('ribs', V, Q, principled('u-rib', '#F4F7FD', rough=.3, spec=.5), True, hd); f.rotation_euler = (math.pi/2, 0, 0); lathe('shaft', [(0, 6), (.5, 6), (.5, U.H_+5), (.2, U.H_+9), (0, U.H_+9)], st, 16, hd)
    tube('grip', bez((0, 0, 8), (0, 0, -8), (0, 2, -14), (0, 7, -15), (0, 9, -10), n=12), 1.5, principled('g-grip', '#C98F45', rough=.3, coat=.5), 14, 4, hd)
    lathe('foot', [(0, 0), (15, 0), (15.4, .8), (14, 2.2), (2.4, 3.4), (1.6, 5), (1.6, 88), (2.2, 89), (2.2, 96), (1.0, 97), (1.0, ZU-U.H_+12), (0, ZU-U.H_+12)], dark, 40, r); tp = principled('g-tapeb', '#F7F8FB', rough=.5); [lathe('wrap', [(1.9, 0), (2.15, .1), (2.2, 5.6), (1.9, 5.8)], tp, 24, r, (0, 0, ZU-U.H_-4+dz)) for dz in (0, 11)]; return r
def rain_(FR, T, on, n=2600):
    """Streaks of rain. Under the umbrellas it is dry."""
    g = np.random.default_rng(5); X, Y, Z, L = g.uniform(-420, 420, n), g.uniform(-1150, 160, n), g.uniform(0, 760, n), g.uniform(20, 46, n); dry = (np.abs(X) < 118) & (Y > -745) & (Y < -415); dry2 = (np.abs(X) < 200) & (Y > -415); r = .26
    a = np.array([(math.cos(q), math.sin(q)) for q in (0, 2.09, 4.19)])*r; V0 = np.zeros((n, 6, 3)); V0[:, :3, 0] = a[:, 0]; V0[:, :3, 1] = a[:, 1]; V0[:, 3:, 0] = a[:, 0]-.6; V0[:, 3:, 1] = a[:, 1]; F = np.concatenate([np.array([(0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)])+6*i for i in range(n)])
    def shape(t): z = (Z-31.*t) % 760; lo = np.where(dry | dry2, 262., 0.); hi = np.maximum(z, lo); V = V0.copy(); V[:, :, 0] += X[:, None]; V[:, :, 1] += Y[:, None]; V[:, :3, 2] = hi[:, None]; V[:, 3:, 2] = np.maximum(hi[:, None], (z+L)[:, None]); V[(z+L) < lo+2] = (0, 0, -500); return V.reshape(-1, 3)
    m = emission('g-rain', '#D6E5FF', 1.9); o = mesh_obj('rain', shape(T[FR[0]]), F, m, False); shape_anim(o, FR, [shape(T[f]) for f in FR]); o.visible_shadow = o.visible_diffuse = False; bake_vis(o, FR, [on(f) for f in FR])
    ns = 420; SX, SY, SP = g.uniform(-330, 330, ns), g.uniform(-1000, 100, ns), g.uniform(0, 12, ns); ok = ~(((np.abs(SX) < 118) & (SY > -745)) | ((np.abs(SX) < 200) & (SY > -415))); SX, SY, SP = SX[ok], SY[ok], SP[ok]; ns = len(SX); q = 12; an = np.linspace(0, 2*math.pi, q, endpoint=False)          # rings where the drops land
    def rings(t): u = ((t+SP) % 12)/12; R = 1.5+13*u; w = .9*(1-u); V = [np.stack([SX[:, None]+(R+s*w)[:, None]*np.cos(an), SY[:, None]+(R+s*w)[:, None]*np.sin(an), np.full((ns, q), .5)], -1) for s in (-1, 1)]; return np.stack(V, 1).reshape(-1, 3)
    F = [(i*2*q+j, i*2*q+(j+1) % q, i*2*q+q+(j+1) % q, i*2*q+q+j) for i in range(ns) for j in range(q)]; o = mesh_obj('rings', rings(T[FR[0]]), F, emission('g-ring', '#9DC0FF', .9), False); shape_anim(o, FR, [rings(T[f]) for f in FR]); o.visible_shadow = o.visible_diffuse = False; bake_vis(o, FR, [on(f) for f in FR])
def cup(FR, T, back_):
    """A paper cup on a flight case, nearly full, and what falls into it on every beat."""
    x, y, z = 112., -768., 62.; cs = coat('g-case', '#1746D8', .45, .05); al = steel_(); rbox('case', 62, 46, 58, 1.2, cs, loc=(x+8, y+8, 31)); [rbox('edge', 2.6, 47.6, 59.6, .4, al, loc=(x+8+s*30.4, y+8, 31)) for s in (-1, 1)]; [rbox('edge', 63.6, 47.6, 2.4, .4, al, loc=(x+8, y+8, h)) for h in (2.4, 59.8)]
    w = principled('g-paper', '#F8F9FC', rough=.7, spec=.2); lathe('cup', [(0, .6), (2.9, .6), (2.9, 0), (3.05, 0), (4.25, 10.6), (4.5, 10.8), (4.5, 11.2), (4.2, 11.25), (4.1, 10.8), (2.95, .8)], w, 72, None, (x, y, z)); lathe('band', [(3.42, 3.2), (3.80, 6.6), (3.83, 6.6), (3.45, 3.2)], principled('g-cupb', '#1C55EE', rough=.6), 72, None, (x, y, z)); n = 28; seg = 60; R, A_ = np.meshgrid(np.linspace(0, 4.08, n), np.linspace(0, 2*math.pi, seg, endpoint=False), indexing='ij')
    def surf(t):
        h = np.full(R.shape, 10.35+.010*max(t, 0))
        for d in DROPS:
            u = t-d
            if 0 < u < 16: h = h+.42*math.exp(-u/4.)*np.cos((R-1.1*u)*2.6)*np.exp(-((R-1.1*u)/2.2)**2)
        h = h+.10*(R/4.08)**6; return np.stack([x+R*np.cos(A_), y+R*np.sin(A_), z+h], -1).reshape(-1, 3)
    o = mesh_obj('water', surf(T[FR[0]]), [(i*seg+j, (i+1)*seg+j, (i+1)*seg+(j+1) % seg, i*seg+(j+1) % seg) for i in range(n-1) for j in range(seg)], principled('g-water', '#BFD4FA', rough=.03, spec=.9, coat=1., coat_rough=.01), True); shape_anim(o, FR, [surf(T[f]) for f in FR]); v, fc = ball_part((0, 0, 0), 1., (1, 1, 1.25), 14, 20); d = mesh_obj('drop', v, fc, U.water('g-drop'), True); ztop = 176.
    def fall(t):
        nx = next((q for q in DROPS if q > t), None)
        if nx is None or nx-t > 6.2: return Matrix.Translation((x, y, ztop)) @ Matrix.Scale(.001, 4)
        u = nx-t; h = 10.4+4.6*u*u*.62 if u < 4.6 else 71+(6.2-u)*0; s = .82 if u < 4.6 else .82*(6.2-u)/1.6; return Matrix.Translation((x, y, z+min(h, ztop-z))) @ Matrix.Scale(max(s, .02), 4) @ Matrix.Diagonal((1, 1, 1.+.10*min(4.6-min(u, 4.6), 3), 1))
    bake(d, FR, [fall(T[f]) for f in FR]); d.visible_shadow = False
def build(F):
    FR = list(F); sd, T = times(FR); wet = sd in 'bq'; cam = begin(32); g = gold_(); wh = coat('g-white', '#F3F5FA', .42, .04); world('#1B4CFF', '#3E78FF', .42 if not wet else .40)
    fl, k = fresh('g-pave%d' % wet, '#B9CBF4' if not wet else '#5E82D8', rough=.28 if not wet else .06, spec=.5, coat=.0 if not wet else 1., coat_rough=.02)
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; br = N('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = .0125; br.inputs['Mortar Size'].default_value = .008; br.inputs['Color1'].default_value = (*lin('#C6D5F8' if not wet else '#6C90E4'), 1); br.inputs['Color2'].default_value = (*lin('#AFC4F3' if not wet else '#557AD2'), 1); br.inputs['Mortar'].default_value = (*lin('#6C8BD6' if not wet else '#1E3E9C'), 1); K_(P, br.inputs['Vector']); K_(br.outputs['Color'], b.inputs['Base Color']); K_(rng(noise(P, .012, 5, .6), .35, .7, .04 if wet else .20, .16 if wet else .36), b.inputs['Roughness']); K_(bump(noise(P, .06, 3, .5), .06 if wet else .02, 2.), b.inputs['Normal'])
    quad('pave', [(-1600, -1900, 0), (1600, -1900, 0), (1600, 0, 0), (-1600, 0, 0)], fl); from ten.invisible.g1_carpet import carpet_mat; rbox('carpet', 170, 900, 1.6, .5, carpet_mat(), loc=(0, -440, .8))
    # the house
    st_ = coat('g-stone', '#EDF1FA', .6, .06); [rbox('wall', 700, 60, 900, 2., st_, loc=(s*(165+350), 30, 450)) for s in (-1, 1)]; rbox('over', 330, 60, 520, 2., st_, loc=(0, 30, 640+2)); [rbox('col', 34, 34, 385, 3., wh, loc=(s*190, -46, 192)) for s in (-1, 1)]; rbox('canopy', 470, 190, 22, 3., wh, loc=(0, -70, 396)); rbox('fascia', 474, 5, 9, 1., g, loc=(0, -166, 392)); [rbox('band', 1500, 8, 10, 1., wh, loc=(0, -4, z)) for z in (440, 660)]
    for i in range(9): lathe('spot', [(0, 0), (5, 0)], emission('g-dl%d' % i, '#FFD79A', 14.), 20, None, (-192+48*i, -120, 384.6)).rotation_euler = (math.pi, 0, 0)
    [area('dl', (x, -110, 380), (x, -120, 0), 40, 3.2e5, '#FFC880') for x in (-150, 0, 150)]; room_ = empty('room'); drape(840, 400, 600, folds=26, amp=11, seed=6); [quad('sidew', [(s*420, 30, 0), (s*420, 620, 0), (s*420, 620, 400), (s*420, 30, 400)], coat('g-warm', '#F6D9A8', .7, .03)) for s in (-1, 1)]; [lathe('incol', [(20, 0), (20, 6), (15, 10), (14, 370), (20, 380), (20, 385)], wh, 40, None, (s*x, 420, 0)) for s in (-1, 1) for x in (120, 270)]; quad('fin', [(-420, 30, .4), (420, 30, .4), (420, 620, .4), (-420, 620, .4)], principled('g-fin', '#EED9B4', rough=.12, spec=.5)); quad('cin', [(-420, 30, 385), (420, 30, 385), (420, 620, 385), (-420, 620, 385)], coat('g-warm', '#F2D6A6', .7, .03)); area('inside', (0, 330, 380), (0, 330, 0), 380, 5.5e6, '#FFCB86', 420)
    for i in range(16): t = 2*math.pi*i/16; ball('bulb', 5, emission('g-inb', '#FFD698', 16.), (75*math.cos(t), 330+75*math.sin(t), 300+(14 if i % 2 else 0)), 14)
    tube('inring', [(75*math.cos(t), 330+75*math.sin(t), 296) for t in np.linspace(0, 2*math.pi, 60)], 2., g, 10, 2)
    from ten.handled.things import glass as thin
    gl = thin(); fr = g
    for s in (-1, 1):
        for x0, x1 in ((6, 80), (84, 160)): quad('pane', [(s*x0, 6, 6), (s*x1, 6, 6), (s*x1, 6, 372), (s*x0, 6, 372)], gl); [rbox('stile', 5, 9, 372, .8, fr, loc=(s*x, 6, 189)) for x in (x0, x1)]; [rbox('rail', x1-x0, 9, 6, .8, fr, loc=(s*(x0+x1)/2, 6, z)) for z in (5, 250, 372)]
        tube('pull', [(s*14, -10, 90), (s*14, -10, 180)], 1.6, fr, 16, 4); rbox('tub', 58, 58, 56, 2., coat('g-tub', '#1C55EE', .4, .05), loc=(s*240, -150, 28)); lathe('trunk', [(0, 50), (2.4, 50), (2.2, 110), (0, 110)], principled('g-trunk', '#6A4A30', rough=.8), 16, None, (s*240, -150, 0)); gg = np.random.default_rng(7+s); lf = principled('g-leaf', '#1E5A48', rough=.5, spec=.4); V, Fc = [], []
        for i in range(2600): d = gg.normal(0, 1, 3); d /= np.linalg.norm(d); p = np.array([s*240, -150, 142])+d*gg.uniform(33, 40); t = np.cross(d, gg.normal(0, 1, 3)); t /= np.linalg.norm(t); u = np.cross(d, t)*1.9+d*.9; b = len(V); V += [p-t*2.6, p+u, p+t*2.6, p-u]; Fc.append((b, b+1, b+2, b+3))
        mesh_obj('bush', V, Fc, lf, False)
    sk = area('dusk', (-500, -900, 700), (0, 0, 200), 600, 1.6e7 if not wet else 1.0e7, '#7FA6FF'); sk.visible_glossy = False
    if wet:
        st, dk = steel_(), principled('g-mst', '#101B4C', rough=.35, coat=.4); [umbrella(x, y, t, c, st, dk) for x, y, t, c in UMB]; go = (lambda f: True) if sd == 'b' else (lambda f: True); rain_(FR, T, go); cup(FR, T, True); area('work', (330, -1010, 330), (30, -640, 130), 80, 2.6e6, '#FFF3E0'); area('street', (-420, -1000, 260), (0, -640, 150), 130, 2.4e6, '#7FAEFF'); area('cuplight', (60, -880, 130), (112, -768, 66), 26, 6e4, '#FFFFFF')
    P0 = ((0, -430, 138), (0, 0, 196)); front = path_cam([(-9, (-34, -500, 118), (0, 0, 206), 1., 27, 8.), (0, (-30, -494, 120), (0, 0, 205), .8, 27, 8.), (41, P0[0], P0[1], 0., 27, 8.), (54, P0[0], P0[1], 0., 27, 8.)])
    rear = path_cam([(-3, P0[0], P0[1], 0., 27, 8.), (3, P0[0], P0[1], 0., 27, 8.), (15, (-20, -1010, 168), (0, -300, 160), -1.5, 27, 8.), (24, (30, -960, 140), (40, -560, 130), 1., 29, 8.), (33, (92, -838, 112), (111, -768, 72), 2., 56, 8.), (45, (97, -833, 110), (111.8, -768, 72.4), 2.4, 62, 8.), (48, (97.5, -832, 110), (111.8, -768, 72.4), 2.4, 62, 8.)])
    home = path_cam([(-3, (26, -1040, 176), (0, -300, 166), 2., 27, 8.), (0, (24, -1030, 174), (0, -300, 166), 1.8, 27, 8.), (22, P0[0], P0[1], 0., 27, 8.), (40, P0[0], P0[1], 0., 27, 8.)])
    def fn(f): k = (home if sd == 'q' else rear if wet else front)(T[f]); k['focus'] = float(np.interp(T[f], (0, 14, 24, 33), (430, 330, 260, 92))) if sd == 'b' else 430.; return k
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.18, thr=1.15, vig=.18, contrast=1.08, sat=1.03, clean=.75)

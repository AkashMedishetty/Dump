"""426-474. An auditorium folds open like a drum fill: row after row, on the sixteenths. Last the seat in front of the lens: its oak pan drops on the beat, and behind it, on deep blue velvet, the words stand in solid brass."""
from room.kit import *
A = START['r09_seat']; W_, H_ = 53., 66.
def pillow(w_, h_, t, ch=0., nch=6, nu=120, nv=90, p=7):
    """Upholstery: a rounded slab in the x-z plane, bulging towards -y, with nch padded channels. Returns points and faces."""
    u, v = np.linspace(-1, 1, nu), np.linspace(-1, 1, nv); U, V = np.meshgrid(u, v, indexing='ij'); s = lambda a: np.sign(a)*(1-(1-np.abs(a))**1.6); U, V = s(U), s(V); e = np.maximum((1-np.abs(U)**p)*(1-np.abs(V)**p), 0)**.36; c = np.abs(np.sin(math.pi*nch*(U+1)/2))**.55 if ch else 1.; Y = -(t+ch*c)*e; F_ = grid(nu, nv); P = np.stack([U*w_/2, Y, V*h_/2], -1).reshape(-1, 3); Q = P*[1, -.35, 1]; return np.vstack([P, Q]), np.vstack([F_[:, ::-1] if False else F_, F_[:, ::-1]+len(P)])
def build(F):
    FR = list(F); T_ = lambda f: f-A; at_ = (30., -150., 0.); psi = 201.; w = World('blue', (), ring=False, lit=lit_for((at_[0], at_[1], 90)), win=(330, 46, 560), pitch=440., bars=(0, 1), fill=1.25, wall_h=760.); P = Place(at_, psi); ve = velvet(); wood = oak(axis=0); br = brass(); st = coat('r-leg', '#0B0A4A', .42, .05, spec=.3)
    bV, bF = pillow(W_-3, H_, 5.2, 2.0, 6); cV, cF = pillow(W_-4, 46., 6.2, 0., 1, 70, 70, 5); rec = math.radians(-9)
    back_ = merged('back', [(bV, bF, 0)], [ve]); pan = merged('pan', [(cV, cF, 0)], [ve]); shell = merged('shell', [(np.array(plate(rounded(W_-5, 45., 5., 10), 1.5, .4)[0])@np.array([[1, 0, 0], [0, 0, 1], [0, 1, 0]]).T-[0, -2.2, 22.5], plate(rounded(W_-5, 45., 5., 10), 1.5, .4)[1], 0)], [wood], False); wing = merged('arm', [(np.array(plate(rounded(6.2, 41., 3., 12), 3.2, .5)[0])*[1, -1, 1]+[0, 6., 62.], plate(rounded(6.2, 41., 3., 12), 3.2, .5)[1], 0), (*tube_part((0, -4, 0), (0, -4, 62.), 2.6, 32), 1)], [wood, st], False); num = merged('num', [(np.array(plate(rounded(7., 3.2, .5, 8), .25, .06)[0])@np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]]).T, [f[::-1] for f in plate(rounded(7., 3.2, .5, 8), .25, .06)[1]], 0)], [br], False)
    for o in (back_, pan, shell, wing, num): o.hide_render = True
    hits = lambda r, c: 12-3*r+(abs(c)*.45 if r == 0 else (c % 2)*.9)
    def ang(t, h):
        """Folded pan at 82 degrees, open at 6: it falls faster and faster, lands, bounces once."""
        return mix(82, 6, in2(ramp(t, h-6.5, h))) if t < h else 6+7*abs(math.sin((t-h)*.85))*math.exp(-(t-h)/2.4)
    for r in range(6):
        for c in range(-6, 7):
            x = c*(W_+3.4)+(0 if r % 2 == 0 else (W_+3.4)/2); y = 100.*r; z = 30.*r; q = empty('seat', (x, y, z), P.root); h = hits(r, c); d = link(bpy.data.objects.new('b', back_.data), q); d.matrix_basis = Matrix.Translation((0, 4, 46)) @ Matrix.Rotation(rec, 4, 'X') @ Matrix.Translation((0, 0, H_/2)); hub = empty('hub', (0, 0, 0), q)
            for me, L_ in ((pan.data, Matrix.Translation((0, -24., 0)) @ Matrix.Rotation(-math.pi/2, 4, 'X')), (shell.data, Matrix.Translation((0, -24., -4.2)) @ Matrix.Rotation(-math.pi/2, 4, 'X'))): o = link(bpy.data.objects.new('p', me), hub); o.matrix_basis = L_
            bake(hub, FR, [Matrix.Translation((0, 1., 45)) @ Matrix.Rotation(math.radians(-ang(T_(f), h)), 4, 'X') for f in FR])
            o = link(bpy.data.objects.new('a', wing.data), q); o.location = ((W_+3.4)/2, -12., 0)
            if not (r == 0 and c == 0): o = link(bpy.data.objects.new('n', num.data), d); o.location = (0, -7.6, H_/2-9)
            if r: b = rbox('riser', (W_+3.4), 100., 30.*r, .4, w.M['blue'], loc=(x, y+18, z-15.*r), parent=P.root) if c == 0 and False else None
    for r in range(1, 6): rbox('step', 900, 100., 30.*r, .4, coat('r-step', '#1746C8', .5, .06), loc=(0, 100.*r+8, 15.*r), parent=P.root)
    hero = empty('hero', (0, 4, 46), P.root); hero.rotation_euler = (rec, 0, 0); sz = 17.2
    for i, s in enumerate(('We', 'seat', 'it.')): t = solid_text('word', s, sz, br, .55, .10, (0, -7.7, H_-17.2-i*sz*.93), (math.pi/2, 0, 0), parent=hero)
    softbox(P, (-120, -190, 190), (0, 0, 80), 170, 120, 2.6e5, seen=False); mirror(P, (-80, -330, 150), (0, 0, 90), 270, 300, 3.0, '#FFF4E2', .5); mirror(P, (190, -250, 60), (0, 0, 90), 120, 200, .9, '#7FA6FF', .5)
    def cam(f):
        t = T_(f); e = out3(ramp(t, -3, 13)); s = ramp(t, 10, 48); tg = np.array([0, 0., 46+H_/2+1]); k = frame(tuple(tg), 90.+13*(1-e), 9.+17*(1-e), 146.+46*(1-e)-7*s, .47, lens=48); return P.cam(dict(k, roll=7*(1-e)+.5*settle(t, 12, 2.2, 2.), fstop=.7, focus=(0, -8, 80)))
    w.camera(cam, F); return None, grade(w)

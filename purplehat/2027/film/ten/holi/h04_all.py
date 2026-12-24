"""264-308: all of them. An avenue of drums, every one with its own colour on the skin, hit two and two; the lens races between the columns, and the last one, blue, takes it."""
from ten.holi.things import *
from ten.miccheck import things as MC
A = START['h04_all']; BOUNCES = (3, 2); RATE = .0095
# colour, where, when the stick meets the skin, how high
ROW = ((BLU, -33, 0, -4, 1.7), (YEL, 35, 22, -2, 1.7), (RED, -37, 74, 3, 1.8), (WHI, 36, 98, 6, 1.7), (GRE, -36, 150, 10, 1.9), (IND, 38, 174, 13, 1.8), (YEL, -38, 228, 17, 1.9), (RED, 42, 250, 17, 1.7), (BLU, 0, 300, 23, 2.6), (BLU, 56, 322, 22, 2.3), (WHI, -62, 330, 22, 1.8))
def build(F):
    FR = list(F); t_ = lambda f: f-A; cam = begin(28); s_ = big_sun(az=214, el=36, power=6., sky=.7); wall(470, plaster(), 1500.); mesh_obj('floor', [(-900, -400, -88), (900, -400, -88), (900, 470, -88), (-900, 470, -88)], [(0, 1, 2, 3)], plaster(), False); gobo(s_, (0, 470, 60), 520, (5, 4), (90., 96.), 7., 50, 7, 90, (0, 0), 1500)
    class H_: root = empty('root')
    d = MC.dhol(H_); K0 = [(o, o.data) for o in d.children]; base = Matrix.Translation((0, 0, -43.3)) @ Matrix.Rotation(-math.pi/2, 4, 'Y'); d.matrix_basis = Matrix.Translation((ROW[0][1], ROW[0][2], 0)) @ base; seen = {}
    for i, (col, x, y, t0, k) in enumerate(ROW):
        e = d if i == 0 else empty('dh'); e.matrix_basis = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(i*1.1, 4, 'Z') @ base
        for o, me in K0:
            q = o if i == 0 else link(bpy.data.objects.new(o.name, me), e); q.matrix_basis = o.matrix_basis
            if q.name.startswith('skin'):
                if (col, me.name) in seen: q.data = seen[col, me.name]
                else: coated([q], [FR[0]], col, (0, 0, -1), lambda f: .62, scale=.22); seen[col, me.name] = q.data
    c = sims.get('leap')
    def what(f):
        t, r, out = t_(f), t_(round(f)), []; y = fn(f)['loc'][1]
        for i, (col, x, yy, t0, k) in enumerate(ROW):
            u = t-t0; near = yy-y > (-8 if i < 8 else -30); out.append((c, .004+u*RATE if 0 <= r-t0 < 42 and near else None, Matrix.Translation((x, yy, 0)) @ Matrix.Rotation(i*1.7, 4, 'Z') @ Matrix.Diagonal((1.12, 1.12, k, 1)), {0: col}, *((.62, .62 if i < 8 else .34) if yy-y < 160 else (.34, .34))))
        return out
    cam_ = path_cam([(-3, (-10, -128, 26), (4, 60, 34), -9., 28, 60.), (11, (3, -58, 28), (0, 110, 36), 3., 28, 60.), (22, (-3, 26, 30), (2, 190, 38), -4., 28, 60.), (34, (3, 142, 34), (0, 300, 42), 4., 28, 60.), (47, (0, 288, 46), (0, 430, 52), 0., 28, 60.)])
    def fn(f): t = t_(f); return whip(cam_(t), 34*(1-ramp(t, -1, 3))**3)
    du = Dust(cam, s_, what, body=2.4, near=lambda f: 13., floor=.3); Cam(cam, fn, FR); return du, lambda f: dict(bloom=.08, vig=.12, contrast=1.08, sat=1.05, clean=.45)

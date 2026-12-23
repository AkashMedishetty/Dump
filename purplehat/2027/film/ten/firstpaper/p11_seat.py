"""728-768: a hand leaves the arm of a seat in the third row. The seat flips up: clack. She is standing. Then the seat next to it."""
from ten.firstpaper.p02_row import *
from ten.firstpaper.hall import seat_mesh, seats_mats, pan_matrix, swing, HINGE
A = START['p11_seat']; BOUNCES = (4, 2); T_ = lambda f: f-A; UP = {0: 4, 1: 20, 2: 27, -1: 30, 3: 32, 4: 35, 5: 37}           # when each seat of the row lets go; the clack comes 4 frames later
def build(F):
    FR = list(F); cam = begin(40); world('#1B40AE', '#081048', .28); B, Pn = seat_mesh(*seats_mats()); P = 56.
    for c in range(-1, 9): b = link(bpy.data.objects.new('back', B)); b.location = (c*P, 0, 0); q = link(bpy.data.objects.new('pan', Pn)); bake(q, FR, [pan_matrix((c*P, 0, 0), swing(T_(f)-UP.get(c, 99))) for f in FR])
    for r in (1, 2, 3, 4):
        for c in range(-2, 11): b = link(bpy.data.objects.new('back', B)); b.location = (c*P+28*(r % 2), -92*r, 27*r); q = link(bpy.data.objects.new('pan', Pn)); q.matrix_basis = pan_matrix(b.location, 0.)
    mesh_obj('floor', [(-600, -900, 0), (900, -900, 0), (900, 900, 0), (-600, 900, 0)], [(0, 1, 2, 3)], principled('f-floor', '#0E1C62', rough=.30, spec=.5), False)
    top = 65.; ax = -27.; g_ = lambda x, y, z=0.: np.array([ax+x, y, top+z]); goals = dict(index=(g_(-.6, 21.6, -.2), (0, 0, -1)), middle=(g_(1.0, 22.0, -.2), (0, 0, -1)), ring=(g_(2.3, 20.6, -.8), (-.5, 0, -1)), thumb=(g_(-2.6, 13.6, -1.2), (1, 0, -.2))); base = dict(thumb=(0, 0, 12, 14), index=(2, 20, 26, 14), middle=(0, 22, 28, 14), ring=(2, 26, 30, 16), pinky=(4, 32, 34, 20)); pose, M0 = grip(goals, way((.02, 1, -.12), (0, 0, 1), g_(.2, 4.6, 4.2)), base, keep=(.05, .7))
    h = Hand('mother1', FR, lambda f: pose, None, look=OLD, age=1., nail='#B87A5A', long=.04); gold = (brass('f-gold', '#F0B95A', .16), brass('f-gold2', '#E6A94A', .24)); bangles(h.root, 5, 1, 4, gold); sleeve('blouse', cotton('f-blouse', '#1C49C8', '#12329A', tint='#8FB2FF'), (4.4, 4.0), (6.2, 5.6), y0=-7.2, parent=h.root, seed=6)
    bake(h.root, FR, [Matrix.Translation((0, 0, 0)) @ Matrix.Translation((-4*in2(ramp(T_(f), 0, 9)), 22*in2(ramp(T_(f), 0, 9)), 95*in2(ramp(T_(f), 0, 10)))) @ M0 for f in FR], [T_(f) < 10 for f in FR])
    area('stage', (30, 330, 260), (60, 0, 50), 170, 1.5e6, '#BFD3FF', 110); area('warm', (-150, 160, 190), (0, 0, 50), 34, 9.5e5, '#FFD9A8', 34); area('rim', (240, -240, 220), (80, 0, 60), 120, 5.e5, '#5F90FF')
    pc = path_cam([(-3, (-78., 122., 84.), (6., 2., 50.), -3., 36, 5.6, (0, 10, 55)), (0, (-77., 120., 84.), (6., 2., 50.), -3., 36, 5.6, (0, 10, 55)), (20, (-66., 112., 80.), (14., 2., 50.), -1., 36, 5.6, (6, 14, 60)), (43, (-34., 132., 98.), (46., 0., 48.), 2., 32, 6.3, (40, 14, 60))]); Cam(cam, lambda f: pc(T_(f)), FR); return None, lambda f: dict(bloom=.10, vig=.18, contrast=1.07, ev=.35)

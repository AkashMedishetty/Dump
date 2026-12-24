"""0-64: one date on a small white plate, the last sun on its folds; the glass behind it throws its ring of light over the blue cloth, and the star light of the lattice creeps on.
500-512 (r06_open): out of the light of the lamp comes the wet edge of the date, and there is the first picture again."""
from ten.ramzan.things import *
BOUNCES = (12, 3); GLASS = (-4.2, 8.); AZ, EL = 82., 34.; SUN_ = 13.
def T_(f): return f-film.END if f > 300 else f
def pose(f):
    t = T_(f); u = in2(ramp(t, 42, 65)); az = float(spline(t, [(-12, -106), (0, -99.), (40, -86.), (64, -82.)])); el = float(spline(t, [(-12, 24), (0, 14.5), (42, 17.), (64, 20.)])); D = float(spline(t, [(-12, 9.), (0, 33.5), (42, 30.5), (64, 17.)])); a, e = math.radians(az), math.radians(el); T = Vector((-.9, .6, .0)); T = T.lerp(Vector((1.9, -.9, 1.7)), 1-smooth(ramp(t, -12, 0))); T = T.lerp(Vector((-3.5, 9.0, 11.5)), u); o = Vector((math.cos(a)*math.cos(e), math.sin(a)*math.cos(e), math.sin(e))); return dict(loc=tuple(T+o*D+Vector((0, 0, 5*u))), at=tuple(T), lens=50, roll=float(spline(t, [(-12, -8), (0, -4), (64, 0)])), fstop=float(spline(t, [(-12, 1.6), (-3, 5.5), (0, 7.1)])), focus=float(max(5., (T+o*D-Vector((1.4, -.8, 1.2))).length)))
def build(F):
    bpy.context.scene.cycles.transmission_bounces = 14; FR = list(F); cam = begin(50); s_ = daylight(az=AZ, el=EL, power=SUN_, hex_='#FFCF92', sky=.62, angle=.40); o, M, q = jaali(s_, (0, 2, 0), 60, 6.4, .95, (24, 24), 200, 12., (.6, .2)); d = Vector(s_['dir'])
    bake(o, FR, [Matrix.Translation(q.to_3x3() @ Vector((.030*T_(f), .045*T_(f), 0))) @ M for f in FR])
    im = light_map('ring', tuple(d)); k = SUN_/math.pi*math.sin(math.radians(EL)); rm, cm, dm = runner_mat(), china(), date_mat(); [cast(m, im, GLASS, d, k*z) for m, z in ((rm, 2.6), (cm, 1.), (dm, 1.))]
    mesh_obj('cloth', [(-190, -60, 0), (190, -60, 0), (190, 190, 0), (-190, 190, 0)], [(0, 1, 2, 3)], rm, False)
    plate_obj(5.3).location = (2.4, 0, 0); a = date(3, 5.4, 1.36); a.matrix_world = Matrix.Translation((2.4, 0, .34)) @ Matrix.Rotation(math.radians(24), 4, 'Z')
    G = turned_('glass', glass_prof(), clear('r-glass', 1.5), 160); W_ = turned_('water', water_prof(), clear('r-water', 1.333), 160)
    for x in (G, W_): x.location = (*GLASS, 0)
    for i, (x, y) in enumerate(((11, 34), (-9, 42), (4, 66), (24, 62), (-22, 74), (12, 98), (-8, 104))):          # the next places, far out of focus
        for me in (G.data, W_.data): link(bpy.data.objects.new('far', me)).location = (x, y, 0)
        p = link(bpy.data.objects.new('far', bpy.data.objects['plate'].data)); p.location = (x+7, y-9, 0)
    g = glow_screen('r-dusk', FR, None); g.location = (0, 185, 62)
    Cam(cam, pose, FR); return None, lambda f: dict(bloom=.12, vig=.16, contrast=1.06, sat=1.05)

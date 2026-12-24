"""56-112: no walls. Both wings of the gate swing out into the light; the lens goes through and stands in an open meadow with nothing on it."""
from ten.independence.things import *
from ten.independence.i01_lock import gate_paint, drops_on, iron, link_mesh, PITCH
from ten.independence import i03_one as O_
A = START['i02_gate']; BOUNCES = (4, 2); GY = -1120.; HW = 188.; Z0 = 110.; SWING = (2, 32)
def wing(sd, mat):
    """One wing, its hinge at the origin, reaching inwards; bars, two rails, a brace and a bowed top."""
    g = empty('wing'); w = HW-1.8; box = lambda n, sx, sy, sz, x, z, r=.3: rbox(n, sx, sy, sz, r, mat, 3, (-sd*x, 0, z), g); top = lambda x: 214+26*math.sin(math.pi/2*x/w); box('post', 4., 4., 232, 2., 118); box('stile', 3.4, 3.4, 236, w-2.4, 120)
    for i in range(1, 17): x = i*10.9; (x < w-6) and (box('bar', 2.4, 2.4, top(x)-8, x, 8+(top(x)-8)/2), mesh_obj('tip', *ball_part((-sd*x, 0, top(x)+3.4), 2.3, (1, 1, 1.7), 8, 14), mat, True, g))
    for z in (16., 69., 129.): rbox('rail', w-2, 1.6, 5.2, .3, mat, 3, (-sd*w/2, 0, z), g)
    tube('bow', [(-sd*x, 0, top(x)-9) for x in np.linspace(2, w-2, 40)], 1.7, mat, 14, 3, g); return g
def LENS():
    c = path_cam([(-3, (-26., GY-610., 92.), (0, GY, 142.), 0., 26, 9., (0, GY, Z0)), (10, (-14., GY-560., 94.), (0, GY, 140.), 0., 26, 9., (0, GY, Z0)), (20, (-4., GY-440., 98.), (0, GY+100., 128.), 0., 26, 9., (0, GY+60, Z0)), (30, (2., GY-150., 104.), (0, GY+300., 108.), 0., 26, 8., (0, GY+260, 80.)), (38, (-4., GY+200., 84.), (0, 0., 84.), 0., 27, 7., (0, -400., 40)), (49, (-24., -450., 36.), (0, 0, 54.), -2., 31, 6., (-30., -80, 30)), (59, (-29., -259., 19.), (0, 0, 40.), -3., 34, 5.6, (-46., 0, 40.))]); return lambda f: c(f-A)
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(30); cam.data.clip_end = 120000; cam.data.clip_start = 26.; s = daylight(az=O_.AZ(112), el=O_.EL(112), power=7.5, hex_='#FFE4B4', angle=.6); dawn(s); fn = LENS(); P = {f: fn(f) for f in FR}; H = {f: 30. for f in FR}; tf = turf(); hazed(tf, s, 5200.); hazed(grass_mat(), s, 5200.); dew_mat(); mesh_obj('ground', [(-60000, -60000, 0), (60000, -60000, 0), (60000, 60000, 0), (-60000, 60000, 0)], [(0, 1, 2, 3)], tf, False); trees(s)
    O0 = set(bpy.data.objects); sward(FR, P, H); [bpy.data.objects.remove(o) for o in list(set(bpy.data.objects)-O0) if o.location.y < GY+20]                          # the grass begins at the gate
    gp = gate_paint(); wl, k = fresh('i-limewash', '#F4F6FA', rough=.85, spec=.15)
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; Q = N('ShaderNodeNewGeometry').outputs['Position']; n1, n2 = noise(Q, .02, 6, .65), noise(Q, .35, 5, .7); K_(mix_(rng(n1, .4, .68, 0, 1, True), '#F6F7FB', '#CFDAEE'), b.inputs['Base Color']); K_(bump(M('ADD', n1, M('MULTIPLY', n2, .5)), .7, .8), b.inputs['Normal'])
    for sd in (-1, 1):
        rbox('pillar', 62, 62, 286, 2.5, wl, 4, (sd*(HW+34), GY+4, 143)); rbox('cap', 78, 78, 12, 2.5, wl, 4, (sd*(HW+34), GY+4, 291)); ball('orb', 21, wl, (sd*(HW+34), GY+4, 316), 48); rbox('wall', 900, 34, 236, 2.5, wl, 4, (sd*(HW+34+480), GY+4, 118)); rbox('coping', 900, 44, 9, 2., wl, 3, (sd*(HW+34+480), GY+4, 240))
    st, k = fresh('i-flag', '#9FB0CC', rough=.6, spec=.4)
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; Q = N('ShaderNodeNewGeometry').outputs['Position']; n1 = noise(Q, .03, 6, .65); K_(mix_(rng(n1, .35, .7, 0, 1, True), '#B6C3DA', '#7F91B4'), b.inputs['Base Color']); K_(rng(noise(Q, .012, 3, .5), .42, .6, .08, .7), b.inputs['Roughness']); K_(bump(n1, .4, .6), b.inputs['Normal'])
    g_ = np.random.default_rng(3)
    for i in range(-8, 9):
        for j in range(0, 14): rbox('slab', 78, 56, 8, 1.6, st, 3, (i*80+(40 if j % 2 else 0), GY-40-j*58, -3.4+g_.uniform(-.5, .5)))
    op = lambda f: 112*(lambda u: 1-(1-u)**2.6)(ramp(T_(f), *SWING))+2.*math.exp(-max(0, T_(f)-SWING[1])/6.)*math.sin(max(0, T_(f)-SWING[1])*.7)
    for sd in (-1, 1):
        w = wing(sd, gp); bake(w, FR, [Matrix.Translation((sd*HW, GY, 0)) @ Matrix.Rotation(math.radians(-sd*op(f)*(1. if sd > 0 else .96)), 4, 'Z') for f in FR]); r = drops_on([(-sd*(HW-3.4)-1.5, -sd*(HW-3.4)+1.5, -1.74, 60, 190)], 120, 5+sd); r.parent = w
    area('sky', (0, GY-260, 330), (0, GY, 100), 300, 2.2e5, '#A9C6FF')
    global WHERE; WHERE = dict(); Cam(cam, fn, FR); return None, lambda f: dict(bloom=.12+.10*math.sin(math.pi*ramp(T_(f), 4, 34)), vig=.14, contrast=1.10, sat=1.05)

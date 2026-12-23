"""75-150. The plaster is three hundred bricks. A wave runs through them, blue light stands in the gaps, whole columns play like piano keys on the beat. The lens glides along the surface."""
from ten.wall.things import *
A = START['a02_brick']; BX, BZ, NX, NZ = 56., 24.32, 13, 50; X0 = -BX*NX/2
def cells():
    C = []
    for r in range(NZ):
        z0, z1 = r*BZ, (r+1)*BZ; xs = [X0+i*BX for i in range(NX+1)] if r % 2 == 0 else [X0]+[X0+(i+.5)*BX for i in range(NX)]+[-X0]
        for a, b in zip(xs[:-1], xs[1:]): C.append([(a, z0), (b, z0), (b, z1), (a, z1)])
    return C
SIDES = [[(-790, -60), (X0, -60), (X0, 1450), (-790, 1450)], [(-X0, -60), (790, -60), (790, 1450), (-X0, 1450)], [(X0, NZ*BZ), (-X0, NZ*BZ), (-X0, 1450), (X0, 1450)], [(X0, -60), (-X0, -60), (-X0, 0), (X0, 0)]]
KEYS = ((15, (-168, 0, 168)), (30, (-280, -56, 112, 280)), (45, (-224, -112, 56, 224)), (60, (-168, 0, 168)))          # frame of the shot, columns that answer
def out(t, x, z):
    """How far a brick stands out of the wall (cm, towards us)."""
    r = math.hypot(x+80, (z-600)*.9); d = t-r/31.; a = 46*math.exp(-((d-7.5)/4.2)**2)*(.75+.5*hash1(int(x*3+z), 4)) if t < 45 else 0
    h = 0.
    for k, (t0, cs) in enumerate(KEYS):
        for c in cs:
            if abs(x-c) < 29: q = t-t0-.018*abs(z-600+60*math.sin(c)); h += 58*(ramp(q, -2.5, 0) if q < 0 else math.exp(-(q/6.5)**1.5))*(.72+.28*math.cos((z-600)/150.+c))
    n = 5*max(0, math.sin(x*.021+z*.013+t*.16))*ramp(t, 12, 25)*(1-ramp(t, 62, 71)); return (max(a, 0)+max(h, 0)+n)*(1-smooth(ramp(t, 66, 74)))
def gap(t, x, z): r = math.hypot(x+80, z-600); return smooth(ramp(t, r/75.-1, r/75.+3))*(1-smooth(ramp(t, 69, 74)))
def build(F):
    FR = list(F); cam = begin(27); M = plasters(); S = solids(); C = cells(); Q = cut(S, C, 'bricks'); W_ = cut(S, SIDES, 'sides'); [piece('side', q, M) for q in W_ if q]; ground(); evening_ = world('#1E5BFF', None, .9)
    for c, q in zip(C, Q):
        if not q: continue
        o = piece('brick', q, M); x, z = (c[0][0]+c[1][0])/2, (c[0][1]+c[2][1])/2; w = c[1][0]-c[0][0]; K = []
        for f in FR: t = f-A; g = gap(t, x, z); s = 1-2.0*g/BZ; sx = 1-2.0*g/w; K.append(Matrix.Translation((x, -out(t, x, z), z)) @ Matrix.Diagonal((sx, 1, s, 1)) @ Matrix.Translation((-x, 0, -z)))
        bake(o, FR, K)
    from ten.wall.a01_off import sweep_
    em = glow('w-gap', '#1F55FF', FR, lambda f: 7.*(1+.7*max(math.exp(-max(f-A-t0, 0)/5.)*(f-A >= t0) for t0, _ in KEYS))); P = plate(); n = len(P[0])//2; F_ = [f for f in P[1] if len(f) == 3 and max(f) < n]; mesh_obj('light', [(x, 33., z) for x, y, z in P[0][:n]], F_, em, False)
    p = spot('projector', sweep_(75), (0, 0, 660), 5.0e7, '#FFF8EC', 95, 3.5, .3); K = []
    for f in FR: t = f-A; q = Vector(sweep_(75))+Vector((mix(0, 120, smooth(t/75)), mix(0, -260, smooth(t/75)), mix(0, 380, smooth(t/75)))); K.append(Matrix.Translation(q) @ (Vector((0, 0, 640))-q).to_track_quat('-Z', 'Y').to_matrix().to_4x4())
    bake(p, FR, K)
    pc = path_cam([(-3, (-294., -352., 655.), (60., 0., 575.), -5.6, 27, 9.), pose(0, P75, 9.), (16, (-250., -210., 610.), (110., 10., 560.), -5., 25, 9.), (34, (-90., -190., 560.), (190., 20., 640.), 5., 24, 9.), (52, (90., -330., 440.), (30., 0., 560.), 3., 27, 9.), (66, (60., -720., 330.), (0., 0., 440.), .5, 33, 10.), pose(75, P150), (79, (36., -846., 302.), (0, 0, 402.), 0., 35, 11.)])
    Cam(cam, lambda f: pc(f-A), FR); return None, lambda f: dict(bloom=.12, thr=1.2, vig=.15, contrast=1.10, clean=.5)

"""364-442: the arrow folds itself into a dart, shoots up into the sun, bursts open: a certificate. It rocks down through the light like a leaf, its writing goes before it as a shadow, and it lies down on the spectacles."""
from ten.hi.things import *
from ten.hi import h04_way as W
A = START['h05_cert']; BOUNCES = (5, 3); GO, OPEN_, LAND = 12, 25, 63
P0 = W.walk(A).translation; C0 = Vector((1.5, 17., 45.)); AZ, EL = 97., 41.
def dart(f):
    t = f-A
    if t >= OPEN_: return None
    a = back(ramp(t, 1, 9), 1.3); u = in2(ramp(t, GO, OPEN_+1)); M0 = W.walk(A)
    if t < GO: q = M0.to_quaternion().slerp((Matrix.Rotation(math.radians(8), 4, 'Z') @ Matrix.Rotation(math.radians(58), 4, 'X')).to_quaternion(), smooth(ramp(t, 3, GO))); return Matrix.Translation(P0+Vector((0, -.8*math.sin(math.pi*ramp(t, 6, GO+3)), 1.6*a))) @ q.to_matrix().to_4x4() @ Matrix.Rotation(math.radians(360*smooth(ramp(t, 2, 10))), 4, 'Y')
    S = P0+Vector((0, -.8*math.sin(math.pi*ramp(t, 6, GO+3)), 1.6)); return Matrix.Translation(S.lerp(C0, u)) @ Matrix.Rotation(math.radians(8), 4, 'Z') @ Matrix.Rotation(math.radians(58), 4, 'X') @ Matrix.Rotation(math.radians(400*u), 4, 'Y')
def leaf_(f):
    t = f-A
    if t < OPEN_-.5: return None
    e = CERT_AT.translation; u = ramp(t, 33, LAND); s = back(ramp(t, OPEN_-.5, 32), 1.4); w = math.sin(u*math.pi*3.)*(1-u)**.35; d = 1-(1-u)**1.0; h = mix(C0.z, e.z, smooth(u)*.35+u*.65)+2.2*abs(math.cos(u*math.pi*3))*(1-u)*u*2
    p = Vector((mix(C0.x, e.x, smooth(u))+7.5*w, mix(C0.y, e.y, smooth(u)), h)); tip = mix(131, 17, smooth(ramp(t, 31, 50))); r = -24*math.cos(u*math.pi*3.)*(1-u)*ramp(u, 0, .12)*(1 if u < 1 else 0); st = 1.2*math.exp(-(t-LAND)/3.)*math.sin((t-LAND)*1.5) if t > LAND else 0
    return Matrix.Translation(p) @ Matrix.Rotation(math.radians(9*u), 4, 'Z') @ Matrix.Rotation(math.radians(tip+st), 4, 'X') @ Matrix.Rotation(math.radians(r-3*u), 4, 'Y') @ Matrix.Rotation(math.radians(200*(1-ramp(t, OPEN_-.5, 31))**2), 4, 'Z') @ Matrix.Scale(max(.12, s), 4)
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(28); az = lambda f: AZ; s_ = room(az=AZ, el=EL, at_=(2, 28, 0), leaves=24, pitch=(40., 40.), bar=1.7, shift=(-2, 6), spread=36, seed=5, dist=130, power=5.4, wall_=420.); cloth(); phone_(FR, (('s3', -99),)); chai_(FR, flag=lambda f: W.flag(400)); spectacles(); biscuits(); marigold(); map_(FR, one, one)
    arrow_(FR, dart, lambda f: mix(20, 64, ramp(T_(f), 4, 10)) if T_(f) < 10 else 64-34*ramp(T_(f), 10, 13), lambda f: smooth(ramp(T_(f), 3, 9))); cert_(FR, leaf_, lambda f: 9.+46*math.exp(-max(0, T_(f)-26)/4.)+10*math.sin(T_(f)*.42)*(1-ramp(T_(f), 40, LAND)), lambda f: 1-back(ramp(T_(f), 25, 32), 1.2))
    d = -Vector(s_['dir']); q = ball('sun', 34., emission('h-sun', '#FFF2D8', 60.), tuple(d*900), 32); q.visible_diffuse = q.visible_glossy = q.visible_shadow = False
    area('front', (0, -20, 30), (0, 17, 30), 40, 14000., '#EAF0FF')
    k0, k1 = W.pose(101), W.pose(104); K = lambda k, t: (t, k['loc'], k['at'], k['roll'], k['lens'], k['fstop'], k['focus'])
    pc = path_cam([K(k0, -3), K(k1, 0), (11, (-9., 2.0, 6.0) if False else (-8.6, 17.4, 4.6), (-9.4, 6., 3.4), 0., 27, 9., (-9.4, 8., 2.)), ])
    pb = path_cam([(0, (-2., -10., 7.), (-6., 8., 4.), 0., 30, 8., (-9.4, 8., 2.)), (10, (-1.5, -14., 6.), (-7.6, 8., 5.5), -3., 30, 8., (-9.4, 8., 2.)), (19, (0., -17., 8.), (-2., 12., 24.), -2., 31, 8., (0, 14, 30)), (27, (1., -18., 11.), (1.4, 17., 42.), 0., 34, 9., (1.5, 17., 45.)), (36, (1., -17., 22.), (2., 18., 40.), 0., 34, 9., (1.5, 18, 42)), (50, (3., -8., 47.), (6., 27., 16.), 2., 32, 9., (6, 28, 18)), (63, (7., 5., 38.), (9., 34., 1.), 3., 32, 9., (11, 38, 3)), (81, (7.4, 7., 34.), (9.4, 35.6, 1.), 2., 32, 9., (11, 38, 3))])
    def fn(f): return pb(T_(f))
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.10, vig=.13, contrast=1.07, sat=1.03)

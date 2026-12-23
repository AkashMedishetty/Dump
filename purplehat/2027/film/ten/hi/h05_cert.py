"""364-442: the arrow folds itself into a dart, shoots up into the sun, bursts open: a certificate. It rocks down through the light like a leaf, its writing goes before it as a shadow, and it lies down on the spectacles."""
from ten.hi.things import *
from ten.hi import h04_way as W
A = START['h05_cert']; BOUNCES = (4, 2); GO, OPEN_, LAND = 12, 25, 63
P0 = W.walk(A).translation; C0 = Vector((1.5, 17., 45.)); AZ, EL = 97., 41.
WAY = [(GO-1, P0+Vector((0, -.6, 1.6))), (GO+1.5, P0+Vector((-.4, -2.2, 4.2))), (16, (-19., 5., 13.)), (19.5, (-17., 24., 27.)), (23, (-5., 24., 39.)), (OPEN_+1, C0)]
def fly(t): return Vector(tuple(spline(t, [(a, np.array(p, float)) for a, p in WAY])))
def dart(f):
    t = f-A
    if t >= OPEN_: return None
    M0 = W.walk(A)
    if t < GO: q = M0.to_quaternion().slerp((Matrix.Rotation(math.radians(178), 4, 'Z') @ Matrix.Rotation(math.radians(55), 4, 'X')).to_quaternion(), smooth(ramp(t, 3, GO))); return Matrix.Translation(P0+Vector((0, .9*math.sin(math.pi*ramp(t, 6, GO))-.6*ramp(t, GO-2, GO-1), 1.6*back(ramp(t, 1, 8), 1.3)))) @ q.to_matrix().to_4x4() @ Matrix.Rotation(math.radians(360*smooth(ramp(t, 2, 10))), 4, 'Y')
    v = (fly(t+.4)-fly(t-.4)).normalized(); return Matrix.Translation(fly(t)) @ v.to_track_quat('Y', 'Z').to_matrix().to_4x4() @ Matrix.Rotation(math.radians(30*(t-GO)), 4, 'Y') @ Matrix.Scale(1+.5*ramp(t, 16, OPEN_), 4)
def leaf_(f):
    t = f-A
    if t < OPEN_-.5: return None
    e = CERT_AT.translation; u = ramp(t, 33, LAND); s = back(ramp(t, OPEN_-.5, 32), 1.4); w = math.sin(u*math.pi*3.)*(1-u)**.35; d = 1-(1-u)**1.0; h = mix(C0.z, e.z, smooth(u)*.35+u*.65)+2.2*abs(math.cos(u*math.pi*3))*(1-u)*u*2
    p = Vector((mix(C0.x, e.x, smooth(u))+7.5*w, mix(C0.y, e.y, smooth(u)), h)); tip = mix(131, 17, smooth(ramp(t, 31, 50))); r = -24*math.cos(u*math.pi*3.)*(1-u)*ramp(u, 0, .12)*(1 if u < 1 else 0); st = 1.2*math.exp(-(t-LAND)/3.)*math.sin((t-LAND)*1.5) if t > LAND else 0
    return Matrix.Translation(p) @ Matrix.Rotation(math.radians(9*u), 4, 'Z') @ Matrix.Rotation(math.radians(tip+st), 4, 'X') @ Matrix.Rotation(math.radians(r-3*u), 4, 'Y') @ Matrix.Rotation(math.radians(200*(1-ramp(t, OPEN_-.5, 31))**2), 4, 'Z') @ Matrix.Scale(max(.12, s), 4)
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(28); az = lambda f: AZ; s_ = room(az=AZ, el=EL, at_=(2, 28, 0), leaves=24, pitch=(40., 40.), bar=1.7, shift=(-2, 6), spread=36, seed=5, dist=130, power=6.4, walls=(1, 2, 3)); cloth(); phone_(FR, (('s3', -99),)); chai_(FR, flag=lambda f: W.flag(400)); spectacles(); biscuits(); marigold(); map_(FR, one, one)
    arrow_(FR, dart, lambda f: mix(20, 64, ramp(T_(f), 4, 10)) if T_(f) < 10 else 64-34*ramp(T_(f), 10, 13), lambda f: smooth(ramp(T_(f), 3, 9))); cert_(FR, leaf_, lambda f: 9.+46*math.exp(-max(0, T_(f)-26)/4.)+10*math.sin(T_(f)*.42)*(1-ramp(T_(f), 40, LAND)), lambda f: 1-back(ramp(T_(f), 25, 32), 1.2))
    sky_(-Vector(s_['dir']))
    area('front', (0, -20, 30), (0, 17, 30), 40, 14000., '#EAF0FF')
    k0, k1 = W.pose(101), W.pose(104); K = lambda k, t: (t, k['loc'], k['at'], k['roll'], k['lens'], k['fstop'], k['focus'])
    pl = [(-3, k0['loc']), (0, k1['loc']), (10, (-9.2, 16.6, 5.4)), (16, (-5., 6., 12.)), (22, (.5, -9., 12.)), (28, (1.2, -15., 13.)), (36, (1., -16., 24.)), (50, (3., -8., 47.)), (63, (7., 5., 38.)), (81, (7.4, 7., 34.))]; pa = [(-3, k0['at']), (0, k1['at']), (10, tuple(P0+Vector((0, -1, 2.)))), (13, tuple(fly(13))), (16, tuple(fly(16.5))), (19.5, tuple(fly(20))), (23, tuple(fly(23.4))), (28, (1.4, 17., 42.5)), (36, (2., 18., 40.)), (50, (6., 27., 16.)), (63, (9., 34., 1.)), (81, (9.4, 35.6, 1.))]
    def fn(f):
        t = T_(f); at_ = spline(t, [(a, np.array(p, float)) for a, p in pa]); l = spline(t, [(a, np.array(p, float)) for a, p in pl]); at_ = at_+(np.array(leaf_(f).translation[:])*np.array([.95, 1, 1])-at_)*.95*smooth(ramp(t, 26, 31))*(1-smooth(ramp(t, 46, 62))) if t >= OPEN_ else at_; fo = tuple(fly(t)) if GO < t < OPEN_ else tuple(leaf_(f).translation) if t >= OPEN_ else W.pose(104)['focus']; return dict(loc=tuple(l), at=tuple(at_), roll=float(spline(t, [(0, 0.), (15, -10.), (24, 2.), (40, 0.), (63, 3.), (81, 2.)])), lens=float(spline(t, [(0, 26.), (14, 27.), (28, 33.), (81, 32.)])), fstop=9., focus=fo)
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.10, vig=.13, contrast=1.07, sat=1.03)

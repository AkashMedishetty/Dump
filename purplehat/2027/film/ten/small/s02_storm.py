"""120-180. The flap was enough. The galleon comes over the crest of a wave as high as its masts and plunges down at the lens. Lightning."""
from ten.small.gale import *
A = A2; SPP = 1.; g0 = np.random.default_rng(2)
def crest(f): return 66.-.36*(f-A)                                                           # the wave comes closer
def wall(x, y, f):
    """The one wave: gentle behind, steep in front, its edge uneven."""
    S = SEA.at(clock(f)); yc = crest(f)+5.*np.sin(x*.043+.8)+2.2*np.sin(x*.117+f*.01); d = y-yc; h = 25.*np.where(d < 0, np.exp(-(np.abs(d)/17.)**2.1), np.exp(-(d/46.)**2)); k = .45+.55*np.exp(-(d/40.)**2); hz = S.look(S.Z, x, y); h2 = S.look(S.Z, x*4.1+7, y*4.1+3); rill = .55*np.sin(x*1.3+2.2*np.sin(d*.11+x*.09)+1.7*np.sin(x*.31))*np.exp(-((d+11.)/11.)**2); return h+rill+(S.amp*.62*hz+S.small*1.3*h2)*k+2.2*np.sin(y*.045+x*.02+f*.02)*(d < -30), hz, np.full_like(x, 9.)
def froth(x, y, f): yc = crest(f)+5.*np.sin(x*.043+.8)+2.2*np.sin(x*.117+f*.01); d = y-yc; S = SEA; sx, sy = keel(f); q = np.abs(x-sx-(y-sy)*-.30)/6.5; v = np.exp(-(q-1.05)**2/.09)*ss(y, sy-24, sy-12)*(1-ss(y, sy+6, sy+34)); return .95*np.exp(-((d+1.)/2.4)**2)+.95*np.exp(-((d+9.)/9.)**2)*np.clip(.15+.75*S.look(S.Z, x*3.1, y*.35)+.35*np.sin(x*1.3+2.2*np.sin(d*.11+x*.09)), 0, 1)+1.1*v
def keel(f): t = f-A; return -2.+.055*t, crest(f)+31.-1.02*t+.0010*t*t
def Hw(x, y, f): return float(wall(np.array([x*1.]), np.array([y*1.]), f)[0][0])
def pose(f):
    t = f-A; w = in3(1-ramp(t, -2, 8)); y = float(spline(t, [(-4, 16.), (14, 9.), (34, 0.), (64, -9.)])); x = 3.5+.035*t; z = max(2.6, Hw(x, y+2., f)*.75+2.4); return dict(loc=(x, y, z), at=(mix(-3., -1.5, ramp(t, 0, 60))-34*w, 62., mix(30., 22., smooth(ramp(t, 0, 60)))+26*w), lens=mix(23., 20., smooth(ramp(t, 4, 60))), roll=-9+7*math.sin(t*.09)-24*w, fstop=8., focus=(-4., 62., 20.))
def build(F):
    FR = list(F); cam = begin(22); cam.data.clip_end = 9000; r = empty('ship'); [link(o, r) for o in model('dutch_ship_large_01').values()]; [haze(m, AIR, D*1.8, 25., .93) for o in r.children for m in o.data.materials if m]
    for f in FR: x, y = keel(f); z = .5*Hw(x, y, f)+.25*(Hw(x+3, y-10, f)+Hw(x-3, y+10, f)); s = (Hw(x+3., y-11, f)-Hw(x-3., y+11, f))/22.; M = Matrix.Translation((x, y, z-1.6)) @ Matrix.Rotation(math.radians(24), 4, 'Z') @ Matrix.Rotation(-math.atan(s)*.85+.05*math.sin(f*.2), 4, 'X') @ Matrix.Rotation(math.radians(11+5*math.sin(f*.11)), 4, 'Y'); r.matrix_world = M @ Matrix.Diagonal((1.75, 1.75, 1.75, 1)); r.keyframe_insert('location', frame=f); r.keyframe_insert('rotation_euler', frame=f)
    lights(FR); w, rn = Water(), Rain(3600); w.fn, w.more = wall, froth; Cam(cam, pose, FR); g = np.random.default_rng(8); B = bolt((-52., 330., 270.), (-20., 320., 0.), g, .5); bk = area('back', (40., 210., 90.), (0., 60., 18.), 60., 0., '#BFE0FF'); bk.visible_camera = False; ft = area('front', (30., -30., 60.), (0., 60., 14.), 40., 0., '#A9C6DC'); ft.visible_camera = ft.visible_glossy = False
    for f in FR: v = not (150 <= f < 157); [(setattr(o, 'hide_render', v), o.keyframe_insert('hide_render', frame=f)) for o in B]; k = flash(f); bk.data.energy = 420000*(.45+1.2*k); ft.data.energy = 240000*(.40+1.0*k); [q.data.keyframe_insert('energy', frame=f) for q in (bk, ft)]
    # spray torn off the crest and thrown up by the bow
    n = 26000; q0 = g0.random((n, 6)); sp = cloud('spray', np.zeros((n, 3)), np.full(n, .02), np.full((n, 3), .85), None, .5); pa, ra = sp.data.attributes['position'], sp.data.attributes['radius']
    def each(f):
        M = cam.matrix_world; w.lay(f, M.translation, heading(M)); rn.lay(f, M.translation, M.to_3x3() @ Vector((1, 0, 0))); t = f/24.; a = (q0[:, 0]+t*(.5+.5*q0[:, 1])) % 1.; m = n//2; X = np.empty((n, 3)); x = (q0[:m, 2]-.5)*150; yc = crest(f)+5.*np.sin(x*.043+.8)+2.2*np.sin(x*.117+f*.01); X[:m] = np.stack([x+a[:m]*5, yc-1-a[:m]*13-(q0[:m, 3])*2, wall(x, yc, f)[0]+.4+7*a[:m]*(1-a[:m])*q0[:m, 4]+a[:m]*1.2], 1); sx, sy = keel(f); b = a[m:]; an = (q0[m:, 2]-.5)*2.6; v = 4+13*q0[m:, 3]; X[m:] = np.stack([sx+4.2+np.sin(an)*b*v+(q0[m:, 5]-.5)*3, sy-17-np.cos(an)*b*v*.8, Hw(sx+4, sy-17, f)+1+b*(6+15*q0[m:, 4])*(1-b)*1.7], 1); pa.data.foreach_set('vector', np.float32(X).ravel()); ra.data.foreach_set('value', np.float32((.018+.075*q0[:, 5]**4)*(1-.6*a)*(1.+.02*0))); sp.data.update_tag()
    return each, lambda f: dict(grade(f), ev=1.0)

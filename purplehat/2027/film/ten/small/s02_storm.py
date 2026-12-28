"""120-180. The flap was enough. The galleon comes over the crest of a wave as high as its masts and plunges down at the lens. Lightning."""
from ten.small.gale import *
from ten.small.spray import Spray
A = A2; SPP = 1.; BOUNCES = (5, 2, 3, 6, 40)
def crest(f): return 66.-.36*(f-A)                                                           # the wave comes closer
def wall(x, y, f):
    """The one wave: gentle behind, steep in front, its edge uneven."""
    S = SEA.at(clock(f)); yc = crest(f)+5.*np.sin(x*.043+.8)+2.2*np.sin(x*.117+f*.01); d = y-yc; h = 25.*np.where(d < 0, np.exp(-(np.abs(d)/17.)**2.1), np.exp(-(d/46.)**2)); k = .45+.55*np.exp(-(d/40.)**2); hz = S.look(S.Z, x, y); h2 = S.look(S.Z, x*4.1+7, y*4.1+3); rill = .55*np.sin(x*1.3+2.2*np.sin(d*.11+x*.09)+1.7*np.sin(x*.31))*np.exp(-((d+11.)/11.)**2); return h+rill+(S.amp*.62*hz+S.small*1.3*h2)*k+2.2*np.sin(y*.045+x*.02+f*.02)*ss(-d, 24., 52.), hz, np.full_like(x, 9.)
def froth(x, y, f): yc = crest(f)+5.*np.sin(x*.043+.8)+2.2*np.sin(x*.117+f*.01); d = y-yc; S = SEA; sx, sy = keel(f); q = np.abs(x-sx-(y-sy)*-.30)/6.5; v = np.exp(-(q-1.05)**2/.09)*ss(y, sy-24, sy-12)*(1-ss(y, sy+6, sy+34)); n1 = S.look(S.Z, x*5.3+11, y*5.3); n2 = S.look(S.Z, x*1.9, y*.5+3); return np.clip(.74*np.exp(-((d+1.)/2.2)**2)*(.75+.25*n1)+.62*np.exp(-((d+10.)/11.)**2)*np.clip(.30+.42*n2+.22*n1, 0, 1)+.70*v*np.clip(.72+.35*n1+.2*n2, 0, 1.1)+.20*np.clip(.2+.5*n2, 0, 1)*np.exp(-((d+30.)/30.)**2), 0, .92)
def keel(f): t = f-A; return -2.+.055*t, crest(f)+31.-1.02*t+.0010*t*t
def Hw(x, y, f): return float(wall(np.array([x*1.]), np.array([y*1.]), f)[0][0])
def pose(f):
    t = f-A; w = in3(1-ramp(t, -2, 8)); y = float(spline(t, [(-4, 16.), (14, 9.), (34, 0.), (64, -9.)])); x = 3.5+.035*t; z = max(2.6, Hw(x, y+2., f)*.75+2.4); return dict(loc=(x, y, z), at=(mix(-3., -1.5, ramp(t, 0, 60))-34*w, 62., mix(30., 22., smooth(ramp(t, 0, 60)))+26*w), lens=mix(23., 20., smooth(ramp(t, 4, 60))), roll=-9+7*math.sin(t*.09)-24*w, fstop=8., focus=(-4., 62., 20.))
def build(F):
    FR = list(F); cam = begin(22); cam.data.clip_end = 9000; r = empty('ship'); [link(o, r) for o in model('dutch_ship_large_01').values()]; [haze(m, AIR, D*1.8, 25., .93) for o in r.children for m in o.data.materials if m]
    for f in FR: x, y = keel(f); z = .5*Hw(x, y, f)+.25*(Hw(x+3, y-10, f)+Hw(x-3, y+10, f)); s = (Hw(x+3., y-11, f)-Hw(x-3., y+11, f))/22.; M = Matrix.Translation((x, y, z-1.6)) @ Matrix.Rotation(math.radians(24), 4, 'Z') @ Matrix.Rotation(-math.atan(s)*.85+.05*math.sin(f*.2), 4, 'X') @ Matrix.Rotation(math.radians(11+5*math.sin(f*.11)), 4, 'Y'); r.matrix_world = M @ Matrix.Diagonal((1.75, 1.75, 1.75, 1)); r.keyframe_insert('location', frame=f); r.keyframe_insert('rotation_euler', frame=f)
    lights(FR); w, rn = Water(), Rain(3600); w.fn, w.more = wall, froth; matt(w.o); Cam(cam, pose, FR); g = np.random.default_rng(8); B = bolt((-52., 330., 270.), (-20., 320., 0.), g, .5); bk = area('back', (40., 210., 90.), (0., 60., 18.), 60., 0., '#BFE0FF'); bk.visible_camera = False; ft = area('front', (30., -30., 60.), (0., 60., 14.), 40., 0., '#A9C6DC'); ft.visible_camera = ft.visible_glossy = False
    for f in FR: v = not (150 <= f < 157); [(setattr(o, 'hide_render', v), o.keyframe_insert('hide_render', frame=f)) for o in B]; k = flash(f); bk.data.energy = 420000*(.45+1.2*k); ft.data.energy = 240000*(.40+1.0*k); [q.data.keyframe_insert('energy', frame=f) for q in (bk, ft)]
    # spray torn off the crest by the wind, and thrown up where the bow cuts the water
    bow = Spray('bow', 1700, 46, 1.25, 8, (.018, .80, .10), 230, (.6, 3.0), .20, (.085, .55), beats=3); rim = Spray('rim', 1500, 22, 1.5, 9, (.012, .75, .06), 260, (.9, 3.6), .20, (.14, .5), 5.); H_ = math.radians(24); ahead, side = np.array([math.sin(H_), -math.cos(H_)]), np.array([math.cos(H_), math.sin(H_)])
    def edge(x, f): return crest(f)+5.*np.sin(x*.043+.8)+2.2*np.sin(x*.117+f*.01)
    def each(f):
        M = cam.matrix_world; E = M.translation; w.lay(f, E, heading(M)); rn.lay(f, E, M.to_3x3() @ Vector((1, 0, 0))); sx, sy = keel(f); stem = np.array([sx+4.2, sy-17.]); h0 = Hw(*stem, f); go = [(a-b)*24. for a, b in zip((*keel(f+.5), Hw(keel(f+.5)[0]+4.2, keel(f+.5)[1]-17, f+.5)), (*keel(f-.5), Hw(keel(f-.5)[0]+4.2, keel(f-.5)[1]-17, f-.5)))]
        def cut(q, t0, age):
            """Along both cheeks of the bow; every time it hits the water it throws more."""
            s = q[:, 0]**1.4; k = np.where(q[:, 1] < .5, -1., 1.); hit = .50+.50*np.abs(np.sin(t0*3.3+.6))**3+.35*np.exp(-((t0*24-153)/4.)**2); o = 5.2*np.sqrt(s); xy = stem-ahead*(s*12.)[:, None]+side*(k*o)[:, None]; P = np.c_[xy, h0-.4+1.2*q[:, 5]+s*1.0]; out = (3.+9.*q[:, 2]**1.5)*hit; V = np.c_[side*(k*out)[:, None]-ahead*(1.+9.*q[:, 3])[:, None], (6.+16.*q[:, 4]**1.15)*hit*(1-.40*s)]; return P, V
        def blow(q, t0, age): x = (q[:, 0]-.5)*150; y = edge(x, f)-.6-1.5*q[:, 1]; return np.c_[x, y, wall(x, y, f)[0]+.1], np.c_[2+3*q[:, 2], -3-5*q[:, 3], 1.6+4.2*q[:, 4]**1.6]
        bow.lay(f, cut, E, (5., 3., 1.), 1.3, go, lambda X: wall(X[:, 0], X[:, 1], f)[0]); rim.lay(f, blow, E, (8., -13., 1.5), .7, (0, -8.6, 0))
    return each, lambda f: dict(grade(f), ev=1.0)

"""396-444 August. Electric-blue silk lies over the digits like a second skin. On the beat somebody pulls it away (sim_silk.py): polished chrome."""
from ten.year27.things import *
from room.night import satin
A = START['y08_silk']; K_ = .07; HI_ = 3.; SIM = '/opt/phe/work/sim/silk27.npz'; EL = 74.; GO = 5.
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(50); e = math.radians(EL); L = Lens(K_, 50, (0, -math.cos(e), math.sin(e)), at=(0, 0, HI_), fstop=11., size=1.); s_ = daylight(az=215, el=38, power=4.6, hex_='#FFE9C6', sky_hex='#2F6BFF', sky=.62, angle=.5); gobo(s_, (2, 2, 0), 220, (2, 3), (46., 50.), 2.4, 24, 5, 34, (16, 24), 700.)
    fl = coat('y-table', '#F6F7FA', .22, .03, spec=.5); mesh_obj('floor', [(-400, -400, 0), (400, -400, 0), (400, 400, 0), (-400, 400, 0)], [(0, 1, 2, 3)], fl, False); ch = chrome('y-chrome', '#F1F3F8', .045)
    for i, (c, L_) in enumerate(outlines()): o = smooth_by_angle(solid_digit('d%d' % i, L_, K_, HI_, .42, ch)); o.rotation_euler = (0, 0, 0); o.location = (0, 0, HI_/2)
    q = np.load(SIM); P = q['P']; ny, nx = q['n']; i = np.arange(nx*ny).reshape(ny, nx); F_ = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); n = len(P)
    def at(t):
        x = max(0., t-GO)*1.12; a = int(min(x, n-1)); b = min(a+1, n-1); u = min(x, n-1)-a; return (P[a]*(1-u)+P[b]*u).astype(float)
    if T_(FR[0]) < GO+(n-2)/1.12: o = mesh_obj('silk', at(T_(FR[0])), [tuple(f) for f in F_], satin('y-silk', '#0A44DC', '#3B8BFF')); shape_anim(o, FR, [at(T_(f)) for f in FR]); s = o.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = 1; bake(o, FR, [Matrix.Identity(4)]*len(FR), [GO+(n-2)/1.12 > T_(f) for f in FR])
    P_ = type('P', (), dict(M=Matrix.Identity(4))); mirror(P_, (-60, 60, 90), (0, 0, 0), 60, 130, 3.2); mirror(P_, (90, 20, 70), (0, 0, 0), 30, 150, 2.6, '#FFE2AE'); mirror(P_, (0, -110, 60), (0, 0, 0), 120, 22, 2.4); mirror(P_, (0, 130, 50), (0, 0, 0), 200, 20, 2.8); mirror(P_, (-20, 10, 160), (0, 0, 0), 26, 60, 1.6)
    area('silk', (-70, 90, 90), (0, 0, 0), 60, 1.3e5, '#FFFFFF', 160); L.go(cam, FR); return None, lambda f: dict(bloom=.09, vig=.13, contrast=1.10, sat=1.03)

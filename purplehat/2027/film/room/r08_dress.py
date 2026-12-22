"""378-426. A sheet of electric-blue satin lies over the words like a second skin. On the beat somebody pulls it away: real cloth, every fold computed (sim_satin.py). Under it the letters stand in fresh lacquer."""
from room.kit import *
from room.night import satin
from room.dress_words import words
A = START['r08_dress']; SIM = '/opt/phe/work/sim/satin.npz'
def build(F):
    FR = list(F); T_ = lambda f: f-A; w = World('white', (), ring=False, lit=(4, 6), at_u=.5, win=(270, 46, 560), pitch=440., bars=(0, 2), fill=.42, power=9.6); lq = principled('r-lacquer', '#1048E0', rough=.10, spec=.5, coat=1., coat_rough=.03); L_ = words(1., lq); [o.data.materials.clear() or o.data.materials.append(lq) for o in L_]
    q = np.load(SIM); P = q['P']; ny, nx = q['n']; i = np.arange(nx*ny).reshape(ny, nx); F_ = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); n = len(P)
    def at(t):
        x = max(0., t-11.)*1.15; a = int(min(x, n-1)); b = min(a+1, n-1); u = min(x, n-1)-a; return (P[a]*(1-u)+P[b]*u).astype(float)
    o = mesh_obj('satin', at(T_(FR[0])), [tuple(f) for f in F_], satin('r-satin8', '#003CCB', '#2F86FF')); shape_anim(o, FR, [at(T_(f)) for f in FR]); s = o.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = 1; bake(o, FR, [Matrix.Identity(4)]*len(FR), [11.+(n-2)/1.15 > T_(f) for f in FR])
    area('silk', (-70, 90, 90), (0, 0, 0), 60, 9e4, '#FFFFFF', 160)
    def cam(f):
        t = T_(f); e = out3(ramp(t, -3, 16)); s = ramp(t, 6, 48); k = frame((0, 0, 1.5), 90.-20*(1-e), 58.-16*(1-e)+3*s, 131.-34*(1-e)-6*s, .47, lens=50); return dict(k, roll=8*(1-e), fstop=mix(1.0, 2.8, e), focus=(0, -4, 2.5))
    w.camera(cam, F); return None, grade(w, sky=1.)

"""Seven of the eight things (the chairs live in chair.py). 1 unit = 1 cm. Everything is white; each thing is exactly as wide as the stroke it lies on."""
import math, numpy as np, bpy
from mathutils import Matrix, Vector
from phe3d.core import *
from phe3d.stage import person, inst
from the_chair.table import *
from rain_1610.page import mat_ink

def mats():
    return dict(card=principled('card', '#FBFBFE', rough=.55, coat=.15, coat_rough=.3, bump=(30, .06, .01)), gloss=principled('gloss', '#F7F8FC', rough=.22, coat=.6), rubber=principled('rubber', '#F0F1F6', rough=.48, bump=(18, .10, .02)), resin=principled('resin', '#F6F6FA', rough=.62, sss=.25, sss_radius=(1, .95, .9)), steel=principled('steel', '#D5D8E2', rough=.2, metal=1.), porcelain=principled('porcelain', '#F8F8FA', rough=.12, coat=1., sss=.2, sss_radius=(1, .95, .9)), tape=principled('tape', '#F3F4F8', rough=.6, bump=(24, .25, .03)), kraft=principled('kraft', '#C9A37A', rough=.8, bump=(12, .3, .02)), blue=principled('bluecap', BLUE, rough=.2, coat=.8), ink=mat_ink('ink-indigo', INDIGO), inkblue=mat_ink('ink-blue', BLUE), chai=principled('chai', '#A9632F', rough=.06, coat=1., spec=.6))

def pill_pts(l, w, n=28):
    """Outline of a pill of total length l and width w, long axis along y."""
    r = w/2; a = np.linspace(0, math.pi, n); return np.vstack([np.stack([r*np.cos(a), l/2-r+r*np.sin(a)], 1), np.stack([-r*np.cos(a), -(l/2-r)-r*np.sin(a)], 1)])

def slab(name, P, t, mat, bev=.03, parent=None, hole=None):
    """Flat piece with a soft edge, from an outline (counter-clockwise); optional hole outline."""
    P = np.asarray(P); c = P.mean(0); n = len(P); nr = np.roll(P, -1, 0)-np.roll(P, 1, 0); nr = np.stack([nr[:, 1], -nr[:, 0]], 1); nr /= np.linalg.norm(nr, axis=1)[:, None]; lay = [(-bev, t), (-bev*.3, t-bev*.3), (0, t-bev), (0, bev), (-bev*.3, bev*.3), (-bev, 0)]; V = [(*(p+q*d), z) for d, z in lay for p, q in zip(P, nr)]; F = [(j*n+i, (j+1)*n+i, (j+1)*n+(i+1) % n, j*n+(i+1) % n) for j in range(5) for i in range(n)]; F += [tuple(range(n)), tuple(reversed(range(5*n, 6*n)))]; o = mesh_obj(name, V, F, mat, parent=parent, smooth=False); return o

ROLE = ('Guest', 'Speaker', 'Crew', 'Press', 'Delegate', 'Partner', 'Host', 'Student', 'Panel', 'Team', 'Faculty', 'Media', 'the badge')
def badge(M, word, i=0, l=13., w=W, last=False):
    e = empty('badge'); slab('card', pill_pts(l, w), .09, M['card'], parent=e); s = slab('slot', pill_pts(1.9, .42)[:, ::-1]*[1, 1], .004, M['inkblue'], .001, parent=e); s.location = (0, l/2-1.35, .0895)
    if last: t = text('the\nbadge', 1.55, M['ink'], (-2.55, -.2, .0935), align='LEFT', parent=e, face='AnekLatin-ExpandedSemiBold')
    else: text(word, .95, M['ink'], (0, -l/2+3.55, .0935), align='CENTER', parent=e, face='AnekLatin-ExpandedSemiBold')
    return e

def badges(M, n=13, l=13.):
    """Dealt in a line down the stem; the last one lies on top."""
    L_ = length('h-stem'); s0, s1 = -W/2+l/2, L_+W/2-l/2; out = []; sc = length('h-stem')*((113.59-12.37)/131.36)
    for i in range(n): s = s0+(s1-s0)*i/(n-1); p, a = at('h-stem', s); e = badge(M, ROLE[i], i, l, last=i == n-1); lift = .95*math.exp(-((s-sc+4)/9)**2); e.location = (p[0], p[1], .02+.02*i+lift+.06); e.rotation_euler = (math.radians(1.3), 0, math.radians([0, .9, -.7, .4, -1.1, .6, -.3, 1., -.8, .3, -.5, .8, 0][i % 13])); out.append(e)
    return out

def cable(M, n=4, r=.445):
    """One bundle, four hairpins inside each other: the turns at the end make the round end of the stroke."""
    u, q, t, nn = path('h-arch'); out = []; a = np.linspace(0, math.pi, 26)[1:-1]
    for j in range(n):
        o = W/2*(2*j+1)/(2*n); e, te, ne = q[-1], t[-1], nn[-1]; P = np.vstack([q+nn*o, [e+ne*o*math.cos(b)+te*o*math.sin(b) for b in a], (q-nn*o)[::-1]]); out.append(tube('cable', [(x, y, r+.005) for x, y in P], r, M['rubber'], seg=18, cap=4))
    return out

def carpet(id_, mat, t=.28):
    a = np.linspace(math.pi/2, -math.pi/2, 30); u, q, tt, n = path(id_); h = W/2; P = np.vstack([q-n*h, [q[-1]+tt[-1]*h*math.cos(b)-n[-1]*h*math.sin(b) for b in a], (q+n*h)[::-1], [q[0]-tt[0]*h*math.cos(b)+n[0]*h*math.sin(b) for b in a]]); return slab('carpet', P, t, mat, .05) if False else _thick(P, q, n, h, t, mat)

def _thick(P, q, n, h, t, mat):
    from mathutils.geometry import tessellate_polygon
    m = len(P); F = [tuple(x) for x in tessellate_polygon([[Vector((x, y, 0)) for x, y in P]])]; V = [(x, y, t) for x, y in P]+[(x, y, 0) for x, y in P]; return mesh_obj('carpet', V, F+[(i, m+i, m+(i+1) % m, (i+1) % m) for i in range(m)], mat, smooth=False)

SC = 100/24                                                                                 # people are a 1:24 model
def queue(M, files=2, pitch=2.7, seed=3, z=.28):
    r = np.random.default_rng(seed); L_ = length('E-bowl'); kinds = [person(s, p, M['resin'], .02) for s, p in ((11, 'rest'), (12, 'rest'), (13, 'phone'), (14, 'rest'), (15, 'one'), (16, 'rest'), (17, 'phone'), (18, 'rest'))]; n = int((L_-1)//pitch); out = []
    for k in kinds: k.hide_render = True; k.location = (0, 0, -500)
    for i in range(n+1):
        for f in range(files): s = 1+(i+.5*(f % 2))*pitch*(L_-2)/(n*pitch); p, a = at('E-bowl', min(s, L_), (f-(files-1)/2)*2.5+r.normal(0, .12)); k = kinds[int(r.integers(len(kinds)))]; o = link(bpy.data.objects.new('p', k.data)); o.location = (p[0], p[1], z); o.rotation_euler = (0, 0, a-math.pi/2+r.normal(0, .25)); o.scale = (SC*r.uniform(.93, 1.05),)*3; out.append(o)
    posts = []
    for side in (-1, 1):
        ss = np.linspace(-.5, L_+.5, 9); pts = [at('E-bowl', min(max(s, 0), L_), side*(W/2-.55))[0] for s in ss]
        for p in pts: posts.append(lathe('post', [(0, 0), (.62, 0), (.62, .10), (.16, .16), (.10, .3), (.10, 3.7), (.2, 3.75), (.2, 4.05), (0, 4.05)], M['gloss'], 28, loc=(p[0], p[1], z)))
        u = np.linspace(0, L_, 160); B = np.array([at('E-bowl', s, side*(W/2-.55))[0] for s in u]); V = [(x, y, z+3.25) for x, y in B]+[(x, y, z+3.75) for x, y in B]; m = len(B); posts.append(mesh_obj('belt', V, [(i, i+1, m+i+1, m+i) for i in range(m-1)], M['card']))
    return out, posts

def sign(M, th=.9):
    a, b = np.array(C(324.08, 13.26)), np.array(C(426.24, 13.26)); l = b[0]-a[0]+W; e = empty('sign', (*(a+b)/2, .02)); o = slab('board', pill_pts(l, W), th, M['card'], .08, parent=e); o.rotation_euler = (0, 0, math.pi/2); text('the sign', 2.5, M['ink'], (-l/2+3.4, .15, th+.003), align='LEFT', parent=e, face='AnekLatin-ExpandedSemiBold')
    x0, x1, h = 1.5, l/2-3.0, .34; y = 0; mesh_obj('arrow', [(x0, y-h, th+.004), (x1-1.6, y-h, th+.004), (x1-1.6, y+h, th+.004), (x0, y+h, th+.004)], [(0, 1, 2, 3)], M['inkblue'], smooth=False, parent=e)
    q = 2.1; mesh_obj('head', [(x1-q, y+q, th+.004), (x1-q-.48, y+q-.48, th+.004), (x1-.96, y, th+.004), (x1-q-.48, y-q+.48, th+.004), (x1-q, y-q, th+.004), (x1, y, th+.004)], [(0, 1, 2, 5), (5, 2, 3, 4)], M['inkblue'], smooth=False, parent=e); return e

def tape(M, R=RD, r=1.75, h=4.8, loc=(0, 0, 0)):
    e = empty('tape', loc); side = [(r+.28+(R-r-.28)*t+.0, h+.035*math.sin(t*61)*.5-.03*t) for t in np.linspace(0, 1, 90)]; prof = [(r+.28, 0)]+[(x, h-z if False else -(z-h)) for x, z in side]+[(R+.02, .06), (R+.02, h-.06)]+[(x, z) for x, z in reversed(side)]+[(r+.28, h)]; lathe('roll', prof, M['tape'], 120, parent=e); lathe('core', [(r+.30, .02), (r, .02), (r, h-.02), (r+.30, h-.02)], M['kraft'], 96, parent=e); return e

def cup(M, R=RD, h=5.4, loc=(0, 0, 0)):
    e = empty('cup', loc); lathe('cup', [(0, .15), (R*.50, .15), (R*.52, 0), (R*.60, 0), (R*.64, .25), (R*.80, 1.4), (R*.92, 3.1), (R*.985, 4.9), (R, h-.06), (R-.07, h), (R-.17, h-.04), (R-.24, h-.4), (R*.92-.28, 3.1), (R*.80-.3, 1.5), (R*.5, .6), (0, .5)], M['porcelain'], 120, parent=e); z = h-.85; lathe('chai', [(0, z), (R*.6, z), (R*.90, z), (R*.948, z+.05)], M['chai'], 120, parent=e); return e

def switch(M, R=RD, loc=(0, 0, 0)):
    e = empty('switch', loc); lathe('bezel', [(R, 0), (R, .9), (R-.10, 1.05), (R-.95, 1.35), (R-1.10, 1.30), (R-1.12, .4)], M['gloss'], 120, parent=e); cap = lathe('cap', [(R-1.18, 0), (R-1.18, 1.75), (R-1.26, 1.92), (R-1.5, 2.02), (1.2, 2.13), (0, 2.16)], M['blue'], 120, parent=e); return e, cap

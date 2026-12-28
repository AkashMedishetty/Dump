"""2026 stands still: one camera flies through one frozen moment after the other; the screens in the rooms are the doors. A test of the style with five clips.
THREADS=4 python wrap/still.py <from> <to> <percent> <samples> <folder> [step]         24 pictures a second, 120 beats a minute (a beat is 12 pictures)
A room: live and in colour for a moment, then the beat: time stops, a wave runs through the room, everything is black and white and dark, the camera leaves the phone's place and flies."""
import sys, os, time; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from remember.film import start
from phe3d import grade as G
from wrap.room import *
from mathutils import Quaternion
from scipy.interpolate import PchipInterpolator
from room.caps import true_blue
FLAT = dict(hall=[(((108, 622), (560, 632), (558, 778), (104, 776)), (200, 640, 480, 765))], stage=[(((-5, 575), (606, 722), (606, 940), (-5, 905)), (30, 690, 540, 850))]); LIVE = WORK+'/live/%s/%04d.jpg'; F0 = 1000.; LENS = F0/1280*36; BLUE = '#1450F0'
ROOMS = [dict(name='hall', a=0, stop=12, b=60), dict(name='reg', a=60, stop=72, b=120), dict(name='badge', a=120, stop=132, b=168), dict(name='crew', a=168, stop=186, b=228), dict(name='stage', a=228, stop=240, b=306)]; END = ROOMS[-1]['b']
def plane(R, box, n=400):
    """The plane through a flat thing in the picture: a point and the direction it faces."""
    g = np.random.default_rng(0); u, v = g.uniform(box[0], box[2], n), g.uniform(box[1], box[3], n); P = np.array([R.at(a, b) for a, b in zip(u, v)]); c = np.median(P, 0)
    for _ in range(4): w, V = np.linalg.eigh(np.cov((P-c).T)); k = V[:, 0]; d = np.abs((P-c)@k); j = d <= np.quantile(d, .8); P = P[j]; c = P.mean(0)
    k = k if k[1] < 0 else -k; return Vector(c), Vector(k).normalized()
def cast(R, u, v, c, k): d = Vector(((u-R.w/2)/R.f, 1., -(v-R.h/2)/R.f)); return d*(c.dot(k)/d.dot(k))
def corners(R, Q, box, off=.02):
    c, k = plane(R, box); return [cast(R, u, v, c, k)+k*off for u, v in Q], k
def panel(P, asp=9/16., fill=.97, w=None):
    """The upright picture in the middle of a wide screen: its corners, middle, axes, height."""
    a, b, c, d = P; m = (a+b+c+d)/4; r = ((b-a)+(c-d)).normalized(); u = ((a-d)+(b-c)); u = (u-r*u.dot(r)).normalized(); h = min(((a-d).length+(b-c).length)/2*fill, 1e9); w = h*asp; n = r.cross(u); n = n if n.y < 0 else -n; return [m-r*w/2+u*h/2, m+r*w/2+u*h/2, m+r*w/2-u*h/2, m-r*w/2-u*h/2], m, r, u, n, h
def pose(loc, r, u): f = Vector(u).cross(Vector(r)); return Matrix.LocRotScale(Vector(loc), Matrix((Vector(r), Vector(u), Vector(r).cross(Vector(u)))).transposed().to_quaternion(), Vector((1, 1, 1)))
HOME = pose((0, 0, 0), (1, 0, 0), (0, 0, 1))
def look_pose(loc, at, roll=0.): q = (Vector(at)-Vector(loc)).to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), math.radians(roll)); return Matrix.LocRotScale(Vector(loc), q, Vector((1, 1, 1)))
def fly(cam, FR, K, zoom=()):
    """K: [(frame, pose)]; the camera glides through them, with even turns. zoom: [(frame, factor)] of the lens."""
    T = np.array([k for k, _ in K], float); L = np.array([m.to_translation() for _, m in K]); Q = [K[0][1].to_quaternion()]
    for _, m in K[1:]: q = m.to_quaternion(); Q.append(-q if q.dot(Q[-1]) < 0 else q)
    C = [PchipInterpolator(T, L[:, i]) for i in range(3)]; Z = [PchipInterpolator(T, [q[i] for q in Q]) for i in range(4)]; M = []
    for f in FR: t = min(max(f, T[0]), T[-1]); q = Quaternion([float(z(t)) for z in Z]); q.normalize(); M.append(Matrix.LocRotScale(Vector([float(c(t)) for c in C]), q, Vector((1, 1, 1))))
    M0 = M; bake(cam, FR, M); z = zoom or [(T[0], 1.), (T[-1], 1.)]; zz = PchipInterpolator([a for a, _ in z], [b for _, b in z]); Lz = [float(zz(min(max(f, z[0][0]), z[-1][0]))) for f in FR]; bake_value(cam.data, 'lens', FR, [LENS*q for q in Lz]); return dict(zip(FR, zip(M0, Lz)))
def through(o, nxt, on, FR, B, which=0):
    """The hole of a letter is the door: through it one sees the next clip, always as large as the hole, and as large as the whole picture when the camera is there. Returns the pose inside the letter and hang(path), which has to be called with the camera's path."""
    m, w, h = hole(o, which); s = screen('door', [Vector((x/2*9/16, z/2, 0)) for x, z in ((-1, 1), (1, 1), (1, -1), (-1, -1))], 1.); s.o.data.flip_normals(); seen(s.o, FR, on)
    def hang(path):
        H, f1 = {}, None
        for f in range(int(on)-2, B+4):
            M, z = path.get(f) or path[min(path, key=lambda q: abs(q-f))]; q = M.inverted() @ m; D = max(-q.z, .02); k = z*F0/1280; hc = h/D*k*1.12; f1 = f if f1 is None and hc >= 1.02 else f1; H[f] = (hc if f1 is None else 1.02+(DOOR-1.02)*smooth(ramp(f, f1, f1+7)), D)
        L = []
        for f in FR:
            M, z = path[f]; hs, D = H.get(f, (.1, 5.)); q = M.inverted() @ m; k = z*F0/1280; dz = D+.34*min(1, h*1.4)+.02; c = Vector((q.x/D, q.y/D))*smooth(clamp((D-.25)/1.1)) if D > .05 else Vector((0, 0)); L.append(M @ Matrix.Translation((c.x*dz, c.y*dz, -dz)) @ Matrix.Diagonal((hs*dz/k, hs*dz/k, 1, 1)))
        bake(s.o, FR, L); seen(s.o, FR, on)                                                  # the bake makes a new list of keys, so the moment it appears has to be set again
    def each(f): s.live.image = img(LIVE % (nxt['name'], max(1000+f-nxt['stop'], FIRST[nxt['name']])) if 'stop' in nxt else nxt['pic'] % (f-B))
    return pose(m, (1, 0, 0), (0, 0, 1)), each, m, hang
DOOR = 1.06
FIRST = {n: min((int(f[:4]) for f in os.listdir(WORK+'/live/'+n)), default=1000) if os.path.isdir(WORK+'/live/'+n) else 1000 for n in ('hall', 'reg', 'badge', 'crew', 'stage')}
def seen(o, FR, on, off=1e9):
    from remember.rig import _bag, curve; curve(o.animation_data.action if o.animation_data and o.animation_data.action else _bag(o), o, 'hide_render', 0, FR, [0. if on <= f < off else 1. for f in FR], True)
def spot(name, loc, at, power, size=.25, hex_='#FFFFFF', deg=40, FR=None, move=None):
    l = bpy.data.lights.new(name, 'SPOT'); l.energy = power; l.color = lin(hex_)[:3]; l.spot_size = math.radians(deg); l.spot_blend = .25; l.shadow_soft_size = size; o = link(bpy.data.objects.new(name, l)); M = lambda p, a: Matrix.LocRotScale(Vector(p), (Vector(a)-Vector(p)).to_track_quat('-Z', 'Y'), Vector((1, 1, 1))); bake(o, FR, [M(*move(f)) for f in FR]) if move else setattr(o, 'matrix_world', M(loc, at)); return o
def build(i, F):
    X = ROOMS[i]; nxt = ROOMS[i+1] if i+1 < len(ROOMS) else None; FR = list(F); S_, B = X['stop'], X['b']; cam = camera(LENS); cam.data.clip_start = .01; world('#000000', None, 0.); R = Room(X['name'], flat=FLAT.get(X['name'], ())); do = []; n = X['name']; T = lambda f: f-S_
    speed = dict(hall=1.0, reg=.62, badge=.42, crew=.17, stage=1.1)[n]; near = float(R.Z.min())*.8; wave = lambda f: near+speed*(T(f)-.0) if f >= S_ else -5.; R.dress(wave, FR, own=dict(hall=.13, reg=.14, badge=.16, crew=.22, stage=.15)[n], rim=dict(hall=.22, reg=.22, badge=.25, crew=.22, stage=.2)[n]); R.dust(n=dict(hall=26000, reg=26000, badge=26000, crew=14000, stage=7000)[n], size=(.0012, .0046), wave=wave, FR=FR); hit = lambda y: S_+(y-near)/speed
    do.append(lambda f: R.show(LIVE % (n, 1000+min(0, f-S_))) if f <= S_ else None); P_ = dict()
    def word(t, size, loc, **k): o, m = letters(t, size, loc, **k); seen(o, FR, hit(Vector(loc).length)); return o
    if n == 'hall':
        w = word('2026', 2.75, (.02, 8.2, .52)); end, e, m, hang = through(w, nxt, hit(8.2), FR, B); do.append(e); blank(R, FR, hit(13.))
        hang(fly(cam, FR, [(S_, HOME), (S_+9, look_pose((.03, .30, .02), (0, 10, .1), -.6)), (S_+24, look_pose((-.12, 2.3, .16), (-.30, 10, .25), -3.5)), (S_+38, look_pose((m.x+.03, 5.6, m.z+.05), (m.x, 10, m.z), -1.5)), (B, end)], [(0, 1.), (S_, 1.03), (S_+16, 1.), (B, 1.)]))
        spot('key', (0, 0, 0), (0, 0, 0), 1500, .10, deg=34, FR=FR, move=lambda f: ((-4.2+.05*T(f), 1.5, 3.6), (-.6+.07*T(f), 7.5, -1.0))); area('blue', (0, 7.9, .3), (0, 3, -2.), 3.2, 120, BLUE, size_y=1.6)
    if n == 'reg':
        w = word('You', 1.50, (-.42, 5.9, 1.92)); word('came.', 1.50, (-.42, 5.9, .92)); end, e, m, hang = through(w, nxt, hit(6.), FR, B); do.append(e)
        hang(fly(cam, FR, [(S_, HOME), (S_+9, look_pose((.02, .12, .01), (0, 5, .10), .8)), (S_+24, look_pose((.12, 1.15, .22), (.0, 6, 1.0), 4.)), (S_+37, look_pose((m.x+.05, 3.5, m.z-.35), (m.x, 6.4, m.z+.02), 2.)), (B, end)], [(X['a'], DOOR), (S_, 1.), (B, 1.)]))
        spot('key', (0, 0, 0), (0, 0, 0), 420, .06, deg=46, FR=FR, move=lambda f: ((-2.4+.05*T(f), .3, 2.6), (.2, 4.2, -.6))); area('blue', (0, 5.6, 1.0), (0, 3, -1.), 2.4, 50, BLUE, size_y=.8)
    if n == 'badge':
        w = word('You', 1.40, (.05, 5.0, 1.98)); word('met.', 1.40, (.05, 5.0, 1.05)); end, e, m, hang = through(w, nxt, hit(5.), FR, B); do.append(e)
        hang(fly(cam, FR, [(S_, HOME), (S_+8, look_pose((.03, .10, .0), (0, 4, .12), -1.)), (S_+18, look_pose((.16, .85, .18), (.05, 5, .9), -5.)), (S_+27, look_pose((m.x-.04, 2.9, m.z-.25), (m.x, 5.4, m.z+.02), -2.)), (B, end)], [(X['a'], DOOR), (S_, 1.), (B, 1.)]))
        spot('key', (0, 0, 0), (0, 0, 0), 260, .05, deg=50, FR=FR, move=lambda f: ((-1.9+.05*T(f), .2, 1.9), (.1, 3., -.3))); area('blue', (0, 4.8, 1.2), (0, 2.5, -.6), 2., 30, BLUE, size_y=.7)
    if n == 'crew':
        w = word('You', .43, (-.10, 1.95, 1.075), depth=.040, bevel=.003); word('laughed.', .43, (-.10, 1.95, .79), depth=.040, bevel=.003); end, e, m, hang = through(w, nxt, hit(1.95), FR, B); do.append(e)
        hang(fly(cam, FR, [(S_, HOME), (S_+9, look_pose((.05, .02, .01), (.05, 1.3, .08), 1.)), (S_+22, look_pose((.13, .10, .05), (.02, 1.4, .16), 5.)), (S_+32, look_pose((m.x+.10, .72, m.z-.30), (m.x, 1.95, m.z), 2.)), (B, end)], [(X['a'], DOOR), (S_, 1.), (B, 1.)]))
        spot('key', (0, 0, 0), (0, 0, 0), 60, .03, deg=60, FR=FR, move=lambda f: ((-1.1+.022*T(f), .15, 1.2), (.15, 1.25, .05))); area('blue', (0, 1.85, .8), (0, 1., 0.), 1., 9, BLUE, size_y=.4)
    if n == 'stage': wall(R, FR, X, cam, hit, do, word)
    return (lambda f: [d(f) for d in do]), lambda f: dict(haze=0., bloom=.02, halo=.0, ca=.25, vig=.12, grain_amt=.016, ink=0., lilac=0., deep=0., contrast=1.2)
def blank(R, FR, on):
    """The wall of light in the hall: a clean, softly shining blue instead of somebody's slides."""
    P, k = corners(R, ((112, 630), (553, 640), (553, 772), (108, 770)), (200, 640, 480, 765), .35); s = screen('blank', P, 1.); s.live.extension = 'EXTEND'; s.live.image = img(WORK+'/blank.png'); seen(s.o, FR, on)
def wall(R, FR, X, cam, hit, do, word):
    """The last room: the words of the film in front of a wall of light; through the o it goes on to the sign."""
    S_, B = X['stop'], X['b']; T = lambda f: f-S_; c, k = plane(R, (30, 690, 540, 850)); P = [cast(R, u, v, c, k)+k*.05 for u, v in ((-330, 505), (601, 724), (601, 936), (-330, 835))]; s = screen('wall', P, 1.); s.live.extension = 'EXTEND'; s.live.image = img(WORK+'/blank.png'); seen(s.o, FR, hit(9.))
    w = word('You', 1.22, (.0, 4.3, 1.42)); word('were', 1.22, (.0, 4.3, .60)); word('there.', 1.22, (.0, 4.3, -.22)); end, e, m, hang = through(w, dict(pic=WORK+'/end/%04d.png'), hit(4.3), FR, B); do.append(e)
    hang(fly(cam, FR, [(S_, HOME), (S_+10, look_pose((.02, .10, .02), (0, 10, .15), .5)), (S_+40, look_pose((.10, .45, .12), (.05, 9, .85), 2.)), (S_+54, look_pose((m.x+.05, 2.2, m.z-.25), (m.x, 5.4, m.z), 1.)), (B, end)], [(X['a'], DOOR), (S_, 1.), (B, 1.)])); spot('key', (0, 0, 0), (0, 0, 0), 260, .1, deg=40, FR=FR, move=lambda f: ((-3.5+.06*T(f), 1.5, 3.2), (.6, 9.5, -1.5))); area('blue', (0, 6.3, .8), (0, 3, -2.), 3., 90, BLUE, size_y=2.)
def run(F, pct, spp, out):
    F = [f for f in F if not os.path.exists('%s/%04d.jpg' % (out, f))]
    for i, X in enumerate(ROOMS):
        q = [f for f in F if X['a'] <= f < X['b']]
        if not q: continue
        sc = start(pct, spp); sc.cycles.max_bounces, sc.cycles.diffuse_bounces, sc.cycles.glossy_bounces = 1, 0, 1; sc.render.use_persistent_data = bool(os.environ.get('KEEP')); sc.render.motion_blur_shutter = .42; t0 = time.time(); each, gr = build(i, range(min(q)-2, max(q)+3)); print(X['name'], 'built %.1f s' % (time.time()-t0), flush=True); t0 = time.time()
        for f in q:
            if os.path.exists('%s/%04d.jpg' % (out, f)): continue
            sc.frame_set(f); each(f); p = '%s/.%04d_%d' % (out, f, os.getpid()); shoot(p+'.exr'); G.save(p+'.jpg', true_blue(255*G.finish3(G.load(p+'.exr'), f, **gr(f)))/255); os.rename(p+'.jpg', '%s/%04d.jpg' % (out, f)); os.remove(p+'.exr')
        print(X['name'], 'a picture %.1f s' % ((time.time()-t0)/len(q)), flush=True)
if __name__ == '__main__': a, b, pct, spp, out = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]; os.makedirs(out, exist_ok=True); run([int(x) for x in sys.argv[7].split(',')] if len(sys.argv) > 7 else list(range(a, b, int(sys.argv[6]) if len(sys.argv) > 6 else 1)), pct, spp, out)

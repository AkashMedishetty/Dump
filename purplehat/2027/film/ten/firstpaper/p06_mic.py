"""304-400: a lapel microphone crackles; its sound stands in the air as a jagged line. Two fingers from behind take it off and put on a new one. The line becomes a calm wave. She did not notice."""
from ten.firstpaper.things import *
A = START['p06_mic']; BOUNCES = (4, 2); T_ = lambda f: f-A; OFF, ON = 32, 64
def coat_front():
    """The white coat over a blue dress: a lapel that folds back, its edge running down at x = 0; behind it the ground of the coat."""
    w = cotton('f-coat2', '#FBFAF7', '#DDE1EA', 1.6); n, m = 70, 40; root = empty('coat')
    def sheet(name, fn, mat, th=.22): V = [fn(i/(n-1), j/(m-1)) for i in range(n) for j in range(m)]; o = mesh_obj(name, V, [(i*m+j, i*m+j+1, (i+1)*m+j+1, (i+1)*m+j) for i in range(n-1) for j in range(m-1)], mat, True, root); s = o.modifiers.new('t', 'SOLIDIFY'); s.thickness = th; b_ = o.modifiers.new('b', 'BEVEL'); b_.width = .07; b_.segments = 3; return o
    bulge = lambda x, z: .10*math.sin(.35*z+.4*x)+.16*math.sin(.21*z-.5*x+1.)
    edge = lambda z: .30*z*.35+.012*z*z*.3                                                      # the lapel's free edge
    sheet('ground', lambda u, v: (mix(-16, 16, v), 1.0+bulge(mix(-16, 16, v), mix(-15, 15, u))+.012*mix(-16, 16, v)**2, mix(-15, 15, u)), cotton('f-dress', '#1F56E6', '#1741B8', 1.2, tint='#9DBDFF'))
    def lap(u, v): z = mix(-13.5, 15, u); x1 = edge(z)-(0 if z < 5.2 else 1.6*smooth(ramp(z, 5.2, 5.9))*(1-ramp(z, 5.9, 11))); x0 = 9.5+.5*z; x = mix(x1, x0, v); return (x, .34+bulge(x, z)*.55+.012*x*x+.42*(v)**2-.24*math.sin(math.pi*min(1, v*1.5))*.6, z)
    l = sheet('lapel', lap, w, .24); st = principled('f-stitch', '#E3E8F2', rough=.8)
    for i in range(64):
        z0 = -13+i*.42; P = [];
        for d in (0, .14, .27): z = z0+d; u = (z+13.5)/28.5; x1 = edge(z)-(0 if z < 5.2 else 1.6*smooth(ramp(z, 5.2, 5.9))*(1-ramp(z, 5.9, 11))); q = lap(u, .055); P.append((q[0], q[1]-.13-.03*math.sin(math.pi*d/.27), q[2]))
        tube('stitch', P, .030, st, 8, 3, root)
    return root, lap
def wave_(t):
    """The sound in the air: jagged, then nothing, then calm. Points along x."""
    X = np.linspace(-9, 9, 360); g = np.random.default_rng(int(max(t, 0)//2)+11); k = max(0., 1-ramp(t, OFF, OFF+1.5))*ramp(t, -4, 0); n = 46; J = g.uniform(-1, 1, n)*np.where(g.random(n) < .4, 1., .35); J[::2] *= -1; jag = np.interp(X, np.linspace(-9, 9, n), J)*2.3*k*(.55+.45*math.sin(t*1.9)**2); c = smooth(ramp(t, ON, ON+14)); front = np.clip((c*20-9-X)/3.+1, 0, 1)*(t > ON); calm = .95*np.sin(X*.92-t*.30)*(.72+.28*np.sin(X*.31-t*.12))*front; env = np.exp(-(np.abs(X)/8.6)**6); return X, (jag+calm)*env
def build(F):
    FR = list(F); cam = begin(60); world('#1C48C8', '#0B1F78', .55); coat_, lap = coat_front(); q = lap((0+13.5)/28.5, 0.)
    seat = Matrix.Translation((q[0]+.72, q[1]-.02, 0)) @ Matrix.Rotation(math.radians(-5), 4, 'Y'); old = lavalier('old', '#0B0E18'); ring = glow('f-ringl', '#3E7BFF', FR, lambda f: 1.5+7*ramp(T_(f), ON, ON+3)); new = lavalier('new', '#E9EDF6', ring)
    # two fingers in a black sleeve come round from the right and behind; solved once on the grip of the clip
    P0 = np.array([-1.72+2.75, 0, 0]); sk = ('#8F5E40', '#BC8566', '#6A402A'); lk = np.array(seat.translation)
    g0 = lk+np.array([.62, -.62, .30]); nat = dict(thumb=(16, 12, 22, 18), index=(0, 40, 42, 22), middle=(0, 58, 60, 32), ring=(1, 66, 64, 34), pinky=(2, 68, 62, 32)); goals = dict(thumb=(g0+[-.62, -.0, -.42], (.55, .2, .7)), index=(g0+[-.62, -.05, .45], (.35, .25, -.9)))
    pose, M0 = grip(goals, way((-1, -.10, .05), (.05, -1, .35), (g0[0]+13., g0[1]-1.8, 1.2)), nat, keep=(.02, .3)); openp = mixp(pose, dict(thumb=(4, 0, 8, 6), index=(2, 14, 18, 8)), .55); black = cotton('f-black', '#10131F', '#070910', tint='#6F93E8', sheen=.5)
    def shut(t): return 1-ramp(t, 24, 30)*(1-ramp(t, 66, 71)) if 0 else (smooth(ramp(t, 24, 30))*(1-smooth(ramp(t, ON+2, ON+7))))
    def off(t):                                                                               # how far the hand is away from its hold
        a = 1-out3(ramp(t, 14, 27)); b = in2(ramp(t, OFF+1, OFF+12))*(1-out3(ramp(t, 47, ON-2))); c = in2(ramp(t, ON+4, ON+17)); return max(a, b, c)
    pull = lambda t: Matrix.Translation(tuple(np.array([17., 3.4, -4.6])*off(t)+np.array([.55, -.25, 0])*(smooth(ramp(t, OFF-3, OFF))*(1-ramp(t, OFF+1, OFF+4))+1.0*(1-smooth(ramp(t, ON-4, ON)))*ramp(t, 50, 52)))) @ Matrix.Rotation(math.radians(16*off(t)), 4, 'Z')
    h = Hand('crew', FR, lambda f: mixp(openp, pose, shut(T_(f))), None, look=sk, nail='#A9714F', long=.05); sleeve('sl', black, (3.7, 3.1), (5.2, 4.8), y0=2.2, parent=h.root, seed=9); bake(h.root, FR, [pull(T_(f)) @ M0 for f in FR])
    gone = Matrix.Translation((0, 0, -900)); bake(old, FR, [gone if T_(f) >= OFF+13 else (pull(T_(f)) if T_(f) >= OFF-3 else Matrix.Identity(4)) @ seat for f in FR]); bake(new, FR, [gone if T_(f) <= OFF+13 else (pull(T_(f)) if T_(f) < ON+1 else Matrix.Identity(4)) @ seat for f in FR])
    m = emission('f-sound', '#FFFFFF', 5.); sg = 6; aa = 2*math.pi*np.arange(sg)/sg; r = .060
    def tubeV(t): X, Z = wave_(t); r_ = r*np.clip(ramp(t, -4, 0)*1., .01, 1)*(1 if t < OFF or t > ON else .35)*np.exp(-(np.abs(X)/8.8)**14); T = np.gradient(Z, X); c = 1/np.sqrt(1+T*T); return np.stack([(X+3.2)[:, None]-(T*c*r_)[:, None]*np.cos(aa), np.full((len(X), 1), -3.1)+r_[:, None]*np.sin(aa), (Z+.8)[:, None]+(c*r_)[:, None]*np.cos(aa)], -1).reshape(-1, 3)
    n = 360; L_ = mesh_obj('sound', tubeV(T_(FR[0])), [(i*sg+j, i*sg+(j+1) % sg, (i+1)*sg+(j+1) % sg, (i+1)*sg+j) for i in range(n-1) for j in range(sg)], m, True); shape_anim(L_, FR, [tubeV(T_(f)) for f in FR]) if len(FR) > 1 else None; L_.visible_shadow = False
    area('key', (-22, -26, 24), (0, 0, 0), 9, 17000., '#FFE3BE', 9); area('rim', (26, -8, 18), (2, 0, 0), 12, 9000., '#6F9CFF'); area('fill', (-6, -34, -14), (0, 0, 0), 20, 3000., '#BFD3FF')
    pc = path_cam([(-3, (-4.6, -17.5, 3.6), (.8, 0, -1.4), -5., 55, 13., (.3, -.3, .5)), (0, (-4.4, -17.5, 3.5), (.8, 0, -1.4), -5., 55, 13., (.3, -.3, .5)), (26, (-1.8, -21.5, 2.4), (2.9, 0, -1.9), -1., 45, 11., (.5, -.4, .5)), (48, (.6, -22.5, 1.8), (3.1, 0, -2.0), 1., 42, 11., (.5, -.4, .4)), (ON, (1.2, -21., 1.5), (2.0, 0, -2.0), 2., 43, 11., (.5, -.4, .4)), (99, (-1.0, -24., 2.4), (1.0, 0, -2.6), 0., 46, 10., (.5, -.6, .4))]); Cam(cam, lambda f: pc(T_(f)), FR); return None, lambda f: dict(bloom=.12, vig=.16, contrast=1.07)

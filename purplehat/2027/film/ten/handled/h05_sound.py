"""270-340: sound handled. A microphone falls past the lens on its cable, turning. The cable goes tight just above the boards, flings it up in an arc, and it lands in its clip. A ring of light goes on round it. The lens is tied to the microphone: it is the hall that turns."""
from ten.handled.things import *
A = START['h05_sound']; BOUNCES = (4, 2); L0 = 17.6; TIGHT, LAND = 19, 40; CLIP = Vector((64., 0., 58.)); FLOOR = -42.; TOP = Vector((-6., 10., 190.))          # length; when the cable is tight; when it sits; where the clip holds its middle
def mid(t):
    """The middle of the microphone, and its turn in the picture plane (degrees, clockwise)."""
    if t <= TIGHT: u = TIGHT-t; z = 5.2*u*(u/(u+2.5))+.16*u*u; return Vector((0, 0, z)), 90*smooth(ramp(t, 2, TIGHT-1))
    if t <= TIGHT+4: u = (t-TIGHT)/4; return Vector((0, 0, -5.*math.sin(math.pi*u)*(1-.3*u))), 90.+4*math.sin(math.pi*u)
    if t <= LAND: u = (t-TIGHT-4)/(LAND-TIGHT-4); return Vector((CLIP.x*smooth(u)**.9, -9*math.sin(math.pi*u), CLIP.z*u+64*math.sin(math.pi*min(1, u))*(1-.15*u)+5*(1-u)*0)), 90+270*smooth(u*.96+.04*u*u)
    return CLIP+Vector((0, 0, -.9*math.sin((t-LAND)*1.4)*math.exp(-(t-LAND)/2.2))), 360.+2.2*math.sin((t-LAND)*1.4)*math.exp(-(t-LAND)/2.4)
def pose_(t): p, a = mid(t); return Matrix.Translation(p) @ Matrix.Rotation(math.radians(a), 4, 'Y')
def mic(root):
    """A stage microphone along x, tail at -L0/2, head at +L0/2."""
    m = empty('m', (-L0/2, 0, 0), root); bd = principled('m-body', '#FBFCFE', rough=.28, coat=.6, coat_rough=.08, spec=.5); ch = chrome('m-chrome', '#E3E7EF', .10); o = lathe('body', [(0, 0), (.85, 0), (1.0, .15), (1.0, .9), (1.08, 1.0), (1.22, 1.6), (1.42, 7.), (1.62, 11.6), (1.72, 12.3), (0, 12.3)], bd, 72, m); o.rotation_euler = (0, math.pi/2, 0)
    for r, z, h in ((1.83, 12.2, .55), (2.62, 14.55, .5), (1.06, .85, .22)): o = lathe('ring', [(0, z), (r-.1, z), (r, z+.1), (r, z+h-.1), (r-.1, z+h), (0, z+h)], ch, 72, m); o.rotation_euler = (0, math.pi/2, 0)
    # the grille: a real wire net over a dark core
    prof = lambda u: (mix(1.85, 2.52, smooth(u/.42))*(1 if u < .42 else math.sqrt(max(0., 1-((u-.42)/.58)**2.3))), 12.7+4.9*u); dk = principled('m-core', '#0C1550', rough=.8); P = [prof(u) for u in np.linspace(0, 1, 40)]; o = lathe('core', [(r*.93, z-.05) for r, z in P], dk, 48, m); o.rotation_euler = (0, math.pi/2, 0); V, F = [], []; n = 44
    U, F = np.linspace(0, 1, 27), []
    for i, u in enumerate(U): r, z = prof(u); V += [(r*math.cos(2*math.pi*(k+.5*(i % 2))/n), r*math.sin(2*math.pi*(k+.5*(i % 2))/n), z) for k in range(n)]
    for i in range(26):
        for k in range(n): a, b, c, d = i*n+k, i*n+(k+1) % n, (i+1)*n+k, (i+1)*n+(k+1) % n; F += [(a, b, c), (b, d, c)] if i % 2 == 0 else [(a, b, d), (a, d, c)]
    o = mesh_obj('grille', V, F, ch, True, m); o.rotation_euler = (0, math.pi/2, 0); q = o.modifiers.new('w', 'WIREFRAME'); q.thickness = .10; q.use_replace = True
    o = lathe('belt', [(1.36, 5.9), (1.47, 6.0), (1.56, 7.9), (1.46, 8.0)], gloss_blue('m-blue', '#1546E8'), 72, m); o.rotation_euler = (0, math.pi/2, 0); rbox('switch', 1.9, .5, .7, .16, ch, 4, (5.4, 0, 1.36), m); return m
def build(F):
    FR = list(F); w = hold(LAND+1); T_ = lambda f: f-A; S = [w(T_(f)) for f in FR]; cam = begin(35); s_ = daylight(az=238, el=40, power=8.2, hex_='#FFE0B8', sky_hex='#5E8DFF', sky=.62, angle=.5); gobo(s_, (30, 60, 60), 260, (5, 6), (84., 80.), 3., 34, 3, 40, (4, 4), 460)
    R_ = empty('mic'); mic(R_); bake(R_, FR, [pose_(t) for t in S])
    # the curtain
    cl = principled('m-curtain', '#1F5BEA', rough=.62, spec=.25, sheen=.5, sheen_tint='#8FB2FF'); V, Q = [], []; nx = 700; zs = (FLOOR+1, FLOOR+60, 120, 420)
    for i in range(nx+1): x = -420+i*1.4; y = 95+9.*math.sin(x*.21)+3.5*math.sin(x*.31+1.+.6*math.sin(x*.05)); V += [(x+(1.5*math.sin(z*.03+x*.04)), y+.8*math.sin(z*.05+x*.1), z) for z in zs]
    Q = [(i*4+j, (i+1)*4+j, (i+1)*4+j+1, i*4+j+1) for i in range(nx) for j in range(3)]; mesh_obj('curtain', V, Q, cl, True); mesh_obj('boards', [(-600, -500, FLOOR), (600, -500, FLOOR), (600, 130, FLOOR), (-600, 130, FLOOR)], [(0, 1, 2, 3)], walnut('l-walnut', axis=0, rough=.22), False)
    # stand and clip
    ch = chrome('m-chrome', '#E3E7EF', .10); x0 = CLIP.x-3.2; turned_('pole', [(0, 0), (12.5, 0), (13., .4), (13., 1.4), (11.5, 2.2), (2.2, 3.0), (1.5, 4.5), (1.05, 6.), (1.05, CLIP.z-FLOOR-9), (1.5, CLIP.z-FLOOR-8.8), (1.5, CLIP.z-FLOOR-6.2), (.7, CLIP.z-FLOOR-6), (.7, CLIP.z-FLOOR-3.4), (0, CLIP.z-FLOOR-3.4)], ch, 64, None, (x0, 0, FLOOR)); wh = principled('m-clip', '#FAFBFD', rough=.35, coat=.4, spec=.5)
    a = np.radians(np.linspace(-58, 238, 40)); V, Q = [], []
    for x in (-2.4, 2.4):
        for r in (1.62, 2.1): V += [(x, r*math.cos(q), -r*math.sin(q)) for q in a]
    n = len(a); s = lambda i, k: i*n+k; Q = [(s(0, k), s(0, k+1), s(1, k+1), s(1, k)) for k in range(n-1)]+[(s(2, k), s(3, k), s(3, k+1), s(2, k+1)) for k in range(n-1)]+[(s(1, k), s(1, k+1), s(3, k+1), s(3, k)) for k in range(n-1)]+[(s(0, k), s(2, k), s(2, k+1), s(0, k+1)) for k in range(n-1)]+[(s(0, k), s(1, k), s(3, k), s(2, k)) for k in (0, n-1)]; cp = empty('clip'); mesh_obj('c', V, Q, wh, False, cp); rbox('foot', 2.6, 1.6, 2.6, .3, wh, 4, (0, 0, -3.2), cp); bake(cp, FR, [Matrix.Translation((x0, 0, CLIP.z-.5*settle(t, LAND, 1.4, 2.2)*(t >= LAND)))  for t in S])
    # the ring of light behind it
    on = lambda t: 0. if t < LAND+1 else 1.+1.6*math.exp(-(t-LAND-1)/3.); em = glow('m-ring', '#EAF1FF', FR, lambda f: .06+7.5*on(w(T_(f)))); RC = Vector((CLIP.x, 34., CLIP.z)); a = np.linspace(0, 2*math.pi, 121); RR = 21.5; Pn = [(RC.x+RR*math.cos(q), RC.y, RC.z+RR*math.sin(q)) for q in a]; o = tube('ring', Pn, 1.25, em, 20, 2); o.visible_diffuse = False; hs = [(RC.x+(RR+.2)*math.cos(q), RC.y+1.3, RC.z+(RR+.2)*math.sin(q)) for q in a]; tube('house', hs, 1.9, wh, 24, 2); [tube('leg', [(RC.x+sx*3, RC.y+2, RC.z-RR-1), (RC.x+sx*20, RC.y+8+0*sx, FLOOR)], .9, wh, 16, 3) for sx in (-1, 1)]
    for lo, to, k in (((RC.x, RC.y+6, RC.z), (RC.x, 110, RC.z), 5.2e4), ((RC.x, RC.y-4, RC.z), (RC.x, -20, RC.z), 2.6e4)): l = area('rl', lo, to, 52, 1., '#DCE8FF'); l.visible_glossy = False; bake_value(l.data, 'energy', FR, [1.+k*2.2*on(t) for t in S])
    # the cable: from the tail up to the grid; loose while it falls, tight at the bottom, a long loop at the end
    Ls = 200.; C = []; n = 90; u = np.linspace(0, 1, n)[:, None]
    for t in S:
        M = pose_(t); p0 = np.array((M @ Vector((-L0/2-.4, 0, 0)))[:]); d0 = np.array((M.to_3x3() @ Vector((-1, 0, 0)))[:]); p1 = np.array(TOP[:]); gap = np.linalg.norm(p1-p0); sl = max(0., Ls-gap)*(1 if t < TIGHT-1 else smooth(ramp(t, TIGHT+2, TIGHT+9))) if t < TIGHT-1 or t > TIGHT+2 else 0.; k0 = 6+.55*sl; c0, c1 = p0+d0*min(k0, 80), p1-np.array([0, 0, 1.])*(gap*.3+.5*sl)+np.array([-.35*sl, 0, 0]); C.append((1-u)**3*p0+3*u*(1-u)**2*c0+3*u*u*(1-u)*c1+u**3*p1)
    cb = principled('m-cable', '#F4F7FF', rough=.45, spec=.4); seg = 12; an = np.linspace(0, 2*math.pi, seg, endpoint=False)
    def sweep(P): T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; b = np.array([0, 1., 0]); N_ = np.cross(T, b); N_ /= np.maximum(np.linalg.norm(N_, axis=1), 1e-6)[:, None]; B_ = np.cross(T, N_); return (P[:, None]+.42*(np.cos(an)[None, :, None]*N_[:, None]+np.sin(an)[None, :, None]*B_[:, None])).reshape(-1, 3)
    o = mesh_obj('cable', sweep(C[0]), [(i*seg+j, i*seg+(j+1) % seg, (i+1)*seg+(j+1) % seg, (i+1)*seg+j) for i in range(n-1) for j in range(seg)], cb, True); shape_anim(o, FR, [sweep(c) for c in C])
    area('front', (0, -120, 60), (30, 0, 20), 70, 90000., '#E6EEFF'); shine((-40, -90, 120), (40, 0, 30), 140, 50, 3., '#FFFFFF'); shine((120, -50, 60), (50, 0, 40), 40, 120, 2.6, '#FFDDB0'); area('gold', (150, 50, 150), (60, 0, 50), 30, 160000., '#FFC27A')
    global WHERE; WHERE = dict(e1=(R_, (-L0/2, 0, 0)), e2=(R_, (L0/2, 0, 0)))
    def ends(t): M = pose_(w(t)); return M @ Vector((-L0/2, 0, 0)), M @ Vector((L0/2, 0, 0))
    P = pins([(-4, dict(el=0, lens=30, fstop=8., focus=4.)), (6, dict(lens=26)), (18, dict(lens=24, n=360, roll=-10)), (26, dict(lens=22, n=300, roll=14)), (35, dict(lens=25, n=300, roll=-8)), (42, dict(lens=32, n=330, focus=6.)), (54, dict(lens=38, n=352)), (64, dict(lens=42)), (73, dict(lens=43))]); Y = Vector((0, 1, 0))
    def fn(f):
        t = T_(f); p = P(t); a, b = ends(t); x = (b-a).normalized(); return pin(a, b, up=tuple(x.cross(Y)), **p)
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.09+.07*min(on(w(T_(f))), 1.), vig=.16, contrast=1.09, sat=1.02)

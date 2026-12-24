"""Three speakers in one long cabinet, face up in the sun."""
from ten.kit import *
from ten.dot7.move import *
from ten.dot7.move import KEYS as _
BOUNCES = (5, 2); RC, RS, RF = 18.6, 22.6, 26.; CZ = -64.
R_IN = 8.6
def cone_z(r): u = (RC-r)/(RC-R_IN); return -.1+CAP*(u**.82)
SEG = 128
def cone_rows():
    """Radius, height at rest, how much of the movement a point takes."""
    A = [(r, None, 1.) for r in np.r_[0, np.linspace(.45, R_IN-.2, 20)]]+[(r, cone_z(r)+.13*math.cos((r-R_IN)*2*math.pi/1.43), 1.) for r in np.linspace(R_IN, RC, 99)]
    for a in np.linspace(math.pi, 0, 22): x = (RC+RS)/2+(RS-RC)/2*math.cos(a); A.append((x, 1.55*math.sin(a)-.1, float(smooth((RS-x)/(RS-RC)))))
    A.append((RS+.6, -.1, 0.)); return A
ROWS = cone_rows(); _r = np.array([a[0] for a in ROWS]); _w = np.array([a[2] for a in ROWS]); _n = 21; _a = 2*math.pi*np.arange(SEG)/SEG
def membrane(i, f):
    y, d = skin(i, f), dent(i, f); z = np.empty(len(ROWS)); q = _r[:_n]/(R_IN-.2); z[:_n] = CAP+.05+DOME*np.sqrt(np.clip(1-q*q*.999, 0, 1))**1.3*1.0
    z[:_n] -= d*np.exp(-(_r[:_n]/4.4)**2)*np.clip((1-q)/.25, 0, 1)
    if d > 1.: s = REST+0*y; ball_ = height(i, f)-y-np.sqrt(np.clip(RB*RB-_r[:_n]**2, 0, None)); z[:_n] = np.where(_r[:_n] < 4.4, np.minimum(z[:_n], ball_+.02), z[:_n])
    z[_n:] = [a[1] for a in ROWS[_n:]]; z = z+_w*y; return np.stack([np.outer(np.cos(_a), _r), np.outer(np.sin(_a), _r), np.tile(z, (SEG, 1))], -1).reshape(-1, 3)
def speaker(i, FR, M):
    m = len(ROWS); x = (i-1)*PITCH; F, MI = [], []
    for k in range(SEG):
        for j in range(m-1): F.append((k*m+j, ((k+1) % SEG)*m+j, ((k+1) % SEG)*m+j+1, k*m+j+1)); MI.append(1 if j < _n-1 else 0 if j < _n+98 else 2)
    S = [membrane(i, f) for f in FR]; o = mesh_obj('membrane', S[0], F, [M['cone'], M['cap'], M['rubber']], True); o.data.polygons.foreach_set('material_index', MI); o.location = (x, 0, 0); len(FR) > 1 and shape_anim(o, FR, S)
    ring_ = [(RS-.1, -.3), (RS-.1, .55), (RS+.15, .85), (RS+.5, .95), (RF-.5, .95), (RF-.1, .8), (RF, .5), (RF, 0)]; lathe('frame', ring_, M['chrome'], 192, loc=(x, 0, 0))
    for k in range(8): a = 2*math.pi*(k+.5)/8; r = (RS+RF)/2+.15; q = lathe('bolt', [(0, .55), (.42, .55), (.44, .85), (.78, .85), (.95, .7), (1., .4), (1., 0)], M['steel'], 32, loc=(x+r*math.cos(a), r*math.sin(a), .92))
    o = ball('ball', RB, M['steel' if i == 1 else 'ball'], seg=128); bake(o, FR, [Matrix.Translation(tuple(place(i, f))) @ Matrix.Rotation(.3*f/336*2*math.pi*0, 4, 'X') for f in FR])
def baffle(M):
    """The front plate, with three holes cut through it, and the walnut box around it."""
    X, Y = 1.5*PITCH+5.5, 33.; a = np.linspace(0, 2*math.pi, 97)[:-1]; c = 3.; cr = [(sx*(X-c)+c*math.cos(t), sy*(Y-c)+c*math.sin(t)) for sx, sy, t0 in ((1, 1, 0), (-1, 1, 1), (-1, -1, 2), (1, -1, 3)) for t in np.linspace(t0*math.pi/2, (t0+1)*math.pi/2, 9)]
    from mathutils.geometry import delaunay_2d_cdt as cdt
    L_ = [cr]+[[((i-1)*PITCH+(RS+1.2)*math.cos(t), (RS+1.2)*math.sin(t)) for t in a] for i in range(3)]; Q, F = [Vector(p) for q in L_ for p in q], []; n0 = 0
    for q in L_: F.append(tuple(range(n0, n0+len(q)))); n0 += len(q)
    v, _, f, *_ = cdt(Q, [], F, 1, 1e-5); hole = lambda t: min(math.hypot(sum(v[k][0] for k in t)/len(t)-(i-1)*PITCH, sum(v[k][1] for k in t)/len(t)) for i in range(3)) < RS+1.; mesh_obj('baffle', [(p[0], p[1], 0) for p in v], [tuple(t) for t in f if not hole(t)], M['walnut'], False)
    P = [(x, y) for x, y in cr]; n = len(P); V, F = [], []
    for k, (d, z) in enumerate(((1.2, .35), (1.9, .35), (2.2, .05), (2.2, CZ+6), (1.4, CZ+5))):
        for x, y in P: l = math.hypot(x, y); nx, ny = (np.sign(x) if abs(abs(x)-X) < c else 0, np.sign(y) if abs(abs(y)-Y) < c else 0); V.append((x+(x-np.clip(x, -X+c, X-c))/c*d, y+(y-np.clip(y, -Y+c, Y-c))/c*d, z))
    F = [(k*n+i, k*n+(i+1) % n, (k+1)*n+(i+1) % n, (k+1)*n+i) for k in range(4) for i in range(n)]; mesh_obj('box', V, F, M['walnut'], True)
    V = [(x+(x-np.clip(x, -X+c, X-c))/c*d, y+(y-np.clip(y, -Y+c, Y-c))/c*d, z) for d, z in ((0, .0), (1.2, .0), (1.2, .35)) for x, y in P]; mesh_obj('seam', V, [(k*n+i, k*n+(i+1) % n, (k+1)*n+(i+1) % n, (k+1)*n+i) for k in range(2) for i in range(n)], M['chrome'], False)
    rbox('foot', 2*X-10, 2*Y-10, 6, 1, M['black'], 3, (0, 0, CZ+3)); mesh_obj('inside', [(-X, -Y, -20), (X, -Y, -20), (X, Y, -20), (-X, Y, -20)], [(0, 1, 2, 3)], M['black'], False)
def room(M):
    r = np.random.default_rng(3); V, F = [], []; w = 17.
    for i in range(-30, 30):
        x = -520-r.uniform(0, 200)
        while x < 520: l = r.uniform(130, 240); b = len(V); g, e = .1, .2; y = i*w; q = CZ; V += [(x+g, y+g, q-.25), (x+l-g, y+g, q-.25), (x+l-g, y+w-g, q-.25), (x+g, y+w-g, q-.25), (x+g+e, y+g+e, q), (x+l-g-e, y+g+e, q), (x+l-g-e, y+w-g-e, q), (x+g+e, y+w-g-e, q)]; F += [(b+4, b+5, b+6, b+7)]+[(b+k, b+(k+1) % 4, b+4+(k+1) % 4, b+4+k) for k in range(4)]; x += l
    mesh_obj('planks', V, F, M['wood'], False); mesh_obj('under', [(-900, -700, CZ-.6), (900, -700, CZ-.6), (900, 700, CZ-.6), (-900, 700, CZ-.6)], [(0, 1, 2, 3)], M['black'], False)
    for i in range(-5, 5):
        for k in range(3): rbox('panel', 89.5, 6, 139.5, .7, M['wall'], 3, (i*90+45, 153, CZ+70+k*140))
    mesh_obj('gap', [(-460, 154, CZ), (460, 154, CZ), (460, 154, 340), (-460, 154, 340)], [(0, 1, 2, 3)], M['gap'], False); rbox('base', 920, 3, 11, .4, M['white'], 2, (0, 148.6, CZ+5.5))
    for s in (-1, 1): rbox('side', 8, 700, 420, .5, M['white'], 2, (s*330, -150, CZ+210)); [rbox('pier', 14, 26, 420, .8, M['white'], 2, (s*322, y, CZ+210)) for y in (-250, -60, 110)]
    mesh_obj('ceiling', [(-400, -420, 330), (400, -420, 330), (400, 200, 330), (-400, 200, 330)], [(3, 2, 1, 0)], M['white'], False); [rbox('joist', 660, 16, 26, .8, M['white'], 3, (0, y, 317)) for y in range(-330, 160, 80)]
    for x in (-330, -110, 110, 330): rbox('post', 14, 20, 420, .8, M['white'], 2, (x, -330, CZ+210))
    for z in (CZ+16, 40, 140, 240, 325): rbox('bar', 660, 8, 5 if z not in (CZ+16, 325) else 30, .5, M['white'], 2, (0, -330, z))
    [rbox('bar', 3, 7, 420, .4, M['white'], 2, (x, -330, CZ+210)) for x in (-257, -183, -37, 37, 183, 257)]
def leaves(M):
    r = np.random.default_rng(16); V, F = [], []; a_ = np.linspace(0, 2*math.pi, 15)[:-1]; m = principled('gobo', '#000000')
    for j in range(54): u = j/54; br = j % 3; R_ = r.uniform(8, 15); x = -10-u*260+r.normal(0, 12)+br*30; z = 250-u*(70+80*br)+r.normal(0, 12); th = r.uniform(-1.2, .8); q = np.stack([np.cos(a_)*R_, np.sin(a_)*R_*.3*(1-.45*np.cos(a_))], 1); c, k = math.cos(th), math.sin(th); q = q @ np.array([[c, k], [-k, c]]); b = len(V); V += [(x+p, -390+r.uniform(-12, 12), z+t) for p, t in q]; F.append(tuple(range(b, b+14)))
    shade_only(mesh_obj('leaves', V, F, m, False))
def build(F):
    FR = list(F); cam = begin(28); M = dict(cone=paper('q-cone', '#ECEEF2', '#D3D9E3', scale=.9, rough=.62), cap=principled('q-cap', '#FAFAFB', rough=.32, coat=.5, coat_rough=.1, spec=.4), rubber=principled('q-rubber', '#1C55EE', rough=.30, coat=.35, coat_rough=.15, spec=.45), plate=principled('q-plate', '#1F5BEA', rough=.34, coat=.5, coat_rough=.12, spec=.4, bump=(1.4, .06, .03)), chrome=chrome('q-chrome', '#E4E7EC', .07), steel=chrome('q-steel', '#EEF0F4', .03), ball=principled('q-ball', '#1446E0', rough=.22, coat=1., coat_rough=.015, spec=.12), walnut=walnut('q-walnut', axis=0, rough=.28, s=.7), wood=paper('q-wood', '#DDE3EC', '#BCC7D8', scale=.10, rough=.34), wall=paper('q-wall', '#1F5BEA', '#1A50D6', scale=.12, rough=.8), gap=principled('q-gap', '#1747C4', rough=.9), white=principled('q-white', '#F1F3F7', rough=.6), black=principled('q-black', '#120E1C', rough=.8))
    daylight(az=-116, el=27, power=6.6, hex_='#FFE0B4', sky_hex='#CFE0FF', sky=1.4, angle=.4); bpy.context.scene.render.motion_blur_shutter = .3; room(M); leaves(M); baffle(M); [speaker(i, FR, M) for i in range(3)]
    area('win', (0, -315, 130), (0, 0, 10), 620, 1.5e6, '#DCE8FF', 300).visible_glossy = False; area('top', (0, 40, 300), (0, 0, 0), 400, 3e5, '#EAF1FF', 240).visible_glossy = False
    Cam(cam, eye_, FR); return None, lambda f: dict(bloom=.09, vig=.13, contrast=1.10, sat=1.03)

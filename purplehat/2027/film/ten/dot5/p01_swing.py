"""The hall and the cradle. The lens hangs beside it like a sixth ball, stands where the last ball flies to, dives through the gap that the ball leaves open, and comes back round underneath."""
from ten.kit import *
from ten.dot5 import swing as W
from ten.dot5.swing import R, LEN, ZP, ZC, angles, eye_
BOUNCES = (6, 2); YS, XT = 34., 152.; SUN_AZ, SUN_EL = -110., 18.5
def chrome_truss(a, b, M, size=15., r=1.35, d=.62, n=None):
    """A square truss of chrome tube from a to b."""
    a, b = np.array(a, float), np.array(b, float); L_ = np.linalg.norm(b-a); e = (b-a)/L_; h = np.array([0, 1., 0]) if abs(e[1]) < .5 else np.array([1., 0, 0]); u = np.cross(e, h); u /= np.linalg.norm(u); v = np.cross(e, u); s = size/2; C = [u*s+v*s, u*s-v*s, -u*s-v*s, -u*s+v*s]; A = [(*tube_part(tuple(a+c), tuple(b+c), r, 28), 0) for c in C]; n = n or max(2, int(round(L_/size/1.15)))
    for i in range(n):
        for k in range(4): p, q = C[k], C[(k+1) % 4]; p, q = (p, q) if i % 2 else (q, p); A.append((*tube_part(tuple(a+e*L_*i/n+p), tuple(a+e*L_*(i+1)/n+q), d, 14), 0))
    return merged('truss', A, [M['chrome']])
def cradle(FR, M):
    for y in (-YS, YS): chrome_truss((-XT, y, ZP+7), (XT, y, ZP+7), M)
    for x in (-XT, XT):
        chrome_truss((x, -YS, ZP+7), (x, YS, ZP+7), M, n=4)
        for y in (-YS, YS): chrome_truss((x, y, 3), (x, y, ZP), M); rbox('foot', 34, 34, 2.4, .5, M['chrome'], 3, (x, y, 1.2)); [lathe('bolt', [(0, 1.5), (1.5, 1.5), (1.7, 1.2), (1.7, 0)], M['chrome'], 6, loc=(x+a, y+b, 2.4)) for a in (-13, 13) for b in (-13, 13)]
    mt = ('ball', 'steel', 'steel', 'steel', 'ball')
    for i in range(5):
        x = (i-2)*2*R; e = empty('swing', (x, 0, ZP)); bake(e, FR, [Matrix.Translation((x, 0, ZP)) @ Matrix.Rotation(-angles(f)[i], 4, 'Y') for f in FR]); o = ball('ball', R-.03, M[mt[i]], (0, 0, -LEN), 160, e)
        lathe('eye', [(1.5, -LEN+R-.25), (1.5, -LEN+R+.5), (1.25, -LEN+R+.8), (.85, -LEN+R+.9), (.85, -LEN+R+2.1), (.5, -LEN+R+2.5), (0, -LEN+R+2.6)], M['chrome'], 40, e)
        for y in (-YS, YS): tube('wire', [(0, 0, -LEN+R+1.9), (0, y, 0)], .13, M['wire'], 10, 1, e); lathe('hook', [(0, 2.2), (.8, 2.2), (.9, 1.9), (.9, .1), (.6, -.6), (0, -.7)], M['brass'], 24, loc=(x, y, ZP-.2))
def planks(M):
    """Oiled planks, each with its own grain."""
    r = np.random.default_rng(3); A = []; w = 19.6; V, F, UV = [], [], []
    for i in range(-24, 25):
        x = -620-r.uniform(0, 200)
        while x < 620: l = r.uniform(150, 260); b = len(V); g, e = .12, .22; y = i*w; V += [(x+g, y+g, -.25), (x+l-g, y+g, -.25), (x+l-g, y+w-g, -.25), (x+g, y+w-g, -.25), (x+g+e, y+g+e, 0), (x+l-g-e, y+g+e, 0), (x+l-g-e, y+w-g-e, 0), (x+g+e, y+w-g-e, 0)]; F += [(b+4, b+5, b+6, b+7)]+[(b+k, b+(k+1) % 4, b+4+(k+1) % 4, b+4+k) for k in range(4)]; x += l
    mesh_obj('planks', V, F, M['wood'], False); mesh_obj('under', [(-900, -700, -.6), (900, -700, -.6), (900, 700, -.6), (-900, 700, -.6)], [(0, 1, 2, 3)], principled('p-dark', '#1C0F08', rough=.9), False)
def hall(M):
    planks(M); X, Y0, Y1, Z = 470., -440., 300., 470.
    # the blue wall: tall panels with a shadow gap
    for i in range(-6, 6): rbox('panel', 77.4, 6, 233, .7, M['wall'], 3, (i*78+39, Y1+3, 119)); rbox('panel', 77.4, 6, 233, .7, M['wall'], 3, (i*78+39, Y1+3, 353.5))
    mesh_obj('gap', [(-X, Y1+4, 0), (X, Y1+4, 0), (X, Y1+4, Z), (-X, Y1+4, Z)], [(0, 1, 2, 3)], principled('p-gap', '#1747C4', rough=.9), False); rbox('base', 2*X, 3, 12, .4, M['white'], 2, (0, Y1-1.4, 6))
    # the end walls, and the wall of windows
    for s in (-1, 1): rbox('end', 10, 760, Z, .5, M['white'], 2, (s*(X+5), -70, Z/2)); [rbox('pier', 16, 26, Z, .8, M['white'], 2, (s*(X-6), y, Z/2)) for y in (-330, -110, 110)]; mesh_obj('blue', [(s*(X-1), -96, 14), (s*(X-1), 96, 14), (s*(X-1), 96, 440), (s*(X-1), -96, 440)], [(0, 1, 2, 3)], M['wall'], False)
    for i in range(6): rbox('pier', 30, 34, Z, 1., M['white'], 3, (-X+15+i*(2*X-30)/5, Y0, Z/2))
    for z in (14, 455): rbox('beam', 2*X, 31, 30, 1., M['white'], 3, (0, Y0, z))
    for i in range(5):
        x0 = -X+15+i*(2*X-30)/5+15; w = (2*X-30)/5-30; [rbox('bar', 3.4, 7, 420, .4, M['white'], 2, (x0+w*k/3, Y0, 235)) for k in (1, 2)]; [rbox('bar', w, 7, 3.4, .4, M['white'], 2, (x0+w/2, Y0, z)) for z in (110, 200, 290, 380)]
    mesh_obj('ceiling', [(-X, Y0-20, Z), (X, Y0-20, Z), (X, Y1+10, Z), (-X, Y1+10, Z)], [(3, 2, 1, 0)], M['white'], False); [rbox('joist', 2*X, 20, 34, .8, M['white'], 3, (0, y, Z-17)) for y in range(-360, 300, 110)]; [rbox('joist', 14, 760, 20, .8, M['white'], 3, (x, -70, Z-10)) for x in range(-390, 400, 156)]
def leaves(s, M):
    """A branch outside the window, only its shadow is seen."""
    r = np.random.default_rng(6); d = Vector(s['dir']); V, F = [], []; a_ = np.linspace(0, 2*math.pi, 15)[:-1]; m = principled('gobo', '#000000')
    for j in range(70): u = j/70; br = j % 3; R_ = r.uniform(9, 17); x = 330-u*330+r.normal(0, 14)-br*40; z = 470-u*(120+90*br)+r.normal(0, 14); th = r.uniform(-1.2, .8); q = np.stack([np.cos(a_)*R_, np.sin(a_)*R_*.3*(1-.45*np.cos(a_))], 1); c, k = math.cos(th), math.sin(th); q = q @ np.array([[c, k], [-k, c]]); b = len(V); V += [(x+p, -520+r.uniform(-14, 14), z+t) for p, t in q]; F.append(tuple(range(b, b+14)))
    shade_only(mesh_obj('leaves', V, F, m, False))
def build(F):
    FR = list(F); cam = begin(28); M = dict(chrome=chrome('p-chrome', '#E4E7EC', .07), steel=chrome('p-steel', '#EEF0F4', .025), ball=principled('p-ball', '#1446E0', rough=.22, coat=1., coat_rough=.015, spec=.12), wire=principled('p-wire', '#C9CDD6', metal=1., rough=.3), brass=brass('p-brass', '#EDC377', .14), wall=paper('p-wall', '#1F5BEA', '#1A50D6', scale=.10, rough=.78), white=principled('p-white', '#F1F3F7', rough=.6), wood=walnut('p-wood', '#A56A3C', '#5B331B', axis=0, rough=.30, s=.45))
    s = daylight(az=SUN_AZ, el=SUN_EL, power=7.6, hex_='#FFE0B4', sky_hex='#CFE0FF', sky=1.5, angle=.45); bpy.context.scene.render.motion_blur_shutter = .32; hall(M); cradle(FR, M); leaves(s, M)
    area('win', (0, -425, 240), (0, 0, 130), 820, 2.6e6, '#DCE8FF', 380).visible_glossy = False; area('fill', (0, 120, 420), (0, 0, 60), 500, 4e5, '#EAF1FF', 260).visible_glossy = False
    Cam(cam, eye_, FR); return None, lambda f: dict(bloom=.09, vig=.13, contrast=1.10, sat=1.03)

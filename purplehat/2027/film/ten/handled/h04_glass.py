"""200-270: glass handled. A white flight case comes down on a chain, much too fast, stops two centimetres above the wooden floor, sways, settles like a feather. The lid springs open: a cut-glass trophy, whole, throwing splinters of light."""
from ten.handled.things import *
A = START['h04_glass']; BOUNCES = (6, 2); L0 = 13.2; CX_ = L0/2; W, D, ZB, ZS, ZT = 66., 46., -24., 6.6, 20.; YF = 4.8; FLOOR = -27.; STOP, SET, UNHOOK, SPRING = 19, 30, 32, 38          # the case: width, depth, bottom, seam, top; its front; the floor; when it stops, sits, loses its chain, opens
def high(t):
    """How far the case hangs over its place on the floor."""
    if t < STOP: u = STOP-t; return 2.2+u*19.*(u/(u+1.6))
    return 2.2*(1-smooth(ramp(t, STOP+5, SET)))-1.2*math.sin((t-STOP)*.9)*math.exp(-(t-STOP)/2.6)
def sway(t): return 0. if t < STOP else 3.4*math.sin((t-STOP)*.62)*math.exp(-(t-STOP)/5.)*(1-smooth(ramp(t, SET-6, SET)))
def edge(P, Q, al, par, s=2.3): 
    p, q = Vector(P), Vector(Q); d = q-p; o = rbox('edge', *(max(abs(c), s) if abs(c) > 1 else s for c in d), .35, al, 3, tuple((p+q)/2), par); return o
def shell(root, z0, z1, wh, al, ch, open_top):
    """One half of the case: white panels in an aluminium frame, chrome balls on the corners. Walls 1.4 thick, open where the halves meet."""
    x0, x1, y0, y1 = CX_-W/2, CX_+W/2, YF, YF+D; t = 1.4; h, zc = z1-z0, (z0+z1)/2; [rbox('panel', a, b, c, .12, wh, 2, l, root) for a, b, c, l in ((W, t, h, (CX_, y0+t/2, zc)), (W, t, h, (CX_, y1-t/2, zc)), (t, D, h, (x0+t/2, (y0+y1)/2, zc)), (t, D, h, (x1-t/2, (y0+y1)/2, zc)), (W, D, t, (CX_, (y0+y1)/2, z0+t/2 if open_top else z1-t/2)))]
    zf, zs = (z0, z1) if open_top else (z1, z0)
    for z, s in ((zf, 2.6), (zs-(.55 if open_top else -.55), 1.1)):
        for P, Q in (((x0, y0, z), (x1, y0, z)), ((x0, y1, z), (x1, y1, z)), ((x0, y0, z), (x0, y1, z)), ((x1, y0, z), (x1, y1, z))): rbox('rail', *[max(abs(b-a)+s*(abs(b-a) > 0), s) for a, b in zip(P, Q)][:2], s, .3, al, 3, tuple((a+b)/2 for a, b in zip(P, Q)), root)
    for x in (x0, x1):
        for y in (y0, y1): rbox('post', 2.6, 2.6, h, .3, al, 3, (x, y, zc), root); b = ball('ball', 3.3, ch, (x, y, zf), 40, root); [rbox('wing', *s_, .25, ch, 3, l, root) for s_, l in (((9., .5, 9.), (x+(3.4 if x < CX_ else -3.4), y+(-1.3 if y == y0 else 1.3), zf+(3.2 if open_top else -3.2))),)]
def trophy(root):
    """A cup without a cup: a tall cut-glass blade on a faceted foot."""
    g = principled('g-crystal', '#FFFFFF', rough=.0, trans=1., ior=1.52, spec=.6, emit=.035, emit_hex='#BFD8FF'); n = 9; prof = [(0, 0), (5.2, 0), (5.6, 1.2), (4.2, 2.6), (1.7, 4.4), (2.2, 6.2), (3.6, 9.), (6.0, 15.5), (6.9, 20.), (5.2, 24.2), (0, 27.)]; V, F = [], []
    for i, (r, z) in enumerate(prof): V += [(r*math.cos(2*math.pi*(k+.5*(i % 2))/n), r*math.sin(2*math.pi*(k+.5*(i % 2))/n), z) for k in range(n)]
    for i in range(len(prof)-1):
        for k in range(n):
            a, b, c, d = i*n+k, i*n+(k+1) % n, (i+1)*n+k, (i+1)*n+(k+1) % n; F += [(a, b, d), (a, d, c)] if i % 2 else [(a, b, c), (b, d, c)]
    return mesh_obj('trophy', np.array(V)*.80, F, g, False, root)
def build(F):
    FR = list(F); w = hold(SET); T_ = lambda f: f-A; S = [w(T_(f)) for f in FR]; cam = begin(30); s_ = daylight(az=226, el=36, power=6., hex_='#FFF0DC', sky_hex='#7FA8FF', sky=.55, angle=.5); gobo(s_, (CX_+4, 20., 150.), 330, (3, 9), (64., 60.), 3.4, 60, 14, 60, (4, 8), 900)
    wall_y(130., paper('l-bluecard', '#1F5BEA', '#1A50D6', scale=.35), 900., 300.); mesh_obj('floor', [(-600, -400, FLOOR), (600, -400, FLOOR), (600, 130, FLOOR), (-600, 130, FLOOR)], [(0, 1, 2, 3)], walnut('l-walnut', axis=0), False); rbox('skirt', 1200, 2.4, 14, .5, principled('g-skirt', '#F6F8FC', rough=.4), loc=(0, 129, FLOOR+7))
    wh = principled('g-white', '#F6F7FA', rough=.34, coat=.4, coat_rough=.12, spec=.4, bump=(1.6, .10, .05)); al = alu('g-alu', '#D2D6DE', .30); ch = chrome('g-chrome', '#E6E9F0', .08); fo = principled('g-foam', '#1540CC', rough=.95, spec=.05, sheen=.6, sheen_tint='#6E9BFF', bump=(9., .6, .1)); bl = principled('g-bl', '#1C55EE', rough=.4)
    C_ = empty('case'); body = empty('body', (0, 0, 0), C_); shell(body, ZB, ZS, wh, al, ch, True); lid = empty('lid', (0, YF+D, ZS), C_); sh = empty('lidshell', (0, -YF-D, -ZS), lid); shell(sh, ZS+.05, ZT, wh, al, ch, False)
    # the handle: a chrome bar on two posts over a blue dish
    g_ = bar(L0, 1.12, ch, body, .12, 'grip', 72, .8); [turned_('post', [(0, 0), (.62, 0), (.62, 4.2), (1.5, 4.4), (1.6, 4.9), (0, 4.9)], ch, 40, body, (x, 0, 0), 'y').__setattr__('rotation_euler', (-math.pi/2, 0, 0)) for x in (1.6, L0-1.6)]; P = [(x+CX_, z-5.) for x, z in rounded(23., 10., 1.6, 8)]; d = cut_sheet('dish', P, [], .35, [al, al], 1, body); d.location = (0, YF-.36, 0); P = [(x+CX_, z-4.1) for x, z in rounded(21.2, 8.2, 1.2, 8)]; d = cut_sheet('dishin', P, [], .1, [bl, bl], 1, body); d.location = (0, YF-.44, 0)
    for x in (CX_-21, CX_+21):                                                             # latches over the seam
        b = empty('latch', (x, YF, ZS), body); rbox('pl', 7.4, .5, 6.2, .3, ch, 4, (0, -.3, -3.4), b); r = turned_('disc', [(0, 0), (1.7, 0), (1.9, .3), (1.9, .7), (0, .7)], ch, 40, b, (0, -.5, -3.4), 'y'); r.rotation_euler = (math.pi/2, 0, 0); key_ = empty('kk', (0, -1.3, -3.4), b); rbox('wing', 3.6, .3, 1.5, .14, ch, 4, (0, 0, 0), key_); bake(key_, FR, [Matrix.Translation((0, -1.3, -3.4)) @ Matrix.Rotation(math.radians(90*back(ramp(t, SPRING-4, SPRING-1), 1.4)), 4, 'Y') for t in S]); rbox('hk', 5.6, .5, 3., .3, ch, 4, (x, YF-.3, ZS+1.9), sh)
    # foam: a block with a hole for the trophy, and egg crate in the lid
    rbox('foam', W-3, D-3, ZS-ZB-4, .5, fo, 3, (CX_, YF+D/2, (ZB+ZS)/2-1.), body); V, Fc = [], []; nx, ny = 66, 46
    for i in range(nx+1):
        for j in range(ny+1): x, y = i/nx*(W-3), j/ny*(D-3); V.append((CX_-W/2+1.5+x, YF+1.5+y, ZT-1.4-5.2-1.6*math.sin(x*1.25)*math.sin(y*1.25)))
    Fc = [(i*(ny+1)+j, i*(ny+1)+j+1, (i+1)*(ny+1)+j+1, (i+1)*(ny+1)+j) for i in range(nx) for j in range(ny)]; mesh_obj('egg', V, Fc, fo, True, sh)
    tr = empty('stand', (CX_, YF+D*.4, ZS-9.), body); trophy(tr); col = turned_('collar', [(5.2, 0), (7.6, 0), (7.6, 2.7), (7.0, 3.3), (5.7, 3.3), (5.2, 2.8)], fo, 48, body, (CX_, YF+D*.4, ZS-3.4)); bake(tr, FR, [Matrix.Translation((CX_, YF+D*.4, ZS-9.+9.*back(ramp(t, SPRING+1, SPRING+7), 1.3))) @ Matrix.Rotation(math.radians(1.7*(t-SPRING)), 4, 'Z') for t in S])
    # chain and slings
    hang = empty('hang', (0, 0, 0)); st = weave('g-sling', '#1C55EE', .3)
    for x in (CX_-W/2-1.8, CX_+W/2+1.8): tube('sling', [(x, YF+D/2, ZS-6), (mix(x, CX_, .02), YF+D/2, ZT+4), (CX_, YF+D/2, ZT+62)], .75, st, 14, 3, hang)
    a = np.linspace(0, 2*math.pi, 40); lk = np.c_[1.9*np.cos(a), 0*a, 3.*np.sin(a)]; lk[:, 2] += np.sign(np.sin(a))*1.2*(np.abs(np.sin(a)) > .05); me = None; tube('hook', [(CX_+3.2*math.sin(a_), YF+D/2, ZT+62+3.2*math.cos(a_)) for a_ in np.linspace(-.3, 5.2, 30)], .85, ch, 20, 5, hang)
    for i in range(70):
        if me is None: o = tube('link', lk[:-1], .62, ch, 12, 1, hang); me = o.data
        else: o = link(bpy.data.objects.new('link', me), hang)
        o.location = (CX_, YF+D/2, ZT+70+i*6.9); o.rotation_euler = (0, 0, (i % 2)*math.pi/2)
    top = Vector((CX_, YF+D/2, 330.)); mv = [Matrix.Translation((0, 0, high(t))) @ Matrix.Translation(top) @ Matrix.Rotation(math.radians(sway(t)*.45), 4, 'Y') @ Matrix.Translation(-top) for t in S]
    bake(C_, FR, mv); bake(hang, FR, [m @ Matrix.Translation((0, 0, 1.2*smooth(ramp(t, SET-2, SET+1))*-1+190*in2(ramp(t, UNHOOK, UNHOOK+9)))) for m, t in zip(mv, S)]); bake(lid, FR, [Matrix.Translation((0, YF+D, ZS)) @ Matrix.Rotation(math.radians(-104*back(ramp(t, SPRING, SPRING+8), 1.15)), 4, 'X') for t in S])
    # splinters of light, on the lid and on the wall
    m = bpy.data.materials.new('g-splinter'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K = nt.nodes.new, nt.links.new; e, tt, ad, o_ = N('ShaderNodeEmission'), N('ShaderNodeBsdfTransparent'), N('ShaderNodeAddShader'), N('ShaderNodeOutputMaterial'); e.inputs[0].default_value = (1, .93, .80, 1); K(e.outputs[0], ad.inputs[0]); K(tt.outputs[0], ad.inputs[1]); K(ad.outputs[0], o_.inputs[0]); bake_value(nt, e.inputs[1].path_from_id('default_value'), FR, [1.3*smooth(ramp(t, SPRING+2, SPRING+8)) for t in S]); g = np.random.default_rng(5); pv = empty('spl', (CX_, 0, ZS+20)); V, Fc = [], []
    for i in range(64):
        a, r = g.uniform(0, 6.28), 20+150*g.random()**.8; l, wd, th = g.uniform(3, 17), g.uniform(.5, 2.4), a+g.normal(0, .25); c = np.array([r*math.cos(a), r*math.sin(a)]); d = np.array([math.cos(th), math.sin(th)]); n = np.array([-d[1], d[0]]); b = len(V); V += [(p[0], 0, p[1]) for p in (c-d*l*.5, c+n*wd*.5-d*l*.1, c+d*l*.5, c-n*wd*.5)]; Fc.append((b, b+1, b+2, b+3))
    sp = mesh_obj('splinters', V, Fc, m, False, pv); sp.visible_shadow = sp.visible_diffuse = sp.visible_glossy = False; bake(pv, FR, [Matrix.Translation((CX_, 129.2, ZS+34)) @ Matrix.Rotation(math.radians(.8*(t-SPRING)), 4, 'Y') for t in S])
    area('front', (-50, -90, 40), (CX_, 10, 0), 60, 60000., '#E6EEFF'); shine((-40, -90, 60), (CX_, 0, 0), 110, 50, 2.6, '#FFF4E2'); shine((80, -50, 90), (CX_, 20, 10), 60, 60, 3., '#FFE6C0'); l_ = area('gold', (90, 40, 110), (CX_, YF+D/2, 20), 24, 140000., '#FFC987'); l_.visible_glossy = False
    global WHERE; WHERE = dict(e1=(C_, (0, 0, 0)), e2=(C_, (L0, 0, 0)))
    z = lambda t: Vector((0, 0, high(w(t)))); pinned(cam, FR, T_, [(-4, dict(el=-4, lens=27, fstop=8., focus=4.)), (6, dict(el=-10, lens=22)), (15, dict(el=-6, lens=21, n=370, roll=4)), (21, dict(el=6, lens=25, n=330, cy=850, roll=-4)), (30, dict(el=12, lens=27, n=330, cy=850)), (40, dict(el=20, lens=25, n=290, cy=960, focus=14.)), (50, dict(el=22, lens=26, n=300, cy=985, roll=3, focus=18.)), (63, dict(el=13, lens=20, focus=12.)), (73, dict(el=10, lens=19))], lambda t: (z(t), z(t)+Vector((L0, 0, 0))))
    return None, lambda f: dict(bloom=.10, vig=.14, contrast=1.08, sat=1.02)

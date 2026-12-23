"""420-500: crowd handled. A push bar on a glass door. Five pairs of doors swing open one after the other, the lens runs along them; beyond, against the light, hundreds of people walk in, soft and tall. The sixth pair is waiting for its push."""
from ten.handled.things import *

from phe3d.stage import person
A = START['h07_crowd']; BOUNCES = (4, 2); L0 = 76.; ZH = 104.; Y0_ = -9.; LW_ = 96.; PITCH = 224.; N_ = 6; FIRST, STEP = 8, 7.5; HT = 236.          # the bar and its height; a leaf; from one pair to the next; when they open; height of a leaf
X0 = lambda i: i*PITCH                                                                        # the seam of pair i; its right leaf carries our bar
def opened(i, t): return 0. if i == N_-1 else 96*back(ramp(t, FIRST+STEP*i, FIRST+STEP*i+10), .7)
def walker(o, q, FR, S):
    """Legs and arms that swing: one shape, its strength follows the step. Everybody made from this body keeps the same step."""
    from remember.rig import curve, _bag
    me = o.data; n = len(me.vertices); V = np.empty(n*3, np.float32); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3); k = 1. if np.ptp(V[:, 2]) < 4 else 100.; x, z = V[:, 0]/k, V[:, 2]/k; W = V.copy(); sd = np.tanh(x/.03); leg = np.clip((.90-z)/.9, 0, 1); arm = np.clip((1.36-z)/.45, 0, 1)*np.clip((np.abs(x)-.185)/.03, 0, 1)*(z > .74); W[:, 1] += k*(.30*sd*leg*(arm < .3)-.17*sd*arm); W[:, 2] += k*.05*np.clip(sd, 0, 1)*leg*0
    o.shape_key_add(name='b'); sk = o.shape_key_add(name='s'); sk.data.foreach_set('co', W.ravel()); sk.slider_min = -1; curve(_bag(me.shape_keys), me.shape_keys, 'key_blocks["s"].value', 0, FR, [math.sin(t*.42+(q % 10)*2.4) for t in S]); return o
def build(F):
    FR = list(F); w = hold(50); T_ = lambda f: f-A; S = [w(T_(f)) for f in FR]; cam = begin(28); s_ = daylight(az=74, el=21, power=4.6, hex_='#FFE3B8', sky_hex='#5E93FF', low='#DCE9FF', sky=.95, angle=7.)
    gl = glass(); wh = principled('c-frame', '#F6F8FC', rough=.32, coat=.5, spec=.5); ch = chrome('c-chrome', '#E8EBF2', .12); bl = gloss_blue('c-blue', '#1C55EE', .30); lens_ = principled('c-bar', '#F8FAFD', rough=.25, coat=.8, spec=.5)
    fl, k = fresh('c-floor', '#1C55EE', rough=.34, spec=.22)
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeNewGeometry').outputs['Position']; K_(rng(noise(P, .02, 5, .6), .35, .7, .30, .42), b.inputs['Roughness']); K_(mix_(rng(noise(P, .012, 6, .65), .4, .65, 0, 1, True), '#1C55EE', '#2A66F4'), b.inputs['Base Color'])
    mesh_obj('floor', [(-3000, -1600, 0), (5000, -1600, 0), (5000, 3000, 0), (-3000, 3000, 0)], [(0, 1, 2, 3)], fl, False); [mesh_obj('joint', [(x-.4, -1600, .05), (x+.4, -1600, .05), (x+.4, 3000, .05), (x-.4, 3000, .05)], [(0, 1, 2, 3)], principled('c-joint', '#0F37B0', rough=.4), False) for x in np.arange(-6, 28)*112.-8.]
    # posts, transom and the blue front over the doors
    for i in range(-3, N_+4): x = X0(i)-PITCH/2; rbox('post', 13, 20, 330, 1.5, bl, loc=(x, 4, 165)); rbox('cap', 5, 23, 330, .6, wh, loc=(x, 3.4, 165))
    rbox('beam', 4000, 24, 14, 1.2, wh, loc=(900, 4, HT+11)); rbox('beam2', 4000, 26, 220, 2., bl, loc=(900, 6, HT+212)); quad('transom', [(-1200, 4, HT+16), (3000, 4, HT+16), (3000, 4, HT+104), (-1200, 4, HT+104)], gl)
    def leaf():
        """One leaf of glass with its frame and bar; hinge at the origin, the leaf goes to -x."""
        r_ = []; W_ = LW_-1.; r_.append(rbox('st', 6, 5, HT-3, .6, wh, 3, (-3.2, 0, HT/2+.5))); r_.append(rbox('st', 6, 5, HT-3, .6, wh, 3, (-W_+3, 0, HT/2+.5))); r_.append(rbox('st', W_, 5, 10, .6, wh, 3, (-W_/2, 0, 6.5))); r_.append(rbox('st', W_, 5, 7, .6, wh, 3, (-W_/2, 0, HT-4.5))); r_.append(quad('pane', [(-W_+5, 0, 11), (-5, 0, 11), (-5, 0, HT-7), (-W_+5, 0, HT-7)], gl)); g = bar(L0, 5.2, lens_, None, .0, 'grip', 48, .55); g.location = (-W_/2-L0/2, Y0_, ZH); r_.append(g); r_ += [rbox('bk', 7, 9, 13, .8, ch, 4, (-W_/2+s*(L0/2-7), -3.8, ZH)) for s in (-1, 1)]; g2 = bar(L0+4, 1.4, principled('c-in', '#1C55EE', rough=.3, coat=.6), None, 0, 'strip', 24); g2.location = (-W_/2-L0/2-2, 2.8+3, ZH); r_.append(g2); return [(o.data, o.matrix_basis.copy(), bpy.data.objects.remove(o))[:2] for o in r_]
    LF = leaf(); mid_ = (LW_-1)/2
    for i in range(-1, N_+2):
        for sd in (1, -1):
            hx = X0(i)+sd*(LW_+.6); g = empty('leaf', (hx, 4, 0)); g2 = empty('m', (0, 0, 0), g); g2.scale = (sd, 1, 1)
            for me, m in LF: o = link(bpy.data.objects.new('l', me), g2); o.matrix_basis = m
            a = [(-sd)*(opened(i, t) if 0 <= i < N_-1 else 88. if i < 0 else 0.) for t in S]; bake(g, FR, [Matrix.Translation((hx, 4, 0)) @ Matrix.Rotation(math.radians(q), 4, 'Z') for q in a])
    # beyond the doors: morning
    mo = emission('c-morning', '#FFFAF0', 2.0); o = quad('morning', [(-9000, 2900, -300), (12000, 2900, -300), (12000, 2900, 3800), (-9000, 2900, 3800)], mo); o.visible_diffuse = o.visible_shadow = False
    dk = [principled('c-p%d' % i, h, rough=.75, spec=.2, sheen=.5, sheen_tint='#FFE1B0') for i, h in enumerate(('#101E66', '#16309A', '#0B1550', '#1A2F8C', '#1C46C8'))]; ME = []
    for q in range(10): p = walker(person(3+q, ('rest', 'rest', 'rest', 'phone', 'rest')[q % 5], dk[q % 5], .020), q, FR, S); ME.append((p.data, 100. if max(p.dimensions) < 4 else 1.)); bpy.data.objects.remove(p)
    st_ = tube_mesh([(.25, .02, .98), (.17, .13, 1.22), (.02, .15, 1.38), (-.11, .06, 1.49), (-.15, -.02, 1.50)], .013, 8, 2); BG = []          # a bag on the hip, its strap over the other shoulder
    for h, (a, b_, c) in (('#F3F6FC', (.32, .12, .30)), ('#1C55EE', (.28, .10, .36)), ('#0B1550', (.38, .13, .27)), ('#C98F45', (.26, .11, .24))):
        bx = rbox('bag', a, b_, c, .03, principled('c-bag'+h, h, rough=.6), 3); V0 = np.array([v.co[:] for v in bx.data.vertices])+[.27, .03, .83]; F0 = [tuple(p.vertices) for p in bx.data.polygons]; m = bx.data.materials[0]; bpy.data.objects.remove(bx); q = mesh_obj('bag', np.vstack([V0, np.array(st_[0])]), F0+[tuple(i+len(V0) for i in f) for f in st_[1]], m, True); BG.append(q.data); bpy.data.objects.remove(q)
    g = np.random.default_rng(12); done = []
    for q in range(260):
        for _ in range(20):
            x, y = g.uniform(-420, 1850), 210+1500*g.random()**1.2
            if all(abs(x-a) > 44 or abs(y-b) > 62 for a, b in done): break
        done.append((x, y)); me, k_ = ME[q % len(ME)]; o = link(bpy.data.objects.new('p', me)); ph, sp, h, wob = (q % len(ME))*2.4, g.uniform(2.6, 3.6), g.uniform(.88, 1.10), g.uniform(.8, 1.5); dr = g.normal(0, .15); wide = .88+.26*hash1(q, 8); M = []
        near = min(abs(x-X0(i)) for i in range(N_)); i_ = int(round(x/PITCH)); thru = near < 62 and i_ < N_-1
        for t in S: yy = y-sp*(t+4); lim = 40 if not thru else -900; yy = max(yy, lim+18*hash1(q, 3)); c = t*.42+ph; M.append(Matrix.Translation((x+dr*t+2.2*wob*math.sin(c), yy, 1.6*abs(math.cos(c)))) @ Matrix.Rotation(math.pi+.10*math.sin(c)+(hash1(q, 5)-.5)*.35, 4, 'Z') @ Matrix.Rotation(math.radians(2.2*math.sin(c)), 4, 'Y') @ Matrix.Rotation(math.radians(-3), 4, 'X') @ Matrix.Diagonal((k_*wide, k_*wide, k_*h, 1)))
        bake(o, FR, M)
        if hash1(q, 9) < .45: b = link(bpy.data.objects.new('bag', BG[q % 4]), o); sd = 1 if hash1(q, 10) < .5 else -1; b.scale = (sd*100/k_, 100/k_, 100/k_)
    a = area('sky', (900, -500, 520), (900, 0, 60), 900, 5.0e6, '#8FB2FF'); a.visible_glossy = False; a = area('in', (700, 420, 330), (700, -300, 0), 2400, 2.2e7, '#FFE9C8', 200); a.visible_glossy = False
    shine((300, -500, 420), (300, 0, 100), 900, 200, 2., '#DCE8FF')
    xc = lambda i: X0(i)+LW_+.6-mid_-.0; run_ = lambda t: mix(xc(0), xc(N_-1), .6*smooth(ramp(t, 4, 58))+.4*smooth(ramp(t, 4, 56)))
    def ends(t): x = run_(t) if t < 60 else xc(N_-1); return Vector((x-L0/2, 4+Y0_, ZH)), Vector((x+L0/2, 4+Y0_, ZH))
    global WHERE; e = [empty('e', (xc(j)+s*L0/2, 4+Y0_, ZH)) for j in (0, N_-1) for s in (-1, 1)]; WHERE = dict(e1=(e[0], (0, 0, 0)), e2=(e[1], (0, 0, 0)), z1=(e[2], (0, 0, 0)), z2=(e[3], (0, 0, 0)))
    pinned(cam, FR, T_, [(-4, dict(el=2, lens=30, fstop=6., focus=30.)), (4, dict(el=2, lens=28)), (14, dict(el=3, lens=22, n=290, cy=850, yaw=-34, roll=-5, focus=90.)), (30, dict(el=4, lens=20, n=250, cy=880, yaw=-42, roll=-3)), (46, dict(el=3, lens=22, n=280, cy=860, yaw=-26, roll=3, focus=60.)), (62, dict(el=2, lens=27, n=366, cy=800, yaw=-7)), (75, dict(el=2, lens=30, focus=30.)), (83, dict(el=2, lens=31))], ends)
    return None, lambda f: dict(bloom=.11, vig=.12, contrast=1.12, sat=1.02, thr=1.05)

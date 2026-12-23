"""Things of "First paper.": pen drive, laptop, lectern, clicker, lapel microphone, and handwriting. 1 unit = 1 cm."""
from ten.firstpaper.hands import *
BIG = 'AnekLatin-ExpandedExtraBold'; SEMI = 'AnekLatin-ExpandedSemiBold'; MED = 'AnekLatin-ExpandedMedium'
_S = dict(F=(((0, 1), (.03, .5), (0, 0)), ((-.03, .98), (.52, 1.02)), ((0, .54), (.42, .57))), I=(((.1, 1.0), (.07, .5), (.1, .0)),), N=(((0, 0), (.03, .5), (.02, 1.0)), ((.02, 1.), (.32, .5), (.60, .02)), ((.60, .02), (.60, .5), (.64, 1.05))), A=(((-.02, 0), (.18, .52), (.34, 1.02)), ((.34, 1.02), (.50, .5), (.66, -.02)), ((.10, .36), (.58, .38))), L=(((.05, 1.02), (.02, .5), (.03, .02)), ((.03, .02), (.3, .0), (.58, .05))))
def written(s, h, mat, r=.03, gap=.24, z=0., parent=None, slant=.10, flat=.35):
    """Capitals written with a pen: strokes of ink on a surface. Returns the root; starts at x = 0 on y = 0."""
    root = empty('ink', parent=parent); x = 0.; w = dict(F=.52, I=.2, N=.64, A=.66, L=.58)
    for i, ch in enumerate(s):
        dy = .05*math.sin(i*2.1+.4)
        for q in _S[ch]:
            K = [((x+a+slant*b)*h, (b+dy)*h, z) for a, b in q]; P = bez(*K, n=8) if len(K) > 2 else np.linspace(K[0], K[1], 10); o = tube('s', [tuple(p) for p in P], r, mat, 10, 4, root)
        x += w[ch]+gap
    root.scale = (1, 1, flat); return root, (x-gap)*h
def drive(F, lit):
    """A pen drive along +x: plug in front (its tip at x = 0), body behind it, a paper label on top. lit(f): its little light."""
    root = empty('drive'); w = principled('f-drive', '#F4F5F8', rough=.38, coat=.25, coat_rough=.2, spec=.45); bl = principled('f-driveb', '#1C55EE', rough=.32, coat=.5, coat_rough=.1); st = alu('f-plug', '#D5D9E2', .24, 0, .6); dk = principled('f-dark', '#0A0D18', rough=.5)
    rbox('plug', 1.30, 1.20, .45, .05, st, loc=(-.65, 0, 0), parent=root); [rbox('hole', .22, .24, .02, .008, dk, loc=(-.50, y, .222), parent=root) for y in (-.30, .30)]; rbox('mouth', .02, 1.02, .28, .008, dk, loc=(.002, 0, 0), parent=root); m = glow('f-led', '#2F6BFF', F, lambda f: .16+16*lit(f)); rbox('neck', .26, 1.62, .74, .10, m, loc=(-1.40, 0, 0), parent=root); rbox('body', 4.0, 1.86, .92, .20, w, 7, loc=(-3.45, 0, 0), parent=root); rbox('tail', .34, 1.5, .62, .14, bl, loc=(-5.45, 0, 0), parent=root)
    p = paper('f-label', '#FBF7EA', '#EFE7D2', scale=2.2); g = np.random.default_rng(5); E = []
    for a, b, n in (((-1.72, -.74), (-4.62, -.76), 40), ((-4.62, -.76), (-4.60, .75), 22), ((-4.60, .75), (-1.70, .73), 40), ((-1.70, .73), (-1.72, -.74), 22)): E += [(mix(a[0], b[0], i/n)+g.normal(0, .010), mix(a[1], b[1], i/n)+g.normal(0, .010)) for i in range(n)]
    n = len(E); mesh_obj('label', [(x, y, .462) for x, y in E]+[(x, y, .474) for x, y in E], [tuple(range(n, 2*n))[::-1]]+[(i, n+i, n+(i+1) % n, (i+1) % n) for i in range(n)], p, False, root)
    ink = principled('f-ink', '#0F2FA8', rough=.35, spec=.5); r, L = written('FINAL', .70, ink, .036, parent=root); r.rotation_euler = (0, 0, math.pi+.03); r.location = (-3.16+L/2, .33, .476)
    return root
def laptop(F, pic=None, k=1.4):
    """An open laptop, its left flank in the plane x = 0, lying on z = 0 and running to +x; the port at (0, 0, .98). Its screen stands at the back (+x is not the back: the hinge runs along y = 10)."""
    root = empty('laptop'); al = anodised('f-lap', '#B9C2D6', rough=.36, wear=.10, scale=.6, metal=1., streak=(1, 1, 1), bump=.02); dk = principled('f-dark2', '#05070F', rough=.45); W2, D2, T = 32., 22., 1.62
    P = np.array(rounded(D2, T, .30, 8)); hole = np.array([(x+3.0*0, y+T/2-.225) for x, y in rounded(1.34, .56, .06, 5)])[::-1]; port = [hole]; jack = np.array([(3.4+.23*math.cos(a), T/2+.23*math.sin(a)) for a in np.linspace(0, 2*math.pi, 25)[:-1]])[::-1]; c = np.array([(x-3.4+1.34*0+1.2+.05, y+T/2-.16) for x, y in rounded(.95, .34, .165, 8)])[::-1]
    f = cut_sheet('flank', P, port+[jack, c], .12, [al, al], 1, root); f.rotation_euler = (0, 0, -math.pi/2)                                         # its x runs along -y now, its thickness to +x
    rbox('shell', W2, D2-.02, T-.02, .28, al, loc=(W2/2+.13, 0, T/2), parent=root); return root
def lectern(size=(60., 44.), z=0., name='f-oak'):
    """The sloping top is not needed at this distance: a solid board of oiled oak with a soft edge, its top at z."""
    o = rbox('board', size[0], size[1], 3.2, .5, oak(name, '#B98F62', '#83603C', 0, .42), loc=(0, 0, z-1.6)); return o
def clicker(F, hex_='#10183A', led=None, name='clicker', led_hex='#4F86FF', label=None):
    """A presenter's remote lying on its back, 11.4 long along y, its nose at +y. One big round key, two small ones, a light at the nose. Origin: under the big key, on the table."""
    root = empty(name); b = principled('f-'+name, hex_, rough=.42, coat=.35, coat_rough=.18, spec=.45); k = principled('f-key'+name, '#E9EDF6', rough=.40, coat=.2, spec=.45); rb = rubber('f-rub'+name, '#1A2248')
    n, m = 40, 44; V = []; a = np.linspace(0, 2*math.pi, m, endpoint=False)
    for i in range(n):
        u = i/(n-1); y = mix(-6.6, 4.8, u); e = (1-abs(2*u-1)**6)**(1/2.6) if 0 < u < 1 else 0.; w = (1.72+.22*math.cos(math.pi*(u-.25)*1.6))*e; h = (.86-.16*u)*e; V += [((w)*np.sign(math.cos(t))*abs(math.cos(t))**.72, y, .92+h*np.sign(math.sin(t))*abs(math.sin(t))**.80) for t in a]
    o = mesh_obj('shell', V, [(i*m+j, i*m+(j+1) % m, (i+1)*m+(j+1) % m, (i+1)*m+j) for i in range(n-1) for j in range(m)], b, True, root)
    key = empty('key', (0, 0, 1.60), root); lathe('cap', [(0, .16), (.55, .13), (.74, .10), (.80, .02), (.80, -.2)], k, 48, key); lathe('well', [(.80, 1.70), (.86, 1.735), (.95, 1.70)], chrome('f-ring', '#C9D2E6', .16), 56, root); arrow = mesh_obj('arrow', [(-.20, -.22, .155), (.26, 0, .152), (-.20, .22, .155)], [(0, 1, 2)], principled('f-arrow', '#1C55EE', rough=.4), False, key)
    for y in (-1.75, -3.1): lathe('small', [(0, .10), (.34, .08), (.44, .0), (.44, -.2)], rb, 40, root, (0, y, 1.72))
    if led: q = glow('f-led-'+name, led_hex, F, led); lathe('led', [(0, .05), (.13, .03), (.16, -.04)], q, 24, root, (0, 2.35, 1.60)); w = rbox('nose', 1.3, .10, .42, .05, q, loc=(0, 4.62, .86), parent=root)
    if label: rbox('tape', 2.0, 1.5, .03, .01, paper('f-tape', '#F6F1E2', '#E8E0CB', scale=2.), loc=(0, -4.6, 1.755), parent=root); t = text(label, .82, principled('f-ink2', '#0F2FA8', rough=.5), (0, -4.6, 1.775), (0, 0, 0), SEMI, 0., 'CENTER', root)
    return root, key
def lavalier(name='lav', body='#0B0E18', ring=None):
    """A lapel microphone in its clip, standing in the x-z plane, looking towards -y; the capsule on top. Origin: the middle of the clip's jaw, which bites an edge at x = 0 from the right."""
    root = empty(name); b = principled('f-lav'+name, body, rough=.38, coat=.3, coat_rough=.2, spec=.5); me_ = anodised('f-clip'+name, '#1B2233' if ring is None else '#C9D2E4', rough=.3, wear=.12, scale=.5, metal=1., streak=(1, 1, 1), bump=.01); fo = rubber('f-foam'+name, '#0A0C14', .85)
    c = empty('cap', (-.30, -.62, .30), root); lathe('barrel', [(0, -1.10), (.24, -1.10), (.30, -1.04), (.33, -.6), (.33, .52), (.31, .56)], b, 48, c); lathe('grille', [(.31, .52), (.36, .56), (.40, .70), (.40, .92), (.33, 1.10), (.18, 1.20), (0, 1.23)], fo, 48, c)
    for i in range(5): z = .60+i*.115; r = .405 if i < 3 else .36-.05*(i-3); lathe('wire', [(r-.012, z-.012), (r+.014, z), (r-.012, z+.012)], me_, 48, c)
    if ring: lathe('ring', [(.335, .30), (.352, .32), (.352, .42), (.335, .44)], ring, 48, c)
    lathe('band', [(.335, -.42), (.40, -.40), (.40, .02), (.335, .04)], me_, 48, c); rbox('arm', .34, .30, .36, .06, me_, loc=(-.30, -.24, .10), parent=root)
    for y, a in ((-.13, 0), (.16, 0)): rbox('jaw', 2.1, .10, .52, .05, me_, loc=(-.55, y, .10), parent=root)
    turned_('pin', [(0, -.34), (.09, -.34), (.09, .34), (0, .34)], me_, 20, root, (-1.42, .02, .10), 'z'); rbox('grip', .42, .62, .56, .08, me_, loc=(-1.72, .02, .10), parent=root)
    cb = tube('cable', bez((-.30, -.62, -.78), (-.32, -.60, -1.6), (-.10, -.44, -2.8), (.25, -.40, -4.4), (.10, -.40, -6.8), (-.4, -.40, -10.), (-.2, -.40, -16.), (.6, -.40, -24.), n=14), .085, rubber('f-cable', '#0C101C', .5), 14, 4, root); return root

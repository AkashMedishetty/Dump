"""60-108 January. Four white kites in the shape of the digits, sewn from ripstop, bamboo behind the cloth, high in a deep blue sky; their tails snap in the wind. Far behind them the kites of the whole town."""
from ten.year27.things import *
A = START['y01_kites']; K_ = .32
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(50); s_ = daylight(az=235, el=46, power=6.4, hex_='#FFF3E2', sky=.75, angle=.5); backdrop(9000, '#0B3FD0', '#2F7BF6', 9000, -4200, 3200, .30, 1.)
    white = through('y-ripstop', '#FFFFFF', '#FFFFFF', .28, .55, .3, 2.2); hem = principled('y-hem', '#1C55EE', rough=.6); bam = principled('y-bamboo', '#C99A5B', rough=.5); cord = principled('y-cord', '#F2F4FA', rough=.7); tb = through('y-tail', '#1C55EE', '#4C86FF', .3)
    g = np.random.default_rng(5)
    for n, (ch, L_) in enumerate(outlines()):
        lo = L_[0][0].min(0); hi = L_[0][0].max(0); c = (lo+hi)/2; keep = lambda P, c=c, lo=lo, hi=hi: (dist(P) > 0) & (P > lo-1).all(1) & (P < hi+1).all(1); V, T = cloth([P for P, _ in L_], 11., keep); d = np.clip(dist(V), 0, 60)/60; root = empty('kite%d' % n); ph = n*1.9
        def y_(P, t, d): u = (P-c)/200; return -(9*np.sqrt(np.clip(d, 0, 1))+1.4*np.sin(u[:, 0]*5+u[:, 1]*3-t*1.1+ph)*(.4+d)+.8*np.sin(u[:, 0]*3-u[:, 1]*9-t*1.9+ph)*(.3+d))+7*(u[:, 0]**2)        # the cloth stands out between its edges, waves run through it, the wings bend back
        S = lambda P, t, d: np.stack([(P[:, 0]-c[0])*K_, y_(P, t, d), (P[:, 1]-c[1])*K_], 1)
        o = tri('cloth', S(V, T_(FR[0]), d), T, white, V*K_, root); shape_anim(o, FR, [S(V, T_(f), d) for f in FR])
        for P, _ in L_:                                                                       # the hem: blue tape round every edge
            Q, _u = along(np.vstack([P, P[:1]]), 9.); m = len(Q); nn = np.gradient(Q, axis=0); nn /= np.maximum(np.linalg.norm(nn, axis=1), 1e-6)[:, None]; nn = np.stack([-nn[:, 1], nn[:, 0]], 1); W2 = np.vstack([Q+nn*7.5, Q-nn*.8]); z = np.r_[np.full(m, .12), np.zeros(m)]; f_ = lambda t, W2=W2, z=z: S(W2, t, z)+[0, -.9, 0]; h = mesh_obj('hem', f_(T_(FR[0])), [(i, i+1, m+i+1, m+i) for i in range(m-1)], hem, True, root); shape_anim(h, FR, [f_(T_(f)) for f in FR])
        w, h_ = (hi-lo)*K_/2
        for a, b, r in (((-w*.98, 9, -h_*.05), (w*.98, 9, -h_*.05), .55), ((0, 3, -h_), (0, 3, h_), .6), ((-w*.8, 5, -h_*.86), (w*.8, 5, h_*.86), .45)): v, q = tube_part(a, b, r, 10); mesh_obj('spar', v, q, bam, True, root)
        # bridle and line, down to the hands that hold it
        kn = np.array((0, -46, -20.)); [mesh_obj('b', *tube_part(p, kn, .16, 6), cord, True, root) for p in ((-w*.55, -6, h_*.55), (w*.55, -6, h_*.55), (0, -6, -h_*.8))]
        P = bez(kn, kn+[(n % 2-.5)*30, -60, -120], kn+[(n % 2-.5)*90, -170, -420], n=30); tube('line', P, .16, cord, 6, 2, root)
        # tails: they start behind the lower edge and stream away to the left and back
        for j, (x0, wd, ln) in enumerate(((-w*.62, 6.5, 330.), (w*.55, 6.5, 300.), (0., 5., 260.))):
            m = 80; u = np.linspace(0, 1, m)
            def tail(t, x0=x0, wd=wd, ln=ln, j=j):
                q = t*.95+j*1.3+ph; am = 26*u**.75; ang = 1.0*np.sin(u*13-q*1.7); cx = x0-ln*.62*u+am*.35*np.sin(u*11-q*1.5); cy = 14+ln*.50*u+am*.8*np.sin(u*9-q*1.3+1); cz = -h_*.86-ln*.50*u-16*u*u+am*np.sin(u*12-q*1.6); a = np.stack([np.sin(ang)*.55, np.cos(ang)*.45, .72+0*u], 1)*wd; C = np.stack([cx, cy, cz], 1); return np.stack([C-a, C+a], 1).reshape(-1, 3)
            o = mesh_obj('tail', tail(T_(FR[0])), [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(m-1)], [tb, white], True, root); o.data.polygons.foreach_set('material_index', [(i//9) % 2 for i in range(m-1)]); shape_anim(o, FR, [tail(T_(f)) for f in FR])
        M = []
        for f in FR: t = T_(f); a = math.exp(-max(t, 0)/7.)*(1 if t >= 0 else 1); M.append(Matrix.Translation((c[0]*K_+2.2*noise1(t*.16, ph), 5*noise1(t*.14, ph+2), c[1]*K_+2.0*noise1(t*.19, ph+4))) @ Matrix.Rotation(math.radians(3.2*noise1(t*.2, ph+1)), 4, 'Y') @ Matrix.Rotation(math.radians(-7+5*noise1(t*.17, ph+3)), 4, 'X') @ Matrix.Rotation(math.radians(5*noise1(t*.21, ph+5)), 4, 'Z'))
        bake(root, FR, M)
    # the kites of the town: paper diamonds with a bow and a small tail
    V = [(0, 0, 34), (30, 5, 4), (0, 0, -34), (-30, 5, 4), (0, -3, 4), (6, 2, -44), (-6, 2, -44)]; Fc = [(0, 4, 1), (1, 4, 2), (2, 4, 3), (3, 4, 0), (2, 5, 6)]; cols = [through('y-k%d' % i, a, b, .4) for i, (a, b) in enumerate((('#FFFFFF', '#FFFFFF'), ('#F5B63C', '#FFD36B'), ('#FFFFFF', '#FFFFFF'), ('#6FA0FF', '#A9C6FF')))]; ms = [link_out(mesh_obj('kk', V, Fc, [c_, cols[0]], False)) for c_ in cols]
    for i in range(34):
        D = g.uniform(900, 5200); x, z = g.uniform(-.34, .34)*D, g.uniform(-.62, .42)*D
        if D < 1700 and abs(x) < 210 and -330 < z < 230: z -= 520
        o = link(bpy.data.objects.new('k', ms[i % 4])); r = g.uniform(-.7, .7); sp = g.uniform(6, 16); p2 = g.uniform(0, 6); bake(o, FR, [Matrix.Translation((x+sp*2*noise1(T_(f)*.1, p2), D, z+sp*2*noise1(T_(f)*.12, p2+2))) @ Matrix.Rotation(r+.25*noise1(T_(f)*.2, p2+1), 4, 'Y') for f in FR])
    Lens(K_, 50, fstop=2.8, size=1.15).go(cam, FR); return None, lambda f: dict(bloom=.08, vig=.13, contrast=1.08, sat=1.03)

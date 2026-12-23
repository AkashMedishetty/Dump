"""252-300 May. On a hill at sundown: a wall of blue tent cloth, the digits cut out of it, the evening behind them. Wind."""
from ten.year27.things import *
A = START['y05_tent']; K_ = .42; ZG = 262.                                                        # ground lies ZG below the middle of the digits
def sky_():
    """Evening over a misty valley, painted once: half a metre of haze between one ridge and the next."""
    h, w = 1100, 1400; y, x = np.mgrid[0:h, 0:w].astype(np.float32); u, v = x/w, y/h; r = np.hypot((u-.60)*w/h*1.0, v-.445); a = LIN('#5E97F2')*(1-np.clip(v/.36, 0, 1))[..., None]+LIN('#FFD48A')*np.clip(v/.36, 0, 1)[..., None]; a = a*1.05+LIN('#FFE9BE')*(1.3*np.exp(-(r/.16)**1.3)+.55*np.exp(-(r/.42)))[..., None]; a += np.float32([1., .93, .75])*(16*np.clip((.024-r)/.004, 0, 1))[..., None]
    n = fbm(u[0]*7, 5, 4)
    for i in range(3): m = np.exp(-((v-(.13+.09*i)-.012*np.interp(u*1000, np.arange(0, 1400), fbm(np.arange(0, 1400)/130., 11+i, 5)[:1400]))/.010)**2)*.32; a = a*(1-m[..., None])+LIN('#FFF0CF')*1.35*m[..., None]
    for i, (y0, am, c, f_) in enumerate(((.53, .030, '#F3BE7C', 5.), (.575, .036, '#D99F6E', 7.), (.63, .040, '#8E86A8', 6.), (.70, .05, '#4C5FA6', 5.))):
        e = y0-am*fbm(u[0]*f_, 20+i, 7)*.8; m = np.clip((v-e[None])*h/2, 0, 1); fog = np.clip((v-e[None])/.07, 0, 1); c_ = LIN(c)*(1-.45*fog[..., None])+LIN('#FFDDA6')*.45*fog[..., None]; a = a*(1-m[..., None])+c_*m[..., None]
    return a
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(50); world('#6F9BFF', None, .55); az, el = 90-9.5, 7.; a_, e_ = math.radians(az), math.radians(el); d = Vector((-math.cos(a_)*math.cos(e_), -math.sin(a_)*math.cos(e_), -math.sin(e_))); sun('key', d, 9., '#FFC98A', 1.); sun('side', (.86, .42, -.20), 3.4, '#FFD6A0', 2.); Y_ = 60000.; painted('eve', sky_(), 9000., 5600., -4800., 4000., 1.)
    cl = through('y-tent', '#1546DC', '#1F62FF', .50, .70, .15); rings = [np.array([(-780., -600.), (780., -600.), (780., 900.), (-780., 900.)])]+[P for ch, L_ in outlines() for P, h in L_]; V, T = cloth(rings, 17., lambda Q: (dist(Q) < 0) & (Q[:, 0] > -781) & (Q[:, 0] < 781) & (Q[:, 1] > -601)); edge = np.clip(-dist(V)/70, 0, 1)
    def S(P, t, z=0.):
        x, y = P[:, 0]/100, P[:, 1]/100; gu = 1+.7*math.exp(-((t-3)/6.)**2)+.6*math.exp(-((t-27)/6.)**2); low = np.clip((-P[:, 1]+500)/1100, 0, 1); q = 2.3*gu*(3.6*np.sin(x*1.5+y*.7-t*.42)+2.4*np.sin(x*2.9-y*.9-t*.63+1)+1.1*np.sin(x*5.3+y*2.2-t*.95+2))*(.45+.9*low); return np.stack([P[:, 0]*K_+.10*q, q+z, P[:, 1]*K_+.06*q], 1)
    o = tri('tent', S(V, T_(FR[0])), T, cl); shape_anim(o, FR, [S(V, T_(f)) for f in FR])
    hm = through('y-tenthem', '#0F38BE', '#1D55EE', .30, .7, .15)                                 # hems: doubled cloth round the holes and along the foot
    v_, f_ = cloth([P for ch, L_ in outlines() for P, h in L_]+level(-9.), 7., lambda Q: (dist(Q) < 0) & (dist(Q) > -9.)); h_ = mesh_obj('hem0', S(v_, T_(FR[0]), -.6), f_, hm, True); shape_anim(h_, FR, [S(v_, T_(f), -.6) for f in FR])
    for Q, w in [(np.array([(-780., -600.), (780., -600.)]), 26.)]:
        q, _ = along(Q, 9.); m = len(q); t = np.gradient(q, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; nn = np.stack([-t[:, 1], t[:, 0]], 1); W2 = np.vstack([q, q+nn*w]); f_ = lambda tt, W2=W2: S(W2, tt, -.5); h_ = mesh_obj('hem', f_(T_(FR[0])), [(i, i+1, m+i+1, m+i) for i in range(m-1)], hm, True); shape_anim(h_, FR, [f_(T_(f)) for f in FR])
    br = brass('y-eye', '#E9BE6A', .2); rp = principled('y-rope', '#F3EEE2', rough=.8)
    for x in np.arange(-720, 721, 144.):                                                         # eyelets and lines to the pegs
        e = empty('eye'); tube('ring', [(1.7*math.cos(a), 0, 1.7*math.sin(a)) for a in np.linspace(0, 2*math.pi, 25)], .5, br, 10, 2, e); p = np.array([[x, -586.]]); bake(e, FR, [Matrix.Translation(S(p, T_(f), -.9)[0]) for f in FR]); q0 = np.array([S(p, T_(f), -.9)[0] for f in FR]); pg = np.array([x*K_*1.06, -46., -ZG+4]); v0, f0 = tube_part(q0[0], pg, .42, 8); h = mesh_obj('rope', v0, f0, rp, True); shape_anim(h, FR, [tube_part(q, pg, .42, 8)[0] for q in q0]); mesh_obj('peg', *tube_part(pg+[0, -2, 7], pg+[0, 5, -9], .9, 10), principled('y-peg', '#C98F4E', rough=.6), True)
    # the crest of the hill: a dark slope with tall grass, the sun in its tips
    g = np.random.default_rng(4); so = principled('y-soil', '#2B4A1E', rough=1.); gx, gy = np.meshgrid(np.linspace(-700, 700, 60), np.r_[np.linspace(-900, 100, 40), np.linspace(140, 900, 12)]); gz = -ZG-6*np.sin(gx*.011+1)*np.cos(gy*.009)-np.clip(gy-60, 0, None)*.45; mesh_obj('hill', np.stack([gx, gy, gz], -1).reshape(-1, 3), grid(*gx.shape).tolist(), so, True)
    gm = [through('y-gr%d' % i, a, b, .5, .6, .2) for i, (a, b) in enumerate((('#7C9C34', '#F2E25C'), ('#97A63C', '#FFDE66'), ('#5C8A30', '#D6E04E')))]
    def tuft(seed, m):
        r = np.random.default_rng(seed); V, F_ = [], []
        for i in range(60):
            x, y, h, a, b = r.uniform(-16, 16), r.uniform(-9, 9), r.uniform(9, 26), r.uniform(0, 6.3), r.uniform(2, 13); w = r.uniform(.22, .42); n = len(V); c, s = math.cos(a), math.sin(a)
            for k_, u in enumerate((0, .4, .75, 1.)): V += [(x+c*b*u*u-s*w*(1-u), y+s*b*u*u*.5+c*w*(1-u), h*u), (x+c*b*u*u+s*w*(1-u), y+s*b*u*u*.5-c*w*(1-u), h*u)]
            F_ += [(n+2*j, n+2*j+1, n+2*j+3, n+2*j+2) for j in range(3)]
        return link_out(mesh_obj('tf', V, F_, m, True))
    TF = [tuft(i, gm[i % 3]) for i in range(6)]
    for i in range(1500):
        y = -820+900*g.uniform()**.8; x = g.uniform(-.36, .36)*(1200+y)*1.05; z = -ZG-6*math.sin(x*.011+1)*math.cos(y*.009)-max(0, y-60)*.45; o = link(bpy.data.objects.new('g', TF[int(g.integers(6))])); r = g.uniform(-.5, .5); sc = g.uniform(.7, 1.3); o.matrix_basis = Matrix.Translation((x, y, z-1)) @ Matrix.Rotation(r, 4, 'Z') @ Matrix.Scale(sc, 4)
    area('fill', (-300, -900, 200), (0, 0, -60), 500, 2.6e6, '#C9D8FF'); area('gold', (500, -500, 60), (0, -300, -ZG), 200, 1.8e6, '#FFC06A')
    L = Lens(K_, 50, fstop=8., size=.8); L.go(cam, FR); sc = bpy.context.scene; P0 = Vector(((.60-.5)*11200., 9000., 4000.-.445*8800.))
    def gr(f):
        from bpy_extras.object_utils import world_to_camera_view as Wv
        q = Wv(sc, sc.camera, P0); return dict(sun=(q.x, 1-q.y), haze=.14, bloom=.10, vig=.14, contrast=1.06, sat=1.04)
    return None, gr

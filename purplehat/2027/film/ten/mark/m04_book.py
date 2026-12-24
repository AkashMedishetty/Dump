"""224-288: the sheet was a page. A thick book lets its pages race from right to left; a band of electric-blue silk falls in between and is pulled tight. The lens goes after it, into the fold. The band is the upper bar of the E."""
from ten.mark.things import *
from ten.mark.m01_make import silk
A = START['m04_book']; BOUNCES = (5, 3); PW, PL = 13.5, 20.; N = 112; TIGHT = 40
def page_angles(i, t):
    """How far page i has turned (0 right, 180 left, degrees) and how much it bends."""
    left = i < N//2; u = i/N; end = 172-62*(i/(N/2)) if left else 70-62*((i-N/2)/(N/2)); t0 = -7+34.*u; d = t-t0; w = ramp(d, 0, 15) if left else ramp(d, 0, 15)
    rest = 3+9*(1-u)
    if left: a = mix(rest, end, smooth(w)**.9); b = -62*math.sin(math.pi*w)+(14 if w > .5 else 0)*w
    else: a = mix(rest, end, back(w, 1.5)); b = -46*math.sin(math.pi*w)*(1-w*.5)-10*w
    f = 4.*math.exp(-max(0, d-15)/9.)*math.sin((d-15)*.7+i*.3) if d > 15 else 0; f += 1.2*math.sin(t*.35+i*.23)*ramp(d, 0, 10); return a+f, b
def fan(t, n=16, th=.030):
    s = np.linspace(0, PW, n); V = []
    for i in range(N):
        a, b = page_angles(i, t); fi = np.radians(a+b*(s/PW)-b*.35); dx = np.r_[0, np.cumsum(np.cos((fi[1:]+fi[:-1])/2)*np.diff(s))]; dz = np.r_[0, np.cumsum(np.sin((fi[1:]+fi[:-1])/2)*np.diff(s))]; x0 = .55*math.cos(math.radians(a)); z0 = 1.55+.18*math.sin(math.radians(a)); x, z = x0+dx, np.maximum(z0+dz, 1.5+.0001*i); nx, nz = -np.sin(fi)*th/2, np.cos(fi)*th/2
        for y in (-PL/2, PL/2):
            for q in (1, -1): V.append(np.stack([x+q*nx, np.full(n, y), z+q*nz], 1))
    return np.vstack(V)
def silkband(t, n=150, m=7):
    """The band: falls in waves, lies in the fold, is drawn tight along it, and out over the front edge."""
    u = np.linspace(0, 1, n); y = mix(15., -27., u); w = np.linspace(-.5, .5, m); fall_ = out3(ramp(t, 17, 33)); k = 1-in3(ramp(t, 32, TIGHT))
    lie = 1.95+.8*np.exp(-((y-10.5)/1.4)**2)*0+5.5*smooth(1.)*np.clip((y-9.8)/5, 0, 1)**1.3; hang = 7.6-.0*y; z = mix(24.+6*np.sin(u*7+t*.25)+10*u, lie+k*(2.2*np.sin(u*13+t*.35)**2+.6*np.sin(u*23)), fall_); tw = math.radians(80)*np.sin(u*9+t*.22)*(1-fall_*.75)*k+math.radians(5)*np.sin(u*5+t*.4)*0; x = k*(1.5*np.sin(u*8+t*.2)*(1-.72*fall_))+.03*settle(t, TIGHT, 2.1, 4.)*np.sin(u*math.pi)*8
    if t >= TIGHT: z = z+.35*settle(t, TIGHT, 2.0, 3.5)*np.sin(u*math.pi*2)
    return np.stack([x[:, None]+w*1.15*np.cos(tw)[:, None], np.repeat(y[:, None], m, 1), z[:, None]+w*1.15*np.sin(tw)[:, None]], -1).reshape(-1, 3)
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(35); s_ = daylight(az=212, el=37, power=6.0, hex_='#FFF0DC', sky_hex='#6F9CFF', sky=.55, angle=.5); gobo(s_, (0, 2, 5), 110, (3, 3), (21., 19.), 1.5, 30, 12, 13, (-3, 2), 380)
    mesh_obj('desk', [(-160, -160, -.5), (160, -160, -.5), (160, 34, -.5), (-160, 34, -.5)], [(0, 1, 2, 3)], walnut('l-walnut', axis=0), False); mesh_obj('wall', [(-160, 34, -1), (160, 34, -1), (160, 34, 160), (-160, 34, 160)], [(0, 1, 2, 3)], paper('l-bluecard', '#1F5BEA', '#1A50D6', scale=.35), False)
    pg, k = fresh('m-page', '#FFFFFF', rough=.8, spec=.12)
    b, N_, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N_('ShaderNodeTexCoord').outputs['Object']; K_(bump(noise(P, 6., 4, .7), .22, .02), b.inputs['Normal']); nt = pg.node_tree; o = next(q for q in nt.nodes if q.type == 'OUTPUT_MATERIAL'); tr, mx = N_('ShaderNodeBsdfTranslucent'), N_('ShaderNodeMixShader'); tr.inputs[0].default_value = (*lin('#FFFFFF'), 1); mx.inputs[0].default_value = .30; K_(b.outputs[0], mx.inputs[1]); K_(tr.outputs[0], mx.inputs[2]); K_(mx.outputs[0], o.inputs['Surface'])
    n = 16; S = [fan(T_(f)) for f in FR]; Q = []
    for i in range(N):
        c = i*4*n; a_, b_, c_, d_ = c, c+n, c+2*n, c+3*n                                # front upper, front lower, back upper, back lower
        for j in range(n-1): Q += [(a_+j, a_+j+1, c_+j+1, c_+j), (b_+j+1, b_+j, d_+j, d_+j+1), (b_+j, b_+j+1, a_+j+1, a_+j), (c_+j, c_+j+1, d_+j+1, d_+j)]
        Q.append((a_+n-1, b_+n-1, d_+n-1, c_+n-1))
    pp = mesh_obj('pages', S[0], Q, pg, False); shape_anim(pp, FR, S) if len(FR) > 1 else None
    st, k = fresh('m-stack', '#FFFFFF', rough=.85, spec=.1); b, N_, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N_('ShaderNodeTexCoord').outputs['Object']; l = noise(mapping(P, (.12, .12, 26.)), 1.7, 3, .7); K_(mix_(rng(l, .38, .56, 0, 1, True), '#AEB6CC', '#FFFFFF'), b.inputs['Base Color']); K_(bump(l, .8, .03), b.inputs['Normal'])
    for sd in (-1, 1): rbox('block', PW+.2, PL, 1.45, .05, st, loc=(sd*(PW/2+.35), 0, .78)); rbox('board', PW+1.2, PL+1., .34, .09, pile_cloth('m-cloth', '#1C55EE'), loc=(sd*(PW/2+.95), 0, -.17+.05))
    rbox('spine', 1.6, PL+1., .3, .1, pile_cloth('m-cloth', '#1C55EE'), loc=(0, 0, -.2)); rb = silk('m-silkb', '#1C55EE', 1); rb.node_tree.nodes  # the threads run along y
    S = [silkband(T_(f)) for f in FR]; q = mesh_obj('band', S[0], [(i*7+j, i*7+j+1, (i+1)*7+j+1, (i+1)*7+j) for i in range(149) for j in range(6)], rb, True); shape_anim(q, FR, S) if len(FR) > 1 else None; so = q.modifiers.new('s', 'SOLIDIFY'); so.thickness = .035; bake_vis(q, FR, [T_(f) > 15 for f in FR])
    area('front', (-14, -60, 34), (0, 0, 6), 34, 11000., '#DCE7FF'); area('strip', (30, 6, 44), (0, 0, 4), 14, 9000., '#FFFFFF', 50)
    global WHERE; WHERE = dict(fold=(pp, (0, -10, 2)))
    pc = path_cam([(-3, (17.5, -11.5, 1.4), (10., -5., 2.4), -10., 32, 9.), (6, (15., -19., 4.5), (4., -5., 4.8), -7., 30, 8.), (16, (5.5, -27., 7.5), (0., -4., 5.5), -2., 30, 8.), (28, (-3.2, -27.5, 9.5), (0, -2., 4.4), 3., 30, 8.), (40, (0., -32.5, 9.), (0, 0., -.2), 0., 30, 8.), (56, (0., -30.8, 8.4), (0, 0, -.1), 0., 30, 8.), (62, (0., -15.5, 5.6), (0, 2., 3.0), 0., 26, 9.), (68, (0., -5., 4.0), (0, 8., 3.2), 0., 24, 9.)])
    Cam(cam, lambda f: pc(T_(f)), FR); return None, lambda f: dict(ev=.12, bloom=.06, vig=.15, contrast=1.12, sat=1.03)

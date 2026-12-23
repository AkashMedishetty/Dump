"""48-96: sour. Ripe tamarind is pressed through beaten brass. A drop gathers under a hole, lets go on the beat, and the lens falls with it to the dark juice: a crown."""
from ten.ugadi.things import *
A = START['u02_sour']; BOUNCES = (7, 2); TOP = 15.; HIT = 24; GO = 12                      # t: the drop lets go, the drop strikes
RES = .075; HOLES = [(0., 0.)]+[(1.75*math.cos(a), 1.75*math.sin(a)) for a in np.arange(6)*math.pi/3+.3]+[(3.5*math.cos(a), 3.5*math.sin(a)) for a in np.arange(12)*math.pi/6]
def smin(a, b, k): h = np.clip(.5+.5*(b-a)/k, 0, 1); return b*(1-h)+a*h-k*h*(1-h)
def fall(t): return TOP-1.3-(TOP-1.3)*in2(ramp(t, GO, HIT))
def crown(t):
    """The surface and all that stands up out of it, t frames after the strike, as distances on a grid; far away the grid is stretched to the horizon."""
    q = np.arange(-6.2, 6.2, RES); z = np.arange(-1.4, 7.2, RES); X, Y, Z = np.meshgrid(q, q, z, indexing='ij', sparse=True); R = np.hypot(X, Y); TH = np.arctan2(Y, X); g = np.random.default_rng(12)
    u = max(t, 0.); r0 = .55+2.25*(1-math.exp(-u/5.5)); up_ = math.sin(math.pi*min(1, (u/21.)**.62)) if u < 21 else 0.; H = 3.3*up_; c = 1.5*u**.72                                                 # radius and height of the wall, the wave that runs out
    lvl = .16*math.exp(-u/14.)*np.sin((R-c)*2.6)*np.exp(-((R-c)/1.5)**2)-(1.15*math.exp(-((u-7)/6.5)**2)*np.exp(-(R/(r0*.82+.2))**4) if u else 0)
    D = Z-lvl*np.clip((6.0-R)/1.5, 0, 1)
    if H > .12:
        n = 17; ph = np.sort(2*math.pi*(np.arange(n)+g.uniform(-.27, .27, n))/n); k = g.uniform(.72, 1.25, n); lob = sum(a*np.cos(m_*TH+p) for a, m_, p in ((.10, 3, 1.), (.07, 5, 2.), (.05, 9, .4))); hh = H*(1+lob); s = np.clip(Z/np.maximum(hh, .01), 0, 1); wall = r0+(.62*up_+.035*u)*s**1.7; th = (.20-.10*s)*(.6+.4*up_); W_ = np.hypot(np.abs(R-wall)*.93, np.maximum(Z-hh, 0)+np.maximum(-Z, 0))-th; D = smin(D, W_, .42)
        rimr = r0+.62*up_+.035*u
        for a, q_ in zip(ph, k):                                                             # fingers along the rim, each with a bead at its end, some already free
            hz = H*(1+sum(a_*math.cos(m_*a+p) for a_, m_, p in ((.10, 3, 1.), (.07, 5, 2.), (.05, 9, .4)))); d = np.array([math.cos(a), math.sin(a)]); L_ = q_*(.25+.095*u)*up_**.5; p0 = np.array([*(d*rimr), hz-.05]); p1 = p0+np.array([*(d*L_*.55), L_*.85]); rr = .13; br = (.17+.05*q_)
            lo = np.minimum(p0, p1)-.9; hi = np.maximum(p0, p1)+1.4; i0 = np.maximum(((lo-[q[0], q[0], z[0]])/RES).astype(int), 0); i1 = np.minimum(((hi-[q[0], q[0], z[0]])/RES).astype(int), [len(q), len(q), len(z)])
            if (i1 <= i0).any(): continue
            sl = tuple(slice(a_, b_) for a_, b_ in zip(i0, i1)); x_, y_, z_ = X[sl[0]], Y[:, sl[1]], Z[:, :, sl[2]]; pa = (x_-p0[0], y_-p0[1], z_-p0[2]); ba = p1-p0; h = np.clip((pa[0]*ba[0]+pa[1]*ba[1]+pa[2]*ba[2])/(ba@ba+1e-6), 0, 1); cap = np.sqrt((pa[0]-h*ba[0])**2+(pa[1]-h*ba[1])**2+(pa[2]-h*ba[2])**2)-rr*(1-.45*h); bd = np.sqrt((x_-p1[0])**2+(y_-p1[1])**2+((z_-p1[2])*.88)**2)-br; q2 = smin(cap, bd, .16); D[sl] = smin(D[sl], q2, .22)
            if q_ > .95 and u > 5: e = (u-5)*.13; p2 = p1+np.array([*(d*e*.8), e*(1.5-.055*u)])+[0, 0, .25]; D[sl] = np.minimum(D[sl], np.sqrt((x_-p2[0])**2+(y_-p2[1])**2+(z_-p2[2])**2)-br*.62)
    if u > 13:                                                                              # the jet that answers from the middle
        j = math.sin(math.pi*clamp((u-13)/17.)**.8); hj = 4.6*j; rj = .20+.34*np.clip(1-Z/max(hj, .1), 0, 1)**2.2+.05*np.sin(Z*3.5+u*.5); J = np.maximum(R-rj, Z-hj); D = smin(D, J, .35); D = smin(D, np.sqrt(R**2+(Z-hj)**2)-.42*min(1, j*2), .22)
    V, Q = skin(np.maximum(D, -(Z+1.25)).astype(np.float32)*1., (q[0], q[0], z[0]), RES); r = np.abs(V[:, :2]).max(1); f = 1+np.where(r > 5.3, ((r-5.3)/.85)**2*9., 0); V[:, :2] *= f[:, None]; V[:, 2] = np.where(V[:, 2] < -.6-0*r, -.6+(V[:, 2]+.6)*6, V[:, 2]); return V, Q
def drop_shape(k, s=0.):
    """A drop that hangs at 0 and grows (k 0..1), its neck gets thin; s > 0: free, it swings."""
    n = 40; u = np.linspace(0, 1, n)
    if s <= 0: L_ = .35+1.55*k**1.4; R = .30+.34*k; z = -L_*u; neck = .30*(1-.72*k**2); r = np.where(u < .5, neck+(R-neck)*smooth_(np.clip((u-.18)/.32, 0, 1)), R)*np.sqrt(np.clip(1-np.clip((u-(1-R/L_))/(R/L_), 0, 1)**2, 0, 1))
    else: w = .16*math.sin(s*1.9)*math.exp(-s/9.); a = math.pi*u; z = -1.+.60*(1+w)*np.cos(a); r = .60*(1-w*.5)*np.sin(a)
    a = 2*math.pi*np.arange(28)/28; return np.stack([np.outer(r, np.cos(a)), np.outer(r, np.sin(a)), np.repeat(z[:, None], 28, 1)], -1).reshape(-1, 3), grid_faces(n, 28, True)
def smooth_(x): return x*x*(3-2*x)
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(50); s_ = daylight(az=52, el=30, power=8.0, hex_='#FFDFAE', sky_hex='#6E9CFF', sky=.6, angle=.6); golden(.9, '#EDB05C', '#6A3510'); jm = juice('u-juice', '#7A2E06', .45, .8, .45); br = beaten('u-brass2', '#E8B04C', .15, .8, .045)
    # the juice below, one mesh a frame
    o = fast('juice', *crown(-1.), jm); keep = {f: None for f in FR}; last = [None]
    def each(f):
        t = f-A-HIT
        if last[0] != max(t, -1): last[0] = max(t, -1); fill(o.data, *crown(max(t, -1.)))
    # behind: the sunlit wall of the bowl, blue linen over it
    a = np.linspace(.12*math.pi, .88*math.pi, 120); z = np.linspace(-3, 6.2, 40); A_, Z_ = np.meshgrid(a, z); R_ = 15+3.5*np.clip((Z_+3)/9.2, 0, 1)**.5; fast('wall', np.stack([R_*np.cos(A_), R_*np.sin(A_)-3, Z_], -1).reshape(-1, 3), grid_faces(40, 120)[:, ::-1], br).visible_shadow = False; tube('rim', [(18.6*math.cos(q), 18.6*math.sin(q)-3, 6.3) for q in a], .36, br, 24, 4).visible_shadow = False; curtain(62.)
    # the strainer: a brass plate with holes, pulp on it, pressed down
    P = [(7.5*math.cos(t), 7.5*math.sin(t)) for t in np.linspace(0, 2*math.pi, 90, endpoint=False)]; H_ = [[(x+.46*math.cos(-t), y+.46*math.sin(-t)) for t in np.linspace(0, 2*math.pi, 28, endpoint=False)] for x, y in HOLES]; pl = cut_sheet('strainer', P, H_, .35, [br, br]); pl.rotation_euler = (math.pi/2, 0, 0); pl.location = (0, 0, TOP); bv = pl.modifiers.new('b', 'BEVEL'); bv.width = .07; bv.segments = 3; bv.limit_method = 'ANGLE'; tube('edge', [(7.5*math.cos(t), 7.5*math.sin(t), TOP+.2) for t in np.linspace(0, 2*math.pi, 120)], .42, br, 24, 2)
    pm, k = flesh('u-tamarind', '#5E2208', .75, (1., .33, .08), .5, .14, 1.); b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; Po = N('ShaderNodeTexCoord').outputs['Object']; fib = noise(mapping(Po, (.35, 2.6, 1.6)), 1.6, 6, .68, 1.5); K_(mix_(rng(fib, .38, .66, 0, 1, True), '#4A1A06', '#A84A12'), b.inputs['Base Color']); K_(bump(fib, .8, .16), b.inputs['Normal'])
    press = lambda t: out5(ramp(t, 0, 7)); g = np.random.default_rng(4); n, m = 60, 90; e, w = np.meshgrid(np.linspace(0.02, math.pi*.98, n), 2*math.pi*np.arange(m)/m, indexing='ij'); lump = 1+.09*np.sin(3*w+e*2)*np.sin(e)+.07*np.sin(5*w-e*5)+.05*np.sin(9*w+e*9)
    def heap(t): p = press(t); x, y, z_ = 5.4*(1+.16*p)*np.sin(e)*np.cos(w)*lump, 5.0*(1+.16*p)*np.sin(e)*np.sin(w)*lump, (3.4-1.3*p)*np.cos(e)*lump; return np.stack([x, y, np.maximum(z_, -1.)+TOP+1.25], -1).reshape(-1, 3)
    S = [heap(T_(f)) for f in FR]; hp = fast('heap', S[0], grid_faces(n, m, True)[:, ::-1], pm); shape_anim(hp, FR, S)
    # through every hole the pulp comes, wet, at its own pace; the middle one lets a drop go
    for i, (x, y) in enumerate(HOLES):
        p0 = g.uniform(.5, 1.); pk = lambda t: p0*(.35+.65*out3(ramp(t, 1+i % 4, 13+i % 5)))
        def worm(t): L_ = .25+1.15*pk(t)*p0; q = np.linspace(0, 1, 18); r = .42*(1-.12*q)*(1+.10*np.sin(q*9+i+t*.05)); V, Q = rope(np.stack([.12*np.sin(q*4+i)*q, .1*np.cos(q*3+i)*q, .1-L_*q], 1), r, 20); return V, Q
        S = [worm(T_(f)) for f in FR]; o_ = fast('worm', *S[0], pm); o_.location = (x, y, TOP); shape_anim(o_, FR, [s[0] for s in S])
        if i:
            s0 = g.uniform(.15, .8); S = [drop_shape(clamp(s0*(.4+.6*ramp(T_(f), 0, 30)))) for f in FR]; q_ = fast('hang', *S[0], jm); q_.scale = (.75,)*3; shape_anim(q_, FR, [s[0] for s in S]); bake(q_, FR, [Matrix.Translation((x+.12*math.sin(4+i), y+.1*math.cos(3+i), TOP-.05-1.15*pk(T_(f))*p0)) @ Matrix.Scale(.7, 4) for f in FR])
    S = [drop_shape(ramp(T_(f), 0, GO)**.7, max(0, T_(f)-GO)) for f in FR]; d_ = fast('drop', *S[0], jm); shape_anim(d_, FR, [s[0] for s in S]); bake(d_, FR, [Matrix.Translation((0, 0, (TOP-1.25 if T_(f) <= GO else fall(T_(f))+.9))) for f in FR], [T_(f) < HIT for f in FR])
    a_ = area('fill', (-26, -34, 16), (0, 0, 8), 22, 2600., '#CFE0FF'); a_.visible_glossy = False; area('kick', (24, 20, 6), (0, 0, 4), 10, 2600., '#FFB65C'); area('strip', (-20, 6, 20), (0, 0, 6), 3, 1500., '#FFFFFF', 24); [setattr(l, 'visible_glossy', False) for l in (area('below', (8, -9, 3), (0, 0, TOP), 9, 1500., '#FFD9A0'), area('back', (-9, 11, 9), (0, 0, TOP-1), 8, 1500., '#FFE2B0'))]
    pc = path_cam([(-3, (2.2, -15.5, 11.2), (.2, 0, 13.6), -7., 50, 10., (0, 0, 13.6)), (GO, (1.2, -16., 12.4), (0, 0, 12.9), -3., 50, 10., (0, 0, 13.)), (18, (.4, -17., 9.6), (0, 0, 8.8), 0., 50, 10., (0, 0, 8.)), (HIT, (0., -21., 5.4), (0, 0, -.7), 2., 50, 10., (0, -1, 1.)), (36, (4.2, -21.4, 4.4), (0, 0, -1.0), 0., 50, 11., (0, -1.5, 1.6)), (50, (8.4, -19.2, 4.0), (0, 0, -.6), -3., 50, 11., (0, -.6, 1.6))]); Cam(cam, lambda f: pc(T_(f)), FR); return each, lambda f: dict(bloom=.08, vig=.13, contrast=1.09, sat=1.03)

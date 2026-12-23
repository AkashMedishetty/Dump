"""0-60. Drop us a line. A white message fills the picture, the blue cursor blinks at its end. Then it lets go: it runs down the glass, over the edge of what turns out to be a real phone, and across a desk in the morning sun, after the lens."""
from line.props import *
A = START['l01_drop']; TOPZ = .82; ZG = TOPZ+.004
CX, CT_, CB = (656-540)/PXC, (960-878)/PXC, (960-1064)/PXC                                   # the cursor in the big type (see caps.py): x, top, bottom
YE = -7.73                                                                                    # lower edge of the phone
def road():
    """The way of the line: down the glass, over the edge, across the desk."""
    a = np.linspace(0, math.pi/2, 10); e = [(CX, YE-.10-.12*math.sin(t), ZG-.12+.12*math.cos(t)) for t in a]; b = [(CX, YE-.30-.16*(1-math.cos(t)), .20-.17*math.sin(t)) for t in a]; d = bez((CX, YE-.5, .03), (1.5, -13, .03), (4.6, -21, .03), (3.2, -30, .03), (-2.6, -38, .03), (-3.4, -47, .03), (.2, -57, .03), (.4, -70, .03), (0., -90, .03))
    return np.vstack([[(CX, CT_, ZG), (CX, YE+.1, ZG)], e, b, d])
def build(F):
    FR = list(F); cam = begin(50); s = daylight(az=168, el=27, power=13., hex_='#FFC988', sky_hex='#6E86C8', sky=.34, angle=.5); gobo(s, (1, -34, 0), 80, (5, 2), (17., 23), 1.7, 60, 5, 62, (7.5, 1), 260); area('warm', (30, -120, 70), (0, -30, 0), 60, 26000., '#FFD2A0'); wd = walnut('l-walnut', axis=0); mesh_obj('desk', [(-140, -110, 0), (140, -110, 0), (140, 62, 0), (-140, 62, 0)], [(0, 1, 2, 3)], wd, False)
    phone(UI+'phone.npy'); br = brass('l-brass', '#E9B65E', .16)
    # the room behind: a dark wall, a tall window far out of focus, a few lamps
    wl = principled('l-back', '#141A46', rough=.9); mesh_obj('back', [(-400, 230, -60), (400, 230, -60), (400, 230, 300), (-400, 230, 300)], [(0, 1, 2, 3)], wl, False)
    for x0 in (-92, 30):
        for i in range(2):
            for j in range(4): x, z = x0+i*34, 8+j*36; mesh_obj('pane', [(x, 228, z), (x+30, 228, z), (x+30, 228, z+32), (x, 228, z+32)], [(0, 1, 2, 3)], emission('l-pane', '#FFC078', 1.5), False)
    g = np.random.default_rng(6)
    for i in range(16): b = ball('lamp', g.uniform(2.5, 4.5), emission('l-bulb', '#FFB35C', 7.), (g.uniform(-110, 110), g.uniform(120, 200), g.uniform(20, 95)), 16); b.visible_shadow = False
    tape_roll((-8.8, -14.5, 0)); chai((9.8, -19.5, 0)); notebook((-11.8, -36.5, 0), .16); pencil((-7.2, -49.5, .36), (-2.2, -31.8, .36)); sheet_ = slab([(-46, -140), (52, -140), (47, -59.5), (-40, -63.5)], .0, .03, .008, paper('l-sheet'), 'sheet'); [clip((x, y, 0), a, br) for x, y, a in ((5.6, -12.6, .5), (7.0, -33.5, 1.9), (6.0, -36.6, -.4), (2.8, -44.0, 2.4), (-6.0, -52., .9), (4.4, -55., -1.1), (3.0, -17.4, 1.2))]
    C = cast('white'); o = card('Zoya', 'Speaker', C); o.matrix_basis = Matrix.Translation((9.6, -49.5, .25)) @ Matrix.Rotation(-.42, 4, 'Z'); lan = principled('l-lanyard', '#2563EB', rough=.6, spec=.2); P = bez((7.3, -36.9, .3), (6.0, -33.2, .5), (3.2, -29.4, .9), (6.4, -25.6, .7), (12.6, -25.8, .5), (18.6, -27.4, .9), (17.6, -32.4, .6), (12.2, -34.6, .9), (8.6, -36.9, .4), n=16); n = len(P); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; w_ = np.stack([-T[:, 1], T[:, 0], 0*T[:, 0]], 1); mesh_obj('lanyard', np.vstack([P+w_*.5, P-w_*.5]), [(i, i+1, n+i+1, n+i) for i in range(n-1)], lan)
    # the line
    P = road(); blue_ = ink_blue('l-line', '#1C55EE', .16, 1.); nodes(blue_).inputs['Emission Color'].default_value = (*lin('#1C55EE'), 1); nodes(blue_).inputs['Emission Strength'].default_value = .5; Lg = CT_-CB
    rad = lambda u: .052+.36*np.clip((np.asarray(u, float)-Lg)/9., 0, 1)**1.3
    def head(f): return Lg*(1-.16*smooth(ramp(f, 14, 18))*(1-ramp(f, 18, 20))) if f < 20 else Lg+float(spline(f, [(20, [0.]), (24, [3.4]), (29, [9.4]), (36, [19.]), (46, [42.]), (56, [74.]), (62, [98.])])[0])
    L_ = Line('line', P, rad, blue_, FR, head, flat=.62, step=.12, seg=14)
    if any(9 < f < 15 for f in FR): bake_vis(L_.o, FR, [not 9 < f < 15 for f in FR])
    K = [(-3, (0, 0, 17.42), (0, .0, .82), 0., 50, 5.6, (0, 0, .82)), (18, (0, 0, 17.42), (0, .0, .82), 0., 50, 5.6, (0, 0, .82)), (24, (.4, -6., 28.), (.4, -6.2, .8), -5., 44, 5., (.6, -5, .8)), (32, (1.6, -38., 66.), (.2, -26., 0), -13., 36, 4., (1.0, -20, .4)), (40, (-1.5, -66., 50.), (-.4, -38., 0), -5., 34, 4., (0, -34, .3)), (48, (-4.4, -82., 19.), (-1.4, -52., .6), 9., 31, 3.6, (-3., -49, .3)), (55, (-1.8, -87., 4.6), (0, -62., .8), 5., 28, 3.2, (.2, -67, .3)), (62, (1., -89., 2.6), (.4, -80., .6), -8., 26, 3.0, (.3, -82, .3))]; pc = path_cam(K)
    def fn(f):
        k = pc(f); e = smooth(ramp(f, 22, 36)); a = Vector((0, 1, 0)); d = (Vector(k['at'])-Vector(k['loc'])).normalized(); k['up'] = tuple((a-d*a.dot(d)).normalized().lerp(Vector((0, 0, 1)), e)) if e < 1 else (0, 0, 1); return whip(k, 125*in3(ramp(f, 54.5, 61)))
    br1 = branch(bez((-9, 2.5, 0), (-3.5, .8, .4), (1.2, -.2, 0), (5., -1.4, -.3), n=24), 20, 3, 1.25, leaves=12); before_lens(br1, FR, fn, lambda f: (mix(-1.9, -.62, smooth(ramp(f, 24, 34)))-1.6*smooth(ramp(f, 40, 50)), mix(.30, .86, ramp(f, 24, 48)), 19., -28+f*.5))
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.15*ramp(f, 21, 34), thr=1.6, vig=.10+.16*ramp(f, 20, 34), contrast=1.08, sat=1.0)

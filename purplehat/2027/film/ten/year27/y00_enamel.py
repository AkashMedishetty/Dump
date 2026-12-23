"""0-60: 2026 in white enamel on a blue wall in the morning sun. The 6 loses its hold, swings round on one bolt, falls out of the picture; a 7 swings in and locks.
732-744: the same wall: 2027, and the 7 begins to tip: 2026 stands there again on frame 744 = 0."""
from ten.year27.things import *
K_ = .1; DEP = 4.4; OFFW = 3.2                                                                 # cm to a px: a digit is 40 cm high; depth; how far it stands off the wall
def enamel(): return principled('y-enamel', '#FBFBF9', rough=.16, coat=.9, coat_rough=.03, spec=.5)
def bolt(parent, x, z):
    e = empty('bolt', (x, -DEP/2-.02, z), parent); ch = chrome('y-bolt', '#DADDE4', .12); o = lathe('head', [(0, .62), (.42, .60), (.80, .40), (.98, .12), (1.0, 0)], ch, 32, e); o.rotation_euler = (math.pi/2, 0, 0); rbox('slot', 1.5, .12, .22, .03, principled('y-slot', '#1A2242', rough=.6), loc=(0, -.60, 0), parent=e); return e
SPOT = {'2': ((655, 1180), (655, 130)), '0': ((800, 1190), (800, 86)), '6': ((800, 1190), (800, 86)), '7': ((190, 1155), (560, 130))}          # where the bolts sit, font units: top, foot
def digit(ch, r, c, name):
    """A digit that turns about its upper bolt: returns the pivot object and its home."""
    o0 = place_(ch, r, c); hb = [np.array(p)*U+o0 for p in SPOT[ch]]; L_ = [(P*U+o0-hb[0], h) for P, h in GL[ch][0]]; piv = empty(name, (hb[0][0]*K_, 0, hb[0][1]*K_)); q = smooth_by_angle(solid_digit(name, L_, K_, DEP, .55, enamel(), piv)); bolt(piv, 0, 0); bolt(piv, *((hb[1]-hb[0])*K_)); m = principled('y-post', '#C9CCD6', metal=1., rough=.3)
    return piv, Vector((hb[0][0]*K_, 0, hb[0][1]*K_))
def fall6(t):
    """(angle in degrees about its upper bolt, drop) of the 6 at frame t. The lower bolt snaps on beat 1, it swings, on beat 2 the last bolt goes."""
    if t < 12: return 0., 0., 0.
    d = t-12; a = -58*math.exp(-d/16.)*math.sin(d*.40)*1.5 if d < 12 else None
    if a is None: d1 = 12; a1 = -58*math.exp(-d1/16.)*math.sin(d1*.40)*1.5; e = t-24; return a1+7.*e+.5*e*e*.3, -.62*e*e, .55*e
    return a, 0., 0.
def in7(t):
    """The 7 swings in from the right, upside down, over the top, overshoots, locks on beat 3 (36)."""
    if t < 25: return None
    u = ramp(t, 25, 36); a = -200*(1-in2(u)) if t < 36 else 9.5*math.exp(-(t-36)/3.4)*math.sin((t-36)*1.05); return a, 60*(1-out3(ramp(t, 25, 33))), 0.
def build(F):
    FR = list(F); late = FR[len(FR)//2] >= 700; cam = begin(50); T_ = lambda f: f-744 if late else f; s_ = daylight(az=228, el=38, power=5.2, hex_='#FFF0DC', angle=.5); gobo(s_, (2., OFFW+DEP/2, 0.), 260, (2, 3), (62., 64.), 3.2, 40, 11, 42, (10, 8), 900.)
    wall(OFFW+DEP/2, paper('y-bluewall', '#1F5BEA', '#1A50D6', scale=.10, rough=.8), 900)
    for ch, r, c in (('2', 0, 0), ('0', 0, 1), ('2', 1, 0)): p, h = digit(ch, r, c, 'd%d%d' % (r, c))
    s6, h6 = digit('6', 1, 1, 'six'); s7, h7 = digit('7', 1, 1, 'seven'); M6, V6, M7, V7 = [], [], [], []
    for f in FR:
        t = T_(f)
        if t < 0:                                                                              # the end of the film: the 7 stands from -12, tips over at -7 and is gone; the 6 swings up from below and is home at 0
            d = t+12; a = 6.*math.exp(-d/2.4)*math.sin(d*1.3); u = max(0, t+8); M7.append(Matrix.Translation(h7+Vector((0, -1.1*u, -1.15*u*u))) @ Matrix.Rotation(math.radians(a+9*u), 4, 'Y')); V7.append(True); v = 1-out3(ramp(t, -6, 0)); M6.append(Matrix.Translation(h6+Vector((58*v, 0, 0))) @ Matrix.Rotation(math.radians(-190*v), 4, 'Y')); V6.append(t > -6)
        else:
            a, z, y = fall6(t); M6.append(Matrix.Translation(h6+Vector((0, -y*1.5, z))) @ Matrix.Rotation(math.radians(a), 4, 'Y')); V6.append(z > -130); q = in7(t); V7.append(q is not None); a, x, _ = q or (0, 0, 0); M7.append(Matrix.Translation(h7+Vector((x, -5.5*(1-smooth(ramp(t, 31, 36))), 0))) @ Matrix.Rotation(math.radians(a), 4, 'Y'))
    bake(s6, FR, M6, V6); bake(s7, FR, M7, V7)
    for o, v in ((s6, V6), (s7, V7)): [bake_vis(q, FR, v) for q in o.children_recursive]
    area('low', (30, -190, -150), (0, 0, 0), 160, 42000., '#8FB2FF'); area('strip', (-150, -120, 40), (0, 0, 0), 22, 90000., '#FFFFFF', 260)
    L = Lens(K_, 50, fstop=11.); L.go(cam, FR); return None, lambda f: dict(bloom=.07, vig=.13, contrast=1.08, sat=1.02)

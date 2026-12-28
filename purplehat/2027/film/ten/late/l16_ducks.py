"""1116-1200. And who was it? From above, over the shoulder of the one who opened: on the mat, on the step and far down the path stand 26 rubber ducks and look up. The first one still wears the galleon. "Sorry we're late." And then the 27th comes over the snow, late even for that."""
from ten.late.door import *
A = START['l16_ducks']; T_ = lambda f: f-A; SPP = 1.3
def props(D):
    """What each has brought from its scene. Everything is measured in duck heights and hangs on its duck."""
    toy(); T = KIT['top']; w = principled('helmw', '#EEF1F6', rough=.3, coat=.6); bk = principled('board', '#0C0E14', rough=.75); bl = principled('pblue', '#1450F0', rough=.35, coat=.5)
    s = empty('ship', tuple(T+Vector((0, -.03, -.055))), D[0]); [link(o, s) for o in model('dutch_ship_large_01').values()]; s.rotation_euler = (math.radians(10), math.radians(-10), math.radians(128)); s.scale = (.0215,)*3
    q = empty('helm', tuple(T+Vector((0, .02, -.17))), D[1]); turned_('hh', [(0, .235), (.10, .225), (.19, .175), (.245, .09), (.262, 0), (.33, -.012), (.33, -.026), (.255, -.022), (.235, 0)], w, 48, q, (0, 0, 0)); rbox('rib', .05, .40, .03, .012, bl, 3, (0, 0, .232), q)
    q = empty('cap', tuple(T+Vector((0, .02, -.045))), D[3]); q.rotation_euler = (math.radians(-8), math.radians(9), math.radians(28)); turned_('sk', [(0, .02), (.20, .02), (.235, -.10), (.22, -.10), (.19, 0)], bk, 40, q); rbox('bd', .66, .66, .022, .008, bk, 2, (0, 0, .032), q); tube('tas', [(0, 0, .046), (.16, -.16, .050), (.32, -.32, .046), (.335, -.335, -.02), (.335, -.335, -.17)], .010, bl, 8, 2, q); ball('btn', .020, bl, (0, 0, .046), 16, q)
    q = empty('glass', tuple(T+Vector((0, -.035, -.235))), D[4]); gl = principled('visor', '#FFFFFF', rough=.01, coat=1.); gl = pane(gl, '#EAF2FF', .01); ball('vis', .400, gl, (0, 0, 0), 64, q); turned_('ring', [(.300, -.33), (.345, -.31), (.350, -.25), (.320, -.235), (.300, -.25)], w, 56, q)
    q = empty('party', tuple(T+Vector((0, .02, -.03))), D[6]); q.rotation_euler = (math.radians(-6), math.radians(-14), 0); turned_('cone', [(0, .46), (.012, .455), (.175, 0), (.165, 0)], bl, 40, q); ball('pom', .055, w, (0, 0, .47), 24, q)
    q = empty('bloom', tuple(T+Vector((.10, -.02, -.05))), D[5]); pe = principled('petal', '#F07A1C', rough=.5); ce = principled('eyey', '#5A2A0C', rough=.8); q.rotation_euler = (math.radians(-22), math.radians(24), 0); [(lambda o: setattr(o, 'rotation_euler', (0, 0, a)))(rbox('pt', .165, .060, .012, .005, pe, 3, (.115*math.cos(a), .115*math.sin(a), .02), q)) for a in np.linspace(0, 2*math.pi, 11)[:-1]]; ball('ey', .055, ce, (0, 0, .024), 20, q)
def places():
    """27 places: the first alone, then a crowd that thins out down the path. (x, y, height, turn)"""
    g = np.random.default_rng(2027); L = [(.0, -.31, .205, 0.)]
    for y, xs in ((-.50, (-.24, .22)), (-.62, (-.40, -.04, .36)), (-.80, (-.27, .12, .47)), (-.98, (-.45, -.08, .28)), (-1.24, (-.20, .17)), (-1.44, (-.33, .02, .34)), (-1.64, (-.16, .20)), (-1.84, (-.30, .06)), (-2.05, (-.10, .25)), (-2.28, (.05, -.22)), (-2.56, (.16,)), (-2.90, (-.04,))): L += [(x+g.uniform(-.03, .03), y+g.uniform(-.04, .04), g.uniform(.118, .150), g.uniform(-16, 16)) for x in xs]
    assert len(L) == 27, len(L); return L
def hop(t, a, k=.05): u = (t-a)/8.; return (k*4*u*(1-u), 1.+.10*math.sin(math.pi*2*u)) if 0 < u < 1 else (0., 1.-.10*math.exp(-(t-a-8)/1.8)*math.cos((t-a-8)*1.2) if t >= a+8 else 1.)
LAST, GO, STEP = 2, 36, 5                                                               # which one is late, when it sets off, pictures for a hop
def way(top):
    """Where it touches the ground: over the heap of snow, down on to the step, on to the mat, into its place."""
    return [(.94, -.40, .026), (.76, -.42, .034), (.59, -.45, .012), (.43, -.475, -.050), (.31, -.49, top), (.22, -.50, top)]
def late(t, top):
    """Place, turn, nod and squash of the one that is late."""
    W = way(top); n = len(W)-1; q = (t-GO)/STEP; i = int(clamp(math.floor(q), 0, n-1)); u = clamp(q-i); P = Vector(W[i]).lerp(Vector(W[i+1]), u); P.z += 4*u*(1-u)*(.075 if i < 2 else .055); turn = -90.+(-90.)*smooth(clamp((q-3)/2.)); nod = -15.*math.cos(math.pi*u)*(1 if 0 < u < 1 else 0); s = t-GO-n*STEP
    if s >= 0: return P, -180.+7.*math.exp(-s/4.)*math.sin(s*1.1), 0., 1.-.20*math.exp(-s/1.7)+.045*math.exp(-s/14.)*math.sin(s*1.15)          # there; out of breath
    return P, turn, nod, 1.+.10*math.sin(math.pi*u)-.16*math.exp(-u*STEP/1.1)*(1 if q >= 1 else 0)
def pose(f): t = T_(f); u = smooth(ramp(t, -4, 80)); return dict(loc=(.05-.03*u, .42-.08*u, 1.36-.10*u), at=(.0, -1.02+.05*u, -.05), lens=27.+1.5*u, fstop=8., focus=(0, -.45, .05), roll=0.)
def build(F):
    FR = list(F); cam = begin(28); cam.data.clip_start = .02; cam.data.clip_end = 200; world('#0A1430', '#04070F', .30); h = House(); h.swing(FR, lambda f: 105.); h.knock(FR, ()); h.host.hide_render = True; lo, hi = h.box; h.lo.location = ((lo[0]+hi[0])/2, lo[1]+.06, lo[2]+.05); h.lamp.energy = 70.; D = []; P = places()
    for i, (x, y, k, a) in enumerate(P):
        z = h.top if y > -.66 and abs(x) < .40 else -.054 if y > -1.14 else h.gz(x, y)+.004; o = little('duck%02d' % i, (x, y, z), 180+a+math.degrees(math.atan2(-x, .9-y))*.0, k, (-13., 0.), '#1650F5' if i == 7 else '#FFC20A'); D.append(o); d = 10 if i == 0 else 20+7.*(-.33-y)+.7*(i % 3); base = Matrix.LocRotScale(o.location, o.rotation_euler.to_quaternion(), Vector((1, 1, 1))); M = []
        for f in FR:
            if i == LAST: p, tu, nod, sq = late(T_(f), h.top); M.append(Matrix.Translation(p) @ Matrix.Rotation(math.radians(tu), 4, 'Z') @ Matrix.Rotation(math.radians(-13.*smooth(ramp(T_(f), GO+4.2*STEP, GO+5*STEP))+nod), 4, 'X') @ Matrix.Diagonal((k/math.sqrt(sq), k/math.sqrt(sq), k*sq, 1))); continue
            up, sq = hop(T_(f), d, .055 if i == 0 else .035); r = Matrix.Rotation(math.radians(9*math.sin((T_(f)-d-6)*.5)*math.exp(-abs(T_(f)-d-10)/9.)) if i == 0 else 0., 4, 'Y'); r = (Matrix.Rotation(math.radians(-34.*smooth(ramp(T_(f), 52, 59))*(1-smooth(ramp(T_(f), 68, 74)))), 4, 'Z') if i == 0 else Matrix()) @ r; M.append(Matrix.Translation((0, 0, up)) @ base @ r @ Matrix.Diagonal((k/math.sqrt(sq), k/math.sqrt(sq), k*sq, 1)))
        bake(o, FR, M)
    props(D); sc_ = ball('snowcap', .19, h.sn, tuple(KIT['top']+Vector((0, .02, -.045))), 40, D[LAST]); sc_.scale = (1.05, .95, .34); k = area('key', (.55, .95, 2.25), (0, -.9, 0.), .12, 25., '#FFE7CB'); k.visible_camera = False; sun('moon', Vector((.35, .55, -.75)), .9, '#A9C2FF', .8); sn = Snowfall(5200, (4.2, 6., 4.5), 9, (.0024, .0054)); Cam(cam, pose, FR)
    # their way through the snow
    return (lambda f: sn.lay(f, cam.matrix_world.translation, .5, -1)), lambda f: dict(haze=0., bloom=.03, halo=.0, vig=.14, contrast=1.12, ink=.012, ev=.45)

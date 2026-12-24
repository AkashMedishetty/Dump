"""192-300: all five dance. Each pair as it is: the trainers twist, the office shoes only tap (until they slide), sandals step, boots jump, heels click. The plates beat with them, and the gloss doubles everybody."""
from ten.floor.scene import *
BOUNCES = (4, 2); A, B, C = START['f03_dance'], START['f03_close'], START['f03_slide']; BT = 12
PLACE = dict(trainer=(-1, -8, -80), oxford=(-32, 32, -58), pump=(32, 34, -128), sandal=(-20, 78, -72), boot=(20, 80, -108))
def pair(kind, gap=None):
    x, y, a = PLACE[kind]; g = (gap or SPEC[kind]['gap'])*.92; t = math.radians(a); n = np.array((-math.sin(t), math.cos(t))); return Track(x-n[0]*g, y-n[1]*g, a-5), Track(x+n[0]*g, y+n[1]*g, a+5)          # right, left
def tw(f, amp, per, ph=0.): return amp*math.sin(2*math.pi*(f-A)/per+ph)
SL = (264, 283)                                                                             # the slide
def tracks():
    T_ = {k: pair(k) for k in PLACE}; R, L_ = T_['trainer']
    for i, t in enumerate((R, L_)):                                                         # the twist: heels swing out and in on the balls, up on the off-beat
        t.add(lambda f, i=i: dict(yaw=tw(f, 24, 24), pitch=9*abs(math.sin(math.pi*(f-A)/BT)), roll=tw(f, 4, 24, .6), sq=.7*abs(math.cos(math.pi*(f-A)/BT))**4) if f < 290 else {})
        for h in (228, 276): t.hop(h-8+i, h+i*.5, 9, 20)
    R, L_ = T_['oxford']; [R.toe(h-6, h+.5, 17, .8) for h in range(204, 264, 12)]; [L_.heel(h-5, h+1, 12) for h in range(198, 264, 24)]
    x0 = np.array(PLACE['oxford'][:2]); yaw = PLACE['oxford'][2]
    R, L_ = T_['sandal']
    for n, h in enumerate(range(204, 300, 24)):                                             # side, together; side, together
        d = 10 if n % 2 == 0 else 0; (R if n % 2 else L_).step(h, (L_ if n % 2 == 0 else R).K[0][1][0]+(d if n % 2 == 0 else 0), PLACE['sandal'][1], air=6, rise=3, lift=5, off=24, strike=-10); (L_ if n % 2 else R).step(h+10, (R if n % 2 == 0 else L_).K[0][1][0]+(d if n % 2 == 0 else 0), PLACE['sandal'][1], air=6, rise=3, lift=4, off=22, strike=-6)
    for i, t in enumerate(T_['boot']): [t.hop(h-11, h+i*.3, 15 if n % 2 else 10, 18) for n, h in enumerate(range(204, 300, 12)) if h not in (264, 288)]
    for i, t in enumerate(T_['pump']): [t.hop(h-3.6, h, 3.2, 12) for h in range(196+4*i, 300, 8)]; t.add(lambda f: dict(yaw=tw(f, 13, 48)))
    return T_
def slide_tracks():
    """In profile from the left: the right foot flat and long, the left one drawn after it on its toe; a stop to the point, and one tap."""
    def way(f): u = ramp(f, *SL); return -150+150*(1-(1-u)**2.2)
    R, L_ = Track(0, -47, 0), Track(-26, -36, 0); R.add(lambda f: dict(p=(way(f), 0), pitch=-13*ramp(f, 262, 266)*(1+.5*smooth(ramp(f, 280, 285)))*(1-ramp(f, 285.6, 288)**1.6), sq=.5+1.2*math.exp(-abs(f-288.5)/1.5), roll=-2)); L_.add(lambda f: dict(p=(way(f)-16*(1-smooth(ramp(f, 278, 286))), 0), pitch=34*(1-smooth(ramp(f, 279, 286))), flex=1.)); return R, L_
def slide_pose(f):
    x = slide_tracks()[0].pose(clamp(f, 256, 300))['p'][0] if f < 264 else -150+150*(1-(1-ramp(f, *SL))**2.2); x += -9*ramp(f, 266, 283)+3; g = ramp(f, 283, 303); return dict(loc=(x+4+6*g, -138+14*g, 15+3*g), at=(x, -42, 7.), lens=46, fstop=13., roll=-1.5*(1-ramp(f, 270, 284)))
def build(F):
    FR = list(F); m = FR[len(FR)//2]; T_ = tracks(); part = 0 if m < B else 1 if m < C else 2
    if part == 2: T_.pop('oxford')
    home = {tile(*PLACE[k][:2]): i for i, k in enumerate(PLACE) if not (part == 2 and k == 'oxford')}; SR = slide_tracks()
    def col(i, j, f):
        b = (f-A)/BT; n = int(math.floor(b)); u = b-n; on = (i+j+n) % 2 == 0; d = math.hypot(i, (j-1)*.8); e = math.exp(-u*1.7); far = math.exp(-max(d-1.2, 0)/1.6); v = .95*e if on else .95*math.exp(-(u+1)*1.7); v = .40+.16*v if part == 1 else v; c = SLEEP+TRAIL*v*far
        if (i, j) in home: c = np.maximum(c, SLEEP+(WAKE*.62+TRAIL*.3)*(.88+.12*e if part == 1 else .55+.45*e))          # close to the lens the plates only breathe, or the picture flashes
        if part == 2:
            c = c*(1-.75*ramp(f, 262, 266)) if (i, j) not in home else c*(1-.35*ramp(f, 262, 266)); x = SR[0].pose(f)['p'][0]
            if j == -1 and i <= 0:                                                            # the light runs ahead of the toe in a soft wave and dies away behind the heel: no plate jumps on under the lens
                go = next((g for g in np.arange(258, 286, .5) if SR[0].pose(g)['p'][0] > T*i+30), 1e4); x = SR[0].pose(max(f, 262))['p'][0]; c = np.maximum(c, SLEEP+(wake(f, 200, go, 26.)-SLEEP)*smooth((x+125-T*i)/85.))
        return tuple(c)
    X, Y = range(-8, 9), range(-4, 9); lit = [(i, j) for i in range(-3, 3) for j in range(-1, 4)]; cam = set_up(FR, col, lit, X, Y, sh=100. if part == 2 else 60., most=10, gain=.40)
    Q = dict(trainer=1. if part < 2 else .7, oxford=.7, pump=1., sandal=.7, boot=.8)
    for k, (R, L_) in T_.items(): Shoe(k, R, FR, A, q=Q[k]); Shoe(k, L_, FR, A, left=True, q=Q[k])
    if part == 2: Shoe('oxford', SR[0], FR, C-2, q=1.); Shoe('oxford', SR[1], FR, C-2, left=True, q=1.)
    area('soft', (70, -190, 110), (0, 20, 5), 80, 1.1e5, '#FFF1DE').visible_glossy = part == 2
    fn = [path_cam([(189, (34, -112, 54), (0, 26, 9.), 0., 41, 14.), (216, (4, -114, 36), (0, 22, 10.), 0., 41, 14.), (243, (-32, -104, 22), (0, 18, 11.), 0., 41, 14.)]), path_cam([(237, (-58, -52, 10), (2, 0, 7.), -3., 34, 13.), (252, (-6, -70, 9), (2, 6, 8.), 0., 34, 13.), (267, (46, -44, 11), (18, 40, 8.), 3., 34, 13.)]), slide_pose][part]
    Cam(cam, lambda f: dict(fn(f), focus=(0, -8, 5) if part == 0 else (4, 4, 5) if part == 1 else (fn(f)['at'][0], -45, 5)), FR); return None, lambda f: dict(bloom=.07, vig=.13, contrast=1.10, sat=1.02)

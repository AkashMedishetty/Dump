"""468-540: all in. Badges from every side slide over a sunlit blue floor and find their places, row by row, until one is left open. The last one drops in, and everybody feels it."""
from ten.kit import *
from remember.things import cast, NAME as WHO
from reels.kit import card, link_out, CH
A = START['i09_all']; BOUNCES = (4, 2); PX_, PY_ = 13.2, 17.4; COLS, ROWS_ = range(-8, 9), range(-11, 11); LAND = 60; AISLE = (-3, -4)          # the word stands in the free rows
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(30); s_ = daylight(az=214, el=36, power=5.2, hex_='#FFE6C2', sky_hex='#7FB0FF', sky=.40, angle=.5); gobo(s_, (0, 10, 0), 260, (3, 4), (58., 62.), 3.4, 44, 12, 34, (6, 6), 900)
    mesh_obj('floor', [(-3000, -3000, 0), (3000, -3000, 0), (3000, 3000, 0), (-3000, 3000, 0)], [(0, 1, 2, 3)], paper('l-bluecard', '#1F5BEA', '#1A50D6', scale=.35), False); C = cast('blue'); C['gloss'] = principled('i-badge', '#F9F9F6', rough=.40, spec=.35); C['band'] = coat('i-bandb', '#4F8BFF', .4, .03, spec=.3)
    roles = ['Delegate']*9+['Speaker', 'Faculty', 'Guest']; ME = [link_out(card(WHO[i % len(WHO)], roles[(i*5) % 12], C)) for i in range(26)]; mid = Matrix.Translation((0, -CH/2, 0)); seats = [(i, j) for j in ROWS_ for i in COLS if j not in AISLE and (i, j) != (0, 0)]; far = max(math.hypot(i*PX_, j*PY_) for i, j in seats)
    def hop(x, y, t):
        u = t-LAND-math.hypot(x, y)/15.; return 0. if u < 0 else 2.6*math.sin(math.pi*clamp(u/7.))*math.exp(-math.hypot(x, y)/120.)
    for n, (i, j) in enumerate(seats):
        x, y = i*PX_, j*PY_; r = math.hypot(x, y)/far; t1 = 4+46*(1-r)**1.35+7*(hash1(n, 1)-.5); t1 = min(max(t1, 1), 51); q = hash1(n, 2); a = math.atan2(y, x)+(hash1(n, 5)-.5)*1.1 if q < .55 else (0, math.pi/2, math.pi, -math.pi/2)[int(hash1(n, 7)*4)]; far_ = 230+220*hash1(n, 3); tw = (hash1(n, 4)-.5)*150; o = link(bpy.data.objects.new('card', ME[n % len(ME)])); M = []
        for f in FR:
            t = T_(f); e = clamp((t-(t1-15))/15.); w = 1-(1-(1-e)**3.2)*1.; over = .9*math.exp(-(t-t1)/1.8)*math.sin((t-t1)*1.5) if t > t1 else 0; h = hop(x, y, t); M.append(Matrix.Translation((x+math.cos(a)*(far_*w+over), y+math.sin(a)*(far_*w+over), .03+h+.0007*n*(w > .002))) @ Matrix.Rotation(math.radians(tw*w+(hash1(n, 9)-.5)*1.6+h*(hash1(n, 8)-.5)*3), 4, 'Z') @ Matrix.Rotation(math.radians(h*(hash1(n, 6)-.5)*9), 4, 'X') @ mid)
        bake(o, FR, M, [T_(f) > t1-15.5 for f in FR])
    o = card('Zoya', 'Speaker', C); M = []
    for f in FR:
        t = T_(f); u = clamp((LAND-t)/7.); h = 150*u*u if t < LAND else 0; up = in3(ramp(t, 66, 74)); M.append(Matrix.Translation((26*u, -30*u, .03+h+120*up)) @ Matrix.Rotation(math.radians(40*u+150*up), 4, 'Z') @ Matrix.Rotation(math.radians(-38*u+30*up), 4, 'X') @ mid)
    bake(o, FR, M, [T_(f) > LAND-9 for f in FR])
    pc = path_cam([(-3, (-70., -190., 18.), (-30, -40, 4.), 12., 25, 8.), (8, (-60., -150., 34.), (-22, -10, 0.), 8., 25, 8.), (22, (-34., -96., 104.), (-8, 0, 0.), 4., 27, 8.), (38, (-10., -40., 178.), (0, -6., 0.), -6., 31, 8.), (52, (0., -12., 196.), (0, -12.0, 0.), -2., 34, 8.), (61, (0., -12.2, 178.), (0, -12.2, 0.), 0., 34, 8.), (68, (0., -11., 160.), (0, -11., 0.), 3., 34, 8.), (75, (0., -2., 96.), (0, -2., 0.), 30., 34, 8.)])
    def fn(f): t = T_(f); k = pc(t); e = smooth(ramp(t, 16, 44)); d = (Vector(k['at'])-Vector(k['loc'])).normalized(); u = Vector((0, 0, 1)).lerp(Vector((0, 1, 0)), e); k['up'] = tuple((u-d*u.dot(d)).normalized()); k['focus'] = (k['loc'][0]+22, k['loc'][1]+90, 0.) if t < 16 else k['at']; return k
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.10+.30*(1-ramp(T_(f), 0, 9)), vig=.14, contrast=1.08, sat=1.02, ev=1.6*(1-smooth(ramp(T_(f), -1, 9))))

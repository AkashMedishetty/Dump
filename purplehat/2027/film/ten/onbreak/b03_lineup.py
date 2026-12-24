"""120-192. Five suspects against the wall. All of them are still warm, and number three can't stand still."""
from ten.onbreak.things import *
A = START['b03_lineup']; GAP = 12.5
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(70); s_ = daylight(az=-118, el=33, power=5.8, hex_='#FFF3DF', sky_hex='#8FB2FF', sky=.52, angle=.35); wl = principled('o-lwall', '#1F5CF2', rough=.7, spec=.2); mesh_obj('wall', [(-300, 9.5, -80), (300, 9.5, -80), (300, 9.5, 200), (-300, 9.5, 200)], [(0, 1, 2, 3)], wl, False); rbox('ledge', 600, 24, 5, .4, principled('o-ledge', '#F3F5FA', rough=.35, coat=.4, coat_rough=.1), loc=(0, -2.4, -2.5)); rbox('front', 600, 2, 80, .3, principled('o-lfront', '#1746C8', rough=.6), loc=(0, 6, -45)); ln = principled('o-lines', '#FFFFFF', rough=.6)
    for i in range(1, 9): z = i*3.; mesh_obj('l', [(-300, 9.44, z-(.10 if i % 2 else .17)), (300, 9.44, z-(.10 if i % 2 else .17)), (300, 9.44, z+(.10 if i % 2 else .17)), (-300, 9.44, z+(.10 if i % 2 else .17))], [(0, 1, 2, 3)], ln, False)
    D_ = {(i, k): text('%d' % (i*3), 1.7, ln, ((k-2.5)*GAP, 9.40, i*3.+.97), (math.pi/2, 0, 0), SEMI, 0., 'CENTER') for i in (2, 4, 6, 8) for k in range(6)}; o = D_[4, 2]          # this one would stand behind the clock label in the last hold: gone in the blur of the last pan
    for f in (A, A+45): o.hide_render = f > A; o.keyframe_insert('hide_render', frame=f)
    LV = (5.2, 4.6, 5.0, 3.6, 4.9); wh = principled('o-tag', '#FBFBFD', rough=.4, coat=.3); ink = principled('o-ink', '#1B0A55', rough=.5)
    for i in range(5):
        x = (i-2)*GAP; o = cup(level=LV[i]); g = np.random.default_rng(i); M = []; yaw = math.radians((28, 150, -24, 35, 160)[i])
        for f in FR: t = T_(f); fear = (1.5 if i == 2 else .45)*(1+1.4*(i == 2)*ramp(t, 38, 48)); M.append(Matrix.Translation((x+.05*fear*math.sin(t*2.9+i), .06*fear*math.sin(t*2.3+2*i), .05*fear*abs(math.sin(t*2.7+i)))) @ Matrix.Rotation(yaw+math.radians(.8*fear*math.sin(t*2.5+i)), 4, 'Z') @ Matrix.Rotation(math.radians(.55*fear*math.sin(t*3.1+i*.7)), 4, 'Y'))
        bake(o, FR, M); steam(FR, (x, 0, LV[i]), 15., 3, i, .9); rbox('tag', 4.6, .5, 3.8, .3, wh, loc=(x+1.0, -8.2, 1.9)); text(str(i+1), 3.0, ink, (x+1.0, -8.5, 1.98), (math.pi/2, 0, 0), BIG, 0., 'CENTER')
    XS = ((-2, -1.35*GAP), (12, -.55*GAP), (24, .55*GAP), (34, 1.3*GAP), (44, 0.)); area('fill', (30, -70, 40), (0, 0, 5), 50, 26000., '#EAF1FF')
    def fn(f):
        t = T_(f); x = XS[0][1]
        for (a, p), (b, q) in zip(XS[:-1], XS[1:]): x = mix(x, q, 0) if t < b-4 else mix(p, q, smooth(ramp(t, b-4, b+1)))
        s = snap(t, 45); D = mix(96, 58, s); n = lambda k, h: math.sin(2*math.pi*h*f/24.+k*2.1); z = mix(7.0, 4.6, s); y_ = mix(.42, .40, s); h = D*18/70; return dict(loc=(x+3*math.sin(t*.02)+.18*n(1, .4), -D, z+7+.15*n(2, .37)), at=(x+.10*n(3, .9), 0, z-(.5-y_)*2*h+.10*n(4, .8)), lens=70., fstop=4.5, focus=(x, -1.5, 5.), roll=.5*n(5, .3))
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.08, vig=.15, contrast=1.10, sat=1.04)

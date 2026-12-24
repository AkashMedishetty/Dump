"""0-48: low over a case of metal type, the sun on worn faces. On the beat the letters jump. At the end they leap past the lens.
540-576: the same case, seen from the inside of the letterbox: the slot closes above, and there lie letters again, metal ones: the first frame."""
from ten.brief.things import *
A = START['b01_case']; B = START.get('b09_in', 540); BOUNCES = (4, 2); L_ = 'aaeeiimnnoorsstuuhdlcgpwyfkbvWFRPhE'
def pose(t):
    pc = path_cam([(-3, (5.6, -17.2, 9.6), (.4, -3.4, 2.0), -9., 52, 10., (.6, -5.6, 2.33)), (0, (5.4, -16.6, 9.4), (.4, -3.0, 2.0), -9., 52, 10., (.6, -5.2, 2.33)), (24, (1.6, -9.6, 8.2), (-.8, 3.4, 2.0), 3., 46, 10., (-.4, 1.0, 2.33)), (40, (-2.4, -3.6, 9.6), (-.6, 9., 2.2), 8., 40, 10., (-.6, 6., 2.4)), (51, (-3.4, -.4, 13.), (0, 11., 3.), 12., 36, 10., (0, 8, 3))]); return pc(t)
def build(F):
    FR = list(F); late = FR[len(FR)//2] > 300; T_ = (lambda f: f-END) if late else (lambda f: f-A); cam = begin(50); s_ = light(az=156, el=25, at_=(0, 2, 2), pitch=(16., 17.), leaves=20, power=9.); glints((0, 2, 2)); window_((0, 2, 2), .42, .5); w = walnut('b-walnut', axis=0); g = np.random.default_rng(3); y0 = -20.; blue_ = mesh_obj('lining', [(-60, -60, 0), (60, -60, 0), (60, 90, 0), (-60, 90, 0)], [(0, 1, 2, 3)], paper('b-lining', '#1F5BEA', '#1A50D6'), False); br = brs(); ink = typemetal('b-wetblue', '#1C55EE'); n = 0
    for r in range(20):
        y = y0+r*(LEAD+.14); rbox('rule', 60, .07, 2.05, .01, br, loc=(0, y-DESC-.07, 1.02))
        if r % 5 == 0: rbox('slat', 64, .55, 2.9, .10, w, loc=(0, y-DESC-.42, 1.45)); y0 += .75; y += .75
        x = -21.+g.uniform(0, 1.5)
        while x < 21:
            c = L_[g.integers(len(L_))]; wet = g.random() < .13; o = sort(c, SZ, ink if wet else None); q = adv(c); n += 1; j, a1, a2, ph = g.normal(0, .045), g.normal(0, .7), g.normal(0, .8), g.uniform(0, 1.4); x1 = x; d = math.hypot(x+.5, y+1.); sp = g.uniform(.8, 1.25); tw = g.normal(0, 1, 2)
            def fn(f, x1=x1, y=y, q=q, j=j, a1=a1, a2=a2, ph=ph, sp=sp, tw=tw, d=d):
                t = T_(f); h = 0.; rx = ry = 0.
                if not late or t > -4:
                    for t0, H_ in ((12, .55), (24, 1.1), (36, 1.9)):
                        u = (t-t0-ph*.9-d*.05)/(5.+2*H_*.8)
                        if 0 < u < 1: h = H_*sp*4*u*(1-u); rx, ry = tw*9*H_*math.sin(math.pi*u)
                    u = t-43.-ph-d*.10
                    if u > 0: h = 1.7*sp*u; rx, ry = tw*7*u
                return TR(x1+q/2, y, HT+j+h) @ RX(a1+rx) @ RY(180+a2+ry) @ TR(-q/2, 0, 0)
            put_(o, FR, fn); x += q+.02+abs(g.normal(0, .02))
    pc = path_cam([K(-40, dict(loc=(6., -12., 44.), at=(2., -2., 2.), lens=40, fstop=8., roll=-24.)), K(-22, dict(loc=(6.4, -15., 22.), at=(1., -3.4, 2.), lens=46, fstop=9., roll=-16.)), K(-6, pose(0)), K(3, pose(0))]) if late else None
    if late:                                                                                 # the flap of the slot lets one band of light in, then falls open: day
        k = [ramp(T_(f), -36, -14) for f in FR]; bake_value(s_.data, 'energy', FR, [9.*(.05+.95*smooth(q)) for q in k])
        for a in [o for o in bpy.data.objects if o.type == 'LIGHT' and o.data.type == 'AREA']: e = a.data.energy; bake_value(a.data, 'energy', FR, [e*(.30+.70*smooth(q)) for q in k])
    Cam(cam, (lambda f: pc(T_(f))) if late else (lambda f: pose(T_(f))), FR); return None, lambda f: dict(bloom=.09, vig=.16, contrast=1.12, sat=1.04)

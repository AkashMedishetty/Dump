"""288-348: set alight. Up into the rig in the blue of the evening. Sixty moving heads wake one row after the other, turn, open; their beams cross in the air; the lens flies between them, until one turns round and looks straight into it."""
from ten.allset.things import *
A = START['s05_light']; BOUNCES = (3, 1); ZR = 800.; YS = [60.+215*i for i in range(9)]; XS = (-520., -315., -125., 125., 315., 520.); HX_, HY_, LOOK = 0., 1420., 34
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(24); H_ = hall(F, lambda f: dict(DUSK, sky=.10, win=1.15), shafts=False); neutral_floor(H_); H = Heads(13.); BK, EK = beam_kit('#6FA2FF', 44., .86, 3.6), eye_kit(); GB = beam_kit('#FFAE22', 44., .86, 3.6); me = truss_mesh()
    for r, y in enumerate(YS):
        for i in range(-3, 3): put(me, None, Matrix.Translation((i*TL, y, ZR)))
        for c, x in enumerate(XS):
            l = H.add(None, (x, y, ZR-15)); t0 = 3.+3.1*r+1.1*abs(c-2.5)+.8*hash1(r*7+c, 2); sg = 1 if x < 0 else -1; k = r*9+c; alt = (r+c) % 2
            p1 = (sg*(1.15+.25*hash1(k, 3)) if alt else sg*(-.75-.3*hash1(k, 4))); t1 = .62+.25*hash1(k, 5)
            pan = lambda f, t0=t0, p1=p1, k=k: 3.0*(hash1(k, 6)-.5)*(1-back(ramp(T_(f), t0-3, t0+9), 1.3))+p1*back(ramp(T_(f), t0-3, t0+9), 1.3)+.30*math.sin((T_(f)-t0)*.075+k)*ramp(T_(f), t0+6, t0+20)
            tilt = lambda f, t0=t0, t1=t1, k=k: -.1+(t1+.1)*back(ramp(T_(f), t0-2, t0+8), 1.9)+.12*math.sin((T_(f)-t0)*.10+k*2)*ramp(T_(f), t0+6, t0+20)
            pose_lamp(l, FR, pan, tilt); light_up(l, GB if (r+2*c) % 7 == 0 else BK, EK, FR, lambda f, t0=t0: 0. if T_(f) < t0+3 else 1.+1.5*math.exp(-(T_(f)-t0-3)/2.5), .62, 14.)
    # the one that turns round: big, near, with everything that belongs to it
    HM = H.M; hl = Lamp(HM, None, (HX_, HY_, ZR-15), 20., hero=True); hl.optics(HM, '#EAF2FF', 1.); put(me, None, Matrix.Translation((-TL/2, HY_, ZR)))
    u = lambda f: back(ramp(T_(f), LOOK-6, LOOK+8), 1.5); pose_lamp(hl, FR, lambda f: math.pi*.95*(1-u(f)), lambda f: .55+(1.42-.55)*u(f)); op = lambda f: ramp(T_(f), LOOK+4, LOOK+20)
    nd = next(n for n in hl.src.node_tree.nodes if n.name == 'POWER'); bake_value(hl.src.node_tree, nd.inputs[1].path_from_id('default_value'), FR, [2.+900.*op(f)**3.2 for f in FR]); HB = beam_kit('#8DB6FF', 40., .86, 7.); o = put(HB, hl.head, None, 'lit'); o.visible_shadow = False; o['on'] = 0.; bake_value(o, '["on"]', FR, [6.*op(f)**2.5 for f in FR])
    each = lambda f: hl.iris.set(.10+.86*smooth(ramp(T_(f), LOOK+3, LOOK+17)))
    s = area('up', (0, 1500, 260), (0, 700, 800), 700, 1.6e6, '#FFB866', 300); s.visible_glossy = False
    for sx in (-1, 1): a = area('rim', (sx*860, 500, 560), (0, 700, 760), 1500, 6.5e6, '#5E90FF', 500); a.visible_glossy = False
    a = area('back', (0, 2100, 900), (0, 900, 760), 1200, 4.5e6, '#9FC0FF', 200); a.visible_glossy = False
    hd = (HX_, HY_, ZR-15-3.45*20)
    pc = path_cam([(-3, (30, -560, 330), (0, 300, 640), -5., 23, 16., (0, 60, 730)), (8, (22, -330, 560), (0, 500, 700), -3., 23, 16., (0, 100, 730)), (20, (-8, 90, 678), (0, 1100, 690), 4., 23, 16., (0, 700, 730)), (34, (6, 640, 672), (0, 1700, 690), -3., 24, 16., (0, 1250, 720)), (46, (0, 960, 676), (0, HY_+200, 690), 0., 27, 16., hd), (60, (0, 1210, 690), (0, HY_+30, 702), 0., 32, 9., hd)])
    Cam(cam, lambda f: pc(T_(f)), FR); return each, lambda f: dict(bloom=.20+.5*in2(ramp(T_(f), 48, 59)), thr=1.0, halo=.03, vig=.16*(1-ramp(T_(f), 46, 58)), contrast=1.08, sat=1.04, ev=1.2*in3(ramp(T_(f), 48, 60)))

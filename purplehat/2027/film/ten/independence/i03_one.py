"""112-168: one chair opens itself in an empty meadow, then a second, and a third that turns round to face them.
168-308: a thousand: ring round ring, every ring a wave of clacks, all of them facing each other. The lens turns among them and climbs, and the sun climbs with it.
308-490: they set off through the grass and come together: the mark. Then the lens falls on to one of them."""
from ten.independence.things import *
A, B, C_ = START['i03_one'], START['i04_many'], START['i05_mark']; BOUNCES = (4, 2); OPEN = (126, 140, 154)
EL = lambda f: float(spline(f, [(112, 11.), (180, 13.), (308, 25.), (356, 40.), (504, 43.)])); AZ = lambda f: float(spline(f, [(112, 30.), (168, 38.), (308, 74.), (356, 112.), (504, 122.)]))
def sun_dir(f): a, e = math.radians(AZ(f)), math.radians(EL(f)); return Vector((-math.cos(a)*math.cos(e), -math.sin(a)*math.cos(e), -math.sin(e)))
def ring_at(k, u): return 171.+7*k+12*u                                                    # when a chair of ring k is open: every ring runs round in 12 frames, the next begins half a beat later
DM = 15900.; MY = -1800.
def glide(a, b, f):
    """From its ring to its place in the mark: x, y, face, how fast."""
    d = math.hypot(b[0]-a[0], b[1]-a[1]); t0 = 309+math.hypot(a[0], a[1])/1500.*9; T = 27+d/2600.*13; u = ramp(f, t0, t0+T); e = u*u*u*(u*(6*u-15)+10); sw = math.sin(math.pi*e)*min(160., d*.12)*(1 if hash1(a[0]) > .5 else -1); n = (-(b[1]-a[1])/max(d, 1), (b[0]-a[0])/max(d, 1)); da = (b[2]-a[2]+180) % 360-180; return a[0]+(b[0]-a[0])*e+n[0]*sw, a[1]+(b[1]-a[1])*e+n[1]*sw, a[2]+da*smooth(ramp(u, .15, .95)), u
def LENS(last):
    one = path_cam([(-3, (-30., -262., 18.), (0, 0, 40.), -3., 34, 5.6, (-46., 0, 40.)), (14, (-20., -244., 24.), (-2, 0, 38.), -1., 34, 5.6, (-40., 0, 45.)), (34, (10., -232., 30.), (0, 10., 35.), 1., 33, 5.6, (0, 10., 45.)), (59, (32., -176., 46.), (0, 24., 40.), 2., 32, 6.3, (0, 20., 45.))])
    K = [(168, -80., 190., 47., 96., 30.), (184, -58., 196., 60., 60., 28.), (206, -22., 200., 78., 34., 26.), (232, 24., 196., 118., 22., 25.), (252, 58., 190., 270., 12., 25.), (274, 88., 330., 560., 0., 27.), (290, 108., 520., 770., 0., 29.), (306, 122., 680., 930., 0., 30.), (322, 136., 960., 1400., 0., 32.)]          # angle round the middle, distance, height, how far it looks to the side, lens
    def many(f):
        v = [float(spline(f, [(k[0], k[i]) for k in K])) for i in range(1, 6)]; a = math.radians(v[0]); l = Vector((v[1]*math.cos(a), v[1]*math.sin(a), v[2])); w = smooth(ramp(f, 244, 286)); da = a+math.radians(v[3]); out_ = l+Vector((math.cos(da), math.sin(da), 0))*mix(420., 760., smooth(ramp(f, 225, 262))); out_.z = mix(l.z-42., 0., smooth(ramp(f, 214, 252))); mid = -Vector((math.cos(a), math.sin(a), 0))*110.; at_ = out_.lerp(mid, w); at_.z += (1-w)*0.; return dict(loc=tuple(l), at=tuple(at_), roll=2.*math.sin(f*.05), lens=v[4], fstop=8., focus=tuple(l.lerp(at_, .8)))
    bolt = on(*last[:3]) @ Vector((27., H_.P0[0], H_.P0[1]))
    def fn(f):
        if f < 168: return whip(one(f-A), -88.*ramp(f, 160, 168)**2.6)
        q = many(f)
        if f < 178: return whip(q, 88.*(1-ramp(f, 168, 177))**2.6)
        if f < 309: return q
        # from the slanting view to straight above, and down on to one chair
        l, at_ = Vector(q['loc']), Vector(q['at']); e = quint(ramp(f, 304, 372)); d0 = at_-l; p0, D0 = math.atan2(-d0.z, math.hypot(d0.x, d0.y)), d0.length; y0 = math.atan2(d0.y, d0.x); y1 = math.pi/2; dy = (y1-y0+math.pi) % (2*math.pi)-math.pi; g = smooth(ramp(f, 462, 489)); p = mix(p0, math.radians(89.9), smooth(ramp(f, 306, 352))); y = y0+dy*smooth(ramp(f, 308, 362)); D = math.exp(mix(math.log(D0), math.log(DM), smooth(ramp(f, 306, 364))))*(1-.045*ramp(f, 364, 462)); T = at_.lerp(Vector((0, MY, 0)), e)
        if g > 0: u = ramp(f, 462, 489.5); D = math.exp(mix(math.log(D), math.log(66.), u**1.25)); T = T.lerp(bolt, 1-(1-smooth(ramp(f, 462, 480)))**2); p = mix(p, math.radians(38.), smooth(ramp(f, 474, 490))); y += .5*smooth(ramp(f, 470, 490))
        d = Vector((math.cos(y)*math.cos(p), math.sin(y)*math.cos(p), -math.sin(p))); up = Vector((math.cos(y)*math.sin(p), math.sin(y)*math.sin(p), math.cos(p))); return dict(loc=tuple(T-d*D), at=tuple(T), up=tuple(up), roll=0., lens=mix(q['lens'], 35., e), fstop=8., focus=D)
    return fn
def build(F):
    FR = list(F); cam = begin(34); cam.data.clip_end = 120000; cam.data.clip_start = 26. if FR[-1] < 165 else 5.; m_ = FR[len(FR)//2]; bpy.context.scene.render.motion_blur_shutter = .26 if 172 <= m_ < 300 else .5; s = daylight(az=AZ(m_), el=EL(m_), power=7.5, hex_='#FFE4B4', angle=.6); bake(s, FR, [sun_dir(f).to_track_quat('-Z', 'Y').to_matrix().to_4x4() for f in FR]); s['dir'] = tuple(sun_dir(m_)); dawn(s); a_, b_ = plan_(); last = b_[int(np.argmin(np.hypot(b_[:, 0]-PM(426.24, 147.09)[0], b_[:, 1]-PM(426.24, 147.09)[1])))]; fn = LENS(last); P = {f: fn(f) for f in FR}; H = {f: P[f]['loc'][2] for f in FR}; thick = lambda f: (1-smooth(ramp(H[f], 500, 2600)))
    tf = turf(trail=trails(glide, a_, b_) if FR[-1] >= 304 else None, F=FR); hazed(tf, s, 5200., FR, thick); gm, dm = grass_mat(), dew_mat(); hazed(gm, s, 5200., FR, thick); mesh_obj('ground', [(-60000, -60000, 0), (60000, -60000, 0), (60000, 60000, 0), (-60000, 60000, 0)], [(0, 1, 2, 3)], tf, False); trees(s)
    sward(FR, P, H)
    if FR[-1] >= 330: cloud(s, FR, 410., lambda f: smooth(ramp(f, 332, 366)))
    me = chair_parts(); late = FR[-1] >= 306
    for i, (a, b) in enumerate(zip(a_, b_)):
        op = OPEN[i] if i < 3 else ring_at(a[3], a[4])
        if FR[-1] < op-9: continue
        if late:
            def base(f, a=a, b=b): x, y, q, u = glide(a, b, f); hop = 5.*abs(math.sin(u*math.pi*5))*(0 < u < 1)*(1-u*.5); return Matrix.Translation((0, 0, hop)) @ on(x, y, q)
            Chair(me, FR, base, None if FR[0] > op+12 else op)
        elif i == 2: Chair(me, FR, lambda f: on(a_[2][0], a_[2][1], a_[2][2]+168*(1-back(ramp(f, 155, 165), 1.2))), op)
        else: Chair(me, FR, on(*a[:3]), None if FR[0] > op+12 else op, rise=8. if i < 3 else 7.)
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.10, vig=.14, contrast=1.10, sat=1.07, ev=.34*smooth(ramp(f, 335, 365))-.25*smooth(ramp(f, 474, 486)))

"""One set, one take. 0-60 coffee break in a full conference hall. 60-320 the lens goes round the cup twice, and behind it: chairs fall like dominoes and are pulled off under the curtain, round tables roll in like coins, cloths come down like parachutes, plates and glasses take their places, the stage turns, chandeliers sink, day becomes evening. 320-400 silence, one crooked fork. 400-600 a hand takes the cup, its ring writes the mark, a cloth wipes, a new cup, the conference is back."""
from ten.changeover.things import *
from ten.firstpaper import hands as HD
import functools
BOUNCES = (3, 2); TREE = True; PSI0 = 5.; KC = 1.28; WHERE = {}
SHOWN = (434, 562)                                                                            # between these frames the lens looks straight down: only the table is in the picture
def T_(f): return f if f < 552 else f-600.                                                    # and there the hall is set back to the morning
# ------------------------------------------------------------------ the lens
CAM = [  # frame, direction, up (degrees), distance, cup below the middle (cm), lens, f-stop, roll
    (0, 5, 11, 42, 6, 24, 13, 0), (30, 3, 12, 41, 5.8, 24, 14, 0), (58, 5, 12, 42, 5.8, 24, 18, 0), (70, 9, 16, 43, 5.4, 23, 22, -1), (78, 30, 18, 44, 5.2, 23, 22, -2), (88, 70, 18, 44, 5.2, 23, 22, -2), (99, 97, 17, 44, 5.4, 23, 22, -1), (124, 106, 16, 44, 5.6, 23, 22, 0), (145, 117, 16, 44, 5.8, 23, 22, 0), (155, 138, 14, 44, 6.8, 22, 22, -2), (166, 166, 12, 44, 7.6, 22, 22, -1), (180, 190, 14, 44, 6.8, 22, 22, 0), (192, 224, 20, 48, 4.6, 23, 22, -2), (200, 248, 31, 50, 2.4, 24, 22, -1), (214, 278, 30, 50, 2.4, 24, 22, -1), (224, 316, 18, 48, 4, 24, 22, -2), (232, 352, 14, 43, 5.2, 24, 22, -2), (246, 366, 11, 43, 7.4, 24, 22, 0), (256, 384, 9, 43, 9.8, 23, 22, -1), (268, 412, 8, 43, 11, 22, 22, -1), (280, 446, 9, 43, 10, 22, 22, -2), (290, 500, 12, 43, 7.2, 23, 22, -3), (304, 620, 14, 42, 6.6, 24, 22, -3), (314, 704, 13, 42, 6.6, 24, 22, -2), (320, 726.5, 12, 42, 5.8, 24, 20, 0), (326, 725, 12, 42, 5.8, 24, 18, 0), (344, 725, 12, 41.5, 5.6, 24, 16, 0), (360, 724, 13.5, 43.5, 5.3, 24, 16, 0), (372, 724, 13, 43.5, 5.5, 24, 18, 0), (396, 726, 12, 42, 6, 24, 18, 0), (408, 725, 16, 45, 3.4, 24, 16, 0), (420, 725, 44, 45, 0.4, 26.5, 14, 0), (434, 725, 82, 44.4, -2.8, 29, 14, 0), (442, 725, 90, 44.4, -2.8, 29, 14, 0), (500, 725, 90, 44, -2.8, 29, 14, 0), (556, 725, 90, 43.4, -2.8, 29, 14, 0), (566, 725, 80, 44, -2.8, 26.5, 14, 0), (578, 725, 44, 45, 0.8, 24, 13, 0), (590, 725, 14, 45, 4.4, 24, 13, 0), (600, 725, 11, 42, 6, 24, 13, 0)]
CUPC = Vector((0, 0, TZ+4.4))
def lens(f):
    p, e, D, v, L_, fs, ro = (float(spline(f, [(k[0], k[i]) for k in CAM])) for i in range(1, 8)); a, e = math.radians(p), math.radians(e); fw = Vector((math.sin(a), math.cos(a), 0)); up = fw*math.sin(e)+Vector((0, 0, 1))*math.cos(e); back_ = -fw*math.cos(e)+Vector((0, 0, 1))*math.sin(e); C = CUPC-Vector((0, 0, 4.4*smooth(ramp(e, .9, 1.5))))
    at_ = C+up*v; loc = C+back_*D+up*v*.0; return dict(loc=tuple(loc), at=tuple(at_), up=tuple(up), roll=ro, lens=L_, fstop=fs, focus=tuple(C+Vector((0, 0, 1.))))
def direction(f): return float(spline(f, [(k[0], k[1]) for k in CAM]))
def seen(f, x, y, half=34.):
    """Is a spot of the floor in the picture?"""
    k = lens(f)['loc']; a = math.degrees(math.atan2(x-k[0], y-k[1])); d = (a-direction(f)+180) % 360-180; return abs(d) < half+math.degrees(math.atan(130/max(130, math.hypot(x-k[0], y-k[1]))))
def mood(f):
    if f < 180: return DAY
    if f < 255: return blend(DAY, GOLDEN, smooth(ramp(f, 182, 246)))
    if f < 546: return blend(GOLDEN, NIGHT, smooth(ramp(f, 258, 312)))
    return blend(NIGHT, DAY, smooth(ramp(f, 548, 570)))
def door(f):
    t = T_(f)
    if t < 60: return 86*(1-smooth(ramp(t, 14, 39)))+1.2*ring(t, 40, 1., 1.6, 2.4)*(t >= 40)
    return 88*back(ramp(t, 372, 390), .6)
# ------------------------------------------------------------------ chairs of the conference
ROWS = [690-92*i for i in range(21)]; COLS = [s*(151+59*i) for s in (-1, 1) for i in range(12)]
def falls(y): return 60+39*((690-y)/1840.)**.62
def leaves(y): return 98+7*(y+1150)/1840.
def seats_(FR, TT):
    if min(TT) > 134: return
    if max(TT) < 60:
        from ten.onbreak.things import chair_mesh; me = chair_mesh(); [obj(me, FR, lambda f, x=x, y=y, i=i, j=j: T3(x+1.6*(hash1(i, j)-.5), y+3*(hash1(j, i)-.5), 0) @ Rz(5*(hash1(i, j+9)-.5))) for i, y in enumerate(ROWS) for j, x in enumerate(COLS)]; return
    from remember.hero import pose
    M3 = folding(); cache = {}
    def p_(q, tip, lean, hop): k = (round(q, 3), round(tip, 3), round(lean, 3), round(hop, 1)); cache[k] = cache.get(k) or pose(*k[:2], hop=k[3], lean=k[2]); return cache[k]
    for i, y in enumerate(ROWS):
        for j, x in enumerate(COLS):
            t0 = falls(y)+.0035*abs(x)+.9*hash1(i*31+j, 4); s0 = leaves(y)+1.2*hash1(i*17+j, 6); B, P = [], []
            for f, t in zip(FR, TT):
                d = max(0., t-s0); s = 6.2*d*d if d < 12 else 6.2*144+148.8*(d-12); Y = y-s
                if Y < Y0-60: B.append(None); P.append(None); continue
                q = smooth(ramp(t, t0-1, t0+5)); u = ramp(t, t0+1.5, t0+8); tip = in2(u)*1.+(-.10*abs(math.sin((t-t0-8)*.95))*math.exp(-(t-t0-8)/2.6) if t > t0+8 else 0); hop = 5*math.sin(math.pi*ramp(t, t0-2, t0+4)) if t < t0+4 else 0.
                B.append(T3(x+1.6*(hash1(i, j)-.5)+d*.8*(hash1(j, i+3)-.5), Y+3*(hash1(j, i)-.5), 2.2*(hash1(i+j, 3))*(t > t0+8)) @ Rz(5*(hash1(i, j+9)-.5)+d*.9*(hash1(i, j+5)-.5))); P.append(p_(q, max(0., tip), 0., hop))
            if all(b is None for b in B): continue
            D = {f: (b, p) for f, b, p in zip(FR, B, P)}
            for n in range(3): obj(M3[n], FR, lambda f, n=n, D=D: None if D[f][0] is None else D[f][0] @ D[f][1][n])
# ------------------------------------------------------------------ the tables of the dinner
class Tab: pass
def tables():
    L = []; add = lambda x, y, clap, lay, dress, near=False, way_=None: (lambda t: (t.__dict__.update(x=x, y=y, clap=clap, lay=lay, dress=dress, near=near, way=way_, k=len(L)), L.append(t)))(Tab())
    for p, c, l, d in ((36, 0, 215, 222), (108, 160, 202, 210), (180, 170, 180, 208), (252, 0, 192, 200), (324, 0, 203, 209)): add(*pol(p, 292), c, l, d, True)
    for p, c, l, d in ((18, 0, 210, 222), (54, 0, 210, 222), (90, 145, 205, 222), (126, 135, 205, 222), (162, 166, 174, 208), (198, 176, 185, 208), (234, 0, 189, 208), (270, 0, 197, 210), (306, 0, 202, 213), (342, 0, 205, 215)): add(*pol(p, 625), c, l, d)
    for x, y, c, l, d in ((690, 905, 0, 210, 222), (-690, 905, 0, 210, 222), (690, -930, 150, 205, 222), (-690, -930, 0, 186, 208), (245, -1010, 163, 175, 208), (-245, -1010, 171, 180, 208)): add(x, y, c, l, d)          # clap 0: it has come in behind our back
    return L
def rolling(tb):
    """The way of a table top: in from under the curtain on its edge, a curve, slower, it tips, wobbles, and lies. Returns fn(t) -> (matrix of the top, how far its legs are out) or None."""
    sx = 1 if tb.x > 0 else -1; x0 = tb.x*.55+sx*150 if abs(tb.x) > 60 else 260.; P = [(x0, Y0-120.), (x0+sx*60, Y0+260.)]
    if tb.y > 0: P.append((sx*(385 if abs(tb.x) < 420 else 700), -250.)); 
    if (tb.x, tb.y) == (0, 0): pass
    P.append((tb.x+(70*sx if tb.y > -100 else -60*sx), tb.y-150)); P.append((tb.x, tb.y))
    if tb.y < -900: P = [(x0, Y0-120.), (tb.x-120*sx, Y0+110), (tb.x, tb.y)]
    W = bez(*P, n=24)[:, :2]; S = np.r_[0, np.cumsum(np.linalg.norm(np.diff(W, axis=0), axis=1))]; L_ = S[-1]; R = 86.; wob = 13.; dur = 9+L_/125.; ta = tb.clap-wob; g = 1 if tb.k % 2 else -1
    def fn(t):
        if tb.clap == 0: return (T3(tb.x, tb.y, TZ-2.2) @ Rz(40*tb.k), 1.) if t > 158 else None
        if t < ta-dur: return None
        u = clamp((t-(ta-dur))/(dur+4.)); s = L_*(1-(1-u)**1.75); p, q = (np.array([np.interp(v, S, W[:, i]) for i in range(2)]) for v in (min(s, L_-1.5), min(s, L_-1.5)+1.5)); h = math.atan2(q[1]-p[1], q[0]-p[0]); pos = np.array([np.interp(s, S, W[:, i]) for i in range(2)])
        w = t-ta
        if w <= 0: al = 7*math.sin(s*.011+tb.k)*1.; pr = 0.
        else: v = clamp(w/wob); al = 90*(1-(1-v)**.62)*.93 if w < wob else 90-6.5*math.exp(-(w-wob)/2.4)*abs(math.cos((w-wob)*1.5)); al = al if w < wob else al; pr = 1.5*v+9.0*v**2.6 if w < wob else 10.5+1.9*(w-wob); al = al+(7*math.sin(L_*.011+tb.k))*(1-v)
        n_ = Vector((-math.sin(h+pr), math.cos(h+pr), 0))*g; a = math.radians(al); z_ = n_*math.cos(a)+Vector((0, 0, 1))*math.sin(a); lo = Vector((0, 0, -1)); lo = lo-z_*lo.dot(z_)
        if lo.length < 1e-4: lo = -n_
        lo.normalize(); y_ = z_.cross(lo); M = Matrix((lo, y_, z_)).transposed().to_4x4(); c = max(TZ-2.2, R*math.cos(a)+.4); spin = -g*s/R-pr
        return Matrix.Translation((pos[0], pos[1], c)) @ M @ Matrix.Rotation(spin, 4, 'Z'), smooth(ramp(al, 30, 74))
    return fn
def dinner_(FR, TT):
    if max(TT) < 102: return
    lo, hi = min(TT), max(TT); TM = top_(); RM, LM, IM = reeded(), legs4(), inlay(); lying = None; cm = cloth_mat(); tab = dict(zip(FR, TT)); see = lambda x, y: any(seen(f, x, y) for f in FR); mirrored = lambda y: False
    SM, LP = seat_mesh(), lamp_mesh(); PL, NP, FK, KN = plate_(14.), None, silver('fork'), silver('knife'); GL = None
    from ten.company.things import napkin_; NP = napkin_('#1F5BEA', 9.5, 15.); far = None
    for tb in tables():
        fn = rolling(tb); ph = tb.k*1.7
        if not see(tb.x, tb.y) and not (lo < tb.clap and tb.clap): continue
        if lo < tb.lay+8:                                                                    # bare: after that the cloth covers everything
            D = {f: fn(tab[f]) for f in FR}; obj(TM, FR, lambda f: D[f] and D[f][0]); obj(RM, FR, lambda f: D[f] and D[f][0]); obj(IM, FR, lambda f: D[f] and D[f][0]); obj(LM, FR, lambda f: D[f] and D[f][0] @ Matrix.Diagonal((1, 1, max(.03, D[f][1]), 1)))
        moving = lo < tb.lay+26 and hi > tb.lay-24 and any(seen(f, tb.x, tb.y) for f in FR if tb.lay-25 < tab[f] < tb.lay+26)
        if moving:
            S = [cloth_at(tab[f]-tb.lay, ph) for f in FR]; o = mesh_obj('cloth', S[0], CF, cm, True); len(FR) > 1 and shape_anim(o, FR, S); o.location = (tb.x, tb.y, TZ+.3); bake_vis(o, FR, [tab[f] > tb.lay-24.5 for f in FR])
        elif hi >= tb.lay:
            if lying is None: o = mesh_obj('cloth', cloth_at(60.), CF, cm, True); lying = link_out(o)
            obj(lying, FR, lambda f: T3(tb.x, tb.y, TZ+.3) @ Rz(tb.k*40.) if tab[f] >= tb.lay else None)
        # chairs, white and blue, tucked in one after the other
        a0 = math.degrees(math.atan2(-tb.y, -tb.x))
        if hi > tb.lay-2:
            for i in range(8):
                a = 45*i+22.5; dv = (a-a0+180) % 360-180
                if tb.near and abs(dv) < 70: continue                                        # an open side towards the cup
                c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); t1 = tb.lay+3+1.5*(((dv+180) % 360)/45)
                def ch(f):
                    t = tab[f]; u = ramp(t, t1-7, t1)
                    if u <= 0: return None
                    r = 112+230*(1-out3(u))-3.*math.sin((t-t1)*1.3)*math.exp(-(t-t1)/2.5)*(t > t1); return T3(tb.x+r*c, tb.y+r*s, 0) @ Rz(a+90)
                obj(SM, FR, ch)
        if hi < tb.dress-6: continue
        # the lamp, plates, napkins, glasses, silver
        top = TZ+.55; near = tb.k in (3, 4) or (tb.near and lo > 312)
        def lamp(f):
            t = tab[f]; u = ramp(t, tb.dress-6, tb.dress); return None if u <= 0 else T3(tb.x, tb.y, top+70*(1-in2(u)*1.)*(1-u)+2.*abs(math.sin((t-tb.dress)*1.2))*math.exp(-(t-tb.dress)/2.)*(t > tb.dress)) @ Rz(300*(1-out3(u)))
        obj(LP, FR, lamp)
        if tb.near and GL is None: GL = coupe()
        if far is None:
            wh = principled('v-china2', '#FBFBFA', rough=.12, spec=.5); gm = principled('v-glass2', '#DCE6F5', rough=.05, spec=.8, metal=.6); bl = principled('v-nap2', '#1F5BEA', rough=.8); q = []
            for i in range(8):
                a = math.radians(45*i+22.5); c, s = math.cos(a), math.sin(a); e = lambda r, z, da=0.: (r*math.cos(a+da), r*math.sin(a+da), z); q += [(*tube_part(e(63, .1), e(63, .9), 9., 28, 13.8), 0), (*tube_part(e(63, .9), e(63, .7), 13.8, 28, .1), 0), (*tube_part(e(63, .9), e(63, 13), 4.6, 12, .4), 2)]; q += [(*tube_part(e(43, .1, d_), e(43, .5, d_), 3.2, 16), 1) for d_ in (-.16, .16)]+[(*tube_part(e(43, .5, d_), e(43, 9, d_), .35, 8), 1) for d_ in (-.16, .16)]+[(*tube_part(e(43, 9, d_), e(43, 18, d_), 1.2, 16, 3.6), 1) for d_ in (-.16, .16)]
            far = link_out(merged('far', q, [wh, gm, bl]))
        if not near: obj(far, FR, lambda f: T3(tb.x, tb.y, top) if tab[f] >= tb.dress else None); continue
        for i in range(8):
            a = 45*i+22.5; dv = (a-a0+180) % 360; t1 = tb.dress+1.7*i; r_ = 65.; R0 = T3(tb.x, tb.y, top) @ Rz(a)
            def fly(f, t1=t1, R0=R0, i=i):
                t = tab[f]; u = ramp(t, t1-8, t1); return None if u <= 0 else R0 @ T3(r_+210*(1-out3(u)), 60*(1-u)**2, 34*(1-smooth(u*1.15))+.9*abs(math.sin((t-t1)*1.5))*math.exp(-(t-t1)/1.6)*(t > t1)) @ Rx(-14*(1-u)) @ Rz(500*(1-out3(u)))
            obj(PL, FR, fly); obj(NP, FR, lambda f, t1=t1, R0=R0: (lambda u: None if u <= 0 else R0 @ T3(r_, 0, 1.0+60*(1-in2(u))) @ Rz(90))(ramp(tab[f], t1-1, t1+5)))
            for d_, me, t2 in ((-18.5, FK, t1+1), (18.5, KN, t1+2)): obj(me, FR, lambda f, d_=d_, t2=t2, R0=R0: (lambda u: None if u <= 0 else R0 @ T3(r_+120*(1-out3(u)), -d_, .1) @ Rz(90))(ramp(tab[f], t2-6, t2)))
            for d_ in (-9., 9.):
                t3 = t1+3+(d_ > 0); g = lambda f, d_=d_, t3=t3, R0=R0: (lambda u, t: None if u <= 0 else R0 @ T3(43, d_, 55*(1-in2(u))+1.6*abs(math.sin((t-t3)*1.3))*math.exp(-(t-t3)/1.8)*(t > t3)))(ramp(tab[f], t3-5, t3), tab[f]); [obj(m, FR, g) for m in GL]
# ------------------------------------------------------------------ the stage
SCR = None
def turn(t): return 180*back(quint(ramp(t, 226, 246)), .0)+1.6*ring(t, 246, 1., 1.3, 2.6)*(t >= 246)
def stage_(FR, TT):
    global SCR; tab = dict(zip(FR, TT)); wt, ed = coat('a-deck', '#F4F6FB', .20, .03, spec=.5), principled('v-skirt', '#173FBE', rough=.55, spec=.3); boxes([(-345, 345, 790, Y1, 0, STZ-5)], ed, 'skirt'); boxes([(-350, 350, 785, Y1, STZ-5, STZ)], wt, 'deck')
    for i in range(2): boxes([(-90, 90, 785-34*(i+1), 785-34*i, 0, 30-15*i)], wt, 'step')
    r = empty('turntable'); turned_('disc', [(0, .6), (322, .6), (323, .2), (323, 0)], coat('v-disc', '#E6ECFA', .16, .03, spec=.5), 160, r); bake(r, FR, [T3(0, SY, STZ) @ Rz(turn(tab[f])) for f in FR])
    dk = principled('a-tileback', '#10184E', rough=.5, spec=.4); eg = alu('a-edge', '#D3D8E2', .28, 0, .4); z0 = SZ-STZ; rbox('scr', SW+8, 12, SH+8, 1.5, eg, 3, (0, 0, z0+SH/2), r); [boxes([(x-5, x+5, -5, 5, 0, z0)], eg, 'leg', r) for x in (-210, 210)]; mA, pA = led('v-led0'); mB, pB = led('v-led1')
    for s, m in ((-1, mA), (1, mB)): y = s*6.4; X = [(-SW/2, 0), (SW/2, 0), (SW/2, SH), (-SW/2, SH)]; X = X if s < 0 else [(-x, z) for x, z in X]; o = mesh_obj('led', [(x, y, z0+z) for x, z in X], [(0, 1, 2, 3)], m, False, r); uvs(o, np.array([(0, 0), (1, 0), (1, 1), (0, 1)])); o.visible_diffuse = False
    pA(screen_img(0)); wipe = lambda t: smooth(ramp(t, 243, 254)); last = [None]
    def each(f):
        u = wipe(T_(f)); 
        if u != last[0]: pB(screen_img(1, u)); last[0] = u
    each(FR[0]); a = area('scrl', (0, SY-40, SZ+SH/2), (0, 0, 60), SW*.9, 5.5e6, '#8FB2FF', SH*.9, 120); a.visible_glossy = False
    wn, cr, bl = walnut('v-walnut', '#7A4A2A', '#3B1F10', 2), chrome(), ink_blue('v-blue', '#1C55EE', .3, .6)
    # morning side: a lectern, three chairs, a low table
    l = empty('lectern', (-225, -150, 0), r); rbox('body', 46, 30, 104, 1.5, wn, 4, (0, 0, 52), l); t = rbox('top', 56, 42, 4, 1.5, wn, 4, (0, 2, 109), l); t.rotation_euler = (math.radians(14), 0, 0); rbox('plate', 30, 1, 16, .4, coat('v-wh', '#F4F6FB', .3), 3, (0, -15.4, 74), l); tube('neck', bez((14, 0, 110), (14, 2, 128), (12, 8, 140), (6, 14, 143), n=10), .5, cr, 12, 4, l); ball('mic', 2.2, dk, (5, 15, 143), 20, l)
    SM = seat_mesh(); [obj(SM, [FR[0]], lambda f, x=x: T3(x, -165, .6) @ Rz(180+a_), r) for x, a_ in ((40, 12), (130, 0), (220, -12))]; turned_('low', [(0, 0), (16, 0), (16, 1), (1.6, 1.6), (1.6, 40), (30, 40), (30, 42), (0, 42)], wn, 48, r, (130, -225, .6))
    # evening side: one microphone, a small forest of lamps
    g = globe_kit(); br = brass('v-brass', '#E8B65C', .16); tube('stand', [(0, 190, 2), (0, 190, 146)], 1.1, cr, 16, 4, r); turned_('foot', [(0, .6), (15, .6), (15, 2), (2, 3.4), (0, 3.4)], cr, 48, r, (0, 190, 0)); ball('mic2', 3.4, cr, (0, 192, 152), 28, r)
    for x, y, h, q in ((-250, 95, 150, 17), (-195, 140, 92, 22), (-285, 60, 60, 15), (250, 95, 128, 20), (200, 145, 70, 16), (285, 55, 175, 14)): tube('rod', [(x, y, 2), (x, y, h)], 1.2, br, 14, 3, r); turned_('foot', [(0, .6), (15, .6), (15, 1.6), (0, 2.2)], br, 40, r, (x, y, 0)); ball('globe', q, g, (x, y, h+q), 40, r)
    return each
# ------------------------------------------------------------------ chandeliers
CH = ((0, 660, 405, 252), (475, 330, 335, 262), (475, -330, 345, 270), (0, -690, 380, 274), (-475, -330, 345, 278), (-475, 330, 335, 280))
def chandeliers_(FR, TT):
    if max(TT) < 226: return
    tab = dict(zip(FR, TT)); me = chandelier_mesh(); br = brass('v-brass', '#E8B65C', .16)
    for x, y, h, t0 in CH:
        z = lambda f: mix(HZ+90, h, 1-(1-ramp(tab[f], t0-22, t0))**2.0*1.)+9*ring(tab[f], t0, 1., .75, 6.)*0+(-10*math.sin((tab[f]-t0)*.55)*math.exp(-(tab[f]-t0)/7.) if tab[f] > t0 else 0.); o = obj(me, FR, lambda f: T3(x, y, z(f)) @ Rz(40*(1-smooth(ramp(tab[f], t0-22, t0+16)))) if tab[f] > t0-22 else None)
        rod = link_out(tube('cable', [(0, 0, 128), (0, 0, 900)], .9, br, 10, 2)); obj(rod, FR, lambda f: T3(x, y, z(f)) if tab[f] > t0-22 else None)
        a = area('ch', (x, y, h-20), (x, y, 0), 190, 1., '#FFDDA6', None, 170); a.data.shape = 'DISK'; a.visible_glossy = False; bake_value(a.data, 'energy', FR, [1.+3.4e6*smooth(ramp(tab[f], t0-12, t0+6)) for f in FR]); bake(a, FR, [T3(x, y, min(z(f), HZ-60)-22) for f in FR])
# ------------------------------------------------------------------ the small blue table, the cup, fork and knife, the mark
K_T = Matrix.Rotation(math.radians(-PSI0), 4, 'Z'); HANG = -32.                                # the table's own space: +y away from the last lens; where the handle points
def lift_(f):
    """How the cup leaves (and how the new one comes): place and tilt, in the table's space. None while it is out of the picture."""
    if f < 500: u = ramp(f, 412, 430)
    else: u = 1-ramp(f, 558, 580)
    if u <= 0: return Matrix.Identity(4)
    if u >= 1: return None
    e = in2(u); return T3(38*e, -17*e, 26*u**1.25) @ Rz(-14*u) @ Ry(0)
MW = 18.; KW = MW/LOGO['width']; Lp = lambda x, y: ((x-LOGO['width']/2)*KW, -(y-LOGO['height']/2)*KW)
CLX = lambda f: mix(-52., 62., smooth(ramp(f, 550, 571)))                                    # the middle of the cloth that wipes
def fork_way(f):
    """Fork at the left of the cup: slides in at 205, comes to rest crooked, puts itself right at 360."""
    u = ramp(f, 197, 206); a = 27+9*math.exp(-(f-206)/2.)*math.sin((f-206)*1.2)*(f > 206) if f < 344 else 27*(1-back(ramp(f, 354, 361), 2.2))+1.6*math.sin((f-344)*2.2)*ramp(f, 344, 354)*(f < 354)
    x = -12.1+.6*(1 if f < 350 else 1-back(ramp(f, 354, 361), 2.2)); push = max(0., CLX(f)+11-x) if f > 545 else 0.; return T3(x-60*(1-out3(u))+push, .3, 0) @ Rz(a-25*(1-u)+push*.5)
def knife_way(f): u = ramp(f, 203, 211); push = max(0., CLX(f)+11-12.1) if f > 545 else 0.; return T3(12.1+60*(1-out3(u))+push, 0, 0) @ Rz(30*(1-u)-push*.4+1.5*math.exp(-(f-211)/2.)*math.sin((f-211)*1.4)*(f > 211))
def milk(FR):
    """Coffee with much milk, wet. It is gone where the cloth has passed."""
    m = coat('v-milk', '#FFFFFF', .12, .02, spec=.5); nt = m.node_tree; b = nodes_(m); N, K = nt.nodes.new, nt.links.new; b.inputs['Emission Color'].default_value = (.86, .93, 1., 1); b.inputs['Emission Strength'].default_value = .42
    if max(FR) < 548: return m
    o = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); src = o.inputs['Surface'].links[0].from_socket; g = N('ShaderNodeNewGeometry'); s = N('ShaderNodeSeparateXYZ'); K(g.outputs['Position'], s.inputs[0]); v = N('ShaderNodeValue'); bake_value(nt, v.outputs[0].path_from_id('default_value'), FR, [CLX(f) if f > 548 else -99. for f in FR]); c, s_ = math.cos(math.radians(PSI0)), math.sin(math.radians(PSI0))
    def M(op, a, b_): q = N('ShaderNodeMath'); q.operation = op; [K(x, q.inputs[i]) if hasattr(x, 'links') else setattr(q.inputs[i], 'default_value', x) for i, x in enumerate((a, b_))]; return q.outputs[0]
    x = M('SUBTRACT', M('MULTIPLY', s.outputs[0], c), M('MULTIPLY', s.outputs[1], s_)); t, mx = N('ShaderNodeBsdfTransparent'), N('ShaderNodeMixShader'); K(M('GREATER_THAN', x, v.outputs[0]), mx.inputs[0]); K(t.outputs[0], mx.inputs[1]); K(src, mx.inputs[2]); K(mx.outputs[0], o.inputs['Surface']); return m
def nodes_(m): return next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
RR = 2.15*KC
@functools.lru_cache(1)
def ways_(ids):
    """For every stroke: its piece of the ring, the way over the table, the stroke. Who gets which piece, and from which end a stroke is written, is chosen so that the ways bend as little as possible."""
    from scipy.optimize import linear_sum_assignment
    n = len(ids); best = None
    def way(a0, sg, st, m):
        a1 = a0+sg*(2*math.pi/n-.06); ar = np.array([(RR*math.cos(a), RR*math.sin(a)) for a in np.linspace(a0, a1, 30)]); tan = sg*np.array([-math.sin(a1), math.cos(a1)]); d0 = st[1]-st[0]; d0 = d0/np.linalg.norm(d0); p0, p3 = ar[-1], st[0]; k = np.linalg.norm(p3-p0)*m+.6; u = np.linspace(0, 1, 60)[:, None]; bz = (1-u)**3*p0+3*(1-u)**2*u*(p0+tan*k)+3*(1-u)*u*u*(p3-d0*k)+u**3*p3; d = np.diff(bz, axis=0); l = np.linalg.norm(d, axis=1)+1e-9; t = np.unwrap(np.arctan2(d[:, 1], d[:, 0])); c = np.abs(np.diff(t))/((l[1:]+l[:-1])/2); q = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([ar, bz[1:-1], st]), axis=0), axis=1))]
        return float((c**2*(l[1:]+l[:-1])/2).sum())+.12*l.sum()+(40. if c.max() > 1.6 else 0.)+30.*max(0., float(np.abs(bz[:, 0]).max())-10.), (np.vstack([ar, bz[1:-1], st]), q[29], q[88], q[-1])
    for sg in (-1, 1):
        for ph in np.arange(0, 72, 12):
            W = [[min((way(math.radians(ph)+2*math.pi*j/n, sg, st, m) for st in (S, S[::-1]) for m in (.35, .55, .8, 1.1)), key=lambda w: w[0]) for j in range(n)] for S in (np.array([Lp(*p) for p in stroke(i)['pts']]) for i in ids)]; C = np.array([[w[0] for w in r] for r in W]); i, j = linear_sum_assignment(C); c = C[i, j].sum()
            if best is None or c < best[0]: best = (c, [W[a][b][1] for a, b in zip(i, j)])
    return best[1]
def mark_(FR, top):
    """The ring under the cup breaks into five pieces; each runs off and writes one stroke. Three drops follow."""
    if max(FR) < 408 or min(FR) > 574: return
    ml = milk(FR); r1 = LOGO['w']/2*KW; ids = [('P', 0.), ('h-stem', 3.), ('h-arch', 5.), ('E-top', 4.), ('E-bowl', 7.)]
    for (id_, dl), (P2, La, Lb, Le) in zip(ids, ways_(tuple(i for i, _ in ids))):
        P = np.c_[P2, np.zeros(len(P2))]
        h = lambda f, dl=dl, La=La, Le=Le: mix(La, Le, smooth(ramp(f, 420+dl*.6, 437+dl*.5))); tl = lambda f, dl=dl, Lb=Lb: Lb*smooth(ramp(f, 424+dl*.6, 440+dl*.5)); wd = lambda s_, La=La, Lb=Lb: .20+(r1-.20)*np.clip((np.asarray(s_)-La)/(Lb-La), 0, 1)**1.5
        L_ = Line('ink-'+id_, P, wd, ml, FR, h, tl, flat=.42, seg=18, step=.22, parent=top); bake_vis(L_.o, FR, [f >= 408 for f in FR])
    for d, t0 in zip(LOGO['dots'], (444, 447, 450)):
        x, y = Lp(d['x'], d['y']); R = LOGO['rd']*KW; o = turned_('drop', [(0, .42*R)]+[(R*math.sin(t), .42*R*math.cos(t)) for t in np.linspace(.1, math.pi/2, 12)], ml, 48, top); bake(o, FR, [T3(x, y, 0) @ Matrix.Scale(max(1e-3, back(ramp(f, t0, t0+5), 2.6)), 4) for f in FR]); bake_vis(o, FR, [f > t0 for f in FR])
    e = empty('mk', (0, 0, 0), top); WHERE.update(mid=(e, (0, 0, 0)), left=(e, (-MW/2, 0, 0)), low=(e, (0, -LOGO['height']/2*KW, 0)), top=(e, (0, LOGO['height']/2*KW, 0)), right=(e, (MW/2, 0, 0)))
def hand_(FR, cupfn, top):
    """A right hand in a blue jacket takes the cup by its ear."""
    if max(FR) < 396 or (min(FR) > 436 and max(FR) < 556) : return
    H = Matrix.Scale(KC, 4); g = lambda x, y, z: np.array([x*KC, y*KC, z*KC]); goals = dict(thumb=(g(5.62, -.36, 4.55), (.15, 1, -.1)), index=(g(5.55, .36, 4.35), (.1, -1, 0)), middle=(g(5.5, .42, 3.05), (0, -.8, .5))); nat = dict(thumb=(20, 8, 18, 14), index=(0, 42, 44, 22), middle=(0, 50, 50, 26), ring=(0, 60, 58, 30), pinky=(2, 64, 58, 30)); pose, M0 = HD.grip(goals, HD.way((-.82, .42, -.30), (.25, -.35, .88), g(14., -4.4, 8.6)), nat, keep=(.03, .5)); op = HD.mixp(pose, dict(thumb=(2, 0, 8, 6), index=(2, 16, 22, 12), middle=(0, 22, 26, 14)), .6); G = Rz(HANG)
    away = lambda f: 1-out3(ramp(f, 398, 410)) if f < 500 else in2(ramp(f, 582, 593)); cl = lambda f: smooth(ramp(f, 405, 411)) if f < 500 else 1-smooth(ramp(f, 580, 584))
    def mt(f):
        c = cupfn(f); c = c if c is not None else Matrix.Identity(4) @ T3(60, -60, 60); a = away(f); return c @ G @ T3(20*a, -5*a, 7*math.sin(math.pi*min(1, a*1.1))*.6-1*a) @ M0
    h = HD.Hand('guest', FR, lambda f: HD.mixp(op, pose, cl(f)), mt, look=('#8E6650', '#BB937D', '#6B4B3B')); h.root.parent = top; HD.sleeve('cuff', HD.cotton('v-shirt', '#FBFCFF', '#E4EAF8', 1.), (3.35, 2.75), (4.0, 3.5), L=16., y0=-.6, parent=h.root, hem=.3); HD.sleeve('sleeve', HD.cotton('v-jacket', '#1A2FA0', '#122270', .8, .85), (4.1, 3.6), (6.0, 5.6), L=46., y0=-2.4, seed=5, parent=h.root, hem=.45); bake_vis_all(h.root, FR, [(398 <= f < 431) or (558 < f < 594) for f in FR])
def bake_vis_all(r, FR, v):
    for o in r.children_recursive: bake_vis(o, FR, v)
def wiper(FR, top):
    """A folded blue cloth goes over the table and takes everything with it."""
    if max(FR) < 549 or min(FR) > 573: return
    m = linen('v-wipe', '#F7F9FF', '#DDE6FA', weave_=2.2, wrinkle=1.2); n, k = 60, 90; u, v = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, k), indexing='ij'); X = u*12*(1+.03*np.sin(v*7)); Y = v*24*(1+.02*np.sin(u*5+1)); e = 1-np.maximum(np.abs(u)**14, np.abs(v)**22); Z = 1.5*np.clip(e, 0, 1)**.35+.35*np.sin(X*.35+.8*np.sin(Y*.22))*np.clip(e, 0, 1)+.22*np.sin(Y*.45+X*.2); Z = np.maximum(Z, .06); o = mesh_obj('wiper', np.stack([X, Y, Z], -1).reshape(-1, 3), [(i*k+j, (i+1)*k+j, (i+1)*k+j+1, i*k+j+1) for i in range(n-1) for j in range(k-1)], [m, principled('v-hem', '#1C55EE', rough=.8, spec=.15, sheen=.3)], True, top); mi = [int(5 < min(j, k-2-j) < 9 or 5 < min(i, n-2-i) < 9) for i in range(n-1) for j in range(k-1)]; o.data.polygons.foreach_set('material_index', mi); bake(o, FR, [T3(CLX(f), 3*math.sin(f*.3), 0) @ Rz(6*math.sin(f*.22)-4) for f in FR])
def table_(FR):
    top = empty('table', (0, 0, TZ)); top.matrix_world = T3(0, 0, TZ) @ K_T; bl = coat('v-top', '#1C55EE', .20, .02, spec=.5); st = chrome(); turned_('plate', [(0, -2.4), (31, -2.4), (33.3, -1.9), (34, -1.1), (33.8, -.4), (33.2, 0), (0, 0)], bl, 200, top); turned_('post', [(3.2, -TZ+2), (3.2, -2.4)], st, 48, top); turned_('foot', [(0, -TZ), (25, -TZ), (25, -TZ+.8), (4, -TZ+2.6), (0, -TZ+2.6)], st, 96, top)
    c = empty('cuproot', (0, 0, 0), top); L_ = {f: lift_(f) for f in FR}; last = None; C = []
    for f in FR: last = L_[f] if L_[f] is not None else last or Matrix.Identity(4); C.append(last)
    bake(c, FR, C); ob = link(bpy.data.objects.new('cup', cup_mesh(level=5.25, seg=128)), c); ob.matrix_basis = Rz(HANG) @ Matrix.Scale(KC, 4); bake_vis(ob, FR, [L_[f] is not None for f in FR])
    s = steam(FR, (0, 0, 6.4), 19., 3, 4, .75, lambda f: (1-ramp(f, 408, 414)) if f < 500 else smooth(ramp(f, 576, 590)), 6.); s.parent = top
    for me, w in ((silver('fork'), fork_way), (silver('knife'), knife_way)):
        o = obj(me, FR, lambda f: w(f) if 197 < f < 573 else None, top)
        if o: o.modifiers.new('s', 'SUBSURF').render_levels = 2
    for x, y, q in ((-150, 60, 5.), (120, -120, 2.2)): c_ = window_card((x, y, TZ+95), (0, 0, TZ), 90, 120, q, '#FFF3DC'); bake_vis(c_, FR, [426 < f < 560 for f in FR])          # bright windows for the silver, only while the lens looks straight down
    k_ = area('fill', (0, 0, 0), (0, 0, 1), 42, 1.5e4, '#F2F6FF'); k_.visible_glossy = False; bake(k_, FR, [(lambda k: Matrix.LocRotScale(Vector(k['loc'])+Vector(k['up'])*30, (CUPC-Vector(k['loc'])-Vector(k['up'])*30).to_track_quat('-Z', 'Y'), Vector((1, 1, 1))))(lens(f)) for f in FR]); bake_value(k_.data, 'energy', FR, [1.5e4*(1-.7*smooth(ramp(f, 420, 440))*(1-smooth(ramp(f, 560, 576)))) for f in FR])          # a soft light goes with the lens, so the cup never turns grey
    mark_(FR, top); hand_(FR, lambda f: L_.get(f, lift_(f)), top); wiper(FR, top); return top
def build(F):
    FR = list(F); TT = [T_(f) for f in FR]; cam = begin(24); cam.data.clip_start = 2.; Q = [mood(f) for f in FR]; light(FR, Q); shell(FR, Q, door); hall_ = not (min(FR) > SHOWN[0] and max(FR) < SHOWN[1]); each = None; table_(FR)
    push = lambda f, x: sum(a*math.exp(-((T_(f)-t)/w)**2) for t, w, a in ((111, 9, 46), (129, 12, 34)))*(.7+.3*math.sin(x*.013+T_(f)*.5)); curtain(FR, push)
    if hall_:
        each = stage_(FR, TT); chandeliers_(FR, TT)
        if min(TT) < 552: seats_(FR, TT); max(TT) < 440 and dinner_(FR, TT)
    for x_, k_ in ((-1, 1.), (1, .8)): q_ = area('wash', (x_*330, 0, 600), (x_*900, 0, 160), 1500, 1., '#EAF1FF', 160); q_.visible_glossy = q_.visible_camera = False; bake_value(q_.data, 'energy', FR, [k_*5.5e6*q['wash'] for q in Q])          # the long walls get their light from inside too
    q_ = area('follow', (0, 0, 0), (0, 0, 1), 200, 1., '#F6F8FF', 130, 100); q_.visible_glossy = q_.visible_camera = False; bake_value(q_.data, 'energy', FR, [1.+1.5e6*smooth(ramp(f, 104, 122))*(1-smooth(ramp(f, 196, 232))) for f in FR]); bake(q_, FR, [(lambda a: Matrix.LocRotScale(Vector((-150*math.sin(a), -150*math.cos(a), 330)), Vector((math.sin(a), math.cos(a), -.16)).to_track_quat('-Z', 'Y'), Vector((1, 1, 1))))(math.radians(direction(f))) for f in FR])          # light from behind us on what comes rolling and falling, above the cup
    g_, lv = gobo(dict(dir=tuple(sun_dir(211., 19.))), (2, 2, TZ), 95, (2, 3), (29., 32.), 1.7, 30, 11, 40, (14.5, 2), 0)          # the crossbar of a window and a branch: their shadow lies on the table and wanders with the sun
    Cam(cam, lens, FR); return each, lambda f: dict(bloom=.12, thr=1.1, vig=.13, contrast=1.08, sat=1.03)

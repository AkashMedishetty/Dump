"""The whole film is one set and one take: the hall after a party. 0-60 the last napkin falls. 60-300 everything leaves in the right order, past the lens, which moves backwards. 300-400 the bare room in the moonlight. 400-460 a forgotten sticker, and the door. 460-600 the mark, then the door opens on the full hall again.
Along y the lens looks to the stage at 1960; behind it, at -1700, is the big door."""
from ten.strike.things import *
BOUNCES = (4, 2); TREE = True
YW, ZW, NX, NZ = 1960., 76., 16, 14; YS_ = 1560.                                                # wall of light: its place, foot and size in tiles; edge of the stage
DOOR, DW, DH = -1700., 660., 800.; HERO = (-128., 1052.); LANES = (300., 470., 660., 800.)
ROWY = (1052., 700., 350., 0., -350.); COLX = (-455., -212., 212., 455.); QT = (105., 135., 165., 210., 240.)          # tables; the beat on which each row is cleared
BARS = ((1330., 120.), (770., 165.), (210., 210.), (-350., 255.)); BZ = 850.                  # truss: where, and when it has come down
def T_(f): return f if f < 541 else f-600.                                                    # behind the closed door the party stands again
def lens(f):
    """Where the lens is, all through the film."""
    K = [(-34, (0, -2300, 170), (0, 0, 190), 0., 30, 8., (0, 900, 100)), (-22, (-10, -1700, 165), (0, 600, 185), 2., 26, 8., (0, 900, 100)), (-12, (-60, 60, 150), (-60, 1500, 190), -2., 26, 7., HERO+(80,)), (-4, (-100, 872, 104), (-62, 1500, 205), 0., 27, 5.6, (HERO[0], 1010, 84)),
         (0, (-101, 905, 100), (-60, 1500, 200), 0., 28, 5.6, (HERO[0], 1010, 84)), (17, (-94, 880, 92), (-80, 1200, 104), 1., 28, 5.6, (-104, 962, 60)), (38, (-66, 780, 66), (-84, 1000, 32), 2., 28, 6.3, (-90, 924, 4)), (58, (-50, 752, 66), (-78, 1000, 36), .5, 28, 7., (-90, 924, 4)),
         (82, (-8, 640, 122), (0, 1500, 170), -1., 24, 11., (0, 1300, 100)), (120, (14, 340, 132), (0, 1400, 112), 1., 23, 11., (0, 900, 80)), (180, (-14, -205, 126), (0, 1000, 104), -1., 23, 11., (0, 400, 80)), (240, (10, -750, 128), (0, 500, 102), 1., 23, 11., (0, -200, 80)), (300, (0, -1180, 118), (0, 200, 112), 0., 24, 11., (0, -500, 60)),
         (318, (0, -1245, 116), (0, 100, 40), 0., 24, 11., (0, -900, 30)), (345, (0, -1325, 104), (0, 200, 104), 0., 24, 11., (0, -800, 40)), (386, (-8, -1418, 66), (0, 100, 104), 0., 25, 9., (0, -1290, 20)), (404, (-12, -1452, 23), (6, -1250, -10), -1., 28, 10., (0, -1370, 3)), (417, (-6, -1462, 22), (16, -1250, 2), -2., 28, 10., (0, -1375, 8)), (426, (0, -1580, 38), (0, -1200, 26), -1., 27, 9., (0, -1420, 8)), (436, (-70, -1880, 74), (-90, -1300, 64), 1., 27, 9., (-160, -1620, 8)), (447, (-20, -2290, 160), (-20, -1000, 176), 0., 29, 9., (0, -1745, 120)), (462, (0, -2420, 205), (0, -1745, 236), 0., 32, 11., (0, -1745, 230)), (560, (0, -2360, 214), (0, -1745, 236), 0., 32, 11., (0, -1745, 230))]
    if f >= 562:                                                                              # and in again, fast
        t = f-600.; k = path_cam([(-40, (0, -2358, 214), (0, -1745, 236), 0., 32, 11., (0, -1745, 230)), (-33, (0, -2310, 206), (0, -1000, 226), 0., 31, 10., (0, -1000, 180))]+K[1:6])(t); return k
    return path_cam(K[4:])(f)
# ------------------------------------------------------------------ light
PARTY = dict(DUSK, sky=.20, win=1.15, winhex='#1C55EE', skyhex='#3F74FF', sun=.0, air=0.); WORK = dict(PARTY, az=189., el=37., sun=5.5, sunhex='#D6E2FF', sky=.20, skyhex='#86A9FF', win=1.25, winhex='#2A62F0', air=.0); MOON = dict(WORK, sun=8.5, sunhex='#D3E2FF', sky=.085, skyhex='#4F80F5', win=1.35, winhex='#8FB4FF')
PARTY.update(az=189., el=37., sunhex='#C9DAFF')
def mood(f):
    t = T_(f)
    if t < 60: return PARTY
    return blend(PARTY, WORK, smooth(ramp(t, 62, 92))) if t < 340 else blend(WORK, MOON, smooth(ramp(t, 345, 398)))
OFF = (345., 360., 375., 390.)                                                                # the work lamps, row by row from the stage to the door
def build(F):
    FR = list(F); lo, hi = T_(min(FR)), T_(max(FR)); lo, hi = min(lo, hi), max(lo, hi); cam = begin(24); cam.data.clip_start = .4; full = lo < 60; H = hall(F, mood, back=True, shafts=False); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.startswith('rear')]; shut = lambda f: slide(f) < 2.
    wl = plaster('a-wall', '#EEF2FA', '#E3E9F5'); B = [(-HX, -DW/2, DOOR-40, DOOR, 0, HZ), (DW/2, HX, DOOR-40, DOOR, 0, HZ), (-DW/2, DW/2, DOOR-40, DOOR, DH, HZ), (-DW/2-6, -DW/2, DOOR-44, DOOR+2, 0, DH), (DW/2, DW/2+6, DOOR-44, DOOR+2, 0, DH)]; ghost(boxes(B, wl, 'front')); mesh_obj('yard', [(-3000, -5200, -.4), (3000, -5200, -.4), (3000, DOOR, -.4), (-3000, DOOR, -.4)], [(0, 1, 2, 3)], principled('b-yard', '#2A5BE0', rough=.55, spec=.3), False)
    door_(FR); lamps_(FR, lo, hi)
    if lo < 330: party_(FR, lo, hi)
    if hi > 285 or min(FR) > 440: bare_(FR, max(FR[0], 0) if FR[0] > 300 else lo, FR[-1])
    Cam(cam, lens, FR); each = WALL_.each if WALL_ and lo < 100 else None
    def gr(f): t = T_(f); return dict(bloom=.11+.05*(1-ramp(t, 60, 90)), thr=1.05, vig=.14, contrast=1.09, sat=1.04, clean=1., ev=.10*(1-ramp(t, 60, 100))-.10*smooth(ramp(t, 360, 400)))
    return each, gr
WALL_ = None
# ------------------------------------------------------------------ the door
def slide(f):
    """How far the door stands open, cm."""
    a = DW+16.
    if f < 300: return a
    if f < 556: return a*(1-in2(ramp(f, 444, 459.4))) if f > 440 else a
    return a*in2(ramp(f, 561, 574))
WHERE = {}
def leak(k=.17):
    """The lattice lets a little light through everywhere, so the shadow of a branch lies on the whole door."""
    m = bpy.data.materials.new('b-lattice'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); t, o = nt.nodes.new('ShaderNodeBsdfTransparent'), nt.nodes.new('ShaderNodeOutputMaterial'); t.inputs[0].default_value = (k, k*1.05, k*1.2, 1); nt.links.new(t.outputs[0], o.inputs[0]); return m
def door_(FR):
    e = empty('mk', tuple(MC)); WHERE.update(mid=(e, (0, 0, 0)), left=(e, (-MW/2, 0, 0)), top=(e, (0, 0, MW*LOGO['height']/LOGO['width']/2)), low=(e, (0, 0, -MW*LOGO['height']/LOGO['width']/2)))
    y = DOOR-46.; wh = coat('b-door', '#F4F6FB', .42, .05, spec=.35); st = alu('b-rail', '#C6CEDC', .3, 0, .4); r = empty('door'); X = DW/2+20
    rbox('leaf', 2*X, 7., DH+30, .8, wh, 4, (0, 0, DH/2+14), r); g = principled('b-groove', '#B9C6E4', rough=.6)
    for x in (-X*.5, 0, X*.5): rbox('joint', .7, .5, DH+26, .2, g, 2, (x, -3.6, DH/2+14), r)
    tube('pull', [(X-26, -9, 82), (X-26, -9, 142)], 1.7, chrome(), 24, 6, r); [tube('pin', [(X-26, -9, z), (X-26, -3, z)], 1.1, chrome(), 16, 4, r) for z in (90, 134)]; rbox('rail', 2*DW+260, 5, 14, .8, st, 3, (-DW/2, y+1, DH+34))
    bake(r, FR, [T3(-slide(f), y, 0) for f in FR])
    if max(FR) < 452: return
    # the moon of the yard: through a lattice that is the mark
    on = lambda f: smooth(ramp(f, 459.5, 468))*(1-smooth(ramp(f, 557, 564))); s = sun('yard', (.12, .84, -.30), 1., '#E9F0FF', .25); s.visible_glossy = False; bake_value(s.data, 'energy', FR, [7.2*on(f) for f in FR]); d = Vector((.12, .84, -.30)).normalized(); fi = area('yardfill', (-500, -3300, 900), (0, y, 260), 900, 1., '#5E90FF'); fi.visible_glossy = False; bake_value(fi.data, 'energy', FR, [1.+2.6e7*smooth(ramp(f, 432, 456))*(1-smooth(ramp(f, 566, 580))) for f in FR]); C = MC; dist = 430.; W = MW
    L_ = mark_loops(W); sx = [(p[:, 0], p[:, 1]) for p in L_]; bg = 3000.; o = cut_sheet('lattice', [(-bg, -bg), (bg, -bg), (bg, bg), (-bg, bg)], [p[::-1] if sum(p[i][0]*p[(i+1) % len(p)][1]-p[(i+1) % len(p)][0]*p[i][1] for i in range(len(p))) > 0 else p for p in L_], .2, leak()); o.data.materials.append(o.data.materials[0]); shade_only(o); s['dir'] = tuple(d); _, lv = gobo(s, (-262., y, 610.), 170, (1, 1), (30., 30.), 1., 90, 4, 44, (0, 0), 0); bpy.data.objects.remove(_); G0 = lv.matrix_world.copy(); bake(lv, FR, [G0 @ Matrix.Scale(4.4, 4) @ Matrix.Rotation(math.radians(1.6*math.sin(f*.09)+.8*math.sin(f*.21)), 4, 'Z') @ Matrix.Translation((.6*math.sin(f*.07), 0, 0)) for f in FR]); sh = [Matrix.Translation(C-d*(dist/d.y*1.)+Vector((1.1*math.sin(f*.05), 0, .7*math.sin(f*.037+1)))) for f in FR]; bake(o, FR, sh)
# ------------------------------------------------------------------ work light under the roof
def lamps_(FR, lo, hi):
    wt = coat('b-shade', '#F4F6FB', .35, .04); ys = (1300., 450., -400., -1150.)
    for r, y in enumerate(ys):
        lv = lambda f, r=r, y=y: smooth(ramp(T_(f), 66+5*r, 76+5*r))*(1. if T_(f) < OFF[r] else 0.) if T_(f) >= 0 else 0.; em = glow('b-bulb%d' % r, '#FFF1DA', FR, lambda f: .25+13.*lv(f)); nolight(em)
        for x in (-420., 0., 420.):
            lathe('shade', [(6, 26), (8, 25), (20, 17), (31, 4), (31.6, 0), (30.4, 0), (19, 15.6), (6, 23)], wt, 48, None, (x, y, 742)); ball('bulb', 9., em, (x, y, 748), 32); tube('wire', [(x, y, 768), (x, y, 1000)], .7, wt, 8, 2)
        for x in (-420., 0., 420.): a = area('pool', (x, y, 738), (x, y, 0), 26, 1., '#FFE3BC', 26, 150); a.visible_glossy = False; bake_value(a.data, 'energy', FR, [1.+4.6e6*lv(f) for f in FR])
# ------------------------------------------------------------------ the party, and how it leaves
def past(x, y, z, lane, t, t0, v=27., turn=0., rx=0.):
    """Something on wheels: it finds its lane and rolls past the lens towards the door. None when it is out."""
    s = go(t, t0, v); u = smooth(clamp(s/420.)); X = mix(x, lane, u); Y = y-s
    return None if Y < -2300 else T3(X, Y, z) @ Rz(turn*u+4*math.sin(s*.012)*(s > 0))
def party_(FR, lo, hi):
    global WALL_; T = {f: T_(f) for f in FR}; ln = {f: lens(f)['loc'][1] for f in FR}; gone = lambda f, y: y < ln[f]-260
    def seen(fn): return lambda f: (lambda m: None if m is None or m.translation.y < ln[f]-420 else m)(fn(f))
    dk = principled('a-ink', '#142A9C', rough=.35, coat=.4, coat_rough=.1); wt = coat('a-deck', '#F4F6FB', .22, .03, spec=.5)
    # 1. the wall of light: column by column it goes out, then it folds down on itself
    dead = lambda i: 60.+30.*abs(i-(NX-1)/2)/(NX/2)+0.; fold = lambda t: smooth(ramp(t, 92, 132))
    if lo < 135:
        def pic(f, w, h): return sun_pic(w, h, 1., r=.33, grain=10*w/320.)
        w = Wall(NX, NZ, YW, ZW, FR, pic, px=20, dots=False); WALL_ = w; o_ = w.im; w.each(0); w_each = w.each; w.each = None; WALL_ = None
        for i, j, o in w.tiles:
            t0 = dead(i)+4*hash1(i*7+j, 2); M, on = [], []
            for f in FR:
                t = T[f]; q = fold(t); th = math.radians(86*q); hh = 50*math.cos(th)+7.4*math.sin(th); s_ = 1 if j % 2 == 0 else -1; M.append(T3(-w.W/2+50*i+25, YW+(24*math.sin(th)), ZW+hh*(j+.5)) @ Matrix.Rotation(s_*th, 4, 'X')); on.append(0. if t >= t0+1.4 else 1.35*(1.6 if t0-1.2 < t < t0+1.4 and t > 58 else 1.))
            bake(o, FR, M); bake_value(o, '["on"]', FR, on)
        lit = lambda f: 1-ramp(T[f], 60, 90); a = area('wall', (0, YW-15, ZW+380), (0, 700, 0), 620, 1., '#FFC37A', 540, 110); b = area('wallb', (0, YW-18, ZW+380), (0, 700, 100), 800, 1., '#3F78FF', 700)
        for l, k in ((a, 1.9e7), (b, 1.7e7)): l.visible_glossy = False; bake_value(l.data, 'energy', FR, [1.+k*lit(f) for f in FR])
    # 2. the stage: units on wheels; they leave last but one
    U = []
    for i in range(6):
        for j in range(2): U.append((-500+200*i, YS_+100+200*j, i, j))
    if hi > -60:
        me = link_out(rbox('unit', 198, 198, 50, 1., dk, 2)); tp = link_out(rbox('utop', 199, 199, 5, .6, wt, 2)); wh = link_out(turned_('wheel', [(0, -2), (5.6, -2), (6, -1.5), (6, 1.5), (5.6, 2), (0, 2)], principled('b-tyre', '#1B2A8C', rough=.5), 24))
        for x, y, i, j in U:
            sd = -1 if i < 3 else 1; t0 = 178.+8*abs(i-2.5)+16*(1-j)*0+18*j; ln_ = sd*(320+215*((i+j) % 2)); P = seen(lambda f, x=x, y=y, t0=t0, ln_=ln_: past(x, y, 0, ln_, T[f], t0, 34.))
            obj(me, FR, lambda f: (lambda m: m and m @ T3(0, 0, 27))(P(f))); obj(tp, FR, lambda f: (lambda m: m and m @ T3(0, 0, 54.5))(P(f)))
            if j == 1 and lo > 120: [obj(CASE_W(), FR, lambda f, k=k: (lambda m: m and m @ T3(0, 0, 57+46*k))(P(f))) for k in (0, 1)]
    # 3. truss and lamps come down on their chains, part in the middle, and roll out
    me = truss_mesh(); ch = chain_mesh(900.); H_ = Heads(13.); BK, EK = beam_kit('#A9C8FF', 58., .86, 4.6), eye_kit(); GB = beam_kit('#FFB52E', 58., .86, 4.6)
    for r, (y, td) in enumerate(BARS):
        z = lambda f, td=td: mix(BZ, 74., quint(ramp(T[f], td-34, td)))+2.4*ring(T[f], td, 1., 1.3, 2.6)*(T[f] >= td); away = td+22
        if all(ln[f] > y+420 for f in FR): continue
        for sd in (-1, 1):
            rt = empty('bar'); M, vis = [], []
            for f in FR: s = go(T[f], away, 31.); u = smooth(clamp(s/520.)); Y = y-s; M.append(T3(sd*mix(0, 285, u), Y, z(f)) @ Rz(sd*-90*u*(-1 if sd > 0 else -1)*(1 if sd > 0 else 1)*(1))); vis.append(Y > ln[f]-900)
            bake(rt, FR, M)
            if not any(vis): continue
            for k in range(2): put(me, rt, T3(k*TL if sd > 0 else -(k+1)*TL, 0, 0))
            for c, x in enumerate((105., 270., 435.)):
                l = H_.add(rt, (sd*x, 0, -16)); k = r*6+c+(3 if sd > 0 else 0); on = lambda f, k=k, td=td: 1.15*(1-ramp(T[f], 60+k*.9, 62+k*.9)) if T[f] < 90 else 0.; pose_lamp(l, FR, lambda f, k=k, sd=sd: -sd*(1.1 if k % 2 else -1.)+.35*math.sin(f*2*math.pi/600*3+k*1.7), lambda f, k=k, td=td: mix(.5+.25*hash1(k, 3), .0, smooth(ramp(T[f], 62, 80))))
                if lo < 90: light_up(l, GB if k % 4 == 1 else BK, EK, FR, on, .60, 13.)
        for x in (-440., 440.): obj(ch, FR, lambda f, x=x, y=y: None if T[f] > away+14 else T3(x, y, 1010-0*T[f]) if z(f) < 85 or True else None, name='chain')
    # 4. tables: glasses, cloth, top. chairs: into towers
    CL, DR, LG, CM = cloth_mesh(), dress_mesh(), legs_mesh(), chair_mesh(); TP, FL, _ = top_mesh()
    for r, y in enumerate(ROWY):
        for c, x in enumerate(COLX):
            hero = (r, c) == (0, 1); 
            if hero: x, y_ = HERO
            else: y_ = y+(24 if c in (0, 3) else 0)
            q = QT[r]+(0 if c in (1, 2) else 7.5); sd = 1 if x > 0 else -1; bx = sd*175.
            if all(ln[f] > y_+330 for f in FR) or lo > q+110: continue
            def arc(f, a, d, h, x=x, y_=y_, bx=bx): u = clamp((T[f]-a)/d); return (mix(x, bx, u**1.2), mix(y_, y_-175, u), h*4*u*(1-u)*1., u)
            def dress(f, q=q): X, Y, Z, u = arc(f, q-9, 11., 150.); return None if u >= 1 else T3(X, Y, Z) @ Ry(sd*50*u)
            def cloth(f, q=q): X, Y, Z, u = arc(f, q, 9., 130.); return None if u >= 1 else T3(X, Y, Z+40*u) @ Ry(sd*75*u) @ Matrix.Scale(1-.62*smooth(u*1.4), 4)
            obj(DR, FR, dress); obj(CL, FR, cloth)
            def top(f, q=q, x=x, y_=y_, sd=sd):
                t = T[f]; k = back(ramp(t, q+6, q+15), .8); s = go(t, q+17, 25.); X = mix(x, sd*(300. if abs(x) < 400 else 420.), smooth(clamp(s/300.))); R = 86.; z = mix(73., R, k); h = 0
                if t < q-1: return None
                m = T3(X, y_-s, z) @ Rz(90*0) @ Ry(90*k*sd); return m @ Rz(-math.degrees(s/R)*sd)
            obj(TP, FR, seen(top)); obj(LG, FR, lambda f, q=q, x=x, y_=y_: T3(x, y_, 0) if q-1 <= T[f] < q+6 else None); obj(FL, FR, seen(lambda f, q=q, top=top: top(f) if T[f] >= q+6 else None))
            tx, ty = x-sd*0+sd*(-118 if abs(x) < 400 else 128)*0+(sd*24), y_-150.; tx = sd*(188 if abs(x) < 400 else 330)
            for k in range(8):
                a = (k+.5)*math.pi/4; hx, hy = x+118*math.cos(a), y_+118*math.sin(a); 
                if hero and k in (5, 6): continue                                              # the place where the lens is
                t1 = q+3+1.875*k+.0; ang = math.degrees(a)+90; go_ = q+24+(4 if abs(x) > 400 else 0); ln_ = sd*(205 if abs(x) < 400 else 330)
                def chair(f, hx=hx, hy=hy, t1=t1, ang=ang, k=k, go_=go_, ln_=ln_, tx=tx, ty=ty):
                    t = T[f]; u = smooth(clamp((t-t1+5.5)/5.5)); zt = 11.5*k; n = T3(mix(hx, tx, u), mix(hy, ty, u), zt*u+70*math.sin(math.pi*u)) @ Rz(mix(ang, 180 if ang < 360 else 540, u))
                    if t < go_: b = 1.6*abs(ring(t, t1, 1., 1.6, 1.8))*(t >= t1); return T3(0, 0, b) @ n
                    s = go(t, go_, 30.); return T3(mix(tx, ln_, smooth(clamp(s/300.))), ty-s, 4+zt) @ Rz(180) @ Ry(1.2*math.sin(s*.03)*k*.3)
                obj(CM, FR, seen(chair))
    # warm light of the evening
    if lo < 70:
        w1 = area('warm', (0, 300, 760), (0, 900, 40), 1100, 1., '#FFDDB4', 700, 120); w2 = area('table', (HERO[0]+10, HERO[1], 112), (HERO[0], HERO[1]-60, 60), 16, 1., '#FFBE74'); w3 = area('front', (60, 640, 220), (-100, 1000, 60), 130, 1., '#CFE0FF')
        for l, k in ((w1, 5.5e6), (w2, 1.2e4), (w3, 3.4e5)): l.visible_glossy = False; bake_value(l.data, 'energy', FR, [1.+k*(1-ramp(T[f], 60, 84)) for f in FR])
    # 5. the runner winds itself up and follows the lens
    Y_FAR, Y_NEAR = 1540., -1020.
    def front(f):
        t = T[f]; a = Y_FAR-0*t
        return float(np.interp(t, (75, 90, 120, 180, 240, 268), (Y_FAR, 1250., 860., 300., -270., -560.))) if t < 268 else max(-560.-19.*(t-268)-.25*(t-268)**2, Y_NEAR)
    pl = principled('b-pile', '#1238CC', rough=.95, spec=.06, sheen=.7, sheen_tint='#7FA6FF', bump=(1.7, .5, .35))
    if lo < 292: carpet(FR, 0., 190., Y_FAR, Y_NEAR, front, pl)
    else:
        rl = turned_('roll', [(0, -95), (28.5, -95), (29.5, -94), (29.5, 94), (28.5, 95), (0, 95)], pl, 96, None, (0, 0, 0), 'x'); Mx = rl.matrix_basis.copy(); bake(rl, FR, [T3(0, Y_NEAR-26*(T[f]-292+0.), 29.5) @ Rx(math.degrees(26*(T[f]-292)/29.5)) @ Mx for f in FR], [T[f] < 312 for f in FR])
    # 6. road cases along the walls: the lids snap on the beat, and they go
    CASES = [(sd*172., y, t0+(7.5 if sd > 0 else 0)) for sd in (-1, 1) for y, t0 in ((ROWY[0]-175, 120.), (ROWY[1]-175, 150.), (ROWY[2]-175, 180.), (ROWY[3]-175, 225.), (ROWY[4]-175, 255.), (-800., 277.5))]
    for n, (x, y, t0) in enumerate(CASES):
        sd = 1 if x > 0 else -1; big = n % 3 == 0; snap_ = t0; go_ = t0+6+3*(n % 2); t_in = t0-46
        if hi < t_in or lo > t0+90: continue
        def base(f, x=x, y=y, go_=go_, sd=sd, t_in=t_in, t0=t0, n=n):                          # in from behind the lens, wait with the lid open, snap, and out again
            t = T[f]; s_ = go(t, go_, 29.); u = clamp((t-t_in)/26.); back_ = 1300*(1-u)**2.2; q = ring(t, t_in+26, 2.2, 1.1, 3.)*(t >= t_in+26); return T3(x+sd*16*smooth(clamp(s_/300.)), y-s_-back_, 1.2*abs(ring(t, t0, 1., 1.6, 2.))*(t >= t0)) @ Rz(sd*90*(1-smooth(clamp(s_/260.)))*0+sd*4*(1-u)+sd*2*math.sin(s_*.02)) @ Rx(q)
        vis = [T[f] > t_in and base(f).translation.y > ln[f]-300 for f in FR]
        if not any(vis): continue
        c = Case(108. if big else 92., 78., 88. if big else 76., True)
        c.bake(FR, base, lambda f: 104*(1-in2(ramp(T[f], snap_-7, snap_)))*smooth(ramp(T[f], t_in+18, t_in+27))+abs(ring(T[f], snap_, 7., 1.3, 1.8))*(T[f] >= snap_))
        for o in [c.root]+list(c.root.children):
            if o.type == 'MESH': bake_vis(o, FR, vis)
    # 7. the cable goes home on its drum
    if lo < 262 and hi > 150: drum_(FR, T, ln)
    # 8. what lies on the hero's table, on the floor, in the air
    if lo < 75: still_(FR, T)
    paper_(FR, T)
_CW = None
def CASE_W():
    """The folded wall in its boxes."""
    m = rbox('box', 150, 88, 44, 1.6, ink_blue('a-lam', '#1230A8', .30, .5), 3); return link_out(m)
def drum_(FR, T, ln):
    x, y = 120., -330.; bl, st, cb = ink_blue('b-drum', '#1C55EE', .3, .6), chrome(), principled('b-cable', '#F1F4FB', rough=.45, spec=.4); r = empty('drum')
    a = np.linspace(0, 2*math.pi, 97); 
    for s in (-1, 1): turned_('cheek', [(9, s*24-1), (44, s*24-1), (45, s*24-.4), (45, s*24+.4), (44, s*24+1), (9, s*24+1), (9, s*24-1)], bl, 96, r, (0, 0, 0), 'x'); [tube('spoke', [(s*25.4, 9*math.cos(q), 9*math.sin(q)), (s*25.4, 43*math.cos(q), 43*math.sin(q))], 1.2, st, 12, 3, r) for q in np.arange(6)*math.pi/3]
    turned_('hub', [(0, -30), (9, -30), (9, 30), (0, 30)], st, 40, r, (0, 0, 0), 'x'); stand = empty('stand', (x, y, 0)); [tube('leg', [(s*30, -34, 0), (s*30, 0, 62), (s*30, 34, 0)], 1.8, st, 14, 4, stand) for s in (-1, 1)]
    w_ = lambda t: clamp((t-165)/60.); S = []
    ang = lambda t: -720*3*smooth(w_(t)); out = lambda f: go(T[f], 238., 30.); bake(stand, FR, [T3(mix(x, 300, smooth(clamp(out(f)/300))), y-out(f), 0) for f in FR], [y-out(f) > ln[f]-300 for f in FR]); bake(r, FR, [T3(mix(x, 300, smooth(clamp(out(f)/300))), y-out(f), 62) @ Rx(ang(T[f])) for f in FR])
    for o in list(r.children)+list(stand.children): bake_vis(o, FR, [y-out(f) > ln[f]-300 for f in FR])
    n, m = 26, 10; TH = np.linspace(0, 2*math.pi, 73)[:-1]
    def coil(t): q = .10+.90*smooth(w_(t)); R = 11+25*math.sqrt(q); X = np.linspace(-22.5, 22.5, 91); prof = R+.9*np.abs(np.sin(np.pi*X/2.5)); V = np.stack([np.repeat(X[:, None], 72, 1), prof[:, None]*np.cos(TH)[None], prof[:, None]*np.sin(TH)[None]], -1); return V.reshape(-1, 3)
    o = mesh_obj('coil', coil(T[FR[0]]), [(i*72+j, i*72+(j+1) % 72, (i+1)*72+(j+1) % 72, (i+1)*72+j) for i in range(90) for j in range(72)], cb, True, r); shape_anim(o, FR, [coil(T[f]) for f in FR]); bake_vis(o, FR, [y-out(f) > ln[f]-300 for f in FR])
    # the free end: a long line on the floor that gets shorter
    P = bez((-560, 1000, 1.2), (-330, 700, 1.2), (120, 520, 1.2), (150, 200, 1.2), (-60, 0, 1.2), (90, -120, 1.2), (118, -250, 3), (121, -306, 40), n=40)[::-1]; L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; tot = L_[-1]; seg = 10; an = np.linspace(0, 2*math.pi, seg, endpoint=False); K = 150
    def line_(t):
        u = np.linspace(0, tot*max(.004, 1-smooth(w_(t))), K); C = np.stack([np.interp(u, L_, P[:, i]) for i in range(3)], 1); wv = 7*np.sin(u*.03-t*1.3)*np.clip(u/200, 0, 1)*(0 < w_(t) < 1); C[:, 0] += wv; G = np.gradient(C, axis=0); G /= np.maximum(np.linalg.norm(G, axis=1), 1e-6)[:, None]; A_ = np.cross(G, [0, 0, 1.]); A_ /= np.maximum(np.linalg.norm(A_, axis=1), 1e-6)[:, None]; B_ = np.cross(A_, G); return (C[:, None]+1.25*(np.cos(an)[None, :, None]*A_[:, None]+np.sin(an)[None, :, None]*B_[:, None])).reshape(-1, 3)
    o = mesh_obj('cable', line_(T[FR[0]]), [(i*seg+j, i*seg+(j+1) % seg, (i+1)*seg+(j+1) % seg, (i+1)*seg+j) for i in range(K-1) for j in range(seg)], cb, True); shape_anim(o, FR, [line_(T[f]) for f in FR]); bake_vis(o, FR, [T[f] < 226 for f in FR])
def papers(): return principled('b-pw', '#FBFBF8', rough=.6, spec=.25), principled('b-pb', '#1C55EE', rough=.5, spec=.3), principled('b-pg', '#F0B54A', rough=.35, spec=.5, metal=.35)
def still_(FR, T):
    """The table the lens starts at: real glasses, a streamer over the edge, the napkin."""
    hx, hy = HERO; g, w = coupe(); vis = lambda f: T[f] < 82
    for k, (x, y, a) in enumerate(((hx+58, hy-52, 0), (hx+74, hy-20, 0), (hx+30, hy-66, 0), (hx-14, hy-60, 0), (hx+50, hy+8, 84.))):
        M = T3(x, y, 75.2+(3.4 if a else 0)) @ Rz(30*k) @ Rx(a)
        def up_(f, M=M, k=k): u = clamp((T[f]-(76+k*.9))/6.); return None if u >= 1 else T3(-90*u, 40*u, 130*u*u) @ M
        obj(g, FR, up_); (not a) and obj(w, FR, up_)
    pw, pb, pg = papers(); streamer(bez((hx+92, hy-120, 1), (hx+76, hy-88, 20), (hx+60, hy-78, 60), (hx+48, hy-70, 77), (hx+16, hy-46, 77), (hx-30, hy-52, 77), n=20), 2.1, 15, 1.6, pg); streamer(bez((hx+8, hy-92, 40), (hx+4, hy-86, 72), (hx-4, hy-70, 77), (hx-36, hy-30, 77), n=20), 1.8, 11, 1.4, pb)
    for o in [o for o in bpy.data.objects if o.name.startswith('streamer')]: bake_vis(o, FR, [T[f] < 88 for f in FR])
def paper_(FR, T):
    """Streamers and the napkin on the floor; at the end the broom takes them."""
    ln = lens(FR[0])['loc'][1]; pw, pb, pg = papers(); g = np.random.default_rng(14); MT = (pw, pb, pg); ME = []
    for i in range(7): P = np.cumsum(np.vstack([[0, 0, 0], g.normal(0, 13, (6, 3))*[1, 1, 0]]), 0); P[:, 2] = 2.3; ME.append(link_out(streamer(bez(*P, n=14), 2., 9+int(g.integers(0, 6)), 1.5, MT[i % 3], phase=g.uniform(0, 6))))
    for i in range(150):
        x, y = g.uniform(-420, 420), g.uniform(-1050, 1500); t0 = float(np.interp(-y, (-1500, 1050), (64, 275)))+g.uniform(0, 6)
        if y > ln+1500 or y < ln-500: continue
        sd = 1 if x > 0 else -1; a = g.uniform(0, 360); obj(ME[i % 7], FR, lambda f: (lambda u: None if u >= 1 else T3(mix(x, sd*760, in2(u)), y-90*u, .3+22*math.sin(math.pi*u)) @ Rz(a+500*u))(clamp((T[f]-t0-26)/16.)))
    if min(T.values()) < 100:
        S, F = napkin_shapes(FR, (HERO[0]+16, HERO[1]-85.5, 75.4), (HERO[0]+38, HERO[1]-128, .9), 14, 40); m = principled('b-linen', '#FAFAF7', rough=.9, spec=.1, sheen=.25, bump=(3.2, .35, .08)); o = mesh_obj('napkin', S[0], F, [m, principled('b-hem', '#1C55EE', rough=.8, spec=.12, sheen=.3)], True); o.data.polygons.foreach_set('material_index', [int(min(i//33, 32-i//33, i % 33, 32-i % 33) in (2, 3)) for i in range(33*33)]); q = o.modifiers.new('s', 'SOLIDIFY'); q.thickness = .22; q.offset = 0; o.modifiers.new('sub', 'SUBSURF').render_levels = 1; shape_anim(o, FR, S); bake_vis(o, FR, [T[f] < 96 for f in FR])
# ------------------------------------------------------------------ the bare room
MW = 236.; RD_ = LOGO['rd']/LOGO['width']*MW; MC = Vector((0, DOOR-49.6, 268.)); DOT = Vector((0., -1370., 0)); KD = LOGO['dots'][-1]; HOME = Vector((MC.x+(KD['x']-LOGO['width']/2)*MW/LOGO['width'], MC.y-.4, MC.z-(KD['y']-LOGO['height']/2)*MW/LOGO['width']))
_P = bez((DOT.x, DOT.y), (34, -1364), (58, -1398), (36, -1446), (-40, -1492), (-140, -1560), (-240, -1660), (-316, -1762), n=30); ROLL = (_P, np.r_[0, np.cumsum(np.linalg.norm(np.diff(_P, axis=0), axis=1))])          # the way of the sticker over the floor: a loop, and out
def dotpose(f):
    """The sticker: it lies, peels up on its edge, and rolls."""
    up = smooth(ramp(f, 406, 418)); 
    if f <= 418: a = 90*up; return T3(DOT.x, DOT.y-RD_*(1-math.cos(math.radians(a)))*0, .12+RD_*math.sin(math.radians(a))) @ Rx(-a) , 0
    if f < 442:
        s = min(1.6*(f-418)+.99*(f-418)**2, ROLL[1][-1]-2); p, q = (np.array([np.interp(s+d, ROLL[1], ROLL[0][:, i]) for i in range(2)]) for d in (0, 1.5)); w = smooth(ramp(f, 418, 422)); h = math.atan2(q[1]-p[1], q[0]-p[0]); lean = 9*math.sin(s*.02)
        return T3(p[0], p[1], RD_+.1) @ Matrix.Rotation(h*w, 4, 'Z') @ Rx(-90+lean*w) @ Rz(math.degrees(s/RD_)), 1
    e = -slide(f)+DW/2+20; p = Vector((e+10, DOOR-62., RD_+.1))
    if f > 461: u = ramp(f, 461, 472); q = HOME; p = Vector((mix(p.x, q.x, smooth(u)), mix(p.y, q.y, u), mix(p.z, q.z, u)+150*4*u*(1-u)*.45))
    return Matrix.Translation(p) @ Rx(-90) @ Rz(math.degrees(-(e)/RD_)*1.+720*smooth(ramp(f, 461, 472))), 2
def bare_(FR, lo, hi):
    wood = walnut('b-stick', '#B98A55', '#8A5D31', 2)
    if hi > 296 and lo < 352:                                                                # a broom crosses, with the last streamers and the napkin before it
        bl, br = ink_blue('b-block', '#1C55EE', .3, .5), principled('b-brist', '#F3F5FA', rough=.7); R = empty('broom'); rbox('block', 10, 92, 6, 1.6, bl, 5, (0, 0, 13), R); g = np.random.default_rng(3); V, F = [], []
        for i in range(1500): x, y = g.uniform(-4, 4), g.uniform(-45, 45); dx, dy = -4.5+g.normal(0, 1.2), g.normal(0, 1.2); b = len(V); V += [(x-.16, y, 11), (x+.16, y, 11), (x+dx+.10, y+dy, .2), (x+dx-.10, y+dy, .2)]; F.append((b, b+1, b+2, b+3))
        mesh_obj('bristles', V, F, br, False, R); tube('stick', [(1, 0, 15), (46, 0, 150), (62, 0, 200)], 1.7, wood, 20, 5, R); X = lambda f: -190+430*ramp(f, 298, 346); yb = -960.; Q = lambda f: 1.6*math.sin((f-306)*2*math.pi/15); bake(R, FR, [T3(X(f), yb, 0) @ Rz(180+4) @ Ry(Q(f)) for f in FR], None)
        pw, pb, pg = papers(); 
        for i in range(11): P = np.cumsum(np.vstack([[0, 0, 0], g.normal(0, 6, (6, 3))*[1, 1, .3]]), 0); P[:, 2] = np.abs(P[:, 2])+2.6; m = link_out(streamer(bez(*P, n=12), 1.9, 9, 1.5, (pw, pb, pg)[i % 3])); dx, dy, a0 = 16+g.uniform(0, 15), g.uniform(-38, 38), g.uniform(0, 360); obj(m, FR, lambda f, dx=dx, dy=dy, a0=a0, i=i: T3(X(f)+dx, yb+dy, 1.2*abs(math.sin(f*.5+i))) @ Rz(a0) @ Ry((X(f)*1.4) % 360*0+20*math.sin(X(f)*.05+i)))
    st, k = fresh('b-dot', '#FCFDFF', rough=.32, coat=.6, coat_rough=.08, spec=.5, emit=.42); n = 72; a = np.linspace(0, 2*math.pi, n+1)[:-1]; me = link_out(mesh_obj('dot', [(RD_*math.cos(q), RD_*math.sin(q), z) for z in (.06, -.06) for q in a]+[(RD_*.5*math.cos(q)+0, RD_*.5*math.sin(q), .075) for q in a], [tuple(range(n)), tuple(range(2*n-1, n-1, -1))]+[(i, n+i, n+(i+1) % n, (i+1) % n) for i in range(n)], [st, principled('b-dotback', '#F1F5FF', rough=.5, emit=.42)], False)); me.polygons.foreach_set('material_index', [0, 1]+[1]*n)
    if hi > 296 or min(FR) > 440: obj(me, FR, lambda f: dotpose(f)[0] if f < 562 else None)
    if hi > 398 and lo < 470: a_ = area('dotl', (-40, DOT.y-90, 90), tuple(DOT), 30, 1., '#E6EEFF'); a_.visible_glossy = False; bake_value(a_.data, 'energy', FR, [1.+1.5e4*smooth(ramp(f, 396, 404))*(1-ramp(f, 422, 432)) for f in FR])


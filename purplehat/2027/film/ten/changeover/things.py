"""The hall of "Same room, 15 minutes later.", life size, 1 unit = 1 cm. The cup stands on the axis x = y = 0; the stage is at +y, the doors at -y, windows on both sides.
Nothing appears or vanishes: every chair, table, cloth and plate has a way of its own. When it moves depends on where it stands, so that the turning lens always meets the next thing."""
from ten.kit import *
from ten.miccheck.things import mathy, quad, flutes, box_part, lathe_part, mesh_fast, smooth_, area
from remember.things import shape_anim, uvs, grid, turned
from remember.hero import parts as chair_parts, pose as chair_pose
from room.night import satin
HW, YS, YB, HZ, TZ = 1250., 1240., -1200., 640., 72.                                       # half the width, wall behind the stage, wall with the doors, ceiling, the height of the little table
# ------------------------------------------------------------------ the lens
TH = [(0, -5.), (30, 0.), (60, 14.), (100, 75.), (140, 160.), (180, 262.), (220, 378.), (260, 505.), (295, 632.), (311, 700.), (322, 720.), (600, 720.)]
_t = np.arange(0, 601); _th = np.array([float(spline(t, TH)) for t in _t])
def turn_(t): return float(np.interp(t, _t, _th))
def az(x, y): return math.degrees(math.atan2(y, x)) % 360
def T_chair(a): return 62+.21*((a-68) % 360)                                               # when a row begins to fold
def T_table(a): return 114+.20*((a-68) % 360)                                              # when a table claps down
def T_cloth(a): return 182+.235*((a-340) % 360)                                            # when a cloth touches its table
def T_plate(a): return 245+.25*((a-190) % 360)                                            # when the plates stand
# ------------------------------------------------------------------ where the tables stand
def tables():
    P = []
    for r, n, o in ((262, 6, 30.), (548, 12, 15.), (845, 18, 5.)):
        for i in range(n):
            a = math.radians(o+360*i/n); x, y = r*math.cos(a)*(1.12 if r > 300 else 1.), r*math.sin(a)
            if y < 740 and y > -1050: P.append((x, y))
    return np.array(P)
TAB = tables(); TR, TH_ = 88., 74.
def push(P, C, R, it=60):
    """A way through the hall that goes round the places C at a distance R. The ends stay."""
    P = P.copy(); n = len(P)
    for _ in range(it):
        if len(C):
            for c in C: d = P-c; r = np.linalg.norm(d, axis=1); k = r < R; k[0] = k[-1] = False; P[k] += d[k]/np.maximum(r[k], 1e-3)[:, None]*(R-r[k])[:, None]*.6
        P[1:-1] = .5*P[1:-1]+.25*(P[:-2]+P[2:])
    return P
def along_(P, u):
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; q = u*s[-1]; p = np.array([np.interp(q, s, P[:, i]) for i in (0, 1)]); e = min(max(q, 2.), s[-1]-2.); d = np.array([np.interp(e+2, s, P[:, i])-np.interp(e-2, s, P[:, i]) for i in (0, 1)]); return p, d/max(np.linalg.norm(d), 1e-6), s[-1]
# ------------------------------------------------------------------ the room
def panel_mat(name, hex_, light, rough=.5):
    m, k = fresh(name, hex_, rough=rough, spec=.3)
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; K_(mix_(rng(noise(P, .010, 5, .6), .35, .65, 0, 1, True), hex_, light), b.inputs['Base Color']); K_(bump(noise(P, .8, 4, .6), .10, .1), b.inputs['Normal'])
    return m
def carpet_mat():
    m, k = fresh('cr-carpet', '#1B50E2', rough=.95, spec=.06, sheen=.3, sheen_tint='#9FC0FF')
    if k:
        b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; sp = N('ShaderNodeSeparateXYZ'); K_(P, sp.inputs[0]); r = M('SQRT', M('ADD', M('MULTIPLY', sp.outputs[0], sp.outputs[0]), M('MULTIPLY', sp.outputs[1], sp.outputs[1]))); ring = M('LESS_THAN', M('ABSOLUTE', M('SUBTRACT', M('FLOORED_MODULO', r, 143.), 71.)), 3.2); c = mix_(rng(noise(P, .5, 5, .7), .35, .65, 0, 1, True), '#1744CC', '#2459F0'); K_(mix_(M('MULTIPLY', ring, .8), c, '#8FB4FF'), b.inputs['Base Color']); K_(bump(noise(P, 1.3, 4, .7), .6, .3), b.inputs['Normal'])
    return m
def wood_floor():
    """Oiled oak boards, 14 cm wide, laid across the hall, with a soft shine."""
    m, k = fresh('cr-boards', '#C08A50', rough=.30, coat=.35, coat_rough=.12)
    if k:
        b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; sp = N('ShaderNodeSeparateXYZ'); K_(P, sp.inputs[0]); w = 14.; col = M('FLOOR', M('DIVIDE', sp.outputs[0], w)); wn = N('ShaderNodeTexWhiteNoise'); wn.noise_dimensions = '1D'; K_(col, wn.inputs['W']); ln = M('ADD', sp.outputs[1], M('MULTIPLY', wn.outputs['Value'], 900.)); row = M('FLOOR', M('DIVIDE', ln, 190.)); w2 = N('ShaderNodeTexWhiteNoise'); w2.noise_dimensions = '2D'; cb = N('ShaderNodeCombineXYZ'); K_(col, cb.inputs[0]); K_(row, cb.inputs[1]); K_(cb.outputs[0], w2.inputs['Vector']); tone_ = w2.outputs['Value']
        g = noise(mapping(P, (1., .05, 1.)), .30, 6, .62, 1.); c = mix_(rng(g, .36, .64, 0, 1, True), '#7E5230', '#B98A58'); c = mix_(M('MULTIPLY', tone_, .45), c, '#7A4A22'); gap = M('MAXIMUM', M('LESS_THAN', M('FLOORED_MODULO', sp.outputs[0], w), .28), M('LESS_THAN', M('FLOORED_MODULO', ln, 190.), .35)); K_(mix_(M('MULTIPLY', gap, .8), c, '#2E1A0C'), b.inputs['Base Color']); K_(rng(noise(P, .05, 5, .6), .35, .65, .22, .40), b.inputs['Roughness'])
    return m
def screen_img():
    """Two pictures side by side for the screen: Session 2, Dinner."""
    im = Image.new('L', (2400, 480), 0); d = ImageDraw.Draw(im)
    for x0, a, s in ((0, 'Session 2', 'Starts after the break'), (1200, 'Dinner', 'is served')): d.text((x0+600, 262), a, 255, font=ImageFont.truetype(TTF % 'ExpandedExtraBold', 190), anchor='ms'); d.text((x0+600, 372), s, 235, font=ImageFont.truetype(TTF % 'ExpandedMedium', 64), anchor='ms')
    return np.asarray(im, np.float32)/255
def value(nt, F, fn): v = nt.nodes.new('ShaderNodeValue'); bake_value(nt, v.outputs[0].path_from_id('default_value'), F, [float(fn(f)) for f in F]); return v.outputs[0]
def room(F, eve, wipe, stage, sink, door):
    """eve(f): 0 day .. 1 evening; wipe(f): how much of the screen says Dinner; stage(f): degrees; sink(f): 0 the lamps are up in the ceiling .. 1 down; door(f): degrees."""
    wl, wt, gd = panel_mat('cr-wall', '#1C55EE', '#1A4CD8'), coat('cr-white', '#F3F5FA', .38, .05, spec=.4), principled('cr-gold', '#E6AE50', metal=1., rough=.20)
    f_ = mesh_obj('floor', [(-HW, YB, 0), (HW, YB, 0), (HW, YS, 0), (-HW, YS, 0)], [(0, 1, 2, 3)], wood_floor(), False)
    # ceiling: white coffers with a gold line
    parts = []; nx, ny = 7, 7; cw, cl = 2*HW/nx, (YS-YB)/ny
    for i in range(nx+1): V, Q = box_part(34, YS-YB, 40); parts.append((V+[-HW+i*cw, (YS+YB)/2, HZ-20], Q, 0))
    for j in range(ny+1): V, Q = box_part(2*HW, 34, 40); parts.append((V+[0, YB+j*cl, HZ-20.5], Q, 0))
    for i in range(nx):
        for j in range(ny): x, y = -HW+(i+.5)*cw, YB+(j+.5)*cl; V, Q = box_part(cw-34, 3, 3); [parts.append((V+[x, y+s*(cl/2-19), HZ-38], Q, 1)) for s in (-1, 1)]; V, Q = box_part(3, cl-34, 3); [parts.append((V+[x+s*(cw/2-19), y, HZ-38], Q, 1)) for s in (-1, 1)]
    cw_ = principled('cr-ceilw', '#F6F7FB', rough=.7, emit=.30, emit_hex='#EEF2FF'); nt = cw_.node_tree; bb = nodes(cw_); bake_value(nt, bb.inputs['Emission Strength'].path_from_id('default_value'), F, [mix(.42, .16, eve(f)) for f in F]); [bake_value(nt, bb.inputs['Emission Color'].path_from_id('default_value'), F, [mix(a_, b_, eve(f)) for f in F], i) for i, (a_, b_) in enumerate(zip(lin('#EEF3FF'), lin('#FFDDB4')))]
    merged('coffers', parts, [cw_, gd], False); quad('ceil', [(-HW, YB, HZ), (-HW, YS, HZ), (HW, YS, HZ), (HW, YB, HZ)], cw_)
    # side walls: tall windows between blue piers, white frames, curtains tied back
    n = 6; pitch = (YS-YB)/n; ww, z0, z1 = 210., 50., 520.; P = []; W = []; ve = velvet('cr-velvet', '#0F3DC8', '#8FB4FF'); g = np.random.default_rng(4)
    for s in (-1, 1):
        X = s*(HW+14); V, Q = box_part(28, YS-YB, z0); P.append((V+[X, (YS+YB)/2, z0/2], Q, 0)); V, Q = box_part(28, YS-YB, HZ-z1); P.append((V+[X, (YS+YB)/2, (HZ+z1)/2], Q, 0))
        for i in range(n+1): w_ = pitch-ww if 0 < i < n else (pitch-ww); V, Q = box_part(28, w_, z1-z0); P.append((V+[X, YB+i*pitch, (z0+z1)/2], Q, 0))
        for i in range(n):
            y = YB+(i+.5)*pitch; q = s*(HW+8)
            for dy, a, b in ((-ww/2+4, 8, z1-z0), (ww/2-4, 8, z1-z0), (-35, 5, z1-z0), (35, 5, z1-z0)): V, Q = box_part(10, a, b); W.append((V+[q, y+dy, (z0+z1)/2], Q, 0))
            for z in (z0+4, z1-4, z0+118, z0+236, z0+354): V, Q = box_part(10, ww, 6); W.append((V+[q, y, z], Q, 0))
            V, Q = box_part(26, ww+30, 5); W.append((V+[s*(HW-8), y, z0], Q, 0))
            for e in (-1, 1):
                nu, nv = 70, 26; u, v_ = np.linspace(0, 1, nu), np.linspace(0, 1, nv); U, K_ = np.meshgrid(u, v_, indexing='ij'); wd = 46*(1-.62*np.exp(-((K_-.60)/.16)**2)); ph = 6*2*math.pi*U+g.uniform(0, 6); Y = y+e*(ww/2+44-(1-U)*wd*1.0-0*K_)-e*wd*0; Yy = y+e*(ww/2+40)-e*U*wd; Xx = s*(HW-16-7*np.sin(ph)*(.6+.4*K_)); o = mesh_obj('drape', np.stack([Xx, Yy, 560-(560-3)*K_], -1).reshape(-1, 3), [tuple(t) for t in grid(nu, nv)], ve); so = o.modifiers.new('s', 'SOLIDIFY'); so.thickness = .8
            tube('pole', [(s*(HW-16), y-ww/2-52, 563), (s*(HW-16), y+ww/2+52, 563)], 2.4, gd, 16, 4)
    # end walls with panels; doors in the one, the stage before the other
    DW, DH = 150., 330.
    for a, b, h in (((-HW, YS), (HW, YS), 0), ): V, Q = box_part(2*HW, 20, HZ); P.append((V+[0, YS+10, HZ/2], Q, 0))
    for s in (-1, 1): V, Q = box_part(HW-DW, 20, HZ); P.append((V+[s*(HW+DW)/2, YB-10, HZ/2], Q, 0))
    V, Q = box_part(2*DW, 20, HZ-DH); P.append((V+[0, YB-10, (HZ+DH)/2], Q, 0))
    for yw, e in ((YS-1, -1), (YB+1, 1)):
        for i in range(-4, 5):
            if yw < 0 and i == 0: continue
            x = i*262.
            for z, h in ((62, 90), (352, 400)):
                for dx, dz, a, b in ((-105, 0, 5, h), (105, 0, 5, h), (0, -h/2, 215, 5), (0, h/2, 215, 5)): V, Q = box_part(a, 5, b); W.append((V+[x+dx, yw+e*1.5, z+dz], Q, 1 if z > 100 else 0))
    for s in (-1, 1):
        for i in range(n+1): V, Q = box_part(8, 34, HZ-30); W.append((V+[s*(HW-3), YB+i*pitch+(17 if i == 0 else -17 if i == n else 0), HZ/2-15], Q, 0))
        V, Q = box_part(20, YS-YB, 26); W.append((V+[s*(HW-10), (YS+YB)/2, HZ-52], Q, 0))
        V, Q = box_part(2*HW, 20, 26); W.append((V+[0, (YS if s > 0 else YB)-s*10, HZ-52], Q, 0)); V, Q = box_part(2*HW, 5, 14); (s > 0) and W.append((V+[0, YS-s*2, 7], Q, 0))
    merged('walls', P, [wl], False); merged('frames', W, [wt, gd], False)
    for s in (-1, 1):
        V, Q = box_part(12, 30, DH+12); merged('jamb', [(V+[s*(DW+4), YB-6, DH/2+6], Q, 0)], [wt], False); h = empty('hinge', (s*DW, YB-8, 0)); rbox('leaf', DW-.4, 6, DH, .6, wt, loc=(-s*DW/2, 0, DH/2), parent=h); tube('bar', [(-s*(DW-14), 6, 90), (-s*(DW-14), 6, 180)], 1.8, gd, 20, 4, h); bake(h, F, [Matrix.Translation((s*DW, YB-8, 0)) @ Matrix.Rotation(-s*math.radians(door(f)), 4, 'Z') for f in F])
    # outside: the sky, from morning white to an evening of gold and blue
    m = bpy.data.materials.new('sky'); m.use_nodes = True; m.node_tree.nodes.clear(); nt, N, K, M = mathy(m); sp = N('ShaderNodeSeparateXYZ'); K(N('ShaderNodeNewGeometry').outputs['Position'], sp.inputs[0]); E = value(nt, F, eve); r = N('ShaderNodeValToRGB'); K(M('DIVIDE', sp.outputs[2], 700.), r.inputs[0]); c = r.color_ramp.elements; c[0].color = (*lin('#FFB054'), 1); c[1].color = (*lin('#3C78F0'), 1); x = c.new(.45); x.color = (*lin('#FFD08A'), 1); mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; K(E, mx.inputs['Factor']); mx.inputs[6].default_value = (*lin('#DCE9FF'), 1); K(r.outputs[0], mx.inputs[7]); e = N('ShaderNodeEmission'); K(mx.outputs[2], e.inputs[0]); K(M('SUBTRACT', 1.7, M('MULTIPLY', E, .7)), e.inputs[1]); o = N('ShaderNodeOutputMaterial'); K(e.outputs[0], o.inputs[0])
    for s in (-1, 1): q = quad('sky', [(s*(HW+260), YB-600, -60), (s*(HW+260), YS+600, -60), (s*(HW+260), YS+600, 1100), (s*(HW+260), YB-600, 1100)], m); q.visible_shadow = q.visible_diffuse = False
    # the foyer behind the doors, warm
    dl = area('foyl', (0, YB+60, 190), (0, 400, 60), 280, 1., '#FFC27A', 320); dl.visible_glossy = False; bake_value(dl.data, 'energy', F, [max(1., 3.2e6*door(f)/88*eve(f)) for f in F]); q = quad('foyer', [(-400, YB-300, -5), (400, YB-300, -5), (400, YB-300, 500), (-400, YB-300, 500)], emission('foyer', '#FFD79A', 3.)); q.visible_shadow = q.visible_diffuse = False
    # the stage: a turntable with a wall across it. One side is the conference, the other the evening
    dk = principled('cr-deck', '#0F37B8', rough=.16, coat=.6, coat_rough=.05); YC = 985.; RS = 232.; rbox('deck', 1240, 470, 40, 1., dk, loc=(0, YC, 20)); rbox('nose', 1244, 3, 5, .8, glow('cr-nose', '#FFC777', F, lambda f: .6+3*eve(f)), loc=(0, YC-236.5, 37)); st = empty('turn', (0, YC, 40)); bake(st, F, [Matrix.Translation((0, YC, 40)) @ Matrix.Rotation(math.radians(stage(f)), 4, 'Z') for f in F]); turned_('disc', [(0, 3), (RS-1, 3), (RS, 2.4), (RS, 0)], wt, 160, st); lathe('rim', [(RS, 2.7), (RS+2, 2.9), (RS+2.6, .2)], gd, 160, st)
    rbox('wand', 2*RS-24, 8, 214, 1.5, wt, loc=(0, 0, 110), parent=st)
    rbox('field', 2*RS-60, 3, 178, 1.2, wl, loc=(0, -4, 110), parent=st); [rbox('gl', 2*RS-60, 1, 2, .3, gd, loc=(0, -6, z), parent=st) for z in (30, 190)]
    le = empty('lectern', (-128, -92, 3), st); rbox('lb', 52, 40, 4, 1., wl, loc=(0, 0, 2), parent=le); rbox('lc', 40, 24, 104, 1.5, wl, loc=(0, 0, 54), parent=le); t = rbox('lt', 60, 46, 4, 1., wt, loc=(0, -2, 110), parent=le); t.rotation_euler = (math.radians(14), 0, 0); tube('lm', [(8, 6, 110), (8, 4, 134), (8, -6, 146)], .5, principled('cr-chrome', '#DDE2EC', metal=1., rough=.1), 10, 3, le)
    for x in (30, 118): ar = empty('arm', (x, -80, 3), st); [rbox('s', *a, 5., ve, loc=l, parent=ar) for a, l in (((66, 62, 22), (0, 0, 31)), ((66, 18, 52), (0, 28, 56)), ((13, 62, 40), (-31, 0, 38)), ((13, 62, 40), (31, 0, 38)))]
    nu, nv = 200, 20; U, K_ = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing='ij'); mesh_obj('back', np.stack([(U-.5)*(2*RS-30), 14+7*np.sin(U*34*math.pi)*(.7+.3*K_), 214-210*K_], -1).reshape(-1, 3), [tuple(t) for t in grid(nu, nv)], ve, True, st); piano(st)
    # the screen above it
    im = picture('scr', screen_img()); m = bpy.data.materials.new('screen'); m.use_nodes = True; m.node_tree.nodes.clear(); nt, N, K, M = mathy(m); uv = N('ShaderNodeSeparateXYZ'); K(N('ShaderNodeUVMap').outputs[0], uv.inputs[0]); wp = value(nt, F, wipe); d = M('LESS_THAN', uv.outputs[0], M('SUBTRACT', M('MULTIPLY', wp, 1.2), .1)); cb = N('ShaderNodeCombineXYZ'); K(M('ADD', M('MULTIPLY', uv.outputs[0], .5), M('MULTIPLY', d, .5)), cb.inputs[0]); K(uv.outputs[1], cb.inputs[1]); tx = N('ShaderNodeTexImage'); tx.image = im; tx.interpolation = 'Cubic'; K(cb.outputs[0], tx.inputs[0]); mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; K(d, mx.inputs['Factor']); mx.inputs[6].default_value = (*lin('#2563EB'), 1); mx.inputs[7].default_value = (*lin('#143CC0'), 1); m2 = N('ShaderNodeMix'); m2.data_type = 'RGBA'; K(tx.outputs[0], m2.inputs['Factor']); K(mx.outputs[2], m2.inputs[6]); m2.inputs[7].default_value = (1.35, 1.35, 1.35, 1); line = M('LESS_THAN', M('ABSOLUTE', M('SUBTRACT', uv.outputs[0], M('SUBTRACT', M('MULTIPLY', wp, 1.2), .1))), .006); e = N('ShaderNodeEmission'); K(m2.outputs[2], e.inputs[0]); K(M('ADD', 1.1, M('MULTIPLY', line, 9.)), e.inputs[1]); o = N('ShaderNodeOutputMaterial'); K(e.outputs[0], o.inputs[0])
    quad('screen', [(-400, YS-14, 288), (400, YS-14, 288), (400, YS-14, 608), (-400, YS-14, 608)], m, None, [(0, 0), (1, 0), (1, 1), (0, 1)]); rbox('sf', 816, 8, 336, 1.5, wt, loc=(0, YS-7, 448))
    # chandeliers: rings of brass with globes; they hang up in the coffers and sink
    gl = glow('cr-globe', '#FFD79C', F, lambda f: .9+15*smooth(ramp(sink(f), .35, 1.))); R_ = 92.; a = np.linspace(0, 2*math.pi, 97); ring = lambda r, z: np.stack([r*np.cos(a), r*np.sin(a), 0*a+z], 1); pr = [(*tube_mesh(ring(R_, 0), 2.1, 12, 1), 0), (*tube_mesh(ring(R_*.55, 34), 1.7, 12, 1), 0)]; gp = []
    for r, z, k in ((R_, 0, 14), (R_*.55, 34, 8)):
        for i in range(k): b = 2*math.pi*i/k; gp.append((*ball_part((r*math.cos(b), r*math.sin(b), z+9.5), 6.6, n=10, m=16), 0)); pr.append((*tube_part((r*math.cos(b), r*math.sin(b), z), (r*math.cos(b), r*math.sin(b), z+4), 2.4, 12), 0))
    for i in range(4): b = math.pi/2*i+.4; pr += [(*tube_part((R_*math.cos(b), R_*math.sin(b), 0), (0, 0, 92), .5, 8), 0)]
    pr.append((*tube_part((0, 0, 90), (0, 0, 900), .8, 10), 0)); br, gb = merged('chb', pr, [gd]), merged('chg', gp, [gl]); br.hide_render = gb.hide_render = True; gb.visible_shadow = False; CH = []
    for i, (x, y) in enumerate(((-640, 520), (0, 640), (640, 520), (-720, -120), (720, -120), (-480, -760), (480, -760), (0, -420), (0, 200))):
        h = empty('ch', (x, y, 0)); lag = .10*(i % 4); M_ = []
        for f in F: q = clamp((sink(f)*1.3-lag)); z = mix(596, 372+26*(i % 3), back(q, .7)); sw = .02*math.sin(f*.35+i)*math.sin(math.pi*q); M_.append(Matrix.Translation((x, y, z)) @ Matrix.Rotation(sw, 4, 'X'))
        bake(h, F, M_)
        for o_ in (br, gb): k = link(bpy.data.objects.new('c', o_.data), h); k.visible_shadow = o_ is br and False
        if i in (0, 2, 5, 6, 7, 8): l = bpy.data.lights.new('chl', 'POINT'); l.color = lin('#FFD6A2'); l.shadow_soft_size = 60; L = link(bpy.data.objects.new('chl', l), h); L.location = (0, 0, -8); L.visible_glossy = False; bake_value(l, 'energy', F, [max(1., 1.0e6*smooth(ramp(sink(f), .4, 1.))) for f in F])
    # light
    world('#7FA8FF', None, .16); s = sun('sun', Vector((-.86, .40, -.250)), 5., '#FFF0DA', .28); bake_value(s.data, 'energy', F, [mix(8.6, 6.4, eve(f)) for f in F]); [bake_value(s.data, 'color', F, [mix(a_, b_, eve(f)) for f in F], i) for i, (a_, b_) in enumerate(zip(lin('#FFF3E2'), lin('#FFC58A')))]
    s['dir'] = tuple(Vector((-.86, .40, -.250)).normalized()); gobo(s, (2, -4, TZ), 230., (3, 4), (19., 21.), 2.4, 26, 5, 44., (0, 0), 0.)
    ct = area('cool', (0, -30, 330), (0, 0, TZ), 60, 1., '#D6E4FF'); ct.visible_glossy = False; ct.data.spread = math.radians(24); bake_value(ct.data, 'energy', F, [max(1., 2.2e4*eve(f)) for f in F])
    top = area('top', (0, 0, HZ-46), (0, 0, 0), 2300, 1., '#EAF1FF', 2200); top.visible_glossy = False; bake_value(top.data, 'energy', F, [mix(5.6e6, 6.0e6, eve(f)) for f in F]); [bake_value(top.data, 'color', F, [mix(a_, b_, eve(f)) for f in F], i) for i, (a_, b_) in enumerate(zip(lin('#EAF1FF'), lin('#FFEBD2')))]
    sk = area('skyl', (HW-40, 0, 300), (0, 0, 120), 460, 1., '#CFE0FF', 2200); sk.visible_glossy = False; bake_value(sk.data, 'energy', F, [mix(4.0e6, 1.6e6, eve(f)) for f in F]); return s
def piano(par):
    """A grand piano, its lid up, seen from the hall."""
    bk = principled('cr-piano', '#0A1C78', rough=.09, coat=1., coat_rough=.02, spec=.6); K = [(-75, -70), (75, -70), (75, 0), (70, 40), (40, 62), (18, 86), (-8, 100), (-46, 98), (-70, 78), (-75, 40)]; P = bez(*[(*k, 0) for k in K+K[:1]], n=10)[:, :2]; P = P[::-1] if np.sum(P[:, 0]*np.roll(P[:, 1], -1)-np.roll(P[:, 0], -1)*P[:, 1]) < 0 else P; from remember.things import plate; g = empty('piano', (20, 104, 3), par); g.rotation_euler = (0, 0, math.pi+.25); V, F = plate(P, 30, 1.); o = mesh_obj('case', V, F, bk, False, g); o.location = (0, 0, 68); V, F = plate(P*.985, 2.4, .4); l = mesh_obj('lid', V+[75, 0, 0], F, bk, False, g); l.location = (-75, 0, 99); l.rotation_euler = (0, math.radians(-38), 0); rbox('keys', 126, 16, 2, .5, coat('cr-white', '#F3F5FA', .38), loc=(0, -72, 88), parent=g); rbox('kb', 146, 24, 14, 1.5, bk, loc=(0, -72, 78), parent=g); [turned_('leg', [(6, 0), (4, 6), (5, 40), (7, 68)], bk, 24, g, p) for p in ((-62, -50, 0), (62, -50, 0), (-20, 76, 0))]; rbox('bench', 74, 34, 8, 2.5, velvet('cr-velvet', '#0F3DC8'), loc=(0, -122, 48), parent=g); [tube('bl', [(sx*30, -122+sy*12, 0), (sx*30, -122+sy*12, 45)], 1.6, bk, 12, 3, g) for sx in (-1, 1) for sy in (-1, 1)]

# ------------------------------------------------------------------ chairs: rows fold and go to the wall, and come back to the tables
def seats():
    """[(x, y, side, row, number from the outside), ...] for the conference."""
    S = []
    for r in range(19):
        y = -1010+r*92.
        for s in (-1, 1):
            X = [s*(66+56*c) for c in range(17)]; X = [x for x in X if math.hypot(x, y) > 128][::-1]
            for k, x in enumerate(X): S.append((x+3*(hash1(r*50+k, 1)-.5), y+3*(hash1(r*50+k, 2)-.5), s, r, k))
    return S
def dinner_seats():
    out = []
    for i, (x, y) in enumerate(TAB):
        a0 = az(x, y)+22.5
        for j in range(8): a = math.radians(a0+45*j); out.append((x+math.cos(a)*(TR+27), y+math.sin(a)*(TR+27), a, i))
    return out
def chairs(F, view=None):
    S = seats(); R = {}; mats = [coat('ck-white', '#F4F6FC', .32, .05, spec=.5), coat('ck-seat', '#1B52EA', .40, .05, spec=.4), principled('ck-foot', '#10163A', rough=.6), coat('ck-white', '#F4F6FC', .32, .05, spec=.5)]; src = []
    for V, Q, mi in chair_parts(): o = mesh_obj('chs', V, Q, mats); o.data.polygons.foreach_set('material_index', mi); src.append(o.data); bpy.data.objects.remove(o)
    cnt = {}
    for x, y, s, r, k in S: cnt[(s, r)] = cnt.get((s, r), 0)+1
    left = {i: 1 for i in range(len(S))}; D = dinner_seats(); order = sorted(range(len(D)), key=lambda i: T_cloth(az(*TAB[D[i][3]]))); give = {}; pos = np.array([(s*(HW-60), y) for x, y, s, r, k in S]); free = np.ones(len(S), bool); dep = np.array([k for *_, k in S])
    for i in order:                                                                         # the chair that stands nearest in the stacks, the front one first
        x, y, a, t = D[i]; d = np.hypot(pos[:, 0]-x, pos[:, 1]-y)-dep*9.; d[~free] = 1e9; c = int(d.argmin()); free[c] = False; give[c] = i
    ways = {}
    def stack(i): x, y, s, r, k = S[i]; return np.array([s*(HW-34-k*5.2), y]), -s*math.pi/2
    def state(i, f):
        x, y, s, r, k = S[i]; mx = s*520.; t0 = T_chair(az(mx, y))+k*.55+.5*hash1(i, 5); q0 = np.array([x, y]); w, wa = stack(i); a = f-t0
        if a <= 0: return q0, 0., 0., 0., 0.
        fold = back(ramp(a, 0, 5), 1.1); go = ramp(a, 4.5, 4.5+8+abs(w[0]-x)/85.); e = go*go*(3-2*go)*.6+go*.4; p = q0+(w-q0)*e; ro = wa*smooth(ramp(a, 3, 11)); hop = 9*math.sin(math.pi*ramp(a, 0, 5))+2.2*abs(math.sin(a*1.3))*math.sin(math.pi*go); lean = .16*math.sin(math.pi*go)
        if go >= 1: b = a-(4.5+8+abs(w[0]-x)/85.); lean = -.05*math.exp(-b/2.)*math.cos(b*1.7)
        if i not in give: return p, ro, fold, hop, lean
        X, Y, an, ti = D[give[i]]; t1 = T_cloth(az(*TAB[ti]))+6+1.1*(give[i] % 8); dst = np.array([X, Y]); a = f-t1+20
        if a <= 0: return p, ro, fold, hop, lean
        if i not in ways: ways[i] = push(np.linspace(w, dst, 40), TAB, TR+30., 40)
        u = ramp(a, 0, 20); e = smooth(u)*.75+u*.25; p, d_, L = along_(ways[i], e); end = an+math.pi/2; tr = math.atan2(d_[1], d_[0])-math.pi/2; tr = wa+((tr-wa+math.pi) % (2*math.pi)-math.pi); r1 = wa+(tr-wa)*smooth(ramp(u, 0, .25)); en = r1+((end-r1+math.pi) % (2*math.pi)-math.pi); ro = r1+(en-r1)*smooth(ramp(u, .68, 1.)); op = back(ramp(a, 15, 22), 1.3); b = a-22; return p, ro, 1-op, 2.2*abs(math.sin(a*1.3))*math.sin(math.pi*u)+7*math.sin(math.pi*ramp(a, 15, 21)), .10*math.sin(math.pi*u)
    for i in range(len(S)):
        P = []
        for f in F: p, ro, q, hop, lean = state(i, f); P.append((Matrix.Translation((p[0], p[1], 0)) @ Matrix.Rotation(ro, 4, 'Z'), chair_pose(q, 0., hop, lean)))
        for j, me in enumerate(src): o = link(bpy.data.objects.new('ch', me)); bake(o, F, [B @ c[j] for B, c in P])
# ------------------------------------------------------------------ tables that roll in like coins
def table_parts():
    top = lathe_part([(0, 0), (TR-1, 0), (TR, -.6), (TR, -2.4), (TR-1, -3), (0, -3)], 96); foot = lathe_part([(0, -3), (7, -3.2), (4.4, -8), (4., -60), (6, -66), (30, -71.5), (33, -73), (33, -74), (0, -74)], 56); edge = lathe_part([(TR+.02, -.5), (TR+.5, -.9), (TR+.5, -2.2), (TR+.02, -2.6)], 96); return top, foot, edge
def table_pose(i, f):
    """The table's own frame: origin in the middle of the top, z up when it stands."""
    x, y = TAB[i]; T = T_table(az(x, y)); a = f-T; s = 1 if x > 0 else -1
    if a > 40: return Matrix.Translation((x, y, TH_))
    st = np.array([s*(900+40*(i % 4)), 1130.-20*(i % 3)]); near = [c for j, c in enumerate(TAB) if j != i and T_table(az(*c)) < T-6]; W_ = WAY.setdefault(i, push(np.array(bez((*st, 0), (s*(1060-26*(i % 5)), 640-60*(i % 3), 0), (x+s*120, y+60, 0), (x, y, 0), n=14))[:, :2], [], 0, 8)); D = 52.; u = ramp(a, -D, -8); e = u*.55+.45*(1-(1-u)**2); p, d, L = along_(W_, e); ax = Vector((-d[1], d[0], 0))*(1 if (i % 2) else -1); dr = e*L                          # rolls with its axis lying across the way
    up = smooth(ramp(a, -10, 0))**1.25; wob = 0. if a < 0 else .13*math.exp(-a/5.5); pr = a*1.15+i; base = Vector((0, 0, 1)); axis = (ax*(1-up)+base*up); axis = axis+Vector((math.cos(pr), math.sin(pr), 0))*wob+Vector((d[0], d[1], 0))*.0; axis.normalize(); q = ax.rotation_difference(axis); R0 = ax.to_track_quat('Z', 'Y'); spin = -dr/TR*(1 if (i % 2) else -1); R = q @ R0 @ Quaternion((0, 0, 1), spin)
    si = math.sqrt(max(0., 1-axis.z**2)); lo = min(-TR*si-3*axis.z, -74*axis.z-33*si); return Matrix.LocRotScale(Vector((p[0], p[1], -lo)), R, Vector((1, 1, 1)))
WAY = {}
def tables_(F):
    a, b, c = table_parts(); me = merged('tab', [(*a, 0), (*b, 1), (*c, 2)], [coat('ct-top', '#1C55EE', .30, .05), coat('ct-foot', '#F3F5FA', .32, .05), principled('cr-gold', '#E6AE50', metal=1., rough=.20)]); me.hide_render = True
    for i in range(len(TAB)): o = link(bpy.data.objects.new('table', me.data)); bake(o, F, [table_pose(i, f) for f in F])
# ------------------------------------------------------------------ white cloths come down like parachutes
RC = 158.
def cloths(F):
    m, k = fresh('cc-linen', '#F6F7FB', rough=.85, spec=.12, sheen=.25, sheen_tint='#FFFFFF')
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; K_(bump(noise(N('ShaderNodeTexCoord').outputs['Object'], 3., 4, .7), .25, .08), b.inputs['Normal'])
    na, nr = 128, 30; r = np.r_[np.linspace(0, TR, 12), TR+(RC-TR)*np.linspace(0, 1, nr-11)[1:]]; A = 2*math.pi*np.arange(na)/na; j = np.roll(np.arange(na), -1); g = np.arange(na*nr).reshape(na, nr); Q = np.stack([g[:, :-1], g[j][:, :-1], g[j][:, 1:], g[:, 1:]], -1).reshape(-1, 4)
    Rr, Aa = np.meshgrid(r, A)
    for i, (x, y) in enumerate(TAB):
        T = T_cloth(az(x, y)); ph = hash1(i)*6
        def shape(f):
            a = f-T; fall = clamp(-a/34.); zc = TH_+.8+(585-TH_)*fall**1.25; k = smooth(ramp(a, -3, 9)); sk = np.maximum(Rr-TR, 0)/(RC-TR); air = 1-k
            dome = 62*(Rr/RC)**2*(1+.10*np.sin(6*Aa+f*.5+ph)*(Rr/RC)); Xf = Rr*(1-.10*(Rr/RC)**2)*(1+.03*np.sin(3*Aa+f*.4)); Zf = zc-dome+(5*np.sin(9*Aa+ph+f*.35)*(Rr/RC)**3)
            sw = .30*math.exp(-max(a-9, 0)/4.)*math.cos((a-9)*.75) if a > 9 else 0.; L = (RC-TR)*sk; lay = 1.45+0*L; fo = 1+.075*np.sin(13*Aa+ph)*sk**.8+.03*np.sin(29*Aa)*sk; Xl = np.where(Rr <= TR, Rr, (TR+2.0*np.minimum(sk*8, 1)+L*(.10+.22*max(sw, -.3)))*fo); Zl = np.where(Rr <= TR, TH_+.5, TH_+.5-L*.99*(1-.10*abs(sw))); X = Xf*air+Xl*k; Z = np.maximum(Zf*air+Zl*k, np.where(Rr <= TR, TH_+.5, .6)); return np.stack([x+X*np.cos(Aa), y+X*np.sin(Aa), Z], -1).reshape(-1, 3)
        if F[-1] < T-36: continue                                                           # still folded in the dark of the coffers
        o = mesh_fast('cloth', shape(F[0]), Q, [m], None, True); shape_anim(o, F, [shape(f) for f in F])
# ------------------------------------------------------------------ the table is laid
def setting_parts():
    """Plate, small plate, glass, fork, knife, napkin; the guest sits at -y, the middle of the table is at +y. [(points, faces, material, name), ...]"""
    pl = lathe_part([(0, .7), (8.6, .7), (9.4, 1.0), (13.2, 2.1), (13.5, 1.9), (9., .2), (0, 0)], 48); sp = lathe_part([(0, 1.6), (6.2, 1.6), (9.6, 2.7), (9.8, 2.5), (6.2, 1.2), (0, 1.1)], 40); rim = lathe_part([(12.5, 1.98), (13.25, 2.2), (13.4, 2.0)], 48); gl = lathe_part([(0, .5), (3.6, .25), (3.7, 0), (3.6, .35), (.5, .9), (.4, 8.5), (1.6, 9.8), (3.7, 13.), (4., 16.), (3.5, 20.), (3.35, 20.), (3.85, 16.), (3.5, 13.2), (1.4, 10.2), (0, 9.9)], 28)
    fork = [box_part(1.5, 11, .35), box_part(2.5, 2.4, .3)]+[box_part(.34, 4.6, .28) for _ in range(4)]; off = [(0, -4.5, .45), (0, 2., .6)]+[((j-1.5)*.68, 5.2, .7) for j in range(4)]; fk = [(V+o, Q) for (V, Q), o in zip(fork, off)]; kn = [(box_part(1.5, 10, .5)[0]+[0, -5., .5], box_part(1, 1, 1)[1]), (box_part(1.9, 12, .22)[0]+[0, 5.4, .55], box_part(1, 1, 1)[1])]; nap = box_part(9, 9, 1.4); return pl, sp, rim, gl, fk, kn, nap
def glass_mat():
    """Thin glass: clear in the middle, bright where it turns away."""
    m = bpy.data.materials.new('cp-glass'); m.use_nodes = True; m.node_tree.nodes.clear(); nt, N, K, M = mathy(m); lw = N('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5; g, t, mx, o = N('ShaderNodeBsdfGlossy'), N('ShaderNodeBsdfTransparent'), N('ShaderNodeMixShader'), N('ShaderNodeOutputMaterial'); g.inputs['Roughness'].default_value = .03; t.inputs[0].default_value = (.93, .95, 1., 1); K(M('ADD', .15, M('MULTIPLY', M('POWER', lw.outputs['Facing'], 3.), .8)), mx.inputs[0]); K(t.outputs[0], mx.inputs[1]); K(g.outputs[0], mx.inputs[2]); K(mx.outputs[0], o.inputs[0]); return m
def plates(F, crooked=None):
    """Every place flies in flat, one after the other, like cards that are dealt from the middle of the stage. crooked(f): the turn of the one fork."""
    wh, gd, bl = coat('cp-china', '#FAFBFD', .16, .02, spec=.6), principled('cr-gold', '#E6AE50', metal=1., rough=.20), coat('cp-nap', '#1B52EA', .8, .05, spec=.1); g_ = glass_mat(); pl, sp, rim, gl, fk, kn, nap = setting_parts()
    ob = dict(plate=merged('p', [(*pl, 0), (*sp, 0), (*rim, 1), (nap[0]+[0, 0, 2.4], nap[1], 2)], [wh, gd, bl]), glass=merged('g', [(*gl, 0)], [g_]), fork=merged('f', [(V, Q, 0) for V, Q in fk], [gd], False), knife=merged('k', [(V, Q, 0) for V, Q in kn], [gd], False)); [setattr(o, 'hide_render', True) for o in ob.values()]
    lamp = [lathe_part([(0, 0), (6, 0), (6.4, .8), (1.2, 1.8), (.8, 3), (.8, 22), (0, 22)], 32), lathe_part([(3.6, 21), (6.6, 21.4), (5.2, 31), (3.4, 31.2)], 32)]; la = merged('l', [(*lamp[0], 0), (*lamp[1], 1)], [gd, glow('cp-lamp', '#FFC77E', F, lambda f: 7.)]); la.hide_render = True; src = np.array([0., 900., 330.])
    for i, (x, y) in enumerate(TAB):
        T = T_plate(az(x, y)); a0 = math.radians(az(x, y)+22.5)
        if F[-1] < T-26: continue
        def fly(f, dst, t1, sp_, up=70.):
            a = f-t1; u = ramp(a, -17, 0); s0 = src+np.array([dst[0]*.25, 0, 0]); e = 1-(1-u)**1.35; p = s0+(dst-s0)*e; p[2] += up*math.sin(math.pi*u**.8); return p, (1-u)*sp_, (.22*math.sin(math.pi*u)), a
        o = link(bpy.data.objects.new('lamp', la.data)); o.visible_shadow = False; M_ = []
        for f in F: p, r, w, a = fly(f, np.array([x, y, TH_+.7]), T-3, 0., 40.); M_.append(Matrix.Translation(p))
        bake(o, F, M_, [f >= T-21 for f in F])
        for j in range(8):
            an = a0+math.pi/4*j; c = np.array([math.cos(an), math.sin(an)]); tn = np.array([-c[1], c[0]]); ro = an+math.pi/2
            for nm, rad, tg, lag in (('plate', TR-17, 0., 0.), ('glass', TR-38, 11., 2.5), ('fork', TR-17, 17.2, 4.), ('knife', TR-17, -17.2, 4.6)):
                q = c*rad+tn*tg*(-1); dst = np.array([x+q[0], y+q[1], TH_+.75]); t1 = T+j*.8+lag; M_ = []
                for f in F:
                    p, r, w, a = fly(f, dst, t1, 9. if nm == 'plate' else 2.); wo = .05*math.exp(-a/2.5)*math.sin(a*2.4) if a > 0 and nm != 'fork' else 0.; tw = crooked(f) if crooked and nm == 'fork' and (i, j) == CROOK else 0.; M_.append(Matrix.Translation(p) @ Matrix.Rotation(ro+r+tw, 4, 'Z') @ Matrix.Rotation(w+wo, 4, 'X'))
                o = link(bpy.data.objects.new(nm, ob[nm].data)); bake(o, F, M_, [f >= t1-18 for f in F])
CROOK = (int(np.argmin(np.hypot(TAB[:, 0]-0, TAB[:, 1]-262))), 3)
# ------------------------------------------------------------------ the little table, the cup, its steam
def coffee():
    m, k = fresh('cu-coffee', '#6B3A1A', rough=.10, spec=.5, coat=.4)
    if k:
        b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; sp = N('ShaderNodeSeparateXYZ'); K_(P, sp.inputs[0]); r = M('SQRT', M('ADD', M('MULTIPLY', sp.outputs[0], sp.outputs[0]), M('MULTIPLY', sp.outputs[1], sp.outputs[1]))); q = M('ADD', r, M('MULTIPLY', M('SUBTRACT', noise(P, .9, 4, .6, 1.2), .5), 1.7)); K_(mix_(rng(q, 2.1, 2.7, 0, 1, True), '#F4E6D0', '#9A5A2A'), b.inputs['Base Color'])
    return m
def cup(par=None):
    """White china, thick at the foot, thin at the lip, a handle."""
    wh = coat('cu-china', '#FBFBFC', .13, .015, spec=.6); g = empty('cup', (0, 0, 0), par); T = lambda n, p, m, k=3, **q: turned(n, p, m, 128, k, parent=g, **q); T('body', [(0, .5), (2.4, .5), (2.7, 0), (3.05, 0), (3.1, .5), (3.7, 1.6), (4.25, 3.6), (4.4, 6.2), (4.42, 7.5), (4.28, 7.62), (4.14, 7.4), (4.1, 6.), (3.9, 3.6), (3.2, 1.7), (0, 1.3)], wh); T('surface', [(4.12, 6.62), (3.9, 6.55), (0, 6.55)], coffee(), 1)
    a = np.linspace(-1.35, 1.35, 40); P = np.stack([4.05+2.55*np.cos(a)**.8, 0*a, 4.15+2.15*np.sin(a)], 1); V, F = tube_mesh(P, .43, 20, 4); V = np.array(V); V[:, 1] *= 1.55; mesh_obj('ear', V, F, wh, True, g); return g
def steam(cam_fn, F, on):
    """One quiet plume. It stands on the axis and always shows the lens the same side."""
    m = bpy.data.materials.new('steam'); m.use_nodes = True; m.node_tree.nodes.clear(); nt, N, K, M = mathy(m); uv = N('ShaderNodeSeparateXYZ'); K(N('ShaderNodeUVMap').outputs[0], uv.inputs[0]); u, v = uv.outputs[0], uv.outputs[1]; tm = value(nt, F, lambda f: f/24.); cb = N('ShaderNodeCombineXYZ'); K(u, cb.inputs[0]); K(M('SUBTRACT', M('MULTIPLY', v, 1.1), M('MULTIPLY', tm, .42)), cb.inputs[1]); K(M('MULTIPLY', tm, .10), cb.inputs[2]); w = N('ShaderNodeTexNoise'); w.inputs['Scale'].default_value = 1.7; w.inputs['Detail'].default_value = 2; K(cb.outputs[0], w.inputs['Vector']); sh = M('MULTIPLY', M('MULTIPLY', M('SUBTRACT', w.outputs[0], .5), 1.3), M('POWER', v, .8)); c2 = N('ShaderNodeCombineXYZ'); x = M('ADD', M('SUBTRACT', u, .5), sh); K(M('MULTIPLY', x, 2.6), c2.inputs[0]); K(M('SUBTRACT', M('MULTIPLY', v, .8), M('MULTIPLY', tm, .42)), c2.inputs[1]); K(M('ADD', 3., M('MULTIPLY', tm, .12)), c2.inputs[2]); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 2.6; n.inputs['Detail'].default_value = 3; n.inputs['Distortion'].default_value = .9; K(c2.outputs[0], n.inputs['Vector']); r = N('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHSTEP'; r.inputs[1].default_value = .43; r.inputs[2].default_value = .70; K(n.outputs[0], r.inputs[0])
    wd = M('ADD', .10, M('MULTIPLY', v, .20)); en = M('EXPONENT', M('MULTIPLY', -1., M('POWER', M('DIVIDE', M('ABSOLUTE', x), wd), 2.))); fd = M('MULTIPLY', M('MINIMUM', M('MULTIPLY', v, 9.), 1.), M('POWER', M('SUBTRACT', 1., v), 1.3)); a = M('MULTIPLY', M('MULTIPLY', M('MULTIPLY', r.outputs[0], en), fd), M('MULTIPLY', value(nt, F, on), .62)); e, t, mx, o = N('ShaderNodeEmission'), N('ShaderNodeBsdfTransparent'), N('ShaderNodeMixShader'), N('ShaderNodeOutputMaterial'); e.inputs[0].default_value = (*lin('#F3F7FF'), 1); e.inputs[1].default_value = 1.; K(a, mx.inputs[0]); K(t.outputs[0], mx.inputs[1]); K(e.outputs[0], mx.inputs[2]); K(mx.outputs[0], o.inputs[0])
    q = quad('steam', [(-7, 0, 0), (7, 0, 0), (7, 0, 24), (-7, 0, 24)], m, None, [(0, 0), (1, 0), (1, 1), (0, 1)]); q.visible_shadow = q.visible_diffuse = q.visible_glossy = False; M_ = []
    for f in F: l = Vector(cam_fn(f)['loc']); M_.append(Matrix.Translation((0, 0, TZ+7.0)) @ Matrix.Rotation(math.atan2(l.y, l.x)+math.pi/2, 4, 'Z'))
    bake(q, F, M_)
def side_table():
    m, k = fresh('ts-top', '#1C56EE', rough=.30, spec=.45, coat=.35, coat_rough=.10)
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; K_(rng(noise(P, .22, 6, .65), .35, .65, .24, .40), b.inputs['Roughness']); K_(mix_(rng(noise(P, .12, 5, .6), .35, .65, 0, 1, True), '#1C54EA', '#1F5BF2'), b.inputs['Base Color']); K_(bump(noise(P, 9., 3, .6), .06, .02), b.inputs['Normal'])
    gd = principled('cr-gold', '#E6AE50', metal=1., rough=.20); turned('top', [(0, TZ), (33.4, TZ), (34, TZ-.3), (34, TZ-2.2), (33, TZ-2.6), (0, TZ-2.6)], m, 200, 2); lathe('band', [(34.02, TZ-.5), (34.5, TZ-.7), (34.5, TZ-2.0), (34.02, TZ-2.2)], gd, 200); turned_('leg', [(17, 0), (17, .8), (3, 2.4), (1.7, 5), (1.7, TZ-3)], gd, 64); return m

# ------------------------------------------------------------------ what the cup leaves behind
from remember.floor import LOGO
def milk():
    m, k = fresh('ml-milk', '#FFFFFF', rough=.16, spec=.5, coat=.5, coat_rough=.04, emit=.85, emit_hex='#EAF1FF')
    return m
def ink_mark(F, t0, width=26., at=(0., 12.4)):
    """The ring opens and runs on as a line; the line becomes the first stroke of the mark, the others follow from drops. The strokes are the mark's own middle lines."""
    k = width/LOGO['width']; hw = LOGO['w']/2*k; m = milk(); P = lambda id_: np.array([((x-LOGO['width']/2)*k+at[0], -(y-LOGO['height']/2)*k+at[1], TZ+.02) for x, y in next(s for s in LOGO['strokes'] if s['id'] == id_)['pts']]); S = P('P'); a = np.linspace(math.radians(225+360), math.radians(225), 90); ring = np.stack([2.92*np.cos(a), 2.92*np.sin(a), 0*a+TZ+.02], 1); d = S[1]-S[0]; d /= np.linalg.norm(d); way = bez(ring[-1], ring[-1]+[-2., 2., 0], S[0]-d*3., S[0], n=24)[1:-1]; Q = np.vstack([ring, way, S]); L0 = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; ls = L0[len(ring)+len(way)]; le = L0[-1]; thin = .17; e = lambda f: smooth(ramp(f, t0, t0+22)); r = lambda u: thin+(hw-thin)*np.clip((u-ls+1.)/1.6, 0, 1)
    if F[-1] < t0-26: return
    o = Line('ring', Q, r, m, F, lambda f: 2*math.pi*2.92-.05 if f < t0 else 18.3+(le-18.3)*e(f), lambda f: 0.01+(ls-.01)*smooth(ramp(f, t0+4, t0+25)), flat=.10, seg=14, step=.12); bake_vis(o.o, F, [f >= t0-26 for f in F])
    for id_, a0, n in (('h-stem', 9, 8), ('h-arch', 14, 9), ('E-top', 18, 8), ('E-bowl', 21, 11)):
        if F[-1] >= t0+a0: q = P(id_); L_ = np.linalg.norm(np.diff(q, axis=0), axis=1).sum(); l = Line(id_, q, hw, m, F, lambda f, a0=a0, n=n, L_=L_: max(.01, L_*smooth(ramp(f, t0+a0, t0+a0+n))), flat=.10, seg=14, step=.2); bake_vis(l.o, F, [f > t0+a0 for f in F])
    rd = LOGO['rd']*k
    for i, q in enumerate(LOGO['dots']):
        x, y = (q['x']-LOGO['width']/2)*k+at[0], -(q['y']-LOGO['height']/2)*k+at[1]; b = ball('dot', 1., m, seg=48); t1 = t0+30+3*i; bake(b, F, [Matrix.LocRotScale(Vector((x, y, TZ+.02+22*(1-in2(ramp(f, t1-5, t1))))), None, Vector((rd*.42, rd*.42, rd*.42)) if f < t1 else Vector((rd*.42+rd*.58*back(ramp(f, t1, t1+4), 1.8),)*2+(rd*.12+.3*(1-ramp(f, t1, t1+2))*rd,))) for f in F], [f > t1-5 for f in F])
def cloth_wipe(cam_fn, F, T):
    """A folded white cloth goes over the lens from right to left and covers it all at frame T."""
    m, k = fresh('cw-cloth', '#F7F8FC', rough=.85, spec=.1, sheen=.3, sheen_tint='#FFFFFF')
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; sp = N('ShaderNodeSeparateXYZ'); K_(P, sp.inputs[0]); st = M('MULTIPLY', M('LESS_THAN', M('ABSOLUTE', M('SUBTRACT', M('ABSOLUTE', sp.outputs[0]), 13.2)), .5), 1.); K_(mix_(st, '#F7F8FC', '#1B52EA'), b.inputs['Base Color']); K_(bump(noise(P, 7., 3, .6), .3, .03), b.inputs['Normal'])
    nu, nv = 110, 60; U, V = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(-1, 1, nv), indexing='ij'); X, Y = U*15., V*17.
    def shape(f): t = f-T; return np.stack([X+1.4*np.sin(V*2.2+t*.3), Y, 1.7*np.sin(X*.55+V*2.+t*.5)+1.0*np.sin(X*1.3-V*3.4+t*.8)+.25*np.sin(Y*.9+X*.4)], -1).reshape(-1, 3)
    o = mesh_obj('wipe', shape(F[0]), [tuple(q) for q in grid(nu, nv)], m); shape_anim(o, F, [shape(f) for f in F]); o.visible_shadow = False; M_ = []
    for f in F: k_ = cam_fn(f); h = 13.*18/k_['lens']; u = (f-T)/11.; M_.append(cam_matrix(k_) @ Matrix.Translation((-(u*1.0+.28*u**3)*21, 1.2*math.sin(u*2), -13.)) @ Matrix.Rotation(.12*u, 4, 'Z'))
    bake(o, F, M_, [abs(f-T) < 13 for f in F])

def hand():
    """The hand of the other films, with all fingers but the first folded away."""
    q = np.load(os.path.join(os.path.dirname(__file__), '..', '..', 'room', 'hand.npz')); V = q['open'].astype(float).copy(); F = [tuple(map(int, f)) for f in q['faces']]; w = np.clip((V[:, 0]+.10-(V[:, 1]-5.)*.05)/.5, 0, 1); y0 = 4.6; L = np.clip(V[:, 1]-y0, 0, None); th = w*np.minimum(L/8.*3.6, 3.5); k = 3.6/8.; y = np.where(w > 0, y0+np.where(th > 1e-4, np.sin(th)/k, L), V[:, 1]); zc = V[:, 2]; z = -(1-np.cos(th))/k
    m = (w > 0) & (V[:, 1] > y0); O = V.copy(); O[m, 1] = y[m]+zc[m]*np.sin(th[m]); O[m, 2] = z[m]+zc[m]*np.cos(th[m]); i = (w <= 0) & (V[:, 1] > 6.); a = np.clip((V[:, 1]-6.)/7., 0, 1)*.42; O[i, 1] = 6.+(V[i, 1]-6.)*np.cos(a[i]*.7)+V[i, 2]*np.sin(a[i]); O[i, 2] = V[i, 2]*np.cos(a[i])-(V[i, 1]-6.)*np.sin(a[i]*.6); return O, F

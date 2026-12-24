"""60-130: rain handled. Drops as big as marbles hang in the low sun. The handle belongs to an umbrella: it snaps open right behind it, a crown of water flies off its rim, and the lens turns under it."""
from ten.handled.things import *
from room.kit import tube_part, ball_part
A = START['h02_rain']; BOUNCES = (6, 2); L0 = 13.2; H_ = 74.; LR = 63.; NR = 8; OPEN = 16; C = Vector((L0/2, 0, 0))          # the grip; how far off the canopy's crown; length and number of the ribs
def rib(s, o):
    """Points along a rib, s 0..1 from the crown: (distance from the shaft, place along the shaft). o: how far it is open."""
    s = np.asarray(s, float); g = np.linspace(0, 1, 121); th = np.radians(3.5+(np.interp(g, (0, .5, 1), (98, 76, 40))-3.5)*o); r = np.r_[0, np.cumsum(np.sin(th[:-1])*LR/120)]+.6; a = H_-np.r_[0, np.cumsum(np.cos(th[:-1])*LR/120)]; return np.interp(s, g, r), np.interp(s, g, a)
NS, NA = 15, 9
def canopy(o, sh=0.):
    V = []; S = np.linspace(0, 1, NS)
    for q in range(NR):
        for j in range(NA):
            m = j/NA; e = math.sin(math.pi*m); r, a = rib(S*(1-.085*e*S**2), o); ph = 2*math.pi*(q+m)/NR+math.pi/NR; r = r*(1-.055*e*o*S)+(1-o)*e*2.6*np.sin(np.pi*S); a = a-1.6*e*S*o+sh*np.sin(9*S+q*2.1)*S*.35*e; V.append(np.c_[r*math.cos(ph), a, r*math.sin(ph)])
    return np.concatenate(V)
def frame_(o):
    """Ribs, stretchers and the runner, as one mesh of thin rods."""
    V, F, b = [], [], 0; S = np.linspace(0, 1, 9); run_ = H_-mix(56., 21., o); r5, a5 = rib([.42], o)
    def rod(P, r):
        nonlocal b
        for p, q in zip(P[:-1], P[1:]): v, f = tube_part(p, q+(q-p)*.02, r, 6); V.append(v); F.extend([tuple(i+b for i in k) for k in f]); b += len(v)
    for q in range(NR):
        ph = 2*math.pi*q/NR+math.pi/NR; c, s = math.cos(ph), math.sin(ph); r, a = rib(S, o); rod(np.c_[(r-.0)*c, a-.5, r*s], .34); rod(np.array([(1.*c, run_, 1.*s), (r5[0]*c, a5[0]-.4, r5[0]*s)]), .34)
    return np.concatenate(V), F
def cloth_(name='u-cloth', hex_='#1C55EE', thru='#2F72FF', k=.62):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*lin(hex_), 1); b.inputs['Roughness'].default_value = .42; o = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); t, x = nt.nodes.new('ShaderNodeBsdfTranslucent'), nt.nodes.new('ShaderNodeMixShader'); t.inputs[0].default_value = (*lin(thru), 1); x.inputs[0].default_value = k; K = nt.links.new; K(b.outputs[0], x.inputs[1]); K(t.outputs[0], x.inputs[2]); K(x.outputs[0], o.inputs['Surface']); return m
def water(name='u-water'):
    """Water in the sky: a drop turns the picture behind it upside down, so it is bright below and deep blue above, dark towards its edge, with a hard glint. Drawn that way it has no noise and costs nothing."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K = nt.nodes.new, nt.links.new; g, sp, r, lw, r2, mx, e, gl, sh, o = (N('ShaderNode'+n) for n in ('NewGeometry', 'SeparateXYZ', 'ValToRGB', 'LayerWeight', 'ValToRGB', 'Mix', 'Emission', 'BsdfGlossy', 'MixShader', 'OutputMaterial')); K(g.outputs['Normal'], sp.inputs[0]); q = N('ShaderNodeMapRange'); q.inputs[1].default_value = -1; q.inputs[2].default_value = 1; K(sp.outputs[2], q.inputs[0]); K(q.outputs[0], r.inputs[0])
    def ramp_(n, L): E = n.color_ramp.elements; E[0].position, E[1].position = L[0][0], L[-1][0]; E[0].color, E[1].color = (*lin(L[0][1]), 1), (*lin(L[-1][1]), 1); [E.new(p).__setattr__('color', (*lin(h), 1)) for p, h in L[1:-1]]
    ramp_(r, ((.02, '#FFF3DC'), (.22, '#E9F2FF'), (.42, '#7FB2FF'), (.62, '#1E5CF0'), (.95, '#0A2FB4'))); lw.inputs[0].default_value = .5; ramp_(r2, ((0., '#FFFFFF'), (.62, '#FFFFFF'), (.84, '#4C78D8'), (.95, '#8FB6FF'), (1., '#FFFFFF'))); K(lw.outputs['Facing'], r2.inputs[0]); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.; K(r.outputs[0], mx.inputs[6]); K(r2.outputs[0], mx.inputs[7]); K(mx.outputs[2], e.inputs[0]); e.inputs[1].default_value = 1.05; gl.inputs['Roughness'].default_value = .10; sh.inputs[0].default_value = .10; K(e.outputs[0], sh.inputs[1]); K(gl.outputs[0], sh.inputs[2]); K(sh.outputs[0], o.inputs[0]); return m
def bamboo(root):
    m, k = fresh('u-bamboo', '#C98F45', rough=.26, coat=.8, coat_rough=.08)
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; K_(mix_(rng(noise(mapping(P, (3., 3., .16)), 1.5, 5, .6), .35, .68, 0, 1, True), '#C08A42', '#E6B868'), b.inputs['Base Color'])
    r = 1.34; P = [(0, 0)]+[(r*.9*math.sin(a), .5-.5*math.cos(a)) for a in np.linspace(0, math.pi/2, 8)]; J = (2.6, 5.3, 8.1, 10.7)
    for z in np.arange(.6, L0-.55, .1): d = min(abs(z-j) for j in J); P.append((r*(1+.05*math.cos(z*.4))+.20*math.exp(-(d/.16)**2)-.10*math.exp(-((d-.32)/.10)**2), z))
    P += [(r*.95*math.cos(a), L0-.5+.5*math.sin(a)) for a in np.linspace(0, math.pi/2, 8)]; o = lathe('grip', P, m, 64, root); o.rotation_euler = (0, math.pi/2, 0); o.location = (-L0/2, 0, 0); return o
def build(F):
    FR = list(F); w = hold(20); T_ = lambda f: f-A; cam = begin(35); s_ = daylight(az=66, el=40, power=9., hex_='#FFD9A6', sky_hex='#0F43DC', low='#4F8DFF', sky=1.0, angle=.6); gobo(s_, (6., 60., 6.), 120, (3, 4), (34., 34.), 2.4, 44, 5, 34, (2, 2), 700)
    U = empty('umbrella'); bamboo(U); br = gold(); ch = chrome('u-chrome', '#DDE2EC', .10); turned_('collar', [(0, .6), (1.25, .6), (1.42, .8), (1.42, 1.5), (1.05, 1.7), (.85, 3.6), (0, 3.6)], br, 48, U, (0, 0, 0), 'y').rotation_euler = (-math.pi/2, 0, 0); turned_('shaft', [(0, 3.), (.52, 3.), (.52, H_+5), (.2, H_+9), (0, H_+9)], ch, 32, U).rotation_euler = (-math.pi/2, 0, 0)
    op = lambda t: back(ramp(t, OPEN, OPEN+5), 1.25)*(1.+.02*settle(t, OPEN+5, 1.3, 4.)); sh = lambda t: (1.6*math.sin(t*2.1)+math.sin(t*3.3))*(t > OPEN); S = [w(T_(f)) for f in FR]
    q = [(p*NA*NS+j*NS+i, p*NA*NS+j*NS+i+1, ((p*NA+j+1) % (NR*NA))*NS+i+1, ((p*NA+j+1) % (NR*NA))*NS+i) for p in range(NR) for j in range(NA) for i in range(NS-1)]; o = mesh_obj('canopy', canopy(op(S[0])), q, [cloth_(), cloth_('u-white', '#FFFFFF', '#FFFFFF', .66)], True, U); o.data.polygons.foreach_set('material_index', [(i//(NA*(NS-1))) % 2 for i in range(len(q))]); shape_anim(o, FR, [canopy(op(t), sh(t)) for t in S])
    V, Q = frame_(op(S[0])); o = mesh_obj('ribs', V, Q, principled('u-rib', '#F4F7FD', rough=.3, spec=.5), True, U); shape_anim(o, FR, [frame_(op(t))[0] for t in S])
    pitch = lambda t: 6+58*smooth(ramp(t, 21, 54)); bake(U, FR, [Matrix.Translation(C) @ Matrix.Rotation(math.radians(pitch(t)), 4, 'X') for t in S])
    # the rain, in slow motion
    g = np.random.default_rng(8); wt = water(); ME = []
    for i in range(3): v, f = ball_part((0, 0, 0), 1., (1, 1, (1.0, 1.12, .92)[i]), 14, 20); o = mesh_obj('drop', v, f, wt, True); me = o.data; bpy.data.objects.remove(o); ME.append(me)
    vf = lambda t: 1.15*min(t, OPEN)+(max(t-OPEN, 0)*2.3)
    for i in range(900):
        x, y, z0 = g.uniform(-75, 88), g.uniform(-30, 130) if i > 60 else g.uniform(-34, 8), g.uniform(-120, 120); r = g.uniform(.45, 1.35) if i > 60 else g.uniform(.34, .62); o = link(bpy.data.objects.new('drop', ME[i % 3])); M, vis = [], []; z0 = z0 if abs(x-C.x) > 11 or y > 12 or y < -20 else z0; H0 = z0-vf(OPEN)*1.; rr = math.hypot(x-C.x, H0); hit = 8 < y < 92 and rr < 62; an = math.atan2(H0, x-C.x); sp = g.uniform(.7, 1.4)
        for t in S:
            z = (z0-vf(t)+120) % 240-120; p = Vector((x, y, z)); v = True
            if hit and t > OPEN:
                d = t-OPEN; k = 58*sp*(1-math.exp(-d/4.))+1.5*d; p = Vector((x+math.cos(an)*k, y-26*sp*(1-math.exp(-d/5.)), H0+math.sin(an)*k-.055*d*d))
            elif t > OPEN+3:                                                              # nothing falls through the cloth
                a = math.radians(pitch(t)); loc = Matrix.Rotation(-a, 3, 'X') @ (p-C); rd = math.hypot(loc.x, loc.z); v = not (rd < 57 and -30 < loc.y < 80 and y > -12)
            if abs(p.x-C.x) < 11 and abs(p.z) < 5 and p.y < 6: v = False
            M.append(Matrix.Translation(p) @ Matrix.Scale(r, 4)); vis.append(v)
        bake(o, FR, M, vis)
    for i in range(300):                                                                  # the crown that flies off the rim
        a = g.uniform(0, 2*math.pi); a = round(a/(2*math.pi/NR)-.5)*(2*math.pi/NR)+math.pi/NR+(a-round(a/(2*math.pi/NR))*(2*math.pi/NR))*.75; r = g.uniform(.24, .85)*(1. if i % 3 else .6); sp = g.uniform(.35, 1.25); fw = g.uniform(.2, 1.1); t0 = OPEN+2.5+g.uniform(0, 1.6); o = link(bpy.data.objects.new('drop', ME[i % 3])); M, vis = [], []
        for t in S: d = t-t0; k = 53+30*sp*(1-math.exp(-max(d, 0)/5.))+.9*sp*max(d, 0); p = Vector((C.x+math.cos(a)*k, 48-38*fw*(1-math.exp(-max(d, 0)/6.))-.6*fw*max(d, 0), math.sin(a)*k-.05*max(d, 0)**2)); M.append(Matrix.Translation(p) @ Matrix.Scale(r, 4)); vis.append(0 < d < 44)
        bake(o, FR, M, vis)
    for i in range(26):                                                                   # and some that pass close to the lens, long and soft
        x = C.x+(3.6+6.5*g.random())*(1 if i % 2 else -1); y = g.uniform(-33, -17); t0 = 1.+i*.62+(24 if i > 21 else 0); v_ = g.uniform(4.2, 6.5); r = g.uniform(.10, .20); o = link(bpy.data.objects.new('streak', ME[i % 3])); bake(o, FR, [Matrix.Translation((x, y, 26-v_*(t-t0))) @ Matrix.Diagonal((r, r, r*9, 1)) for t in S], [0 <= t-t0 < 13 for t in S])
    # the light: a low sun in the haze, far behind
    area('front', (-50, -90, 40), (L0/2, 0, 0), 50, 90000., '#FFF0DC'); shine((-40, -80, 70), (L0/2, 0, 0), 60, 40, 3., '#FFFFFF'); area('gold', (50, 30, 30), (L0/2, 0, 0), 16, 30000., '#FFC27A')
    global WHERE; e = [empty('e', (x, 0, 0)) for x in (0, L0)]; WHERE = dict(e1=(e[0], (0, 0, 0)), e2=(e[1], (0, 0, 0)))
    E_ = (Vector((0, 0, 0)), Vector((L0, 0, 0))); pinned(cam, FR, T_, [(-4, dict(el=12, lens=30, fstop=7., focus=8.)), (5, dict(el=9, lens=31)), (14, dict(el=2, lens=34, roll=3, n=405)), (23, dict(el=-2, lens=31, n=350, roll=-3, cy=790, focus=30.)), (40, dict(el=-20, lens=25, n=350, roll=-8, cy=850)), (60, dict(el=-26, lens=24)), (73, dict(el=-29, lens=24))], lambda t: E_)
    return None, lambda f: dict(bloom=.12, vig=.14, contrast=1.08, sat=1.03, thr=1.2)

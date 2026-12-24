"""The parts of "Same room, 15 minutes later.": the hall and its light, folding chairs, round tables, cloths, plates, chandeliers, the stage that turns. 1 unit = 1 cm. The cup stands over the origin, its table top at height TZ. The stage lies along +y, the windows with the sun along -x, the curtain to backstage along -y."""
from ten.kit import *
from ten.allset.things import boxes, ghost, polished, plaster, nolight, link_out, sun_dir, _c, chair_mesh as seat_mesh, ring
from ten.strike.things import obj, T3, Rx, Ry, Rz, top_mesh
from ten.onbreak.things import cup_mesh, steam
from ten.company.things import silver, plate_, linen, window_card
from ten.strike.things import coupe
TZ = 75.; HX, Y0, Y1, HZ = 900., -1350., 1460., 700.
WY = tuple(-577.+430.*i for i in range(-1, 5)); WW, WZ0, WZ1 = 290., 40., 610.              # the windows: middles, width, sill, head
DX0, DX1, DH = 392., 640., 310.                                                              # the hall doors, right of the stage
SY, SW, SH, SZ, STZ = 1120., 600., 350., 122., 46.                                          # the stage: middle of the turntable, screen, its foot, height of the floor
def pol(psi, r): a = math.radians(psi); return r*math.sin(a), r*math.cos(a)                  # where something stands: direction from the cup (0 the stage, 90 right), distance
# ------------------------------------------------------------------ the hour
DAY = dict(az=212., el=23.7, sun=8.6, sunhex='#FFE6C4', sky=.52, skyhex='#8FB4FF', win=3.4, winhex='#DDE9FF', wash=1.)
GOLDEN = dict(az=213., el=18.6, sun=8.4, sunhex='#FFE2AE', sky=.30, skyhex='#7F9CFF', win=2.0, winhex='#FFD68E', wash=.8)
NIGHT = dict(az=211., el=13., sun=7.4, sunhex='#FFE4BC', sky=.19, skyhex='#5C86FF', win=1.05, winhex='#2F66F2', wash=.32)
def blend(a, b, u): return {k: mix(a[k], b[k], u) if not isinstance(a[k], str) and np.ndim(a[k]) == 0 else _c(a[k])*(1-u)+_c(b[k])*u for k in a}
def light(FR, Q):
    """Sun, sky and the soft light of the windows. Only a stencil in the plane of the left windows shapes the sun; the walls hold nothing back."""
    q0 = Q[len(Q)//2]; w = world('#FFFFFF', None, 1.); bg = w.node_tree.nodes['Background']; [bake_value(w.node_tree, bg.inputs[0].path_from_id('default_value'), FR, [_c(q['skyhex'])[i] for q in Q], i) for i in range(3)]; bake_value(w.node_tree, bg.inputs[1].path_from_id('default_value'), FR, [q['sky'] for q in Q])
    s = sun('key', sun_dir(q0['az'], q0['el']), 1., '#FFFFFF', .5); s.visible_glossy = False; bake(s, FR, [sun_dir(q['az'], q['el']).to_track_quat('-Z', 'Y').to_matrix().to_4x4() for q in Q]); bake_value(s.data, 'energy', FR, [q['sun'] for q in Q]); [bake_value(s.data, 'color', FR, [_c(q['sunhex'])[i] for q in Q], i) for i in range(3)]
    for sx, pw in ((-1, 1.), (1, .55)): a = area('win', (sx*(HX-20), 0, 380), (0, 0, 160), 2300, 1., '#DCE8FF', 560); a.visible_glossy = a.visible_camera = False; bake_value(a.data, 'energy', FR, [pw*8.5e6*q['sky'] for q in Q])
    B = []; X_ = -HX-24; big = 6000.; ed = [-big]+[e for y in WY for e in (y-WW/2, y+WW/2)]+[big]
    for a, b in zip(ed[::2], ed[1::2]): B.append((X_-1, X_+1, a, b, -100, big))
    B += [(X_-1, X_+1, -big, big, -100, WZ0), (X_-1, X_+1, -big, big, WZ1, big)]
    for y in WY:
        for i in range(1, 3): u = y-WW/2+WW*i/3; B.append((X_-1, X_+1, u-4., u+4., WZ0, WZ1))
        for j in range(1, 5): z = WZ0+(WZ1-WZ0)*j/5; B.append((X_-1, X_+1, y-WW/2, y+WW/2, z-4, z+4))
    shade_only(boxes(B, principled('gobo', '#000000'), 'stencil')); return s
def shell(FR, Q, door):
    """Walls, windows, roof, floor. door(f): how far the two leaves of the hall door stand open, in degrees."""
    mesh_obj('floor', [(-HX, Y0-600, 0), (HX, Y0-600, 0), (HX, Y1+700, 0), (-HX, Y1+700, 0)], [(0, 1, 2, 3)], polished(), False)
    wl = plaster('a-wall', '#EEF2FA', '#E3E9F5'); st = principled('a-steel', '#F3F6FC', rough=.45, spec=.3); bw = plaster('a-end', '#1F5BEA', '#1A50D6'); fl = principled('v-flute', '#1C52E4', rough=.5, spec=.3); B = []
    for sx in (-1, 1):
        xo, xi = sorted((sx*HX, sx*(HX+50))); ed = [Y0]+[e for y in WY for e in (y-WW/2, y+WW/2)]+[Y1]
        for a, b in zip(ed[::2], ed[1::2]): B.append((xo, xi, a, b, WZ0, WZ1)); c = (a+b)/2; B.append((sx*HX-(16 if sx > 0 else 0), sx*HX+(0 if sx > 0 else 16), c-24, c+24, 0, HZ))          # pilasters
        B += [(xo, xi, Y0, Y1, 0, WZ0), (xo, xi, Y0, Y1, WZ1, HZ), (sx*HX-(4 if sx > 0 else 0), sx*HX+(0 if sx > 0 else 4), Y0, Y1, 0, 16), (sx*HX-(22 if sx > 0 else 0), sx*HX+(0 if sx > 0 else 22), Y0, Y1, WZ1+22, WZ1+34)]
    ghost(boxes(B, wl, 'walls'))
    B = [(-HX, DX0, Y1, Y1+40, 0, HZ), (DX1, HX, Y1, Y1+40, 0, HZ), (DX0, DX1, Y1, Y1+40, DH, HZ)]; ghost(boxes(B, bw, 'end')); V = [(x, x+17, Y1-7, Y1, 16, HZ) for x in np.arange(-HX+6, HX, 30.) if x+17 < DX0-14 or x > DX1+14 or False]+[(x, x+17, Y1-7, Y1, DH+16, HZ) for x in np.arange(-HX+6, HX, 30.) if DX0-14 <= x+17 and x <= DX1+14]; ghost(boxes(V, fl, 'flutes'))
    ghost(boxes([(DX0-12, DX0, Y1-12, Y1+40, 0, DH+12), (DX1, DX1+12, Y1-12, Y1+40, 0, DH+12), (DX0-12, DX1+12, Y1-12, Y1+40, DH, DH+12)], st, 'frame'))
    # the foyer behind the doors
    fo = plaster('v-foyer', '#F6F4F0', '#EDEAE6'); ghost(boxes([(DX0-260, DX1+260, Y1+640, Y1+660, 0, 500), (DX0-270, DX0-260, Y1+40, Y1+660, 0, 500), (DX1+260, DX1+270, Y1+40, Y1+660, 0, 500), (DX0-260, DX1+260, Y1+40, Y1+660, 480, 500)], fo, 'foyer'))
    op = lambda f: smooth(door(f)/88.); g = glow('v-foyerl', '#FFE2AC', FR, lambda f: 1.6+2.6*op(f)); nolight(g); w = ghost(mesh_obj('foyerglow', [(DX0-250, Y1+630, 0), (DX1+250, Y1+630, 0), (DX1+250, Y1+630, 470), (DX0-250, Y1+630, 470)], [(0, 1, 2, 3)], g, False)); w.visible_diffuse = False
    a = area('foyer', ((DX0+DX1)/2, Y1+30, 170), (60, 200, 30), 230, 1., '#FFDFA0', 290, 95); a.visible_glossy = False; bake_value(a.data, 'energy', FR, [1.+1.5e7*op(f) for f in FR])
    lf = coat('v-door', '#F4F6FB', .36, .05, spec=.4); cr = chrome(); wd = (DX1-DX0)/2
    for s, x in ((1, DX0), (-1, DX1)):
        r = empty('leaf', (x, Y1+4, 0)); rbox('leaf', wd-1, 5, DH-3, .5, lf, 3, (s*wd/2, 0, DH/2), r); [rbox('panel', wd-34, 1.2, h, .5, lf, 3, (s*wd/2, -2.9, z), r) for h, z in ((130, 210), (76, 72))]; tube('push', [(s*(wd-14), -8, 92), (s*(wd-14), -8, 134)], 1.5, cr, 18, 5, r); bake(r, FR, [T3(x, Y1+4, 0) @ Rz(s*door(f)) for f in FR])          # they open into the foyer
    drapes()
    # window bars, sky
    B = []
    for sx in (-1, 1):
        for y in WY:
            for i in range(4): u = y-WW/2+WW*i/3; w_ = 5 if i in (0, 3) else 2.6; B.append((sx*(HX+22)-4, sx*(HX+22)+4, u-w_, u+w_, WZ0, WZ1))
            for j in range(6): z = WZ0+(WZ1-WZ0)*j/5; w_ = 5 if j in (0, 5) else 2.6; B.append((sx*(HX+22)-4, sx*(HX+22)+4, y-WW/2, y+WW/2, z-w_, z+w_))
    ghost(boxes(B, st, 'bars')); m = bpy.data.materials.new('a-sky'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K = nt.nodes.new, nt.links.new; e, o_ = N('ShaderNodeEmission'), N('ShaderNodeOutputMaterial'); K(e.outputs[0], o_.inputs[0]); c0 = N('ShaderNodeRGB'); [bake_value(nt, c0.outputs[0].path_from_id('default_value'), FR, [_c(q['winhex'])[i] for q in Q], i) for i in range(3)]
    ge, sp, tx, cr_, mu = N('ShaderNodeNewGeometry'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeTexNoise'), N('ShaderNodeMapRange'), N('ShaderNodeMix'); mu.data_type = 'RGBA'; mu.blend_type = 'MULTIPLY'; K(ge.outputs['Position'], sp.inputs[0]); K(ge.outputs['Position'], tx.inputs['Vector']); tx.inputs['Scale'].default_value = .012; tx.inputs['Detail'].default_value = 5.; ad = N('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; K(tx.outputs[0], ad.inputs[0]); ad.inputs[1].default_value = -420.; K(sp.outputs[2], ad.inputs[2]); K(ad.outputs[0], cr_.inputs[0]); cr_.inputs[1].default_value, cr_.inputs[2].default_value, cr_.inputs[3].default_value, cr_.inputs[4].default_value = -30., 70., 1., 0.; K(cr_.outputs[0], mu.inputs['Factor']); K(c0.outputs[0], mu.inputs[6]); mu.inputs[7].default_value = (.30, .46, .78, 1); K(mu.outputs[2], e.inputs[0])          # trees outside, out of focus; bake_value(nt, e.inputs[1].path_from_id('default_value'), FR, [q['win'] for q in Q]); nolight(m)
    for sx in (-1, 1): ghost(mesh_obj('sky', [(sx*(HX+52), Y0, 0), (sx*(HX+52), Y1, 0), (sx*(HX+52), Y1, HZ), (sx*(HX+52), Y0, HZ)], [(0, 1, 2, 3)], m, False))
    B = [(-HX, HX, Y0, Y1, HZ, HZ+10)]                                                       # roof: deep white beams both ways
    for y in np.arange(Y0+60, Y1, 215.): B.append((-HX, HX, y-13, y+13, HZ-46, HZ))
    for x in np.arange(-780, 781, 260.): B.append((x-10, x+10, Y0, Y1, HZ-34, HZ))
    ghost(boxes(B, st, 'roof'))
def curtain(FR, push):
    """The curtain to backstage: heavy blue velvet across the whole end. push(f, x): how far its hem is blown towards us."""
    m = velvet('v-velvet', '#1A4FE0', '#8FB2FF'); n, k = 420, 14; x = np.linspace(-HX, HX, n); zs = np.linspace(2, 560, k); f_ = 15*np.sin(x*2*math.pi/58+.7*np.sin(x*.021))+5*np.sin(x*2*math.pi/23+1)
    def shape(f): p = np.array([push(f, a) for a in x]); return np.concatenate([np.stack([x, Y0+f_*(.75+.25*(1-z/560))+p*(1-z/560)**2.2, np.full(n, z)], 1) for z in zs])
    S = [shape(f) for f in FR]; o = mesh_obj('curtain', S[0], [(j*n+i, j*n+i+1, (j+1)*n+i+1, (j+1)*n+i) for j in range(k-1) for i in range(n-1)], m, True); len(FR) > 1 and shape_anim(o, FR, S); ghost(o); ghost(boxes([(-HX, HX, Y0-30, Y0+34, 548, 566), (-HX, HX, Y0-30, Y0-10, 548, HZ)], principled('a-steel', '#F3F6FC', rough=.45, spec=.3), 'pelmet')); return o
# ------------------------------------------------------------------ what comes and goes
def folding():
    """The folding chair in its three moving parts: white tube, blue seat and back."""
    from remember.hero import parts
    from remember.things import cast
    C = cast('blue'); bl = principled('o-seat', '#1C55EE', rough=.42, spec=.35); mats = (C['white'], bl, principled('o-rubber', '#10183A', rough=.6), C['white']); out = []
    for i, (V, F, mi) in enumerate(parts()): o = mesh_obj('c', V, F, mats); mi = list(mi); o.data.polygons.foreach_set('material_index', mi); out.append(link_out(o))
    return out
def reeded(R=86., n=180):
    """The rim of a table top: aluminium, reeded like the edge of a coin."""
    a = np.linspace(0, 2*math.pi, n*4, endpoint=False); r = R+.35+.32*np.sign(np.sin(a*n)); V = [(q*math.cos(t), q*math.sin(t), z) for z in (-1.7, 1.7) for t, q in zip(a, r)]; m = n*4; return link_out(mesh_obj('rim', V, [(i, (i+1) % m, m+(i+1) % m, m+i) for i in range(m)], brass('v-rim', '#F0C06A', .18), False))
def legs4(h=71.):
    st = chrome(); return link_out(merged('legs', [(*tube_part((sx*30, sy*30, -2), (sx*50, sy*50, -h), 1.7, 14), 0) for sx in (-1, 1) for sy in (-1, 1)], [st]))
CR, CDROP = 86., 73.
NA, NU = 144, 30
_a = np.linspace(0, 2*math.pi, NA, endpoint=False)
def drape(k=1., puff=0., ph=0.):
    """The cloth on its table: flat, then down in folds. k: how deep the folds are; puff: how far the air still holds the skirt out."""
    L = np.linspace(0, CR+CDROP-.8, NU+1)[1:]; V = [(0, 0, 0)]
    for s in L:
        if s <= CR-2: r, z, q = s, 0., 0.
        else: d = s-CR; q = clamp(d/CDROP); r = CR+min(d, 0)*0+1.4*smooth((d+2)/4); z = -max(0., d); q_ = q; r += puff*30*math.sin(q*1.9)*1.; z *= 1-puff*.30*q
        w = r+(q**.9)*k*(4.2*np.sin(_a*20+.8*np.sin(_a*5+ph))+1.8*np.sin(_a*9+1+ph)); V += list(zip(w*np.cos(_a), w*np.sin(_a), np.full(NA, z)))
    return np.array(V)
def chute(ph=0., t=0.):
    """The cloth in the air: a wide dome full of wind, its rim scalloped and shivering. Its height is measured from where it will touch the edge of the table."""
    L = np.linspace(0, CR+CDROP-.8, NU+1)[1:]; T = L[-1]; V = [(0, 0, 0)]; R = T/1.62; k = .70; br = 1+.035*math.sin(t*.8+ph)
    for s in L:
        th = s/R; r = R*math.sin(min(th, math.pi/2))*br; z = R*(math.cos(min(th, math.pi/2))-1)*k-max(0., th-math.pi/2)*R; q = clamp(s/T)**1.5; w = r+q*(5.5*np.sin(_a*12+ph)+2.*np.sin(_a*5+t*.9+ph)+1.3*np.sin(_a*31+2*ph+s*.03)); sc = q*2.6*(1-np.cos(_a*12+ph+.6))+q*3.*np.sin(_a*3-t*.7+ph)-4.2*math.sin(math.pi*clamp(s/T)**.8)*np.abs(np.sin(_a*6+ph/2))**3; V += list(zip(w*np.cos(_a), w*np.sin(_a), z+sc))
    V = np.array(V); V[:, 2] += R*k*(1-math.cos(math.asin(min(1., (CR+2)/(R*br))))); return V
CF = [(0, 1+i, 1+(i+1) % NA) for i in range(NA)]+[(1+j*NA+i, 1+(j+1)*NA+i, 1+(j+1)*NA+(i+1) % NA, 1+j*NA+(i+1) % NA) for j in range(NU-1) for i in range(NA)]
def cloth_at(d, ph=0.):
    """d: frames to the moment it touches the table (negative: still in the air). Points above the middle of the table top, which is 0."""
    if d < 0: x = clamp(-d/25.); return chute(ph, d)+[16*math.sin(d*.21+ph)*min(1, -d/5.), 10*math.cos(d*.17+ph)*min(1, -d/5.), 510*x**1.12]
    A = chute(ph, d); B = drape(1.+.5*math.exp(-d/4.)*math.sin(d*.9), math.exp(-d/5.)+.22*math.exp(-d/6.)*math.sin(d*.8), ph); rad = np.hypot(B[:, 0], B[:, 1]); s = np.r_[0, np.repeat(np.linspace(0, 1, NU+1)[1:], NA)]; u = np.array([smooth(clamp((d-3.5*(1-q))/6.)) for q in s])[:, None]; V = A*(1-u)+B*u; top = (rad < CR+1) | (np.hypot(V[:, 0], V[:, 1]) < CR+1.6); V[top, 2] = np.maximum(V[top, 2], .5); return V
def cloth_mat(): return linen('v-cloth', '#F9FAFD', '#EDF0F7', wrinkle=1.1, crease=0., through=.30)
def globe_kit(): return nolight(emission('v-globe', '#FFD690', 5.5))
def lamp_mesh():
    """What stands in the middle of a dinner table: a brass stem, a warm globe."""
    return link_out(merged('lamp', [(*tube_part((0, 0, 0), (0, 0, 1.4), 6.5, 40), 0), (*tube_part((0, 0, 1.4), (0, 0, 1.41), 6.5, 40, .1), 0), (*tube_part((0, 0, 1), (0, 0, 27), .7, 16), 0), (*tube_part((0, 0, 26), (0, 0, 27.4), 3., 24), 0), (*ball_part((0, 0, 35), 8.6, (1, 1, 1), 20, 32), 1)], [brass(), globe_kit()]))
def chandelier_mesh():
    """Two rings of brass, eighteen globes, thin rods to a hub. Origin: the middle of the large ring."""
    br, gl = brass('v-brass', '#E8B65C', .16), globe_kit(); P = []
    for R, z, n in ((108., 0., 12), (62., 46., 8)):
        a = np.linspace(0, 2*math.pi, 73); C = [(R*math.cos(t), R*math.sin(t), z) for t in a]; P += [(*tube_part(C[i], C[i+1], 2.4, 12), 0) for i in range(72)]
        for i in range(n): t = 2*math.pi*i/n; x, y = R*math.cos(t), R*math.sin(t); P += [(*tube_part((x, y, z), (x, y, z+7), 3.4, 16, 2.2), 0), (*ball_part((x, y, z+15), 9.5, (1, 1, 1), 16, 24), 1)]
        for i in range(4): t = 2*math.pi*(i+.5)/4; P.append((*tube_part((R*math.cos(t), R*math.sin(t), z), (0, 0, 120), .8, 10), 0))
    P.append((*tube_part((0, 0, 112), (0, 0, 130), 7., 24, 3.), 0)); return link_out(merged('chandelier', P, [br, gl]))
def screen_img(kind, u=1., w=960, h=560):
    """The picture on the screen, first row on top, linear light. kind 0: Session 2; 1: Dinner, wiped in by u."""
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new('RGB', (w, h), (28, 85, 238)); d = ImageDraw.Draw(im); F = lambda s, n='ExpandedExtraBold': ImageFont.truetype('/opt/phe/ttf/AnekLatin-%s.ttf' % n, s)
    if kind == 0:
        f = F(150); d.text((w/2, h*.45), 'Session 2', font=f, fill='white', anchor='mm'); d.text((w/2, h*.72), 'after coffee', font=F(56, 'ExpandedMedium'), fill='white', anchor='mm')
    else:
        g = Image.new('RGB', (w, h), (247, 249, 255)); e = ImageDraw.Draw(g); e.text((w/2, h*.50), 'Dinner', font=F(205), fill=(28, 85, 238), anchor='mm'); x = (w+260)*u; mk = Image.new('L', (w, h), 0); ImageDraw.Draw(mk).polygon([(-300, 0), (x, 0), (x-260, h), (-560, h)], fill=255); im.paste(g, (0, 0), mk)
    a = np.asarray(im, np.float32)/255; return np.where(a <= .04045, a/12.92, ((a+.055)/1.055)**2.4)
def led(name, w=960, h=560, k=1.25):
    im = bpy.data.images.new(name, w, h, alpha=False, float_buffer=True, is_data=True); m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K = nt.nodes.new, nt.links.new; t, e, g, a, o = N('ShaderNodeTexImage'), N('ShaderNodeEmission'), N('ShaderNodeBsdfGlossy'), N('ShaderNodeAddShader'), N('ShaderNodeOutputMaterial'); t.image = im; K(t.outputs[0], e.inputs[0]); e.inputs[1].default_value = k; g.inputs[0].default_value = (.03, .035, .05, 1); g.inputs['Roughness'].default_value = .4; K(e.outputs[0], a.inputs[0]); K(g.outputs[0], a.inputs[1]); K(a.outputs[0], o.inputs[0]); nolight(m)
    def put_(A): p = np.ones((h, w, 4), np.float32); p[..., :3] = A[::-1]; im.pixels.foreach_set(p.ravel()); im.update()
    return m, put_

def top_(R=86.):
    """A round table top, honey oak on both faces."""
    ok = oak('v-oak', '#F0C68A', '#D09A58', 0, .30); a = np.linspace(0, 2*math.pi, 145)[:-1]; n = 144; V = [(r*math.cos(q), r*math.sin(q), z) for r, z in ((R, 1.55), (R, -1.55)) for q in a]; return link_out(mesh_obj('top', V, [tuple(range(n)), tuple(range(2*n-1, n-1, -1))], ok, False))
def inlay():
    P = []
    for r in (30., 72.):
        for s in (-1, 1): a = np.linspace(0, 2*math.pi, 97)[:-1]; P.append(([(q*math.cos(t), q*math.sin(t), s*1.6) for q in (r-1.3, r+1.3) for t in a], [(i, (i+1) % 96, 96+(i+1) % 96, 96+i) for i in range(96)], 0))
    return link_out(merged('inlay', P, [brass('v-rim', '#F0C06A', .18)], False))
def drapes():
    """Blue curtains, gathered at both sides of every window."""
    m = velvet('v-velvet', '#1A4FE0', '#8FB2FF'); n, k = 64, 10; P = []
    for sx in (-1, 1):
        for y in WY:
            for e in (-1, 1):
                V = []
                for j in range(k):
                    z = mix(3., 652., j/(k-1)); w = 74-20*math.exp(-((z-190)/120.)**2)
                    for i in range(n): u = i/(n-1); V.append((sx*(HX-20-7*math.sin(u*2*math.pi*6+y*.3+e)-3*math.sin(u*2*math.pi*13+y)), y+e*(WW/2+30-w*u), z))
                P.append((V, [(j*n+i, j*n+i+1, (j+1)*n+i+1, (j+1)*n+i) for j in range(k-1) for i in range(n-1)], 0))
    return ghost(merged('drapes', P, [m]))

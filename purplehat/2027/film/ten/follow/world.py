"""The venue of "Follow your dot.": an entrance hall of pale polished stone with tall panes on the left and twelve white doors in a blue wall on the right; a ramp next to a few steps; a long concourse with a coffee bar; an escalator in a wide flight of stairs; a portal; a small theatre.
All in one piece along +y, seen from knee height. 1 unit = 1 cm. ground(x, y) says how high the floor is."""
from ten.way.things import *
from room.kit import oak, merged, tube_part
XL, XR, TOP = -560., 620., 760.                                                           # panes, blue wall, underside of the ceiling
RY0, RY1, ZB, RX = 620., 1320., -105., -70.                                              # ramp from RY0 to RY1, left of RX there are steps
NST, TR = 7, 40.; EX, EY0, EY1, ZC = 40., 3480., 3826., 95.; PORT = 4150.                  # steps; escalator: its middle, foot, head; upper floor; the wall with the portal
CX, CY0, CY1, LZ = 234., 2700., 3230., 55.6                                               # coffee bar: its front, from, to; the low shelf is as high as the case (6.6 + 49)
AX, ROW0, RP = 40., 4330., 96.; ROWS = 'HGFEDCBA'                                          # theatre: middle of the aisle, first row, pitch
def rampz(y): return ZB*np.clip((y-RY0)/(RY1-RY0), 0, 1)
def ground(x, y):
    """Height of the still floor (not of the moving stairs)."""
    x, y = np.asarray(x, float), np.asarray(y, float); z = np.where(x < RX, -np.clip(np.ceil((y-RY0)/TR), 0, NST)*(-ZB/NST), rampz(y)); return np.where(y > EY1, ZC, np.where(y < RY0, 0., z))
def flight(x, y):
    n = 13; return np.where(y > EY1, ZC, ZB+np.clip(np.ceil((y-EY0)/((EY1-EY0)/n)), 0, n)*(ZC-ZB)/n)
# ------------------------------------------------------------------ materials
def stone(name='f-stone', a='#C3CBD9', b_='#AFB9CA', seam='#7C89A0', s=(118., 118.), rough=(.045, .15), off=.5):
    """Polished pale stone in large slabs: every slab a little different, thin joints, a soft vein, wipe marks in the gloss."""
    m, k = fresh(name, a, rough=.1, spec=.5)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeNewGeometry').outputs['Position']; sp = N('ShaderNodeSeparateXYZ'); K_(P, sp.inputs[0]); v = M('DIVIDE', M('ADD', sp.outputs[1], 7000.), s[1]); iv = M('FLOOR', v); u = M('ADD', M('DIVIDE', M('ADD', sp.outputs[0], 7000.), s[0]), M('MULTIPLY', M('FLOORED_MODULO', iv, 2.), off)); iu = M('FLOOR', u); fu, fv = M('SUBTRACT', u, iu), M('SUBTRACT', v, iv); eu, ev = M('MULTIPLY', M('MINIMUM', fu, M('SUBTRACT', 1., fu)), s[0]), M('MULTIPLY', M('MINIMUM', fv, M('SUBTRACT', 1., fv)), s[1]); e = M('MINIMUM', eu, ev); jt = rng(e, .18, .34, 1, 0)
    cx = N('ShaderNodeCombineXYZ'); K_(iu, cx.inputs[0]); K_(iv, cx.inputs[1]); wn = N('ShaderNodeTexWhiteNoise'); K_(cx.outputs[0], wn.inputs['Vector']); h = wn.outputs['Value']; q = N('ShaderNodeVectorMath'); q.operation = 'MULTIPLY_ADD'; K_(wn.outputs['Color'], q.inputs[0]); q.inputs[1].default_value = (900,)*3; K_(P, q.inputs[2]); pv = q.outputs[0]
    cl = noise(pv, .012, 6, .62, 1.); vn = noise(pv, .02, 7, .62, 2.6); vein = rng(M('ABSOLUTE', M('SUBTRACT', vn, .5)), 0, .022, .55, 0, True); grain_ = noise(P, 1.6, 4, .75); c = mix_(rng(M('ADD', M('MULTIPLY', cl, .65), M('MULTIPLY', h, .35)), .30, .70, 0, 1, True), b_, a); c = mix_(vein, c, '#8F9CB3'); c = mix_(M('MULTIPLY', rng(grain_, .58, .72, 0, 1, True), .28), c, '#8895AC'); K_(mix_(jt, c, seam), b.inputs['Base Color'])
    wipe = noise(mapping(P, (.35, 1., 1.)), .018, 5, .6); K_(M('ADD', rng(M('ADD', M('MULTIPLY', wipe, .75), M('MULTIPLY', h, .25)), .32, .68, *rough), M('MULTIPLY', jt, .5)), b.inputs['Roughness']); K_(bump(M('ADD', M('MULTIPLY', jt, -1.), M('MULTIPLY', noise(P, .035, 2, .4), .5)), .10, .5), b.inputs['Normal']); return m
def clear(name='f-glass', tint=(.86, .94, 1., 1), rough=.02):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K = nt.nodes.new, nt.links.new; t, g, x, f, o = N('ShaderNodeBsdfTransparent'), N('ShaderNodeBsdfGlossy'), N('ShaderNodeMixShader'), N('ShaderNodeFresnel'), N('ShaderNodeOutputMaterial'); t.inputs[0].default_value = tint; g.inputs['Roughness'].default_value = rough; f.inputs[0].default_value = 1.5; K(f.outputs[0], x.inputs[0]); K(t.outputs[0], x.inputs[1]); K(g.outputs[0], x.inputs[2]); K(x.outputs[0], o.inputs[0]); return m
def ghost(o, shadow=False):
    """Ceilings and far walls: the lens and the polished floor see them, the light of the hall does not."""
    o.visible_diffuse = o.visible_transmission = False; o.visible_shadow = shadow; return o
def leafy(name='f-leaf', a='#1E5A48', b_='#0F3A33'):
    m, k = fresh(name, a, rough=.30, spec=.5)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; K_(mix_(rng(noise(P, .06, 3, .5), .35, .65, 0, 1, True), b_, a), b.inputs['Base Color']); return m
def plant(loc, seed=1, n=26, h=120., spread=.55, mat=None):
    """Strelitzia: stems that fan out, long blades that bend over, a fold along the middle."""
    g = np.random.default_rng(seed); V, F = [], []
    for i in range(n):
        a = g.uniform(0, 2*math.pi); u_ = g.uniform(.45, 1.); L_ = h*u_; ln = spread*g.uniform(.35, 1.1); d = np.array([math.cos(a), math.sin(a)]); sd = np.array([-d[1], d[0]]); k = 15; T = np.linspace(0, 1, k); bl = np.clip((T-.42)/.58, 0, 1); w = np.where(T < .42, .55, .55+h*.092*np.sin(math.pi*np.minimum(bl*.93+.05, 1))**.75*g.uniform(.8, 1.15)); r = L_*(ln*T+.55*ln*T**3); z = L_*(T-.42*ln*T**3.2); bend = g.uniform(-.25, .25); b = len(V); base = g.normal(0, h*.05, 2)
        for j in range(k):
            c = base+d*r[j]+sd*bend*r[j]*T[j]
            for s in (-1, -.5, 0, .5, 1): p = c+sd*w[j]*s; V.append((p[0], p[1], z[j]+.30*w[j]*abs(s)+.03*h*math.sin(9*T[j]+s*2)*abs(s)*(bl[j] > 0)))
        F += [(b+j*5+q, b+j*5+q+1, b+(j+1)*5+q+1, b+(j+1)*5+q) for j in range(k-1) for q in range(4)]
    o = mesh_obj('plant', V, F, mat or leafy(), True); o.location = loc; return o
def trough(x0, x1, y0, y1, z, h, mat, soil, seed=1, step=95., hp=120.):
    rbox('trough', x1-x0, y1-y0, h, 3.5, mat, loc=((x0+x1)/2, (y0+y1)/2, z+h/2)); quad(x0+4, x1-4, y0+4, y1-4, z+h+.1, soil, 'soil'); n = max(1, int((y1-y0)/step)); m = max(1, int((x1-x0)/step))
    for i in range(n):
        for j in range(m): plant((x0+(x1-x0)*(j+.5)/m, y0+(y1-y0)*(i+.5)/n, z+h), seed*31+i*7+j, 24, hp*(.85+.3*hash1(i+j, seed)), .5)
# ------------------------------------------------------------------ the parts of the hall
def outside(seed=4):
    g = np.random.default_rng(seed); quad(-9000, XL-12, -4000, 9000, -8, principled('f-plaza', '#C6D2E4', rough=.9), 'plaza'); lf = leafy('f-tree', '#2F6B55', '#184A41'); V, F = [], []
    for i in range(26):                                                                   # trees out there, out of focus
        x, y = -1250-g.uniform(0, 900), -1500+i*260+g.normal(0, 60); r0 = g.uniform(130, 210); c = np.array([x, y, 330+r0*.6])
        q = g.normal(size=(330, 3)); q /= np.linalg.norm(q, axis=1)[:, None]; q = c+q*r0*g.uniform(.55, 1., (330, 1))*[1, 1, .85]
        for p in q: a, b_ = g.normal(size=3), g.normal(size=3); a = a/np.linalg.norm(a)*19; b_ = b_/np.linalg.norm(b_)*13; b = len(V); V += [p-a, p+b_, p+a, p-b_]; F.append((b, b+1, b+2, b+3))
        b = len(V); V += [(x-9, y, -5), (x+9, y, -5), (x+6, y, 400), (x-6, y, 400)]; F.append((b, b+1, b+2, b+3))
    mesh_obj('trees', V, F, lf, False); boxes([(-1130, -1080, -4000, 9000, -8, 62)], lf, 'hedge')
    towers([(-5200, -900, 900, 900, 2300), (-6300, 900, 1200, 800, 3100), (-5600, 2700, 800, 1100, 1900), (-6900, 4300, 1300, 900, 3600), (-5400, 6100, 900, 900, 2500)], (principled('f-tw', '#D7E3F8', rough=.8), principled('f-tg', '#7FA8E8', rough=.2)))
def panes(y0, y1, z0, wh):
    """The glass front: slim fins, two transoms, a base; and thin glass that only mirrors the low light."""
    ys = np.arange(math.ceil(y0/156.), math.ceil(y1/156.)).astype(int); fin = lambda k: (XL-22, XL+10, k*156.-4, k*156.+4, z0, TOP+30); boxes([fin(k) for k in ys if k % 4], wh, 'fins').visible_shadow = False; B = [fin(k) for k in ys if k % 4 == 0]          # only every fourth throws a shadow: at this pace all of them would flicker
    B += [(XL-12, XL+2, y0, y1, z, z+7) for z in (z0+262, z0+546)]+[(XL-14, XL+4, y0, y1, z0-10, z0+13)]; boxes(B, wh, 'fins')
def drum(x, y, z, wh, st, r=33., h=None):
    o = lathe('column', [(r, 0), (r, (h or TOP-z)+30)], wh, 96, loc=(x, y, z)); lathe('shoe', [(r+1.4, 0), (r+1.4, 11), (r+.9, 11.7), (r, 11.7)], st, 96, loc=(x, y, z)); return o
def ceiling(y0, y1, near=None):
    """Oiled wood fins across the hall, a white grid of light slots between them."""
    out = []; keep = lambda o: (out.append(ghost(o)), o)[1]; wd = oak('f-fins', '#B97C48', '#855532', 0, .38); keep(boxes([(XL-10, XR+10, y, y+5, TOP-34, TOP) for y in np.arange(y0, y1, 34.)], wd, 'fins')); keep(boxes([(XL-10, XR+10, y0, y1, TOP+20, TOP+24)], principled('f-ceil', '#2B2F45', rough=.9), 'ceil')); e = emission('f-slot', '#FFF6E8', 2.6); keep(boxes([(x-5, x+5, y0, y1, TOP-38, TOP-35.5) for x in (-330, 30, 390)], e, 'slots')); return out
def doors(ys, z, wh, bl, st, first=1, F0=XR):
    """White double-height door leaves with steel frames, a number over each: all the same."""
    K1, D_, G_ = [], [], []
    for i, y in enumerate(ys):
        x = F0-3.; K1 += [(x-7, x+1, y-54, y-47, z, z+244), (x-7, x+1, y+47, y+54, z, z+244), (x-7, x+1, y-54, y+54, z+238, z+245)]; D_ += [(x-3, x-.5, y-46.6, y+46.6, z+.6, z+237)]; h = empty('h', (x-3, y+36, z+104)); tube('lever', [(0, 0, -16), (-5.5, 0, -16), (-5.5, 0, 16), (0, 0, 16)], 1.05, st, 14, 4, h); G_ += [(x-3.4, x-2.9, y-46, y+46, z+1, z+22)]
        t = text(str(first+i), 46/TYPE_K, principled('f-num', '#FFFFFF', rough=.45), (x-2.2, y, z+286), (math.pi/2, 0, -math.pi/2), 'AnekLatin-ExpandedExtraBold', 1.4)
    boxes(K1, st, 'jambs'); boxes(D_, wh, 'leaves'); boxes(G_, st, 'kick')
def escalator(x, F, fn, seed=0, back_=False):
    """Moving stairs between glass panels: black rubber rail, steel skirts, ribbed treads with a yellow-free blue comb. fn(f): how far the steps have come, in steps."""
    st = alu_(); blk = principled('f-rubberrail', '#0D0E16', rough=.42, spec=.5); rb, k = fresh('f-tread', '#8E97A8', rough=.35, metal=1.)
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, fl = k; sp = N('ShaderNodeSeparateXYZ'); K_(N('ShaderNodeTexCoord').outputs['Object'], sp.inputs[0]); r_ = M('SINE', M('MULTIPLY', sp.outputs[0], 2*math.pi/.95)); K_(mix_(rng(r_, -.4, .3, 0, 1, True), '#2B303C', '#A9B2C2'), b.inputs['Base Color']); K_(bump(r_, .6, .4), b.inputs['Normal'])
    w = 50.; run, rise = 40., 23.1; n = 11; EL = EY1-EY0; V, Q = [], []; ed = principled('f-edge', '#1C55EE', rough=.5)
    root = empty('steps')
    bx = boxes([(-w, w, 0, run, -rise, 0)], rb, 'step'); me = bx.data; bpy.data.objects.remove(bx); eg = boxes([(-w, w, -.1, 1.2, -1.6, .12)], ed, 'edge'); me2 = eg.data; bpy.data.objects.remove(eg)
    for i in range(n):
        for q in (me, me2):
            o = link(bpy.data.objects.new('step', q)); M = []
            for f in F: s = (i+fn(f)) % n-1.; M.append(Matrix.Translation((x, EY0-20+s*run, escz(EY0-20+s*run+run/2))))
            jump = [False]+[abs(M[j].translation.y-M[j-1].translation.y) > 200 for j in range(1, len(M))]; hide = [j or (i_+1 < len(jump) and jump[i_+1]) for i_, j in enumerate(jump)]; bake(o, F, M, [not h for h in hide])
    for s in (-1, 1):
        X = x+s*(w+5); q = [(EY0-120, ZB), (EY0-10, ZB), (EY1+10, ZC), (EY1+120, ZC)]; gl = clear(); P = [(y, z+6) for y, z in q]+[(y, z+92) for y, z in q[::-1]]; mesh_obj('panel', [(X, y, z) for y, z in P], [(0, 1, 6, 7), (1, 2, 5, 6), (2, 3, 4, 5)], gl, False)
        pt = bez((X, EY0-96, ZB+22), (X, EY0-134, ZB+50), (X, EY0-104, ZB+93), (X, EY0-50, ZB+95), (X, EY0-4, ZB+100), (X, (EY0+EY1)/2, (ZB+ZC)/2+99), (X, EY1+4, ZC+98), (X, EY1+60, ZC+95), (X, EY1+110, ZC+93), (X, EY1+136, ZC+50), (X, EY1+96, ZC+22), n=14); r = tube('rail', pt, 3.2, blk, 14, 4)
        sk = [(X-5, X+5)]; 
        for a, b_ in sk: mesh_obj('skirt', [(xx, y, z+dz) for xx in (a, b_) for dz in (-40, 7) for y, z in q], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (8, 12, 13, 9), (9, 13, 14, 10), (10, 14, 15, 11), (4, 5, 13, 12), (5, 6, 14, 13), (6, 7, 15, 14), (0, 4, 12, 8), (3, 11, 15, 7)], st, False)
        e = tube('glow', [(X-s*5.3, y, z+5.2) for y, z in q], .7, emission('f-eglow', '#BFD5FF', 5.), 8, 2); e.visible_diffuse = False
    boxes([(x-w-14, x+w+14, EY0-125, EY0-20, ZB-4, ZB+.5), (x-w-14, x+w+14, EY1+14, EY1+125, ZC-4, ZC+.5)], rb, 'plates')
def escz(y):
    """Height of a tread whose middle is at y: flat at both ends, 30 degrees between."""
    u = np.asarray(y, float); s = (ZC-ZB)/(EY1-EY0); a = ZB+(u-EY0)*s; return float(np.clip(a, ZB, ZC)) if np.ndim(y) == 0 else np.clip(a, ZB, ZC)
def alu_(): return anodised('f-steel', '#C4CAD5', rough=.24, wear=.12, scale=.5, metal=1., streak=(1, 9, 1), bump=.02)
def cup_mesh():
    """A white paper cup with a blue sleeve and a lid. Stands on z = 0."""
    return None
def cup(parent=None, s=1.):
    wh = principled('f-paper', '#FBFBFD', rough=.55, spec=.35); bl = coat('f-sleeve', '#1C55EE', .6, .15, spec=.3); ld = principled('f-lid', '#FFFFFF', rough=.25, spec=.5); r = empty('cup', (0, 0, 0), parent); lathe('cup', [(0, .3), (2.8, .3), (2.85, 0), (3.0, 0), (4.05, 10.6), (3.9, 10.6)], wh, 64, r); lathe('sleeve', [(3.26, 2.6), (3.42, 2.6), (3.98, 8.0), (3.80, 8.0)], bl, 64, r); lathe('lid', [(4.0, 10.1), (4.38, 10.1), (4.40, 10.7), (4.15, 11.0), (4.0, 11.9), (3.75, 12.15), (3.5, 12.0), (3.4, 11.4), (0, 11.4)], ld, 64, r)
    o = lathe('sip', [(0, 0), (.55, 0), (.5, .16), (0, .16)], principled('f-dark', '#17142E', rough=.42), 20, r); o.location = (0, 2.7, 11.42); r.scale = (s,)*3; return r
def bar(wh, bl, st):
    """The coffee bar: blue ribbed front, a walnut top, and a low walnut shelf along the front, just as high as a cabin case. Machine, grinder, cups."""
    wn = walnut('f-walnut', axis=1); z = ZB; H = 104.; rib = [(CX+16, CX+17.6, y, y+4.2, z+10, z+H-6) for y in np.arange(CY0+4, CY1-6, 7.)]; boxes([(CX+17, CX+88, CY0, CY1, z+8, z+H-5), (CX+14, CX+88, CY0-1, CY0+1, z+8, z+H-5)], bl, 'front'); boxes(rib, bl, 'ribs'); boxes([(CX+24, CX+84, CY0+6, CY1-6, z, z+8)], st, 'plinth'); o = rbox('top', 82, CY1-CY0+8, 4.4, 1.2, wn, loc=(CX+49, (CY0+CY1)/2, z+H-2.4)); sh = rbox('shelf', 24, CY1-CY0-20, 3.4, 1.1, wn, loc=(CX+12, (CY0+CY1)/2-6, z+LZ-1.7)); [rbox('brk', 15, 1.2, 10, .4, st, loc=(CX+11, y, z+LZ-8.2)) for y in np.arange(CY0+40, CY1, 110)]
    tube('footrail', [(CX+9, CY0+10, z+17), (CX+9, CY1-10, z+17)], 1.9, brass(), 20, 5); [tube('fr', [(CX+9, y, z+17), (CX+18, y, z+17)], 1.1, brass(), 12, 3) for y in np.arange(CY0+40, CY1, 110)]
    T_ = z+H; ch = chrome(); mx, my = CX+56, CY0+330; rbox('mach', 50, 96, 36, 5, coat('f-mach', '#F6F8FC', .22, .04, spec=.5), loc=(mx, my, T_+26)); rbox('machb', 46, 92, 8, 2, ch, loc=(mx-2, my, T_+5)); rbox('machf', 3, 88, 9, 1.2, ch, loc=(mx-26, my, T_+36)); [turned_('grp', [(0, 0), (4.2, 0), (4.2, 5), (3.6, 6.4), (0, 6.4)], ch, 32, None, (mx-29, my+q, T_+22)) for q in (-24, 24)]; [tube('pf', [(mx-29, my+q, T_+21), (mx-46, my+q, T_+19)], 1.4, principled('f-dark', '#17142E', rough=.42), 14, 5) for q in (-24, 24)]; tube('wand', bez((mx-27, my-42, T_+34), (mx-34, my-43, T_+28), (mx-35, my-43, T_+14), n=8), .5, ch, 10, 3)
    for i in range(3):
        for j in range(5): tp = lathe('stack', [(3.0, 0), (4.05, 10.6), (4.2, 10.6), (4.2, 11.4), (4.05, 11.4)], principled('f-paper', '#FBFBFD', rough=.55), 32, loc=(CX+34+i*9.4, CY0+70+hash1(i, 3), T_+j*1.9)); 
    [lathe('jar', [(0, 0), (7, 0), (7.4, 1), (7.4, 22), (6, 24.5), (6, 26)], clear('f-jar'), 48, loc=(CX+50, CY0+150+q*19, T_)) for q in range(3)]; [lathe('beans', [(0, .6), (6.9, .6), (6.9, 14+3*q), (0, 15.5+3*q)], principled('f-beans', '#3A2114', rough=.5, bump=(1.2, .9, .6)), 40, loc=(CX+50, CY0+150+q*19, T_)) for q in range(3)]; [lathe('jlid', [(0, 27.6), (6.2, 27.6), (6.4, 26), (6.4, 25)], brass(), 40, loc=(CX+50, CY0+150+q*19, T_)) for q in range(3)]
    # lamps over it: three blue shades with a warm inside
    for y in (CY0+90, CY0+265, CY0+440): o = lathe('shade', [(2, 34), (5, 33), (8, 28), (27, 6), (31, 0), (30.2, 0), (26, 5.6), (7.4, 27), (0, 30)], bl, 72, loc=(CX+30, y, z+236)); tube('flex', [(CX+30, y, z+268), (CX+30, y, TOP)], .7, principled('f-dark', '#17142E', rough=.42), 8, 2); setattr(ghost(lathe('bulb', [(0, 5), (12, 5), (12, 5.6)], emission('f-bulb', '#FFE3B0', 7.), 32, loc=(CX+30, y, z+236))), 'visible_glossy', False)
    return T_
def railing(x, y0, y1, st):
    n = 6; pt = [(x, y, float(rampz(y))+92) for y in np.linspace(y0, y1, 12)]; tube('hrail', [(x, y0-24, 92)]+pt+[(x, y1+24, float(rampz(y1))+92)], 2.1, st, 18, 6); [tube('post', [(x, y, float(rampz(y))-2), (x, y, float(rampz(y))+92)], 1.3, st, 14, 3) for y in np.linspace(y0+6, y1-6, n)]; [tube('wire', [(x, y0+6, float(rampz(y0+6))+h), (x, y1-6, float(rampz(y1-6))+h)], .35, st, 8, 2) for h in (18, 36, 54, 72)]

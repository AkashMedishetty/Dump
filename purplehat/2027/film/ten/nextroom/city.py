"""One world for the shots 02 and 03: the pixels of your telephone are towers, the towers sink and are the chips of a board, the board curls up along the way and is a tunnel, and in the tunnel fly the greetings of the whole world. Nothing in it moves but the lens, the light in the wires and the greetings.
x to the right, y ahead, z up. A place on the board is u (sideways), v (ahead), h (above it); bend() rolls it up. The lens: way(t), t = frames since 54."""
import math, functools, os, numpy as np, bpy
from ten.kit import *
from ten.nextroom.ui import CACHE, F as FONT
from ten.nextroom.moves import path
P_, HP = 10., 60.                                                                         # one pixel, and how high its towers are
V0, V1, V2, V3 = 420., 640., 860., 1450.                                                    # the towers have become chips; the board begins to curl; it is closed; the end of the tunnel
WT_ = 48.; R_ = WT_/math.pi                                                               # half the width of the board that becomes the tunnel, and the tunnel's radius
def sm(u): u = np.clip(u, 0, 1); return u*u*(3-2*u)
def kappa(v): return sm((np.asarray(v, float)-V1)/(V2-V1))**1.15/R_
def bend(u, v, h):
    k = np.maximum(kappa(v), 1e-7); R = 1/k; a = u*k; return np.stack([(R-h)*np.sin(a), np.asarray(v, float)+0*a, R-(R-h)*np.cos(a)], -1)
# ------------------------------------------------------------------ meshes out of numbers
def build(name, V, F, mat, col=None, uv=None, smooth=False, attrs=None):
    """V (n, 3), F (m, 4) or a list of such; col: one value or colour per vertex as the attribute 'col'."""
    F = np.asarray(F, np.int32); m = bpy.data.meshes.new(name); m.vertices.add(len(V)); m.vertices.foreach_set('co', np.asarray(V, np.float32).ravel()); m.loops.add(F.size); m.loops.foreach_set('vertex_index', F.ravel()); m.polygons.add(len(F)); m.polygons.foreach_set('loop_start', np.arange(0, F.size, F.shape[1], dtype=np.int32)); m.polygons.foreach_set('use_smooth', np.full(len(F), smooth))
    for q in (mat if isinstance(mat, (list, tuple)) else [mat]): m.materials.append(q)
    if col is not None: a = m.attributes.new('col', 'FLOAT_COLOR', 'POINT'); c = np.ones((len(V), 4), np.float32); c[:, :3] = np.asarray(col, np.float32).reshape(len(V), -1); a.data.foreach_set('color', c.ravel())
    for n, a_ in (attrs or {}).items(): q = m.attributes.new(n, 'FLOAT', 'POINT'); q.data.foreach_set('value', np.asarray(a_, np.float32).ravel())
    if uv is not None: m.uv_layers.new(name='uv').data.foreach_set('uv', np.asarray(uv, np.float32)[F.ravel()].ravel())
    m.update(calc_edges=True); o = bpy.data.objects.new(name, m); bpy.context.collection.objects.link(o); return o
_BF = np.array([(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 9, 8), (5, 6, 10, 9), (6, 7, 11, 10), (7, 4, 8, 11), (8, 9, 10, 11)])
def blocks(C, S, c=.12, n=(1, 1)):
    """Boxes with a cut edge: C (k, 3) middle of the foot, S (k, 3) sizes, c the cut. Points in u, v, h, twelve for each box, and faces."""
    C, S = np.asarray(C, float), np.asarray(S, float); k = len(C); c = np.broadcast_to(np.asarray(c, float), (k,)); sx, sy = np.array([-1, 1, 1, -1.]), np.array([-1, -1, 1, 1.]); V = np.empty((k, 12, 3))
    for j, (dz, cut) in enumerate(((0, 0), (1, 0), (2, 1))): z = np.zeros(k) if dz == 0 else S[:, 2]-(c if dz == 1 else 0); V[:, 4*j:4*j+4, 0] = C[:, 0, None]+(S[:, 0, None]/2-cut*c[:, None])*sx; V[:, 4*j:4*j+4, 1] = C[:, 1, None]+(S[:, 1, None]/2-cut*c[:, None])*sy; V[:, 4*j:4*j+4, 2] = (C[:, 2]+z)[:, None]
    F = (_BF[None]+12*np.arange(k)[:, None, None]).reshape(-1, 4); return V.reshape(-1, 3), F
def strips(L, w, h=.06):
    """Flat tapes along lines on the board. L: list of (n, 2) points u, v; every point becomes two."""
    V, F, A, b = [], [], [], 0; w = np.broadcast_to(w, (len(L),))
    for l, w_ in zip(L, w):
        l = np.asarray(l, float); d = np.gradient(l, axis=0); d /= np.maximum(np.linalg.norm(d, axis=1), 1e-9)[:, None]; q = np.stack([-d[:, 1], d[:, 0]], 1); n = len(l); V.append(np.concatenate([np.c_[l+q*w_/2, np.full(n, h)], np.c_[l-q*w_/2, np.full(n, h)]])); i = np.arange(n-1); F.append(np.stack([i, i+n, i+n+1, i+1], 1)+b); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(l, axis=0), axis=1))]; A.append(np.r_[s, s]); b += 2*n
    return np.vstack(V), np.vstack(F), np.concatenate(A)
def B(V): return bend(V[:, 0], V[:, 1], V[:, 2])
# ------------------------------------------------------------------ materials
def lit(name='c-pixel', strength=1.):
    """The top of a pixel gives its colour as light, the glass below it a little less the deeper it is; the colour comes with the mesh."""
    m, k = fresh(name, '#05070F', rough=.18, spec=.5, coat=.5, coat_rough=.05)
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, fl = k; a = N('ShaderNodeAttribute'); a.attribute_name = 'col'; K_(a.outputs['Color'], b.inputs['Emission Color']); sp = N('ShaderNodeSeparateXYZ'); K_(N('ShaderNodeTexCoord').outputs['Object'], sp.inputs[0]); fl_ = M('FRACT', M('MULTIPLY', sp.outputs[2], .33)); nz = N('ShaderNodeSeparateXYZ'); K_(N('ShaderNodeNewGeometry').outputs['True Normal'], nz.inputs[0]); wall_ = M('LESS_THAN', nz.outputs[2], .3); K_(M('MULTIPLY', M('ADD', M('MULTIPLY', M('SUBTRACT', 1., wall_), .95), M('MULTIPLY', wall_, M('ADD', .45, M('MULTIPLY', M('GREATER_THAN', fl_, .72), 3.4)))), strength), b.inputs['Emission Strength'])                  # floors, so that one sees how fast one falls
    return m
def mask_mat():
    """The varnish of the board: deep blue, glossy, uneven where copper lies under it."""
    m, k = fresh('c-board', '#0B2A86', rough=.28, spec=.5, coat=.6, coat_rough=.10)
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, fl = k; P = N('ShaderNodeTexCoord').outputs['Object']; n = noise(P, .9, 6, .65); K_(mix_(rng(noise(P, .06, 5, .6), .35, .7, 0, 1, True), '#08206A', '#0F38A6'), b.inputs['Base Color']); K_(bump(M('ADD', M('MULTIPLY', n, .5), M('MULTIPLY', noise(P, 6., 4, .6), .3)), .10, .06), b.inputs['Normal']); K_(rng(noise(P, .2, 6, .65), .35, .7, .20, .40), b.inputs['Roughness'])
    return m
def gold(name='c-gold', rough=.22): return brass(name, '#E2AE4E', rough)
def tin(): return principled('c-tin', '#C9CED8', rough=.30, metal=1.)
def epoxy():
    m, k = fresh('c-epoxy', '#0A0B0E', rough=.55, spec=.45)
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, fl = k; P = N('ShaderNodeTexCoord').outputs['Object']; n = noise(P, 9., 4, .7); K_(bump(n, .35, .05), b.inputs['Normal']); K_(rng(n, .3, .7, .45, .70), b.inputs['Roughness'])
    return m
def pulse_mat(FR, name='c-pulse', hex_='#8FB6FF', every=62., long_=9., speed=17., k=8.):
    """Light that runs in a wire: short dashes, sharp in front, that overtake us. The wire knows how far along it is ('along') and its own beat ('beat')."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K_ = nt.nodes.new, nt.links.new; at = lambda n: (lambda a: (setattr(a, 'attribute_name', n), a.outputs['Fac'])[1])(N('ShaderNodeAttribute'))
    def M(op, *a):
        q = N('ShaderNodeMath'); q.operation = op
        for i, v in enumerate(a): K_(v, q.inputs[i]) if hasattr(v, 'node') else setattr(q.inputs[i], 'default_value', v)
        return q.outputs[0]
    v = N('ShaderNodeValue'); bake_value(nt, v.outputs[0].path_from_id('default_value'), FR, [float(speed*(f-54)) for f in FR]); s = M('FRACT', M('DIVIDE', M('SUBTRACT', M('ADD', at('along'), M('MULTIPLY', at('beat'), every)), v.outputs[0]), every)); on = M('MULTIPLY', M('GREATER_THAN', s, 1-long_/every), M('POWER', M('DIVIDE', M('SUBTRACT', s, 1-long_/every), long_/every), 1.6)); e = N('ShaderNodeEmission'); e.inputs[0].default_value = (*lin(hex_), 1); K_(M('MULTIPLY', on, k), e.inputs[1]); t = N('ShaderNodeBsdfTransparent'); mx = N('ShaderNodeMixShader'); K_(M('GREATER_THAN', on, .002), mx.inputs[0]); K_(t.outputs[0], mx.inputs[1]); K_(e.outputs[0], mx.inputs[2]); o = N('ShaderNodeOutputMaterial'); K_(mx.outputs[0], o.inputs[0]); return m
# ------------------------------------------------------------------ the pixels
def mosaic(w=100, h=250):
    """What the towers show: the end of your message and the Send button, one picture point for one pixel. Row 0 is the farthest."""
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (w, h), '#0A1024'); d = ImageDraw.Draw(im); y = ROW; d.rounded_rectangle((-60, y-15, 60, y+15), 15, fill='#18234F'); d.text((14, y+1), 'Ma', fill='#FFFFFF', font=FONT('SemiBold', 24), anchor='lm'); d.rectangle((47, y-10, 48, y+10), fill='#7FA9FF'); d.ellipse((66, y-14, 94, y+14), fill='#2F6BFF'); d.polygon([(75, y-6), (88, y), (75, y+6), (77, y)], fill='#FFFFFF')
    for i in range(0, 14): x = 3+i*11; d.rounded_rectangle((x, y+24, x+8, y+37), 2, fill='#33407A')
    return np.asarray(im, np.float32)/255
ROW, X0, Y0 = 150, -325., 1500.                                                            # row of the message; where the mosaic lies: column 0, row 0
def pix(cx, cy): return X0+P_*cx, Y0-P_*cy-1500.+ROW*P_                                      # the middle of a picture point on the plan (the message lies on y = 0)
START_PIX = (91, ROW)                                                                     # a blue point of the button: there we come in
def height(x, y):
    """How high the towers are: all the same under the message, lower and lower ahead."""
    g = np.sin(x*.071+1.3)*np.sin(y*.053+.4)+.6*np.sin(x*.19+y*.11); return np.maximum(1.0, HP*(1-sm((y-110)/150.))**1.5)*(1+.30*g*sm((y-100)/60.)*(1-.4*sm((y-230)/60.)))
PHOS = np.array([(1., .10, .035), (.10, .85, .13), (.022, .135, .92)])                         # the light of the three kinds of points, as a lens sees it
def towers(keep=lambda x, y: True):
    """The pixels as towers. Between M and a two columns are missing: the avenue."""
    A = mosaic(); h, w = A.shape[:2]; J, I = np.meshgrid(np.arange(w), np.arange(h)); x, y = pix(J+0., I+0.); x, y = x.ravel(), y.ravel(); L = np.where(A <= .04045, A/12.92, ((A+.055)/1.055)**2.4).reshape(-1, 3); m = keep(x, y) & (y < 285) & (y > -560) & ~((np.abs(x) < 9) & (y > -150)); x, y, L = x[m], y[m], L[m]; H = height(x, y); dim = 1-sm((y-150)/130.); C, S, K = [], [], []
    for i, dx in enumerate((-3., 0., 3.)): C.append(np.c_[x+dx, y, np.zeros(len(x))]); S.append(np.c_[np.full(len(x), 2.45), np.full(len(x), 8.4), H]); K.append(L[:, i, None]*dim[:, None]*PHOS[i]+L*.02*dim[:, None])
    C, S, K = np.vstack(C), np.vstack(S), np.vstack(K); V, F = blocks(C, S, .28); f = np.tile(np.r_[np.full(4, .16), np.full(4, .42), np.full(4, 1.15)], len(C)); col = np.repeat(K, 12, 0)*(f*2.6)[:, None]; return build('towers', V, F, lit(), col)
# ------------------------------------------------------------------ the board
MOTHERS = ('MA', 'AMMA', 'MAA', 'MUM', 'MAMÁ', 'AAI', 'BEBE', 'MOM', 'MAMAN', 'EOMMA', 'MADRE', 'UMMA', 'MÃE', 'IBU', 'MUTTI', 'ANNE', 'MẸ', 'NANAY', 'MAMMA', 'AMMI', 'BAA', 'IMMA', 'MAMI', 'HAHA')
def atlas():
    """The print on the chips: the word for mother in many languages, over the usual numbers. 4 x 6 fields."""
    p = CACHE+'chips.png'
    if not os.path.exists(p):
        from PIL import Image, ImageDraw, ImageFont
        im = Image.new('L', (2048, 1536), 0); d = ImageDraw.Draw(im); g = np.random.default_rng(4); big = ImageFont.truetype('/opt/phe/ttf/greet/noto.ttf', 118); big.set_variation_by_axes([700, 100]) if False else None
        for i, w in enumerate(MOTHERS): x, y = (i % 4)*512, (i//4)*256; f = FONT('ExpandedSemiBold', 112) if all(ord(c) < 380 for c in w) else big; d.text((x+40, y+84), w, fill=235, font=f, anchor='lm'); d.text((x+44, y+168), '%s%d-%d' % (('SN', 'PH', 'HYD')[i % 3], g.integers(1000, 9999), g.integers(10, 99)), fill=170, font=FONT('Medium', 50), anchor='lm'); d.text((x+44, y+218), '27 01 01', fill=150, font=FONT('Medium', 40), anchor='lm'); d.ellipse((x+440, y+196, x+470, y+226), outline=170, width=5)
        im.save(p)
    return p
def print_mat():
    m, k = fresh('c-print', '#0A0B0E', rough=.6, spec=.4)
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, fl = k; t = N('ShaderNodeTexImage'); t.image = bpy.data.images.load(atlas()); K_(N('ShaderNodeUVMap').outputs[0], t.inputs[0]); K_(mix_(t.outputs[0], '#0A0B0E', '#D9DEE8'), b.inputs['Base Color'])
    return m
def free(v): return np.minimum(170., 3.25/np.maximum(kappa(v), 1e-7))                      # how far sideways there is board
def plan(v0, v1, seed=5):
    """Which part stands where: (kind, u, v, su, sv, h, turned)."""
    g = np.random.default_rng(seed); L = []; v = v0
    while v < v1:
        dv = g.uniform(15, 30)
        for side in (-1, 1):
            u = 6.5+g.uniform(0, 1.5)
            while u < min(free(v+dv/2), 150)-3:
                du = g.uniform(8, 24); w = min(du, free(v+dv/2)-u)-2.2
                if w > 3.5:
                    r = g.random(); c = side*(u+w/2+1.1)
                    if w > 8 and dv > 14 and r < .52: L.append(('chip', c, v+dv/2, w-2.4, dv-5.5, g.uniform(1.6, 3.6)+(g.random() < .12)*4, g.random() < .5))
                    elif r < .68: L.append(('can', c, v+dv/2, min(w, dv-2, 8.)*.9, 0, g.uniform(4, 9), 0)); L += [('small', c+q*side, v+3.5, 1.4, 2.6, .9, 0) for q in np.arange(-w/2+1, w/2-1, 2.6)]
                    elif r < .78: L.append(('sink', c, v+dv/2, w-1, dv-4, g.uniform(4, 8), 0))
                    elif r < .86: L.append(('xtal', c, v+dv/2, min(w-1, 11.), min(dv-5, 5.), 2.2, 0)); L += [('small', c, v+q, 2.6, 1.4, .9, 0) for q in (2.5, dv-2.5)]
                    else: L += [('small', c+a, v+b, 2.8 if g.random() < .5 else 1.4, 2.0, g.uniform(.7, 1.2), g.random() < .5) for a in np.arange(-w/2+1.5, w/2-1, 3.6) for b in np.arange(2.5, dv-2, 3.4) if g.random() < .85]
                u += du
        v += dv
    return L
def avenue(FR, v0=-150., v1=250.):
    """The ground between the letters: gold road, lamps on both sides, light in the wires."""
    s = np.arange(v0, v1+1, 3.); n = len(s); V = np.concatenate([np.c_[np.full(n, -11.5), s, np.zeros(n)], np.c_[np.full(n, 11.5), s, np.zeros(n)]]); i = np.arange(n-1); build('ground', V, np.stack([i, i+n, i+n+1, i+1], 1), mask_mat(), smooth=True); L = lambda X: [np.c_[np.full(n, x), s] for x in X]; V, F, A = strips(L((-3.6, 0, 3.6)), (.5, 1.5, .5), .07); build('road', V, F, gold(), smooth=True); V, F, A = strips(L((-8.6, -7.4, -6.2, 6.2, 7.4, 8.6)), .45, .06); build('wires', V, F, principled('c-wire', '#2B62D8', rough=.30, spec=.5, coat=.6, coat_rough=.1), smooth=True)
    V, F, A = strips(L((-3.6, 3.6)), .55, .12); build('pulses2', V, F, pulse_mat(FR, 'c-pulse2', '#FFD9A0', 48., 7., 33., 9.), smooth=True, attrs=dict(along=V[:, 1], beat=np.where(V[:, 0] > 0, .5, 0.))); V, F, A = strips(L((-7.4, 7.4)), .5, .10); build('pulses', V, F, pulse_mat(FR, 'c-pulse', '#8FB6FF', 62., 9., 36., 8.), smooth=True, attrs=dict(along=V[:, 1], beat=np.where(V[:, 0] > 0, .3, .8)))
    m = int((v1-v0)/5.2); C = np.c_[np.tile((-10.2, 10.2), m), np.repeat(v0+5.2*np.arange(m), 2), np.zeros(2*m)]; V, F = blocks(C, [(.7, 1.2, .5)]*len(C), .08); build('lamps', V, F, emission('c-lamp', '#EAF1FF', 9.)); l = bpy.data.lights.new('low', 'POINT'); l.color = lin('#DCE8FF'); l.shadow_soft_size = .4; o = bpy.data.objects.new('low', l); bpy.context.collection.objects.link(o); bake(o, FR, [Matrix.Translation(tuple(way(f-54)[0]+np.array([4.5, 16., 3.]))) for f in FR]); bake_value(l, 'energy', FR, [float(9000*sm(np.array((f-54-19)/4.))*(1-sm(np.array((f-54-30)/5.)))) for f in FR]); o.visible_camera = False
def board(FR, v0, v1, seed=5):
    """Everything that lies on the board between v0 and v1."""
    ny = int((v1-v0)/3.)+2; vs = np.linspace(v0, v1, ny); q = np.linspace(-1, 1, 121); U = q[None]*free(vs)[:, None]; V = np.stack([U, np.repeat(vs[:, None], 121, 1), np.zeros_like(U)], -1).reshape(-1, 3); i = np.arange(ny*121).reshape(ny, 121); F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); build('board', B(V), F, mask_mat(), smooth=True); g = np.random.default_rng(seed+1); L = plan(v0, v1, seed); Au = gold(); Sn = tin()
    chips = [p for p in L if p[0] == 'chip']; C = np.array([(p[1], p[2], .45) for p in chips]); S = np.array([(p[3], p[4], p[5]) for p in chips]); V, F = blocks(C, S, .22); build('chips', B(V), F, epoxy())
    pins_c, pins_s = [], []                                                                  # legs: a shoulder and a foot
    for k_, u, v, su, sv, h, t in chips:
        n = max(3, int((sv-1)/1.15)); a = (np.arange(n)-(n-1)/2)*1.15
        for s in (-1, 1): pins_c += [(u+s*(su/2+.30), v+y, .45+h*.40) for y in a]+[(u+s*(su/2+.62), v+y, .06) for y in a]+[(u+s*(su/2+1.0), v+y, .06) for y in a]; pins_s += [(.75, .46, .16)]*n+[(.16, .46, .50+h*.40)]*n+[(.80, .46, .13)]*n
        if t: n = max(3, int((su-1)/1.15)); a = (np.arange(n)-(n-1)/2)*1.15; [(pins_c.extend([(u+x, v+s*(sv/2+.30), .45+h*.40) for x in a]+[(u+x, v+s*(sv/2+.62), .06) for x in a]), pins_s.extend([(.46, .75, .16)]*n+[(.46, .16, .50+h*.40)]*n)) for s in (-1, 1)]
    V, F = blocks(pins_c, pins_s, .04); build('pins', B(V), F, Sn); n = len(chips); w = np.minimum(S[:, 0]*.86, S[:, 1]*1.7); w = np.minimum(w, 15.); V = np.stack([np.stack([C[:, 0]+a*w/2, C[:, 1]+b*w/4, C[:, 2]+S[:, 2]+.015], -1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 1).reshape(-1, 3); c = g.integers(0, 24, n); cu, cv = (c % 4)/4., 1-(c//4+1)/6.; uv = np.stack([np.stack([cu+a/4., cv+b/6.], -1) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))], 1).reshape(-1, 2); build('print', B(V), np.arange(4*n).reshape(n, 4), print_mat(), uv=uv)
    sm_ = [p for p in L if p[0] == 'small']; C = np.array([(p[1], p[2], .05) for p in sm_]); S = np.array([((p[3], p[4]) if not p[6] else (p[4], p[3]))+(p[5],) for p in sm_]); lo = S[:, 0] >= S[:, 1]; kind = g.random(len(C)); tan_, blk = principled('c-cer', '#A98B62', rough=.45, coat=.2), epoxy()
    for m_, sel in ((tan_, kind < .6), (blk, kind >= .6)): V, F = blocks(C[sel], S[sel]*np.where(lo[sel, None], [[.62, 1, 1]], [[1, .62, 1]]), .07); build('small', B(V), F, m_)
    E, T_ = [], []
    for s in (-1, 1): e = C.copy(); e[lo, 0] += s*S[lo, 0]*.40; e[~lo, 1] += s*S[~lo, 1]*.40; E.append(e); T_.append(S*np.where(lo[:, None], [[.22, 1.02, 1.03]], [[1.02, .22, 1.03]]))
    V, F = blocks(np.vstack(E), np.vstack(T_), .05); build('ends', B(V), F, Sn)
    for kind_, mt in (('can', principled('c-can', '#B9C3D6', rough=.32, metal=1.)),):                # round capacitors: a sleeve, a bead, the crossed lid
        Q = [p for p in L if p[0] == kind_]; nt_ = 40; a = np.linspace(0, 2*math.pi, nt_, endpoint=False); prof = np.array([(1, 0), (1, .10), (.93, .14), (1, .19), (1, .90), (.95, .97), (.86, 1.), (.02, 1.)]); V, F, K, b = [], [], [], 0
        for _, u, v, d, _, h, _ in Q: r = d/2; V.append(np.stack([u+r*prof[:, 0, None]*np.cos(a), v+r*prof[:, 0, None]*np.sin(a), .1+h*prof[:, 1, None]*np.ones(nt_)], -1).reshape(-1, 3)); i = np.arange(len(prof)*nt_).reshape(len(prof), nt_); F.append(np.stack([i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]], -1).reshape(-1, 4)+b); b += i.size
        if V: build('cans', B(np.vstack(V)), np.vstack(F), mt, smooth=True); C = np.array([(p[1], p[2], .1+p[5]) for p in Q]); r = np.array([p[3]/2 for p in Q]); V, F = blocks(np.vstack([C, C]), np.vstack([np.c_[r*1.5, r*.07, r*0+.03], np.c_[r*.07, r*1.5, r*0+.03]]), .005); build('cross', B(V), F, blk)
    sk = [p for p in L if p[0] == 'sink']
    if sk:
        C, S = [], []
        for _, u, v, su, sv, h, _ in sk: n = max(4, int(su/1.1)); C += [(u, v, .4)]+[(u+(i-(n-1)/2)*su/n, v, 1.2) for i in range(n)]; S += [(su, sv, .8)]+[(su/n*.36, sv, h)]*n
        V, F = blocks(C, S, .05); build('sinks', B(V), F, principled('c-sink', '#1B3FA0', rough=.35, metal=.9))
    xt = [p for p in L if p[0] == 'xtal']
    if xt: V, F = blocks([(p[1], p[2], .2) for p in xt], [(p[3], p[4], p[5]) for p in xt], .45); build('xtal', B(V), F, Sn)
    # wires: bundles that run ahead and change lanes, bare gold in the middle of the road
    W = []; nw = 0
    for u0 in np.r_[np.linspace(-46, 46, 24), np.linspace(-150, -56, 14), np.linspace(56, 150, 14)]:
        s = np.arange(v0, v1+1, 3.); ph = g.integers(0, 40); lane = np.cumsum(np.where((np.arange(len(s))+ph) % 46 < 3, g.choice((-1, 1)), 0))*1.0; lane -= lane[0]; lane = np.clip(lane, -3, 3); n = g.integers(2, 6)
        for j in range(n):
            u = u0+lane*1.7+(j-(n-1)/2)*1.05; ok = np.abs(u) < free(s)-1
            if ok.sum() > 8: e = np.where(ok)[0]; W.append(np.c_[u[e[0]:e[-1]+1], s[e[0]:e[-1]+1]])
    V, F, A = strips(W, .42, .035); cu_ = principled('c-wire', '#2B62D8', rough=.30, spec=.5, coat=.6, coat_rough=.1); build('wires', B(V), F, cu_, smooth=True); s = np.arange(v0, v1+1, 3.); V, F, A = strips([np.c_[np.full(len(s), x), s] for x in (-3.6, 0, 3.6)], (.5, 1.5, .5), .07); build('road', B(V), F, Au, smooth=True)
    sel = [w for i, w in enumerate(W) if g.random() < .34]; V, F, A = strips(sel, .50, .09); be = np.concatenate([np.full(2*len(w), g.random()) for w in sel]); build('pulses', B(V), F, pulse_mat(FR), smooth=True, attrs=dict(along=V[:, 1], beat=be)); V, F, A = strips([np.c_[np.full(len(s), x), s] for x in (-3.6, 3.6)], .55, .12); build('pulses2', B(V), F, pulse_mat(FR, 'c-pulse2', '#FFD9A0', 48., 7., 21., 9.), smooth=True, attrs=dict(along=V[:, 1], beat=np.where(V[:, 0] > 0, .5, 0.)))
    n = int((v1-v0)/2.6)*2; C = np.c_[np.tile((-5.3, 5.3), n//2), np.repeat(v0+2.6*np.arange(n//2), 2)+1.3, np.full(n, .03)]; V, F = blocks(C, [(.62, .62, .05)]*n, .02); build('vias', B(V), F, Au); C2 = C[::8]+(0, 0, 0); V, F = blocks(C2, [(.5, .9, .42)]*len(C2), .06); build('lamps', B(V), F, emission('c-lamp', '#EAF1FF', 9.))
# ------------------------------------------------------------------ the greetings
GR = '/opt/phe/ttf/greet/'
HELLO = (('Feliz año nuevo', 'anek-latin'), ('नया साल मुबारक', 'anek-devanagari'), ('新年快乐', 'sc'), ('Bonne année', 'anek-latin'), ('నూతన సంవత్సర శుభాకాంక్షలు', 'anek-telugu'), ('سنة جديدة سعيدة', 'arabic'), ('Frohes neues Jahr', 'anek-latin'), ('புத்தாண்டு வாழ்த்துகள்', 'anek-tamil'), ('С Новым годом', 'noto'), ('あけましておめでとう', 'jp'), ('ਨਵਾਂ ਸਾਲ ਮੁਬਾਰਕ', 'anek-gurmukhi'), ('Feliz ano novo', 'anek-latin'), ('ಹೊಸ ವರ್ಷದ ಶುಭಾಶಯಗಳು', 'anek-kannada'), ('Mutlu yıllar', 'anek-latin'), ('새해 복 많이 받으세요', 'kr'), ('નવા વર્ષની શુભકામનાઓ', 'anek-gujarati'), ('Buon anno', 'anek-latin'), ('পুনরায়', ''), ('สวัสดีปีใหม่', 'thai'), ('പുതുവത്സരാശംസകൾ', 'anek-malayalam'), ('Heri ya mwaka mpya', 'anek-latin'), ('نیا سال مبارک', 'arabic'), ('Chúc mừng năm mới', 'noto'), ('ନୂଆ ବର୍ଷର ଶୁଭେଚ୍ଛା', 'anek-odia'), ('Selamat tahun baru', 'anek-latin'), ('Καλή χρονιά', 'noto'), ('নতুন বছরের শুভেচ্ছা', 'anek-bangla'))
HELLO = tuple(h for h in HELLO if h[1])
def greet_font(name, size, w=650):
    from PIL import ImageFont
    f = ImageFont.truetype(GR+name+'.ttf', size, layout_engine=ImageFont.Layout.RAQM)
    try: ax = f.get_variation_axes(); f.set_variation_by_axes([w if b'eight' in a['name'] or 'eight' in str(a['name']) else 100 if 'idth' in str(a['name']) else a['default'] for a in ax])
    except OSError: pass
    return f
STYLE = dict(b='#2563EB', n='#0E1A4E')                                                  # nothing white: white cards that fly past the lens flash
def bubble(i, st='b'):
    """A greeting as a picture: (path, its proportion)."""
    from PIL import Image, ImageDraw
    s, n = HELLO[i]; p = CACHE+'hello-%02d%s.png' % (i, st)
    if not os.path.exists(p): f = greet_font(n, 150); d = ImageDraw.Draw(Image.new('L', (8, 8))); x0, y0, x1, y1 = d.textbbox((0, 0), s, font=f); w, h = int(x1-x0)+170, 330; im = Image.new('RGB', (w, h), STYLE[st]); ImageDraw.Draw(im).text((85-x0, h/2-(y0+y1)/2), s, fill='#FFFFFF', font=f); im.save(p)
    w, h = Image.open(p).size; return p, w/h
def card(i, h, st='b', k=.55):
    """A speech bubble as a thin slab that stands upright and faces us, its middle at the origin."""
    p, a = bubble(i, st); w = h*a; O = np.array(rounded(w, h, h*.42, 10)); O[:, 1] -= h/2; tail = np.array([(-w/2+h*.62, -h/2), (-w/2+h*.18, -h*.5-h*.26), (-w/2+h*.30, -h*.42)]); root = empty('card'); m, kk = fresh('c-card%d%s' % (i, st), '#FFFFFF', rough=.5, spec=.2)
    if kk: b, N, K_ = kk[:3]; t = N('ShaderNodeTexImage'); t.image = bpy.data.images.load(p); t.extension = 'EXTEND'; K_(N('ShaderNodeUVMap').outputs[0], t.inputs[0]); hv = N('ShaderNodeHueSaturation'); hv.inputs['Value'].default_value = .22; K_(t.outputs[0], hv.inputs['Color']); K_(hv.outputs[0], b.inputs['Base Color']); K_(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = k       # it shines by itself; lamps hardly light it, or it flashes beside the lens
    n = len(O); f = mesh_obj('face', [(x, 0, y) for x, y in O], [tuple(range(n))], m, False, root); uvs(f, np.c_[O[:, 0]/w+.5, O[:, 1]/h+.5]); e = principled('c-edge'+st, '#1B48B8' if st == 'b' else '#0A1238', rough=.5); mesh_obj('edge', [(x, 0, y) for x, y in O]+[(x, h*.09, y) for x, y in O], [(j, j+n, (j+1) % n+n, (j+1) % n) for j in range(n)]+[tuple(range(n, 2*n))[::-1]], e, False, root); mesh_obj('tail', [(x, .01, y) for x, y in tail]+[(x, h*.09, y) for x, y in tail], [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2)], e, False, root); return root
# ------------------------------------------------------------------ the lens
ST = np.array([pix(*START_PIX)[0]+3., pix(*START_PIX)[1], HP]); FALL = np.array([0., 0.])           # the blue point of the button where we begin; the avenue between the two letters where we fall
_w = path(((-3, (ST[0], ST[1], HP+2.75, 90., 24.)), (0, (ST[0], ST[1], HP+2.75, 90., 24.)), (3, (ST[0]-10, ST[1], HP+40., 90., 24.)), (8, (pix(57, 0)[0], ST[1]-30, HP+860., 90., 24.)), (12, (pix(52, 0)[0], ST[1]-34, HP+960., 90., 24.)), (19, (0., -170., HP+100., 55., 22.)), (23, (0., -52., HP-14., 22., 20.)), (27, (0., 60., 10.5, 7., 19.)), (30, (0., 145., 8.6, 4., 19.)), (36, (0., 300., 15., 10., 19.)), (44, (0., 430., 17., 11., 19.)), (60, (0., 610., 12., 3., 19.)), (72, (0., 760., 12.5, 0., 19.)), (82, (0., 900., R_, 0., 19.)), (101, (0., 1212., R_, 0., 20.)), (106, (0., 1300., R_, 0., 21.)), (110, (0., 1360., R_, 0., 22.)), (114, (0., 1404., R_, 0., 22.)), (117, (0., 1430., R_, 0., 22.))))
def way(t):
    """The lens: where it is, and how many degrees it looks down."""
    x, y, z, down, mm = (float(v) for v in _w(t)); return np.array([x, y, z]), down, mm

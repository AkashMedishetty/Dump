"""The funnel, its spout, and how a ball runs down it. The ball obeys the shape: on every radius it has the speed that holds it there (v^2 = g r tan), friction alone lets it sink."""
from ten.kit import *
G_ = 980.; RB = 4.5; TH, TC = 264, 288                                                    # frames on the brass, frames from rim to rim
R0, R1, KS, PS = 55.5, 9.6, 34., 1.2; H = 116.                                             # contact radius at the start and at the hole; slope = KS r^-PS; height of a storey
slope = lambda r: KS*r**-PS
def _surf(r): return KS/(1-PS)*(r**(1-PS)-R0**(1-PS))                                      # height of the brass, 0 at the start of the ball
r_ = np.linspace(R0, R1, 6000); th_ = np.arctan(slope(r_)); rc_ = r_-RB*np.sin(th_); zc_ = _surf(r_)+RB*np.cos(th_); v_ = np.sqrt(G_*rc_*np.tan(th_)); E_ = G_*zc_+.7*v_**2
_dt = np.gradient(E_)/(G_*v_*np.sqrt(1+np.tan(th_)**2)**0); _t = np.r_[0, np.cumsum((_dt[1:]+_dt[:-1])/2)]; MU = _t[-1]/(TH/24.); t_ = _t/MU*24.; om_ = v_/rc_/24.; ph_ = np.r_[0, np.cumsum((om_[1:]+om_[:-1])/2*np.diff(t_))]          # MU: the friction that brings it down in TH frames
t_ = np.abs(t_); TURNS = abs(ph_[-1])/2/math.pi
def polar(a): return float(np.interp(a, t_, rc_)), float(np.interp(a, t_, np.abs(ph_))), float(np.interp(a, t_, zc_))
def on_brass(a): r, p, z = polar(a); return np.array([r*math.cos(p), r*math.sin(p), z])
A0, A1 = on_brass(0), on_brass(TH); ZT = A1[2]
# ---- the spout: from the hole down, and out to the next rim, where it lets the ball go along the rim
B = np.array([[0, 0, ZT-9.], [0, 0, ZT-52.], [A0[0], -70., A0[2]-H+9.], [A0[0], 0., A0[2]-H]]); _u = np.linspace(0, 1, 500)[:, None]
_bz = (1-_u)**3*B[0]+3*_u*(1-_u)**2*B[1]+3*_u**2*(1-_u)*B[2]+_u**3*B[3]; _v1 = on_brass(TH)-on_brass(TH-1)
_n = 60; _s = np.linspace(0, 1, _n, endpoint=False)[:, None]; _h = lambda p0, m0, p1, m1, s: (2*s**3-3*s**2+1)*p0+(s**3-2*s**2+s)*m0+(-2*s**3+3*s**2)*p1+(s**3-s**2)*m1
_fall = _h(A1, _v1*2.5, B[0], np.array([0, 0, -9.]), _s); PATH = np.vstack([_fall, _bz]); _l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(PATH, axis=0), axis=1))]; LEN = _l[-1]
V0, V1 = float(np.linalg.norm(_v1)), float(np.linalg.norm(on_brass(1)-on_brass(0)))
def _run():
    """Speed along the spout: gravity, less what the walls take, so that it leaves with the speed the rim asks for."""
    n = TC-TH; t = np.linspace(0, 1, 200); a = V0*.8; m = 6*(LEN/n-(a+V1)/2); v = a+(V1-a)*t+m*t*(1-t); return t*n, np.r_[0, np.cumsum((v[1:]+v[:-1])/2)*n/199]
_rt, _rs = _run()
def local(a):
    """Where a ball is a frames after it came on the rim."""
    a = max(a, 0.)
    if a <= TH: return on_brass(a)
    s = np.interp(a-TH, _rt, _rs); return np.array([np.interp(s, _l, PATH[:, i]) for i in range(3)])
def ride(t): n = math.floor(t/TC+1e-9); return local(t-n*TC)-[0, 0, n*H]                       # one ball, for ever
def ball_at(f, k): return ride(f-96*k)
# ------------------------------------------------------------------ materials
def spun(name, hex_='#EDC377', rough=.20, an=.72, deep=.05):
    """Brass from the lathe: fine circles that draw the light out into a bow-tie, a few hand marks, thin lacquer."""
    m, k = fresh(name, hex_, metal=1., rough=rough)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; sp = N('ShaderNodeSeparateXYZ'); K_(P, sp.inputs[0]); r = M('SQRT', M('ADD', M('MULTIPLY', sp.outputs[0], sp.outputs[0]), M('MULTIPLY', sp.outputs[1], sp.outputs[1]))); c = N('ShaderNodeCombineXYZ'); K_(r, c.inputs[0]); K_(M('MULTIPLY', sp.outputs[2], .8), c.inputs[1])
    g = noise(c.outputs[0], 5.5, 4, .7); g2 = noise(c.outputs[0], .55, 3, .6); big = noise(P, .07, 6, .62); K_(rng(M('ADD', M('MULTIPLY', g, .5), M('MULTIPLY', big, .5)), .38, .64, rough-.06, rough+.09), b.inputs['Roughness']); K_(mix_(rng(M('ADD', M('MULTIPLY', g2, .6), M('MULTIPLY', big, .4)), .36, .66, 0, 1, True), hex_, '#DBA64C'), b.inputs['Base Color']); K_(bump(g, deep, .03), b.inputs['Normal'])
    t = N('ShaderNodeTangent'); t.direction_type = 'RADIAL'; t.axis = 'Z'; K_(t.outputs[0], b.inputs['Tangent']); b.inputs['Anisotropic'].default_value = an; return m
def finishes(): return dict(spun=spun('o-spun'), under=spun('o-under', '#E2B25C', .30, .6), pierced=pierced('o-pierced'), bead=brass('o-bead', '#F0CB82', .08), chrome=chrome('o-chrome', '#E4E7EC', .06), ball=principled('o-ball', '#1446E0', rough=.22, coat=1., coat_rough=.02, spec=.12), steel=chrome('o-steel', '#EEF0F4', .03))
# ------------------------------------------------------------------ one storey
def pierced(name, hex_='#EDC377', pitch=3.3, hole=1.05):
    """Brass pipe with rows of round holes, like a silencer: the sun comes through."""
    m, k = fresh(name, hex_, metal=1., rough=.16)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; sp = N('ShaderNodeSeparateXYZ'); K_(N('ShaderNodeUVMap').outputs[0], sp.inputs[0]); v = M('DIVIDE', sp.outputs[1], pitch*.866); row = M('FLOOR', v); u = M('ADD', M('DIVIDE', sp.outputs[0], pitch), M('MULTIPLY', M('FLOORED_MODULO', row, 2.), .5)); du = M('MULTIPLY', M('SUBTRACT', M('FRACT', u), .5), pitch); dv = M('MULTIPLY', M('SUBTRACT', M('FRACT', v), .5), pitch*.866); d = M('SQRT', M('ADD', M('MULTIPLY', du, du), M('MULTIPLY', dv, dv)))
    on = M('LESS_THAN', sp.outputs[0], 900.); cut = M('MULTIPLY', M('LESS_THAN', d, hole), on); nt = m.node_tree; o = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); tr, mx = N('ShaderNodeBsdfTransparent'), N('ShaderNodeMixShader'); K_(cut, mx.inputs[0]); K_(b.outputs[0], mx.inputs[1]); K_(tr.outputs[0], mx.inputs[2]); K_(mx.outputs[0], o.inputs['Surface']); g = noise(N('ShaderNodeTexCoord').outputs['Object'], .5, 5, .6); K_(rng(g, .35, .65, .09, .22), b.inputs['Roughness']); return m
RAD = 6.6; OPEN = (.42, .70)
def spout_mesh(rad=RAD, seg=42):
    """The pipe: closed and pierced where the ball drops in, opening to a gutter where it runs out. UV in cm; the holes stop before the cut."""
    P = np.vstack([PATH[_n-24:len(PATH)-40:5], PATH[len(PATH)-40]]); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; m = len(P); L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; V, UV = [], []; end = np.array([0, 0, 1.]); up = end-T[-1]*(end @ T[-1]); up /= np.linalg.norm(up); NN = [None]*m
    for i in range(m-1, -1, -1): up = up-T[i]*(up @ T[i]); up /= np.linalg.norm(up); NN[i] = up.copy()               # carried back along the pipe without a twist
    for i in range(m):
        S_ = np.cross(T[i], NN[i]); u = L_[i]/L_[-1]; op = math.radians(178)*smooth(ramp(u, *OPEN)); c = P[i]+NN[i]*(rad-RB-.1)*smooth(ramp(u, .1, .5)); c[2] = min(c[2], 1e9)
        for a in np.linspace(op/2, 2*math.pi-op/2, seg+1): V.append(c+rad*(math.cos(a)*NN[i]+math.sin(a)*S_)); UV.append((a*rad*(6*3.3*2/(2*math.pi*rad)), L_[i]) if u < OPEN[0]-.03 else (1000., L_[i]))
    F = [(i*(seg+1)+j, (i+1)*(seg+1)+j, (i+1)*(seg+1)+j+1, i*(seg+1)+j+1) for i in range(m-1) for j in range(seg)]; k = next(i for i in range(m) if L_[i]/L_[-1] > OPEN[0]+.004)
    a_ = [V[i*(seg+1)] for i in range(k, m)]; b_ = [V[i*(seg+1)+seg] for i in range(k, m)]; edge = a_[::-1]+b_ if False else a_[::-1]+b_; return V, F, UV, edge+[V[(m-1)*(seg+1)+j] for j in range(seg-1, -1, -1)], NN
def funnel_profile():
    r = np.r_[np.linspace(R0+2.2, 30, 40), np.linspace(29, R1, 60)]; top = [(q, _surf(q)) for q in r]; z = _surf(R1); s0 = math.atan(slope(R1)); c = [(R1-3.*(math.sin(a)-math.sin(s0)) if False else R1-1.9*(1-math.cos((a-s0)/(math.pi/2-s0)*math.pi/2)) if False else 0, 0) for a in ()]
    x, y = R1, z
    for a in np.linspace(s0, math.pi/2, 10)[1:]: d = .75; x -= d*math.cos(a); y -= d*math.sin(a); c.append((x, y))
    c.append((x, y-6.)); return top+c, x, y-6.
def storey(M):
    """All the parts of one storey, as objects around the origin; the tower repeats their meshes."""
    O = []; prof, xt, zt = funnel_profile(); o = lathe('bowl', prof, M['spun'], 256); O.append(o); un = [(r+.45*math.sin(a), z-.45*math.cos(a)) for (r, z), a in zip(prof, [math.atan(slope(max(r, R1))) if i < 100 else math.pi/2 for i, (r, z) in enumerate(prof)])]; O.append(lathe('under', un, M['under'], 192))
    rb = R0+3.4; zb = _surf(R0+2.2)+.35; a = np.linspace(0, 2*math.pi, 25); O.append(lathe('bead', [(rb+1.25*math.cos(t), zb+1.25*math.sin(t)) for t in a], M['bead'], 256))
    O.append(lathe('ferrule', [(xt+.5, zt+4.5), (xt+1.6, zt+4.4), (xt+1.9, zt+4.0), (xt+1.9, zt+1.4), (xt+1.6, zt+1.), (xt+1.6, zt-.6), (xt+1.9, zt-1.), (xt+1.9, zt-3.4), (xt+1.6, zt-3.8), (6.35, zt-3.9)], M['chrome'], 96))
    V, F, UV, edge, _ = spout_mesh(); p = mesh_obj('spout', V, F, M['pierced'], True); uvs(p, np.array(UV)); q = p.modifiers.new('s', 'SOLIDIFY'); q.thickness = .28; q.offset = 1; O.append(p); O.append(tube('lip', [tuple(q) for q in edge], .36, M['bead'], 14))
    zr = zb-2.6; O.append(lathe('ring', [(rb+1.3+.9*math.cos(t), zr+.9*math.sin(t)) for t in a], M['chrome'], 192))
    for g in ANG:
        c, s = math.cos(g), math.sin(g); O.append(tube('rod', [(ROD*c, ROD*s, -H/2), (ROD*c, ROD*s, H/2)], 1.35, M['chrome'], 40, 1)); O.append(tube('arm', [((rb+1.4)*c, (rb+1.4)*s, zr), (ROD*c, ROD*s, zr)], .85, M['chrome'], 24)); q = lathe('clamp', [(1.4, -2.3), (2.3, -2.3), (2.6, -2.), (2.6, 2.), (2.3, 2.3), (1.4, 2.3)], M['chrome'], 48); q.location = (ROD*c, ROD*s, zr); O.append(q)
    return O
ROD = 69.; ANG = [math.radians(a) for a in (62., 182., 302.)]

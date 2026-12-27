"""The sea at night, for shot 05: black water, a cable on the sand with our light in it, jellyfish lit hard from one side as in a photograph from an aquarium. Sharp, not dreamy: no haze, no glow. 1 unit = 1 cm, z up, y ahead."""
from ten.nextroom.flat import *
from ten.nextroom.lights import fbm
from ten.nextroom.city import build as mesh_
def sand(w=700., y0=-80., y1=1500.):
    """Ripples of sand, sharp-crested, as the current makes them."""
    x, y = np.linspace(-w, w, 360), np.linspace(y0, y1, 760); X, Y = np.meshgrid(x, y); q = np.stack([X*.006, Y*.006, X*0], -1).astype(np.float32); n = fbm(q, 4); ph = Y*.30+X*.05+3.4*fbm(q*1.7+5, 3); r = np.abs(np.sin(ph*.5))**.7; Z = 2.3*r+7*n+.35*fbm(q*22, 3); Z = Z-Z[:, 175:185].mean()*0-6*np.exp(-(X/26)**2)*0; i = np.arange(X.size).reshape(X.shape); F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); m, k = fresh('d-sand', '#3A4656', rough=.9, spec=.15)
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, fl = k; P = N('ShaderNodeTexCoord').outputs['Object']; g = noise(P, 1.6, 6, .75); K_(mix_(rng(g, .3, .7, 0, 1), '#263140', '#56657A'), b.inputs['Base Color']); K_(bump(M('ADD', g, M('MULTIPLY', noise(P, .25, 5, .6), .8)), .7, .5), b.inputs['Normal'])
    mesh_('sand', np.stack([X, Y, Z], -1).reshape(-1, 3), F, m, smooth=True); return lambda x_, y_: float(np.interp(y_, y, Z[:, int(np.argmin(np.abs(x-x_)))]))
def course(y): return 16*np.sin(np.asarray(y)*.0062+.5)+7*np.sin(np.asarray(y)*.017)          # how the cable lies
def cable(FR, light, R=5.2):
    """An armoured cable: twenty-two steel wires laid round it in a slow twist, and between them the light that runs. light(f): how far (y) the head of the light is."""
    y = np.arange(-80, 1500, 2.2); n = 22; m = 7; C = np.stack([course(y), y, np.full(len(y), 4.6)+.8*np.sin(y*.021)], 1); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; U = np.cross(T, (0, 0, 1.)); U /= np.linalg.norm(U, axis=1)[:, None]; V_ = np.cross(U, T); a0 = y*.034; VV, FF = [], []
    for j in range(n):
        a = a0+2*math.pi*j/n; c = C+(U*np.cos(a)[:, None]+V_*np.sin(a)[:, None])*R; rr = R*math.sin(math.pi/n)*.90; e1 = U*np.cos(a)[:, None]+V_*np.sin(a)[:, None]; e2 = np.cross(T, e1); b = 2*math.pi*np.arange(m)/m; P = c[:, None]+rr*(np.cos(b)[None, :, None]*e1[:, None]+np.sin(b)[None, :, None]*e2[:, None]); i = np.arange(len(y)*m).reshape(len(y), m); FF.append(np.stack([i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]], -1).reshape(-1, 4)+len(y)*m*j); VV.append(P.reshape(-1, 3))
    mesh_('wires', np.vstack(VV), np.vstack(FF), steel('d-steel', .34, '#8E99AB', False), smooth=True); b = 2*math.pi*np.arange(20)/20; P = C[:, None]+R*.93*(np.cos(b)[None, :, None]*U[:, None]+np.sin(b)[None, :, None]*V_[:, None]); i = np.arange(len(y)*20).reshape(len(y), 20); F = np.stack([i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]], -1).reshape(-1, 4); mt = bpy.data.materials.new('d-core'); mt.use_nodes = True; nt = mt.node_tree; nt.nodes.clear(); N, K_ = nt.nodes.new, nt.links.new
    def M(op, *a):
        q = N('ShaderNodeMath'); q.operation = op
        for i_, v in enumerate(a): K_(v, q.inputs[i_]) if hasattr(v, 'node') else setattr(q.inputs[i_], 'default_value', v)
        return q.outputs[0]
    v = N('ShaderNodeValue'); bake_value(nt, v.outputs[0].path_from_id('default_value'), FR, [float(light(f)) for f in FR]); a = N('ShaderNodeAttribute'); a.attribute_name = 'along'; d = M('SUBTRACT', v.outputs[0], a.outputs['Fac']); on = M('MULTIPLY', M('GREATER_THAN', d, 0.), M('POWER', M('MAXIMUM', M('SUBTRACT', 1., M('DIVIDE', d, 150.)), 0.), 2.2)); e = N('ShaderNodeEmission'); e.inputs[0].default_value = (*lin('#7FB0FF'), 1); K_(M('MULTIPLY', on, 90.), e.inputs[1]); o = N('ShaderNodeOutputMaterial'); K_(e.outputs[0], o.inputs[0]); mesh_('core', P.reshape(-1, 3), F, mt, smooth=True, attrs=dict(along=np.repeat(y, 20))); return C
def jelly_mat(name, hex_, glow_=0.):
    """Clear in the middle, bright where one looks along the skin: the edges draw the animal."""
    m, k = fresh(name, hex_, rough=.18, spec=.4)
    if k:
        nt = m.node_tree; N_, K_ = nt.nodes.new, nt.links.new; o = next(q for q in nt.nodes if q.type == 'OUTPUT_MATERIAL'); tr = N_('ShaderNodeBsdfTransparent'); tl = N_('ShaderNodeBsdfTranslucent'); tl.inputs[0].default_value = (*lin(hex_), 1); gl = N_('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = .12; df = N_('ShaderNodeBsdfDiffuse'); df.inputs[0].default_value = (*lin(hex_), 1); lw = N_('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .42; a = N_('ShaderNodeAttribute'); a.attribute_name = 'dense'; ad = N_('ShaderNodeMixShader'); ad.inputs[0].default_value = .5; K_(df.outputs[0], ad.inputs[1]); K_(tl.outputs[0], ad.inputs[2]); g2 = N_('ShaderNodeMixShader'); g2.inputs[0].default_value = .16; K_(ad.outputs[0], g2.inputs[1]); K_(gl.outputs[0], g2.inputs[2]); pw = N_('ShaderNodeMath'); pw.operation = 'POWER'; K_(lw.outputs['Facing'], pw.inputs[0]); pw.inputs[1].default_value = 1.5; mx_ = N_('ShaderNodeMath'); mx_.operation = 'MULTIPLY_ADD'; mx_.use_clamp = True; K_(pw.outputs[0], mx_.inputs[0]); mx_.inputs[1].default_value = .92; K_(a.outputs['Fac'], mx_.inputs[2]); mx = N_('ShaderNodeMixShader'); K_(mx_.outputs[0], mx.inputs[0]); K_(tr.outputs[0], mx.inputs[1]); K_(g2.outputs[0], mx.inputs[2]); K_(mx.outputs[0], o.inputs['Surface'])
    return m
def jelly(FR, name, R, place, beat, hex_='#BFD4FF', seed=1, tail=5.0, lean=(0, 0), axis=None):
    """A moon jelly's cousin, R cm across half its bell. place(f): where; beat(f): 0 open .. 1 shut. Bell with its lobes, four frilled arms, thirty-two threads that follow later. lean(f): how far the current carries the threads aside, per cm of their length; the bell leans against it."""
    ln = lean if callable(lean) else (lambda f: lean)
    g = np.random.default_rng(seed); nr, nt = 44, 128; s = np.linspace(0, 1, nr); a = np.linspace(0, 2*math.pi, nt, endpoint=False); S, A = np.meshgrid(s, a, indexing='ij'); lob = .5+.5*np.cos(16*A)
    def bell(b):
        w = 1-.30*b; h = .44+.26*b; an = 1.46+.44*b; r = np.sin(S*an)*w*(1+.05*(1-b)*S**8); z = h*np.cos(S*an)-(.03+.10*b)*S**7; r = r*(1+.030*lob*S**5); z = z-.055*lob*S**7+.012*np.cos(8*A)*S**2; return np.stack([R*r*np.cos(A), R*r*np.sin(A), R*z], -1).reshape(-1, 3)
    i = np.arange(nr*nt).reshape(nr, nt); F = np.stack([i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]], -1).reshape(-1, 4); den = (.05+.30*np.clip(np.cos(16*A), 0, 1)**10*S*(S < .93)+.55*np.exp(-((S-.985)/.02)**2)+.55*np.exp(-((np.hypot(S*np.cos(A)-0, S*np.sin(A))-.34)/.045)**2)*(.5+.5*np.cos(4*A))**2).reshape(-1); m = jelly_mat('d-jelly'+hex_[1:], hex_); o = mesh_(name, bell(beat(FR[0])), F, m, smooth=True, attrs=dict(dense=den)); shape_anim(o, FR, [bell(beat(f)) for f in FR]); q = 60; v = np.linspace(0, 1, q); at_ = lambda f, l: np.asarray(place(f-9.*l), float)
    def threads(f):
        out = []; b = beat(f)
        for k in range(32): an = 2*math.pi*k/32+.1; rr = R*(1-.36*b)*.97; L = R*tail*(.6+.5*((k*7) % 11)/11.); base = np.array([rr*math.cos(an), rr*math.sin(an), -R*.17]); P = np.array([at_(f, l)+base*(1-.55*l)+np.array([R*.16*math.sin(5*l+k+f*.13)*l+ln(f)[0]*L*l**1.5, R*.16*math.cos(4*l+k*1.7+f*.11)*l+ln(f)[1]*L*l**1.5, -L*l]) for l in v]); out.append(P)
        return out
    def arms(f):
        out = []
        for k in range(4): an = math.pi/4+k*math.pi/2; P = np.array([at_(f, l*1.1)+np.array([R*.16*math.cos(an)*(1-.4*l)+R*.12*math.sin(4*l+f*.15+k), R*.16*math.sin(an)*(1-.4*l)+R*.12*math.cos(3.4*l+f*.13+k*2), R*.30-R*tail*.62*l])+np.array([*ln(f), 0])*R*tail*.62*l**1.5 for l in v]); w = R*(.10+.10*np.sin(v*math.pi))*(1-.7*v); fr = np.sin(v*70+k)*w*.55; d = np.array([math.cos(an+1.2), math.sin(an+1.2), 0]); e = np.array([-d[1], d[0], 0]); out.append(np.stack([P+d*w[:, None]+e*fr[:, None], P, P-d*w[:, None]-e*fr[:, None]], 1))
        return out
    bake(o, FR, [Matrix.Translation(tuple(place(f))) @ Matrix.Rotation(-.75*math.atan(ln(f)[0]), 4, 'Y') @ Matrix.Rotation(.75*math.atan(ln(f)[1]), 4, 'X') for f in FR]); c5 = np.stack([np.cos(np.arange(5)*2*math.pi/5), np.sin(np.arange(5)*2*math.pi/5), np.zeros(5)], 1); thin = (R*.0065*(1-.7*v)+.02)[:, None, None]
    def tv(f): return np.vstack([(P[:, None]+c5[None]*thin).reshape(-1, 3) for P in threads(f)])
    i = np.arange(q*5).reshape(q, 5); f1 = np.stack([i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]], -1).reshape(-1, 4); F = np.vstack([f1+q*5*k for k in range(32)]); t_ = mesh_(name+'-t', tv(FR[0]), F, m, smooth=True, attrs=dict(dense=np.full(32*q*5, .55))); shape_anim(t_, FR, [tv(f) for f in FR]); i = np.arange(q*3).reshape(q, 3); f2 = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); av = lambda f: np.vstack([P.reshape(-1, 3) for P in arms(f)]); a_ = mesh_(name+'-a', av(FR[0]), np.vstack([f2+q*3*k for k in range(4)]), m, smooth=True, attrs=dict(dense=np.full(4*q*3, .35))); shape_anim(a_, FR, [av(f) for f in FR]); return o, t_, a_
def snow(FR, box_, n=900, seed=3, drift=(0, 0, .0)):
    """What floats in every sea: small, sharp, lit from the side."""
    g = np.random.default_rng(seed); (x0, x1), (y0, y1), (z0, z1) = box_; P = np.stack([g.uniform(x0, x1, n), g.uniform(y0, y1, n), g.uniform(z0, z1, n)], 1); return merged('snow', [(*ball_part(tuple(p), .10*(1-g.random())**-.35, (1, 1, .7), 3, 5), 0) for p in P], [principled('d-snow', '#C9D6EA', rough=.8)], True)

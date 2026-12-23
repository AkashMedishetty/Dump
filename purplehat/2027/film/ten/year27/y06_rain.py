"""300-348 June. The first rain. A window has steamed up; a fingertip has drawn the digits into it and ends with the 7. Behind them the blue garden and its lamps. Drops hang under the strokes, grow heavy and run."""
from ten.year27.things import *
A = START['y06_rain']; K_ = .10; X_, Z0, Z1 = 760, -1260, 900
def garden():
    h, w = 1400, 1100; y, x = np.mgrid[0:h, 0:w].astype(np.float32); u, v = x/w, y/h; g = np.random.default_rng(7); a = LIN('#1C4FDC')*(1-v)[..., None]+LIN('#0A1F86')*v[..., None]
    from scipy.ndimage import gaussian_filter as gf
    q = gf(g.normal(0, 1, (h, w)).astype(np.float32), (70, 50)); q /= np.abs(q).max(); a *= (1+.9*q)[..., None]
    for i in range(120):
        cx, cy, r = g.uniform(0, w), h*(.10+.75*g.uniform()**1.0), g.uniform(6, 17); d = np.hypot(x-cx, y-cy); m = np.clip((r-d)/2.5, 0, 1)*(.72+.28*np.clip(d/r, 0, 1)**3); c = LIN(('#FFA52E', '#FFC25E', '#FFE3A8', '#5E9BFF')[int(g.choice(4, p=(.55, .27, .03, .15)))]); a += c*m[..., None]*g.uniform(.4, 1.5)
    return a
class Glass:
    """What is wiped and what is steam, for every frame: a picture of the pane, 1 = clear."""
    def __init__(s):
        g = np.random.default_rng(3); s.h, s.w = Z1-Z0, 2*X_; from scipy.ndimage import gaussian_filter as gf
        x, y = np.meshgrid(np.arange(s.w)-X_+.5, Z1-np.arange(s.h)-.5); n1 = gf(g.normal(0, 1, (s.h, s.w)).astype(np.float32), 7); n1 /= n1.std(); n2 = gf(g.normal(0, 1, (s.h, s.w)).astype(np.float32), (2., 26.)); n2 /= n2.std(); P = np.stack([x.ravel(), y.ravel()], 1); s.D = dist(P).reshape(s.h, s.w).astype(np.float32)+1.7*n1; s.x, s.y = x, y; s.streak = np.clip(.055+.05*n2, 0, .2)
        # how far along the 7 the finger has come: the bar from left to right, then down the slope
        x0, y0 = -425+505*1., -22.; s.u7 = np.where(y > y0-105, (x-30)/370*.42, .42+(y0-105-y)/295*.58); s.is7 = (x > 0) & (y < -10); s.base = np.clip(s.D/3.+.5, 0, 1); s.runs = []
        E = np.vstack([along(np.vstack([P, P[:1]]), 3.)[0] for ch, L_ in outlines() for P, h_ in L_]); lowr = [p for p in E if dist(p+[0, -9])[0] < -4 and dist(p+[0, 12])[0] > 3]; pick = []
        for i in g.permutation(len(lowr)):
            if all(abs(lowr[i][0]-q[0]) > 34 or abs(lowr[i][1]-q[1]) > 90 for q in pick): pick.append(lowr[i])
            if len(pick) >= 24: break
        for i, p in enumerate(pick): t0 = g.uniform(-26, 34) if i > 6 else -40; s.runs.append(dict(x=p[0], y=p[1]-3, t0=t0, v=g.uniform(6, 15), r=g.uniform(4.6, 7.5), ph=g.uniform(0, 6), L=g.uniform(130, 620)))
        for i in range(16): s.runs.append(dict(x=g.uniform(-600, 600), y=g.uniform(450, 860), t0=g.uniform(-50, 30), v=g.uniform(9, 20), r=g.uniform(5, 8), ph=g.uniform(0, 6), L=g.uniform(500, 1900)))
    def path(s, r, d): return r['x']+4.5*np.sin(d*.012+r['ph'])+2.5*np.sin(d*.041+r['ph']*2), r['y']-d
    def gone(s, r, t): u = max(0., t-r['t0']); return min(r['L'], r['v']*(u+1.7*math.sin(u*.45+r['ph'])-1.7*math.sin(r['ph'])) if u else 0.)
    def clear(s, t):
        m = s.base.copy(); k = np.clip((mix(-.03, 1.08, smooth(ramp(t, -3, 9)))-s.u7)*22, 0, 1); m = np.where(s.is7, m*k, m)
        for r in s.runs:
            d = s.gone(r, t)
            if d < 2: continue
            i0, i1 = int(np.clip(Z1-r['y'], 0, s.h-1)), int(np.clip(Z1-r['y']+d, 0, s.h)); dd = Z1-r['y']; ys = np.arange(i0, i1)
            if not len(ys): continue
            cx, _ = s.path(r, ys-dd); w = r['r']*(.62+.2*np.sin(ys*.09+r['ph'])); j0, j1 = int(max(0, r['x']+X_-22)), int(min(s.w, r['x']+X_+22)); X = s.x[i0:i1, j0:j1]; m[i0:i1, j0:j1] = np.maximum(m[i0:i1, j0:j1], np.clip((w[:, None]-np.abs(X-cx[:, None]))/1.6+.5, 0, 1)*.93)
        return np.clip(m-s.streak*(m > .5), 0, 1)
def pane(im):
    m = bpy.data.materials.new('y-pane'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K = nt.nodes.new, nt.links.new; t = N('ShaderNodeTexImage'); t.image = im; t.interpolation = 'Linear'; t.extension = 'EXTEND'; tr, rf, df, gl, fog, mx, m2, o = [N('ShaderNode'+q) for q in ('BsdfTransparent', 'BsdfRefraction', 'BsdfTranslucent', 'BsdfGlossy', 'MixShader', 'MixShader', 'MixShader', 'OutputMaterial')]
    rf.inputs['Roughness'].default_value = .42; rf.inputs['IOR'].default_value = 1.12; rf.inputs['Color'].default_value = (.9, .95, 1, 1); df.inputs[0].default_value = (*lin('#CBDFFF'), 1); fog.inputs[0].default_value = .84; K(rf.outputs[0], fog.inputs[1]); K(df.outputs[0], fog.inputs[2]); K(t.outputs[0], mx.inputs[0]); K(fog.outputs[0], mx.inputs[1]); K(tr.outputs[0], mx.inputs[2]); gl.inputs['Roughness'].default_value = .05; m2.inputs[0].default_value = .035; K(mx.outputs[0], m2.inputs[1]); K(gl.outputs[0], m2.inputs[2]); K(m2.outputs[0], o.inputs[0]); return m
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(50); world('#7FAAFF', '#2A5BE0', .35); painted('garden', garden(), 260., 260., -330., 330., 1.25); G_ = Glass(); im = bpy.data.images.new('steam', G_.w, G_.h, alpha=False, float_buffer=True, is_data=True); buf = np.ones((G_.h, G_.w, 4), np.float32)
    p = mesh_obj('pane', [(-X_*K_, 0, Z0*K_), (X_*K_, 0, Z0*K_), (X_*K_, 0, Z1*K_), (-X_*K_, 0, Z1*K_)], [(0, 1, 2, 3)], pane(im), False); u = p.data.uv_layers.new(name='uv'); u.data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1]); p.visible_shadow = False
    st = bpy.data.images.new('steam2', 4, 4, alpha=False, float_buffer=True, is_data=True); st.pixels.foreach_set([0., 0., 0., 1.]*16); st.update(); lo_ = mesh_obj('pane2', [(-200, 0, -260), (200, 0, -260), (200, 0, Z0*K_), (-200, 0, Z0*K_)], [(0, 1, 2, 3)], pane(st), False); lo_.data.uv_layers.new(name='uv'); lo_.visible_shadow = False          # the window goes on below the picture
    # water: little lenses on the glass, fine beads everywhere, bigger ones under the strokes, runners with a tail of beads behind them
    wm = bpy.data.materials.new('y-water'); wm.use_nodes = True; nt = wm.node_tree; nt.nodes.clear(); N, K = nt.nodes.new, nt.links.new; rf, gl, fr, mx, o = [N('ShaderNode'+q) for q in ('BsdfRefraction', 'BsdfGlossy', 'Fresnel', 'MixShader', 'OutputMaterial')]; rf.inputs['Roughness'].default_value = 0.; rf.inputs['IOR'].default_value = 1.33; gl.inputs['Roughness'].default_value = .03; fr.inputs[0].default_value = 1.4; K(fr.outputs[0], mx.inputs[0]); K(rf.outputs[0], mx.inputs[1]); K(gl.outputs[0], mx.inputs[2]); K(mx.outputs[0], o.inputs[0])
    t_ = np.linspace(0, math.pi/2, 7); a = np.linspace(0, 2*math.pi, 21)[:-1]; V = [(math.sin(b)*math.cos(c), -.55*math.cos(b), math.sin(b)*math.sin(c)*(1.0 if math.sin(c) < 0 else 1.12)) for b in t_ for c in a]; Fc = [(i*20+j, i*20+(j+1) % 20, (i+1)*20+(j+1) % 20, (i+1)*20+j) for i in range(6) for j in range(20)]; dm = link_out(mesh_obj('drop', V, Fc, wm, True)); g = np.random.default_rng(9)
    def put_(x, z, r, sy=1.): o = link(bpy.data.objects.new('d', dm)); o.location = (x*K_, -.02, z*K_); o.scale = (r*K_, r*K_, r*K_*sy); o.visible_shadow = False; return o
    n = 0
    for _ in range(2600):
        q = g.uniform((-640, -1200), (640, 860)); D = dist(q)[0]; r = g.gamma(2.2, .95)+1.1
        if D > -8 and D < 6: continue
        if D > 6: 
            if g.uniform() < .82: continue
            r *= .8
        put_(*q, min(r*1.35, 11), g.uniform(1., 1.25)); n += 1
    for r in G_.runs:
        o = put_(r['x'], r['y'], r['r'], 1.25); M = []
        for f in FR: d = G_.gone(r, T_(f)); x, z = G_.path(r, d); gr_ = smooth(ramp(T_(f), r['t0']-26, r['t0'])); q = r['r']*(.45+.75*gr_)*K_; M.append(Matrix.Translation((float(x)*K_, -.02, float(z)*K_)) @ Matrix.Diagonal((q, q, q*(1.2+.25*(d > 0)), 1)))
        bake(o, FR, M)
        for j in range(9):                                                                     # beads that stay behind
            dj = g.uniform(15, r['L']); x, z = G_.path(r, dj); o = put_(float(x)+g.uniform(-2, 2), float(z), g.uniform(1.4, 3.), 1.2); bake_vis(o, FR, [G_.gone(r, T_(f)) > dj+18 for f in FR])
    area('day', (-60, 120, 160), (0, 0, 10), 130, 620000., '#A9C8FF'); area('warm', (120, 90, -40), (0, 0, -20), 60, 26000., '#FFC36B'); area('front', (-80, -160, 120), (0, 0, 0), 60, 26000., '#FFFFFF')
    def each(f): m = G_.clear(T_(f)); buf[..., :3] = m[::-1, :, None]; im.pixels.foreach_set(buf.ravel()); im.update()
    Lens(K_, 50, fstop=5.6, size=1.).go(cam, FR); return each, lambda f: dict(bloom=.10, vig=.14, contrast=1.10, sat=1.04)

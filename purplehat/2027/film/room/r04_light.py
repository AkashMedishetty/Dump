"""162-210. The hall goes dark. In a clear globe the words themselves are the filament: a coil of wire that glows dull red, then gold, then nearly white. Behind it the other lamps come on, row by row, on the beat."""
from room.kit import *
A = START['r04_light']; RG = 9.6
def glass_mat():
    """Thin clear glass without noise: see-through, with real reflections that grow towards the rim."""
    m = bpy.data.materials.new('r-glass'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K_ = nt.nodes.new, nt.links.new; o = N('ShaderNodeOutputMaterial'); tr, gl, mx, fr, lp, mu = N('ShaderNodeBsdfTransparent'), N('ShaderNodeBsdfAnisotropic'), N('ShaderNodeMixShader'), N('ShaderNodeFresnel'), N('ShaderNodeLightPath'), N('ShaderNodeMath'); lw, rp = N('ShaderNodeLayerWeight'), N('ShaderNodeMapRange'); lw.inputs[0].default_value = .25; rp.inputs[1].default_value, rp.inputs[2].default_value, rp.inputs[3].default_value, rp.inputs[4].default_value = .55, 1., 1., .42; K_(lw.outputs['Facing'], rp.inputs[0]); cb = N('ShaderNodeCombineColor'); [K_(rp.outputs[0], cb.inputs[i]) for i in range(3)]; K_(cb.outputs[0], tr.inputs[0]); gl.inputs['Roughness'].default_value = .015; fr.inputs[0].default_value = 1.5; mu.operation = 'MULTIPLY'; K_(fr.outputs[0], mu.inputs[0]); K_(lp.outputs['Is Camera Ray'], mu.inputs[1]); K_(mu.outputs[0], mx.inputs[0]); K_(tr.outputs[0], mx.inputs[1]); K_(gl.outputs[0], mx.inputs[2]); K_(mx.outputs[0], o.inputs[0]); return m
def coil(P, r=.105, pitch=.088, wire=.026, seg=7, turn=13):
    """A helix of wire round a flat path in the x-z plane, as (points, faces)."""
    Q, u = along(P, pitch/turn); n = len(Q); t = np.gradient(Q, axis=0); t /= np.maximum(np.linalg.norm(t, axis=1), 1e-9)[:, None]
    for _ in range(3): t[1:-1] = (t[:-2]+2*t[1:-1]+t[2:])/4
    t /= np.linalg.norm(t, axis=1)[:, None]; nrm = np.stack([-t[:, 1], t[:, 0]], 1); a = 2*math.pi*u/pitch; c = np.stack([Q[:, 0]+r*np.cos(a)*nrm[:, 0], r*np.sin(a), Q[:, 1]+r*np.cos(a)*nrm[:, 1]], 1); d = np.gradient(c, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; e1 = np.stack([np.cos(a)*nrm[:, 0], np.sin(a), np.cos(a)*nrm[:, 1]], 1); e1 -= (e1*d).sum(1)[:, None]*d; e1 /= np.linalg.norm(e1, axis=1)[:, None]; e2 = np.cross(d, e1); b = 2*math.pi*np.arange(seg)/seg; V = (c[:, None]+wire*(np.cos(b)[None, :, None]*e1[:, None]+np.sin(b)[None, :, None]*e2[:, None])).reshape(-1, 3); i = np.arange(n-1)[:, None]*seg; j = np.arange(seg)[None]; k = (j+1) % seg; return V, np.stack([i+j, i+k, i+seg+k, i+seg+j], -1).reshape(-1, 4)
def globe(w, gm, seg=96):
    """Clear globe lamp hanging from its brass cap: glass, stem, cap. Origin in the middle of the glass."""
    a = np.linspace(-math.pi/2, math.radians(66), 60); pr = [(RG*math.cos(b), RG*math.sin(b)) for b in a]+[(3.3, 9.6), (2.95, 10.6), (2.85, 12.2)]; brass = anodised('r-brass', '#D9A441', rough=.18, wear=.10, scale=.6, metal=1., streak=(1, 1, 6), bump=.02); g = lathe('glass', pr, gm, seg); th = [(2.86, 11.4)]+[(2.86+.13*math.cos(q*math.pi), 11.8+q*.42) for q in np.arange(0, 12.01, .25)]+[(2.3, 17.2), (1.2, 17.9), (0, 18.)]; c = lathe('cap', th, brass, 64); s = turned('stem', [(0, 6.2), (.5, 6.3), (.62, 7.2), (1.5, 10.6), (2.3, 11.6)], gm, 40, 2); ho = turned('holder', [(3.5, 12.0), (3.7, 12.2), (3.7, 19.), (3.2, 20.2), (.6, 20.8), (0, 20.8)], coat('r-holder', '#F4F5F9', .3), 64, 2); rod = tube('rod', [(0, 0, 20.), (0, 0, 420.)], .42, w.C['foot'] if 'foot' in w.C else w.M['foot'], 16, 2); return [g, c, s, ho, rod]
def build(F):
    FR = list(F); T_ = lambda f: f-A; at_ = (0., -80., 178.); w = World('blue', (), ring=False, lit=(140, -160), fill=1.); P = Place(at_, 118.); gm = glass_mat()
    def heat(name, power):
        m = emission(name, '#FFFFFF', 1.); t = m.node_tree; e = next(n for n in t.nodes if n.type == 'EMISSION'); return m, e
    def glow(e, k, power):
        """Colour of a wire at heat k: dull red, orange, gold."""
        c = [np.array(lin(h)) for h in ('#1A0400', '#C32A00', '#FF8A2A', '#FFC98A')]; x = clamp(k)*3; i = min(int(x), 2); q = c[i]+(c[i+1]-c[i])*(x-i); e.inputs[0].default_value = (*q, 1); e.inputs[1].default_value = .02+power*clamp(k)**2.2
    fm, fe = heat('r-fil', 1); parts = []; sup = []; Y = (2.75, -.75, -5.35); size = 2.62
    for line, y in zip(('We', 'light', 'it.'), Y):
        for s in mono(line, size)[0]: parts.append((*coil(s+[0, y]), 0))
    fil = merged('filament', parts, [fm]); fil.parent = P.root; fil.visible_shadow = False
    for x, y in ((-1.7, 2.75), (1.5, 2.75), (-3.05, -.75), (3.0, -.75), (-.8, -5.35), (1.1, -5.35)): sup.append((*tube_part((x, .25, y), (x*.26, 1.0, 6.6), .035, 8), 0))
    for o in globe(w, gm)+[merged('support', sup, [chrome('r-moly', '#8E93A0', .2)])]: o.parent = P.root
    rows = []; g = np.random.default_rng(8); src = globe(w, gm, 48); par, _ = [], 0
    for sg in (-1, 1): par.append((*coil(np.array([(sg*1.6*math.sin(q*math.pi)*(.6+.4*q), 3.5-7.5*q) for q in np.linspace(0, 1, 30)]), .22, .2, .05, 6, 10), 0))
    for r in range(4):
        m, e = heat('r-row%d' % r, 1); rows.append(e); f0 = merged('coil', par, [m]); f0.visible_shadow = False
        for c in range(-3, 4):
            x = math.copysign((33.+7*r)*(1+.0*r)+46.*(abs(c+.5)-.5)+g.uniform(-3, 3), c+.5); q = empty('lamp', (x, 62.+r*66, g.uniform(-5, 5)+(12-r*3)), P.root); q.rotation_euler = (0, 0, g.uniform(0, 3))
            for o in src+[f0]: d = link(bpy.data.objects.new('l', o.data), q); d.visible_shadow = False
    for o in src: o.hide_render = True
    kl = bpy.data.lights.new('fil', 'POINT'); kl.color = lin('#FFB06A'); kl.shadow_soft_size = 4.; ko = link(bpy.data.objects.new('fil', kl), P.root); ko.location = (0, 0, -1.); rl = area('rowl', tuple(P.M @ Vector((0, 170, 60))), tuple(P.M @ Vector((0, 170, -170))), 300, 1., '#FFB87A'); rl.visible_glossy = ko.visible_glossy = w.H.fill.visible_glossy = False; day = dimmer(w); panes = [n for m in bpy.data.materials if m.name.startswith('out') and m.use_nodes for n in m.node_tree.nodes if n.type == 'EMISSION']; noon, dusk = np.array(lin('#FFFCF5')), np.array(lin('#1A4CD6'))
    def level(t): return (.05+.10*ramp(t, 2, 11)) if t < 12 else mix(.55, 1., out3(ramp(t, 12, 20)))
    def each(f):
        t = T_(f); k = level(t); d = mix(1., .055, smooth(ramp(t, -2, 9))); day(d, max(d, .10), max(d, .085)); [setattr(n.inputs[0], 'default_value', (*(dusk+(noon-dusk)*clamp((d-.055)/.945, 0, 1)**.8), 1)) for n in panes]; glow(fe, k, 34.); kl.energy = 3.0e4*k**2.2
        for i, e in enumerate(rows): glow(e, (1. if t >= 12+6*i else .12)*(.8+.2*out3(ramp(t, 12+6*i, 18+6*i))), 24.)
        rl.data.energy = 9e5*sum(t >= 12+6*i for i in range(4))/4
    def cam(f):
        t = T_(f); e = out3(ramp(t, -3, 14)); s = ramp(t, 8, 48); k = frame((0, 0, -.9), 90.+20*(1-e), -5.-9*(1-e)+3*s, 52.-15*(1-e)-4*s, .485, lens=52); return P.cam(dict(k, roll=-8*(1-e), fstop=.55, focus=(0, 0, -.9)))
    w.camera(cam, F); return each, grade(w, bloom=.13, thr=1.0)

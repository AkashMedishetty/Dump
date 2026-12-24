"""What all shots share: daylight, hall, plates that wake under a step, and lines of light in the glass."""
from ten.floor.made import *
from ten.floor.stage import *
from ten.floor.walk import Track, SPEC
from reels.kit import eye
from room.kit import floor_points, flat_text
SLEEP, WAKE, TRAIL = np.array((.001, .006, .035)), np.array((1.0, 1.75, 3.0)), np.array((.03, .26, 1.45))
def tile(x, y): return int(math.floor(x/T+.5)), int(math.floor(y/T+.5))
def wake(f, t0, t1=None, fade=20.):
    """A plate that is stepped on at t0 and left at t1: it jumps to light, holds, and dies away in blue."""
    d = f-t0
    if d < -1: return SLEEP
    a = ramp(d, -1, .5)*(1+.35*math.exp(-max(d, 0)/2.5)); h = f-(t1 if t1 is not None else t0+3); q = math.exp(-max(h, 0)/(fade*.33)); b = math.exp(-max(h, 0)/fade); return SLEEP+a*(WAKE*q+TRAIL*b*(1-q*.6))
def from_steps(tracks, extra=(), fade=20.):
    """Every plate answers the steps on it. tracks: [Track]; extra: (i, j, t0, t1). Returns colour(i, j, f) and the plates that ever light up."""
    E = {}
    for tr in tracks:
        for n, (t0, on, p0, p1, *_ ) in enumerate(tr.S): lv = tr.S[n+1][0] if n+1 < len(tr.S) else 1e5; E.setdefault(tile(*p1[:2]), []).append((on, lv))
    for i, j, a, b in extra: E.setdefault((i, j), []).append((a, b))
    def col(i, j, f):
        c = SLEEP
        for a, b in E.get((i, j), ()): c = np.maximum(c, wake(f, a, b, fade))
        return tuple(c)
    return col, E
def words_mat(name, FR, on):
    """Letters made of light under the glass. They stop at the joints, like everything that shines in this floor. on(f): 0..1"""
    m = bpy.data.materials.new(name); m.use_nodes = True; m.cycles.emission_sampling = 'NONE'; nt = m.node_tree; nt.nodes.clear(); N, K = nt.nodes.new, nt.links.new
    from kill_the_lights.plate import node_kit
    e, t, x, o = N('ShaderNodeEmission'), N('ShaderNodeBsdfTransparent'), N('ShaderNodeMixShader'), N('ShaderNodeOutputMaterial'); M = lambda op, a, b=None: (lambda n: ([(setattr(n.inputs[i], 'default_value', v) if isinstance(v, (int, float)) else K(v, n.inputs[i])) for i, v in enumerate((a, b)) if v is not None], n.outputs[0])[1])((lambda n: (setattr(n, 'operation', op), n)[1])(N('ShaderNodeMath'))); sp = N('ShaderNodeSeparateXYZ'); K(N('ShaderNodeNewGeometry').outputs['Position'], sp.inputs[0]); edge = lambda v: M('LESS_THAN', M('ABSOLUTE', M('SUBTRACT', M('FRACT', M('ADD', M('DIVIDE', v, T), .5)), .5)),   .5-.32/T); v = N('ShaderNodeValue'); v.outputs[0].default_value = float(on(FR[0])); e.inputs[0].default_value = (.86, .94, 1., 1); K(M('MULTIPLY', v.outputs[0], 3.2), e.inputs[1]); K(M('MULTIPLY', M('MULTIPLY', edge(sp.outputs[0]), edge(sp.outputs[1])), M('MINIMUM', M('MULTIPLY', v.outputs[0], 3.), 1.)), x.inputs[0]); K(t.outputs[0], x.inputs[1]); K(e.outputs[0], x.inputs[2]); K(x.outputs[0], o.inputs[0]); bake_value(nt, v.outputs[0].path_from_id('default_value'), FR, [float(on(f)) for f in FR]); return m
FACE_ = 'AnekLatin-ExpandedExtraBold'
def lines_(k, L, FR, off=1e9, px=92, x=90, move=None, z=.07):
    """L: [(word, line, frame it lights up)], lines as baselines in pixels: [y, ...] is taken from the tuple. Read from pose k the letters stand upright at that place of the picture. move(f): how far they travel with the lens."""
    at_ = {}
    for i, (w, y, t0) in enumerate(L):
        x0 = at_.get(y, x); V, F = flat_text(w, px/TYPE_K, FACE_); V = np.asarray(V); adv = advance(w, px/TYPE_K, FACE_); X = V[:, 0]-V[:, 0].min()+x0+px*.03; at_[y] = x0+adv+px*(.50 if w.isdigit() else .27); P = floor_points(k, np.stack([X/1080, (y-V[:, 1])/1920], 1), z)
        o = mesh_obj('word', P, [tuple(f) for f in F], words_mat('f-word%d-%d' % (i, int(y)), FR, lambda f, t0=t0: 0. if f < t0 else (1.+.8*math.exp(-(f-t0)/2.))*(1-ramp(f, off-5, off))), False); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
        if move: bake(o, FR, [Matrix.Translation(move(f)) for f in FR])
def set_up(FR, colour, lit, X, Y, day=lambda f: 1., sh=40., gain=.36, most=9, rings=None, sun_=7., free=None, shut=.24):
    """Sun, windows, hall, floor. rings: [fn(f) -> (x, y, r, w, k)]. free: from where to where no white pillar stands (they would flicker past). shut: how long the shutter is open, in frames: short, so that seams and stitches stay sharp on shoes that hardly ever stand still"""
    bpy.context.scene.render.motion_blur_shutter = shut
    cam = begin(50); s_ = daylight(az=202, el=27, power=sun_, hex_='#FFE2BC', sky=.62, angle=.5); windows(s_, (0, 0, 0), shift=sh); FR = list(FR); D = [day(f) for f in FR]
    if max(D) != min(D) or D[0] != 1.: bake_value(s_.data, 'energy', FR, [sun_*d**1.5 for d in D]); w = bpy.context.scene.world.node_tree; bake_value(w, w.nodes['Background'].inputs[1].path_from_id('default_value'), FR, [.62*(.25+.75*d) for d in D])
    RG, nt, ext = floor_(FR, X, Y, colour, 2 if rings else 0); hall(day, FR, ext, free); lamps(FR, lit, colour, gain, most)
    for r, fn in zip(RG, rings or ()):
        q = [fn(f) for f in FR]
        for i, n in enumerate('xyrwk'): bake_value(nt, r[n], FR, [float(v[i]) for v in q])
    return cam

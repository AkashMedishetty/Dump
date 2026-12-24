"""From numbers to Blender: a shoe as an object, its materials, and its movement written as shapes."""
import os, hashlib, inspect, importlib
from ten.kit import *
from ten.floor import last as _last
from ten.floor.last import bend, nrm
def rest_vec(m):
    """The place of a point in the shoe before it moved, so that grain and weave stay where they are while the leather bends."""
    n = m.node_tree.nodes.new('ShaderNodeAttribute'); n.attribute_name = 'rest'; return n.outputs['Vector']
def uv_vec(m): n = m.node_tree.nodes.new('ShaderNodeUVMap'); n.uv_map = 'uv'; return n.outputs[0]
def voro(m, vec, scale, feat='F1', rand=1.):
    n = m.node_tree.nodes.new('ShaderNodeTexVoronoi'); n.feature = feat; n.inputs['Scale'].default_value = scale; n.inputs['Randomness'].default_value = rand; m.node_tree.links.new(vec, n.inputs['Vector']); return n.outputs['Distance']
def leather(name, hex_, low, rough=.42, tint=None, grain=.35, scale=9., coat_=.12, sss=0., pores=.5, coat_rough=.25):
    """Full-grain leather: small cells with fine valleys between them, pores, a touch of polish that is not even."""
    """tint: (colour, its darker tone) of the panel where the number of the point is above 0"""
    m, k = fresh(name, hex_, rough=rough, spec=.42, coat=coat_, coat_rough=coat_rough, sss=sss, sss_radius=(1, .75, .6))
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = rest_vec(m); d = voro(m, P, scale, 'DISTANCE_TO_EDGE'); cell = rng(d, .0, .22, 0, 1, True); big = noise(P, .35, 5, .6); fine = noise(P, scale*3.2, 3, .6); h = M('ADD', M('MULTIPLY', cell, .8), M('MULTIPLY', fine, .5)); K_(bump(h, grain, .02), b.inputs['Normal']); K_(rng(big, .32, .68, rough-.07, rough+.10), b.inputs['Roughness']); c = mix_(rng(big, .3, .75, 0, 1, True), hex_, low); c = mix_(M('MULTIPLY', M('SUBTRACT', 1., cell), pores*.35), c, low)
    if tint: c = mix_(rng(attr('panel'), -.075, -.06, 0, 1), c, mix_(rng(big, .3, .75, 0, 1, True), *tint))
    K_(c, b.inputs['Base Color']); return m
def cloth(name, hex_, low, pitch=.075, rough=.85, depth=.03, sheen=.25):
    """A close weave seen in the cloth's own coordinates."""
    m, k = fresh(name, hex_, rough=rough, spec=.2, sheen=sheen, sheen_tint='#FFFFFF')
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; sp = N('ShaderNodeSeparateXYZ'); K_(uv_vec(m), sp.inputs[0]); u, v = M('MULTIPLY', sp.outputs[0], math.pi/pitch), M('MULTIPLY', sp.outputs[1], math.pi/pitch); s = M('GREATER_THAN', M('MULTIPLY', M('SINE', u), M('SINE', v)), 0.); a = M('ABSOLUTE', M('SINE', M('ADD', u, 0.))); c = M('ABSOLUTE', M('SINE', M('ADD', v, 0.))); h = M('ADD', M('MULTIPLY', a, s), M('MULTIPLY', c, M('SUBTRACT', 1., s))); K_(mix_(rng(h, .15, .9, 0, 1, True), low, hex_), b.inputs['Base Color']); K_(bump(h, .7, depth), b.inputs['Normal']); return m
def lace_mat(name='f-lace', hex_='#E2E0DB', low='#A9A6A0'):
    """Braided cotton: slanted plaits that meet in the middle."""
    m, k = fresh(name, hex_, rough=.8, spec=.2, sheen=.3, sheen_tint='#FFFFFF')
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; sp = N('ShaderNodeSeparateXYZ'); K_(uv_vec(m), sp.inputs[0]); w = M('ABSOLUTE', sp.outputs[1]); a = M('ABSOLUTE', M('SINE', M('MULTIPLY', M('ADD', sp.outputs[0], M('MULTIPLY', w, .9)), math.pi/.13))); c = M('ABSOLUTE', M('SINE', M('MULTIPLY', w, math.pi/.10))); h = M('MULTIPLY', M('POWER', a, .6), M('ADD', .45, M('MULTIPLY', c, .55))); K_(mix_(rng(h, .1, .8, 0, 1, True), low, hex_), b.inputs['Base Color']); K_(bump(h, .8, .03), b.inputs['Normal']); return m
def sole_mat(name, hex_, low, rough=.5, sss=0.):
    m, k = fresh(name, hex_, rough=rough, spec=.4, sss=sss)
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = rest_vec(m); big = noise(P, .5, 6, .65); fine = noise(P, 26., 3, .6); K_(rng(big, .35, .65, rough-.08, rough+.12), b.inputs['Roughness']); K_(mix_(rng(big, .4, .8, 0, 1, True), hex_, low), b.inputs['Base Color']); K_(bump(fine, .12, .015), b.inputs['Normal']); return m
def look_trainer():
    return dict(leather=leather('f-white', '#D9D7D3', '#C6C3BD', .40, ('#1C55EE', '#1647CF'), .22, 10., .10), tab=leather('f-blue', '#1C55EE', '#1647CF', .38, None, .32, 8.5, .15), lining=cloth('f-lining', '#2A63F2', '#1540B8'), rubber=sole_mat('f-rubber', '#D3D1CC', '#C4C1BA'), tread=sole_mat('f-tread', '#1C55EE', '#1949D2', .45), lace=lace_mat(), thread=principled('f-thread', '#B4C3EA', rough=.6, spec=.3), metal=principled('f-metal', '#E9ECF2', rough=.16, metal=1.), insole=cloth('f-insole', '#1E54E0', '#143DB0', .06), hole=principled('f-hole', '#14151C', rough=.9, spec=.1), ink=principled('f-ink', '#1C55EE', rough=.4))
def look_oxford():
    bl = leather('f-black', '#0A0B10', '#050508', .20, None, .05, 14., .85, coat_rough=.05); tan = leather('f-tan', '#A8683A', '#8A5028', .5, None, .2, 9., .05)
    return dict(leather=bl, lining=tan, edge=sole_mat('f-oxedge', '#0C0B0E', '#17120F', .32), under=sole_mat('f-oxunder', '#A56A3C', '#87502A', .45), lace=principled('f-oxlace', '#08080B', rough=.45, spec=.4), thread=principled('f-oxthread', '#1B1C22', rough=.5), welt=sole_mat('f-welt', '#141216', '#1E1714', .5), insole=tan, hole=principled('f-hole', '#14151C', rough=.9, spec=.1), ink=principled('f-gold', '#E2B25E', rough=.25, metal=1.), metal=brass())
def gold_():
    """Gilded leather: metal in the light, leather in the grain."""
    m = leather('f-gilt', '#E3B469', '#C08C40', .24, None, .10, 11., .5, coat_rough=.10); next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Metallic'].default_value = .82; return m
def look_pump():
    return dict(leather=gold_(), lining=leather('f-cream', '#F1EDE4', '#E2DBCD', .5, None, .15, 10., .05), edge=principled('f-puedge', '#8A5F26', rough=.25, coat=.6), under=sole_mat('f-puunder', '#1C55EE', '#1949D2', .3), insole=leather('f-cream', '#F1EDE4', '#E2DBCD', .5), heel=gold_(), tip=principled('f-putip', '#0C0C12', rough=.5), ink=principled('f-ink', '#1C55EE', rough=.4), thread=principled('f-puthread', '#F0D9A8', rough=.4))
def look_boot():
    return dict(rubber=sole_mat('f-gold-rubber', '#F6AE1E', '#EE9F10', .17), white=sole_mat('f-bwhite', '#DAD8D3', '#C9C6BF', .3), tread=sole_mat('f-tread', '#1C55EE', '#1949D2', .45), inside=cloth('f-binside', '#F1EEE6', '#D6D1C4'), ink=principled('f-ink', '#1C55EE', rough=.4))
def look_sandal():
    t = leather('f-koll', '#9C5A2C', '#6E3A19', .36, None, .22, 8., .25); return dict(strap=t, bed=leather('f-kbed', '#B87442', '#925227', .42, None, .25, 7., .15), edge=sole_mat('f-kedge', '#5B2F16', '#43210F', .45), under=sole_mat('f-kunder', '#8A5128', '#6B3B1B', .5), thread=principled('f-kthread', '#F2E3C4', rough=.6), braid=leather('f-kbraid', '#7C421E', '#5C2E12', .4), metal=brass(), ink=principled('f-kink', '#4A230E', rough=.6), hole=principled('f-hole', '#14151C', rough=.9, spec=.1))
LOOKS = dict(trainer=look_trainer, oxford=look_oxford, pump=look_pump, boot=look_boot, sandal=look_sandal)
CACHE = '/opt/phe/cache/floor'
def data(kind, q=1.):
    """The points of a shoe, worked out once and kept."""
    mod = importlib.import_module('ten.floor.'+kind); key = hashlib.md5((inspect.getsource(mod)+inspect.getsource(_last)+str(q)).encode()).hexdigest()[:10]; p = '%s/%s-%s.npz' % (CACHE, kind, key)
    if not os.path.exists(p): os.makedirs(CACHE, exist_ok=True); D = mod.build(q); t = '%s.%d.npz' % (p, os.getpid()); np.savez(t, **{k: v for k, v in D.items() if k != 'mats'}, mats=np.array(D['mats'])); os.replace(t, p)
    D = dict(np.load(p)); D['mats'] = [str(m) for m in D['mats']]; D['xb'] = mod.XB; return D
def fast(name, V, F, mats, MI, uv=None, rest=None, panel=None):
    """A large mesh without the detour through Python lists. F: (n, 4), a triangle has -1 at the end."""
    me = bpy.data.meshes.new(name); tri = F[:, 3] < 0; n = np.where(tri, 3, 4); lo = F.reshape(-1); lo = lo[lo >= 0]; me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).reshape(-1)); me.loops.add(len(lo)); me.loops.foreach_set('vertex_index', lo.astype(np.int32)); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.r_[0, np.cumsum(n)[:-1]].astype(np.int32)); me.polygons.foreach_set('material_index', MI.astype(np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); me.update(calc_edges=True)
    for m in mats: me.materials.append(m)
    if uv is not None: l = me.uv_layers.new(name='uv'); l.data.foreach_set('uv', uv.astype(np.float32)[lo].reshape(-1))
    if rest is not None: a = me.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', rest.astype(np.float32).reshape(-1))
    if panel is not None: a = me.attributes.new('panel', 'FLOAT', 'POINT'); a.data.foreach_set('value', panel.astype(np.float32))
    return link(bpy.data.objects.new(name, me))

def lefty(D):
    """The left shoe is the right one in a mirror, but nobody prints a mark back to front."""
    D = dict(D); V, A = D['V'], D['A']; W = V*[1, -1, 1]
    for i in np.unique(A[A < -90]): m = A == i; c = (V[m, 1].min()+V[m, 1].max())/2; W[m, 1] = V[m, 1]-2*c
    F = D['F']; f = np.where(F[:, 3:] < 0, F[:, [2, 1, 0, 3]], F[:, ::-1]); mk = A < -90; q = mk[np.maximum(F[:, 0], 0)]; D['F'] = np.where(q[:, None], F, f); D['V'] = W; D['C'] = D['C']*[1, -1, 1]; return D
class Shoe:
    """A shoe that follows a track over the frames F. f0: the frame at which its shot begins (the laces are at rest a little before)."""
    def __init__(s, kind, tr, F, f0, left=False, q=1., vis=None):
        from ten.floor import walk; FR = list(F); D = data(kind, q); D = lefty(D) if left else D; xb = D['xb']; L = LOOKS[kind](); sw = walk.swing(kind, tr, FR, xb, f0-16) if D['W'].max() > 0 else None; S, M = [], []; V0, C, W = D['V'], D['C'], D['W']; i = np.nonzero(W > 0)[0]; hi = V0[:, 2].max(); s.pose = {}
        for f in FR:
            o = tr.pose(f); s.pose[f] = o; a, b = walk.split(kind, o); V = V0+C*min(1.15, a/walk.SPEC[kind]['crease'])
            if sw is not None:
                d = np.stack([sw(f-1.-w*1.2) for w in np.linspace(0, 1, 6)]); w = W[i]; V = V.copy() if a == 0 else V; V[i] += np.stack([np.interp(w, np.linspace(0, 1, 6), d[:, j]) for j in range(3)], 1)*w[:, None]
            if o['sq'] > .01: k = .022*o['sq']; V = V*[1+k*.25, 1+k*.6, 1-k]
            S.append(bend(V, math.radians(a), xb)); M.append(walk.matrix(kind, o, xb))
        s.o = fast(kind, S[0], D['F'], [L[m] for m in D['mats']], D['M'], D['UV'], V0, D['A'])
        if len(FR) > 1 and max(np.abs(v-S[0]).max() for v in S) > 1e-4: from remember.things import shape_anim; shape_anim(s.o, FR, S)
        bake(s.o, FR, M, vis)

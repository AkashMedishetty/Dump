"""Thousands of small blues: every one has its own way, its own beat and its own moment to appear. Four wings of eighteen points each, laid out anew for every frame."""
from ten.small.wings import *
def wingmat2(kind):
    """The painted wings without the fine work of the big one: blue above, darker blue below."""
    up, down, _, _ = paint(kind); s = [f[:-4]+'_s.png' for f in (up, down)]
    for a, b in zip((up, down), s):
        if not os.path.exists(b): im = PI.open(a).convert('RGB').resize((512, 512), PI.LANCZOS); im.save(b)
    m = bpy.data.materials.new('swarm_'+kind); m.use_nodes = True; nt = m.node_tree; N, K = nt.nodes.new, nt.links.new; p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); uv = N('ShaderNodeTexCoord').outputs['UV']; T = []
    for f in s: t = N('ShaderNodeTexImage'); t.image = img(f); K(uv, t.inputs[0]); T.append(t)
    g, x, mt = N('ShaderNodeNewGeometry'), N('ShaderNodeMix'), N('ShaderNodeMapRange'); x.data_type = 'RGBA'; K(g.outputs['Backfacing'], x.inputs['Factor']); K(T[0].outputs[0], x.inputs[6]); dk = N('ShaderNodeMix'); dk.data_type = 'RGBA'; dk.blend_type = 'MULTIPLY'; dk.inputs['Factor'].default_value = 1.; K(T[0].outputs[0], dk.inputs[6]); dk.inputs[7].default_value = (.42, .50, .62, 1); K(dk.outputs[2], x.inputs[7]); K(x.outputs[2], p.inputs['Base Color']); K(g.outputs['Backfacing'], mt.inputs[0]); mt.inputs[3].default_value, mt.inputs[4].default_value = .5, .25; K(mt.outputs[0], p.inputs['Metallic']); p.inputs['Roughness'].default_value = .34; tl, mx = N('ShaderNodeBsdfTranslucent'), N('ShaderNodeMixShader'); K(x.outputs[2], tl.inputs[0]); mx.inputs[0].default_value = .16; o = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); K(p.outputs[0], mx.inputs[1]); K(tl.outputs[0], mx.inputs[2]); K(mx.outputs[0], o.inputs[0]); return m
class Swarm:
    def __init__(s, n, m=18):
        s.n = n; s.W = []
        for kind, P in (('fore', FORE), ('hind', HIND)):
            x0, x1, y0, y1 = BOX[kind]; O = outline(P, m); uv = np.stack([(O[:, 0]-x0)/(x1-x0), (O[:, 1]-y0)/(y1-y0)], 1); mt = wingmat2(kind)
            for side in (1, -1):
                q = np.array([(0, i, i+1) for i in range(1, m-1)]); q = q if side < 0 else q[:, ::-1]; Q = (q[None]+np.arange(n)[:, None, None]*m).reshape(-1, 3); o = np_mesh('sw_'+kind, np.zeros((n*m, 3)), Q, mt, np.tile(uv[q.ravel()], (n, 1))); s.W.append((o, O, side, kind))
        b = np.array([[-.045, -.38, 0], [.045, -.38, 0], [0, -.38, .06], [-.05, .28, 0], [.05, .28, 0], [0, .28, .09]]); f = np.array([[0, 1, 4], [0, 4, 3], [1, 2, 5], [1, 5, 4], [2, 0, 3], [2, 3, 5], [3, 4, 5], [0, 2, 1]]); s.b = b; s.B = np_mesh('sw_body', np.zeros((n*6, 3)), (f[None]+np.arange(n)[:, None, None]*6).reshape(-1, 3), principled('swb', '#1B2A55', rough=.6))
    def lay(s, P, F, U, size, ang):
        """P where, F which way it looks, U its up, size (0: not there), ang the opening of the wings in degrees (0 flat, 90 shut)."""
        F = F/(np.linalg.norm(F, axis=1)[:, None]+1e-9); S = np.cross(F, U); S /= np.linalg.norm(S, axis=1)[:, None]+1e-9; U = np.cross(S, F); a = np.radians(ang)
        for o, O, side, kind in s.W: b = a*(1. if kind == 'fore' else .93); x = O[:, 0][None]*np.cos(b)[:, None]*side; z = O[:, 0][None]*np.sin(b)[:, None]+(.01 if kind == 'fore' else 0); y = np.broadcast_to(O[:, 1][None], x.shape); V = P[:, None]+(S[:, None]*x[..., None]+F[:, None]*y[..., None]+U[:, None]*z[..., None])*size[:, None, None]; put_at(o, V.reshape(-1, 3))
        V = P[:, None]+(S[:, None]*s.b[None, :, :1]+F[:, None]*s.b[None, :, 1:2]+U[:, None]*s.b[None, :, 2:]-U[:, None]*.04)*size[:, None, None]; put_at(s.B, V.reshape(-1, 3))
def spots_on(txt, n, width, seed=0, font='/opt/phe/ttf/AnekLatin-ExpandedExtraBold.ttf'):
    """n places evenly on the letters: x to the right, y up, the middle at 0."""
    from PIL import ImageDraw, ImageFont
    F = ImageFont.truetype(font, 600); b = F.getbbox(txt); im = PI.new('L', (b[2]-b[0]+20, b[3]-b[1]+20), 0); ImageDraw.Draw(im).text((10-b[0], 10-b[1]), txt, font=F, fill=255); A = np.asarray(im) > 128; y, x = np.nonzero(A); g = np.random.default_rng(seed); i = g.choice(len(x), min(len(x), n*14), False); P = np.stack([x[i], y[i]], 1).astype(float)
    from scipy.spatial import cKDTree
    C = P[g.choice(len(P), n, False)]
    for _ in range(9): _, k = cKDTree(C).query(P); s = np.stack([np.bincount(k, P[:, j], n) for j in (0, 1)], 1); c = np.bincount(k, minlength=n)[:, None]; C = np.where(c > 0, s/np.maximum(c, 1), C)
    h, w = A.shape; return np.stack([(C[:, 0]-w/2), -(C[:, 1]-h/2)], 1)*width/w, h/w*width

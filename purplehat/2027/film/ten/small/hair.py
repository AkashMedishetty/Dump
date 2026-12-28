"""The old man's hair, for the two chairs (s07_love.py) and for the door (../late/door.py): he has to be recognised."""
from ten.small.world import *
def silver(who, k=.95):
    """His own hair as it is on the head picture, every strand, only without the red in it. (Painted over with one grey he looked bald.)"""
    for m in bpy.data.materials:
        if not m.name.startswith(who+'-head'): continue
        nt, b, N, K = nodes_of(m); s = b.inputs['Base Color'].links[0].from_socket
        def math_(op, a, c=None):
            n = N('ShaderNodeMath'); n.operation = op
            for i, x in enumerate((a, c)):
                if x is not None: setattr(n.inputs[i], 'default_value', x) if isinstance(x, (int, float)) else K(x, n.inputs[i])
            return n.outputs[0]
        def ramp_(x, lo, hi): n = N('ShaderNodeMapRange'); K(x, n.inputs[0]); n.inputs[1].default_value, n.inputs[2].default_value = lo, hi; return n.outputs[0]
        co = N('ShaderNodeTexCoord'); xy = N('ShaderNodeSeparateXYZ'); K(co.outputs['UV'], xy.inputs[0]); bw = N('ShaderNodeRGBToBW'); K(s, bw.inputs[0])
        u = math_('ABSOLUTE', math_('SUBTRACT', xy.outputs[0], .5)); ear = math_('MULTIPLY', math_('MULTIPLY', ramp_(xy.outputs[1], .725, .70), ramp_(u, .185, .21)), ramp_(u, .325, .295))
        w = math_('MULTIPLY', math_('MULTIPLY', ramp_(xy.outputs[1], .60, .67), ramp_(u, .13, .19)), math_('SUBTRACT', 1., ear))          # above the ears, not the face, not the ears
        v = math_('MULTIPLY', math_('POWER', bw.outputs[0], 1.35), 1.45); c = N('ShaderNodeCombineColor'); [K(math_('MULTIPLY', v, q), c.inputs[i]) for i, q in enumerate((.94, .97, 1.))]; mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; K(math_('MULTIPLY', w, k), mx.inputs['Factor']); K(s, mx.inputs[6]); K(c.outputs[0], mx.inputs[7]); K(mx.outputs[2], b.inputs['Base Color'])
def silver_picture(p):
    """A head or hair picture of a woman with brown hair, and the same with silver hair: every strand stays, only its colour goes and its light comes up. Kept next to the first one."""
    from PIL import Image as I_, ImageFilter as F_
    out = p[:-4]+'_silver'+p[-4:]
    if os.path.exists(out): return out
    im = I_.open(p); al = im.getchannel('A') if im.mode == 'RGBA' else None; rgb = im.convert('RGB'); n = rgb.size[0]; A = np.asarray(rgb, np.float32)/255; H, W = A.shape[:2]; y, x = np.mgrid[0:H, 0:W]; x, y = (x+.5)/W, (y+.5)/H; st = lambda q, a, b: (lambda t: t*t*(3-2*t))(np.clip((q-a)/(b-a), 0, 1))
    L = A@np.array([.299, .587, .114], np.float32); blur = lambda r: np.asarray(rgb.convert('L').filter(F_.GaussianBlur(r*n/2048)), np.float32)/255; band = st(A[..., 1]-A[..., 0], .06, .16)                                    # the band round the bun is green
    if al is None:
        dark = np.maximum(1-st(blur(9), .36, .50), (1-st(L, .30, .42))*(1-st(blur(22), .50, .60))); fw = .100+.062*st(y, .205, .275); face = st(np.abs(x-.5), fw, fw+.045); ear = np.maximum(np.exp(-(((np.abs(x-.5)-.260)/.040)**4+((y-.360)/.062)**4)), 0); low = 1-st(y, .47, .54); head = dark*np.maximum(face, 1-st(y, .125, .175))*(1-ear)*low; bun = ((x > .505) & (y > .70))*(1-st(blur(6), .46, .54)); w = np.maximum(head, bun)
    else: w = np.ones_like(L)
    d = blur(30); v = np.clip(.51+2.1*(L-d)+.55*(d-.20), .14, .94)                                                                                                             # strands: what is lighter or darker than its surroundings
    G = v[..., None]*np.array([.965, .975, 1.], np.float32); G = G*(1-band[..., None])+(L*.9)[..., None]*np.array([.35, .5, 1.], np.float32)*band[..., None]*1.3; B = A*(1-w[..., None])+G*w[..., None]; r = I_.fromarray((np.clip(B, 0, 1)*255+.5).astype(np.uint8)); al is not None and r.putalpha(al); t = '%s.%d%s' % (out[:-4], os.getpid(), out[-4:]); r.save(t, **({} if al is not None else dict(quality=94))); os.replace(t, out); return out
def silver_long(who):
    """Long hair, silver to the tips: the head and the loose strands."""
    for m in bpy.data.materials:
        if not m.name.startswith((who+'-head', who+'-opacity')): continue
        for n in m.node_tree.nodes:
            if n.type == 'TEX_IMAGE' and n.image and 'color' in os.path.basename(n.image.filepath) and '_silver' not in n.image.filepath: n.image = img(silver_picture(bpy.path.abspath(n.image.filepath)))

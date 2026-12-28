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

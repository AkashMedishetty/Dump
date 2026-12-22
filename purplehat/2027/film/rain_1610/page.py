"""16:10 Rain: the running order on the table. 1 unit = 1 cm."""
import math, numpy as np, bpy
from mathutils import Vector
from phe3d.core import *
from kill_the_lights.plate import node_kit

def mat_paper(name='paper', hex_='#F6F5FB', bleed=None, k=.38, low=None, tooth=1.):
    """Uncoated stock with tooth: matted fibres in the bump, light glowing a little through it."""
    m = principled(name, hex_, rough=.88, spec=.18, sss=.18, sss_radius=(1, .95, .9)); b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Subsurface Scale'].default_value = .05
    N, Kk, M, rng, noise, mix, mapping, attr, bump, flakes = node_kit(m); tc = N('ShaderNodeTexCoord'); P = tc.outputs['Object']
    f1 = noise(mapping(P, (1, 5.5, 1)), 13*k, 5, .62, 1.6); f2 = noise(mapping(P, (6, 1, 1)), 11*k, 5, .62, 1.9); g = noise(P, 55*k, 4, .6); clump = noise(P, 5*k, 4, .55)
    h = M('ADD', M('ADD', M('MULTIPLY', f1, .4), M('MULTIPLY', f2, .4)), M('ADD', M('MULTIPLY', g, .22), M('MULTIPLY', clump, .35))); Kk(bump(h, .55*tooth, .022), b.inputs['Normal']); col = mix(rng(h, .45, .85, 0, 1), low or '#E9E7F2', hex_)
    if bleed:                                                                              # ink running out along the fibres from one point; the value node BLEED is how far it has got
        sp = N('ShaderNodeVectorMath'); sp.operation = 'SUBTRACT'; Kk(P, sp.inputs[0]); sp.inputs[1].default_value = (*bleed, 0); ln = N('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; Kk(sp.outputs[0], ln.inputs[0]); v = N('ShaderNodeValue'); v.name = 'BLEED'
        warp = M('ADD', M('MULTIPLY', M('SUBTRACT', f1, .5), 1.1), M('ADD', M('MULTIPLY', M('SUBTRACT', f2, .5), 1.1), M('MULTIPLY', M('SUBTRACT', noise(P, 2.2, 5, .7), .5), .9))); q = M('DIVIDE', M('ADD', ln.outputs['Value'], M('MULTIPLY', warp, v.outputs[0])), M('ADD', v.outputs[0], .0001))
        wash = rng(q, .15, 1.05, .92, 0, True); edge = M('MULTIPLY', M('SUBTRACT', 1, M('ABSOLUTE', M('MULTIPLY', M('SUBTRACT', q, .93), 9)), None, True), .55); col = mix(M('ADD', wash, edge, None, True), col, BLUE); Kk(M('SUBTRACT', .88, M('MULTIPLY', M('LESS_THAN', q, 1.25), .5)), b.inputs['Roughness'])
    Kk(col, b.inputs['Base Color']); return m

def mat_ink(name, hex_):
    m = principled(name, hex_, rough=.62, spec=.3); b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); N, Kk, M, rng, noise, mix, mapping, attr, bump, flakes = node_kit(m); tc = N('ShaderNodeTexCoord'); P = tc.outputs['Object']
    h = M('ADD', noise(mapping(P, (1, 5.5, 1)), 13, 5, .62, 1.6), noise(P, 40, 4, .6)); Kk(bump(h, .5, .018), b.inputs['Normal']); return m

def mat_drop(name='drop'):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K = nt.nodes.new, nt.links.new
    g = N('ShaderNodeBsdfGlass'); g.inputs['IOR'].default_value = 1.333; g.inputs['Roughness'].default_value = 0; t = N('ShaderNodeBsdfTransparent'); t.inputs[0].default_value = (.80, .86, .97, 1); lp = N('ShaderNodeLightPath'); mx = N('ShaderNodeMixShader'); K(lp.outputs['Is Shadow Ray'], mx.inputs[0]); K(g.outputs[0], mx.inputs[1]); K(t.outputs[0], mx.inputs[2]); o = N('ShaderNodeOutputMaterial'); K(mx.outputs[0], o.inputs[0]); return m

def dome(name, r, h, mat, loc, seg=96, rings=30, sink=.004, wob=.03, seed=1):
    """Water standing on paper: a fat cap with a steep foot."""
    rg = np.random.default_rng(seed); ph = rg.uniform(0, 6.28, 5); V = []; 
    for i in range(rings+1):
        t = i/rings; a = t*math.pi*.5; rr = r*math.sin(a)**.92; zz = h*(math.cos(a)**.72)
        for k in range(seg): q = 2*math.pi*k/seg; w = 1+wob*sum(math.sin((j+2)*q+ph[j])/(j+2) for j in range(5))*t; V.append((rr*w*math.cos(q), rr*w*math.sin(q), zz-sink))
    F = [(i*seg+k, (i+1)*seg+k, (i+1)*seg+(k+1) % seg, i*seg+(k+1) % seg) for i in range(rings) for k in range(seg)]; o = mesh_obj(name, V, F, mat); o.location = loc; return o

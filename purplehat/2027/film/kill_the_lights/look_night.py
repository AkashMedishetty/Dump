"""Look tests, night side. python look_night.py <rows|mark|macro> <pct> <spp> <out>"""
import sys, math, os, time; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from phe3d import finish as FN
from phe3d.core import *
from kill_the_lights.plate import *
from kill_the_lights.silver import *
from kill_the_lights import rows as RW
mode, pct, spp, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
sc = reset(); setup(1080, 1920, spp, pct, blur=False, fps=24, view='Raw', bounces=4); t0 = time.time(); blk, sil = mat_black(), mat_silver()
W = LW*1080/760*K; p = mesh_obj('plate', [(-W, -W, 0), (W, -W, 0), (W, W, 0), (-W, W, 0)], [(0, 1, 2, 3)], blk); world('#0D0822', '#0D0822', .25)
if mode == 'rows': dashes('people', RW.rows(), sil)
else: inlay(sil); studs(mat_enamel(), mat_silver('rim', .16))
def soft(name, c, hw, hh, n, power, grad=None): 
    m = emission(name, '#FFFFFF', power); n = Vector(n).normalized(); u_ = Vector((-n.y, n.x, 0)); u_ = (u_.normalized() if u_.length > 1e-3 else Vector((1, 0, 0)))*hw; v_ = n.cross(u_).normalized()*hh; c = Vector(c); o = mesh_obj(name, [tuple(c-u_-v_), tuple(c+u_-v_), tuple(c+u_+v_), tuple(c-u_+v_)], [(0, 1, 2, 3)], m); o.visible_camera = False
    if grad:
        nt = m.node_tree; N, Kk = nt.nodes.new, nt.links.new; uv = o.data.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1]); tc = N('ShaderNodeTexCoord'); sx = N('ShaderNodeSeparateXYZ'); Kk(tc.outputs['UV'], sx.inputs[0]); r = N('ShaderNodeValToRGB'); Kk(sx.outputs[grad[0]], r.inputs[0]); e = next(q for q in nt.nodes if q.type == 'EMISSION'); mu = N('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = power; Kk(r.outputs[0], mu.inputs[0]); Kk(mu.outputs[0], e.inputs[1]); el = r.color_ramp.elements; el[0].position, el[1].position = grad[1][0][0], grad[1][-1][0]; el[0].color = (*[grad[1][0][1]]*3, 1); el[1].color = (*[grad[1][-1][1]]*3, 1)
        for a, b in grad[1][1:-1]: q = el.new(a); q.color = (b, b, b, 1)
    return o
if mode in ('rows', 'mark'):
    d = 150; cam = camera(lens=d*36/(LW*1920/760*K)); look(cam, (0, 0, d), (0, .0001, 0), fstop=8, focus=(0, 0, 0)); cam.rotation_mode = 'XYZ'; cam.rotation_euler = (0, 0, 0)
    soft('key', (0, 0, 170), 60, 95, (0, 0, -1), 1.25, (0, [(0, .02), (.30, .25), (.52, 1), (.70, .35), (1, .02)])); area('side', (-60, 30, 26), (0, 0, 0), 14, 16000)
else:
    tx, ty = C(276.24, 147.09); cam = camera(lens=100); look(cam, (tx+5.5, ty-10, 4.6), (tx-.5, ty+.9, 0), roll=10, fstop=.16, focus=(tx, ty, .08))
    soft('strip', (tx-6, ty+34, 17), 26, 7, (0, -1, -.38), 3.0, (0, [(0, 0), (.25, .4), (.5, 1), (.75, .4), (1, 0)])); soft('top', (tx+18, ty+8, 26), 7, 12, (-.6, -.2, -1), 1.6); area('kick', (tx-26, ty+18, 9), (tx, ty, 0), 3, 5200)
print('built %.1f s' % (time.time()-t0)); shoot(out+'.exr'); im = FN.load(out+'.exr'); print('peak', [round(float(x), 2) for x in np.percentile(im.max(2), (5, 50, 90, 99))]); FN.save(out+'.jpg', FN.finish2(im, 0, bloom=.08, thr=1.0, halo=.03, grain_amt=.012, vig=.25, ca=.5)); print('total %.1f s' % (time.time()-t0))

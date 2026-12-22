"""Look test: the first cut. python look_cut.py <pct> <spp> <out> [x0,y0,x1,y1]"""
import sys, math, os, time; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from phe3d import finish as FN
from phe3d.core import *
from kill_the_lights.plate import *
from kill_the_lights.tools import *
pct, spp, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]; crop = [float(v) for v in sys.argv[4].split(',')] if len(sys.argv) > 4 else None
sc = reset(); setup(1080, 1920, spp, pct, blur=False, fps=24, view='Raw', bounces=6); t0 = time.time()
u, q = path('P'); s1 = u[-1]*.70; i = int(np.searchsorted(u, s1)); P0 = Vector((*q[i], 0)); T = Vector((*(q[min(i+6, len(q)-1)]-q[i-6]), 0)).normalized(); Nn = Vector((-T.y, T.x, 0)); W = .036
film = mat_film('film', cut=W); film.node_tree.nodes['TOOL'].outputs[0].default_value = s1-.02; bare = mat_bare('bare')
c = np.array(P0[:2]); grid('near', c[0]-7, c[0]+7, c[1]-7, c[1]+7, .02, film, curve=(u, q)); f2 = mat_film('film2'); far = grid('far', -40, 40, -40, 40, 1., f2); far.location.z = -.004
groove('groove', u, q, s1, W, .045, bare)
M = dict(shaft=hardened('shaft', '#6F7788', .30), mirror=hardened('mirror', '#E3E7EF', .045, (60, 3, 3), .05)); b, ax = burin(mats=M); rz = math.atan2(-T.x, T.y); b.location = P0+Vector((0, 0, -.012)); b.rotation_euler = (0, 0, rz+math.radians(52))
g = chip('curl', W*2.1, [bare, principled('chipblue', BLUE, rough=.24, metal=.6, coat=1.)], turns=2.7, r0=.15, r1=.46, rise=.19); g.location = P0+T*.05+Vector((0, 0, .02)); g.rotation_euler = (math.radians(12), math.radians(-10), rz+math.radians(30))
def at(t, n, z): return P0+T*t+Nn*n+Vector((0, 0, z))
az = math.radians(-8); sd = (T*math.cos(az)+Nn*math.sin(az))*math.cos(math.radians(23))+Vector((0, 0, -math.sin(math.radians(23)))); sun('sun', sd, 7.6, '#FFFFFF', .7)
R = Vector((sd.x, sd.y, sd.z)); side = R.cross(Vector((0, 0, 1))).normalized(); up = side.cross(R).normalized(); g0 = at(-1.5, 0, 0)-R*42                         # window bars, far up the sun's own path
blk = principled('blk', '#0B0B10', rough=.9)
for a, w in ((-5.2, 1.0), (3.1, 1.3), (10, 2)): p = g0+side*a; o = mesh_obj('bar', [tuple(p-side*w/2-up*30), tuple(p+side*w/2-up*30), tuple(p+side*w/2+up*30), tuple(p-side*w/2+up*30)], [(0, 1, 2, 3)], blk); o.visible_glossy = False
for a, w in ((3.6, .8), (-3.6, .7)): p = g0+up*a; o = mesh_obj('bar', [tuple(p-side*30-up*w/2), tuple(p+side*30-up*w/2), tuple(p+side*30+up*w/2), tuple(p-side*30+up*w/2)], [(0, 1, 2, 3)], blk); o.visible_glossy = False
world('#DCE4F6', '#0B0E1A', .10)
def card(name, c, half_w, half_h, n, ramp, power, cam_vis=False, diffuse=False):
    """A soft box that only polished things can see, graded from bottom to top."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, Kk = nt.nodes.new, nt.links.new; tc = N('ShaderNodeTexCoord'); sx = N('ShaderNodeSeparateXYZ'); Kk(tc.outputs['UV'], sx.inputs[0]); rp = N('ShaderNodeValToRGB'); Kk(sx.outputs[1], rp.inputs[0]); e = N('ShaderNodeEmission'); Kk(rp.outputs[0], e.inputs[0]); o_ = N('ShaderNodeOutputMaterial'); Kk(e.outputs[0], o_.inputs[0]); e.inputs[1].default_value = power
    el = rp.color_ramp.elements; el[0].position, el[1].position = ramp[0][0], ramp[-1][0]; el[0].color, el[1].color = (*lin(ramp[0][1]), 1), (*lin(ramp[-1][1]), 1)
    for ps, h in ramp[1:-1]: k = el.new(ps); k.color = (*lin(h), 1)
    n = Vector(n).normalized(); u_ = Vector((-n.y, n.x, 0)).normalized()*half_w; v_ = n.cross(u_).normalized()*half_h; v_ = -v_ if v_.z < 0 else v_; c = Vector(c); o = mesh_obj(name, [tuple(c-u_-v_), tuple(c+u_-v_), tuple(c+u_+v_), tuple(c-u_+v_)], [(0, 1, 2, 3)], m); uv = o.data.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1]); o.visible_camera = cam_vis; o.visible_diffuse = diffuse; o.visible_shadow = False; return o
card('window', at(-46, 16, 30), 7, 11, T*1+Vector((0, 0, -.4)), [(0, '#FFFFFF'), (1, '#FFFFFF')], 1.3)
card('nose', at(30, -6, 25), 13, 13, -T+Vector((0, 0, -.7)), [(0, '#0B1A5C'), (.42, '#2563EB'), (.56, '#FFFFFF'), (1, '#FFFFFF')], 1.05)
lb = card('leftbox', at(12, 34, 20), 26, 13, -Nn+T*-.3+Vector((0, 0, -.45)), [(0, '#FFFFFF'), (1, '#FFFFFF')], 1.5)
mt = lb.data.materials[0]; N_, K_, M_, rng_, *_r = node_kit(mt); tc_ = N_('ShaderNodeTexCoord'); sx_ = N_('ShaderNodeSeparateXYZ'); K_(tc_.outputs['UV'], sx_.inputs[0]); bars = M_('MULTIPLY', M_('GREATER_THAN', M_('FRACT', M_('MULTIPLY', sx_.outputs[0], 4)), .10), M_('GREATER_THAN', M_('FRACT', M_('MULTIPLY', sx_.outputs[1], 2.4)), .08)); em = next(n for n in mt.node_tree.nodes if n.type == 'EMISSION'); K_(M_('ADD', M_('MULTIPLY', bars, 1.5), .04), em.inputs[1])
cam = camera(lens=100); look(cam, at(6.2, 4.3, 3.0), at(-.62, -.12, .66), roll=-11, fstop=.15, focus=at(.05, 0, .10))
if crop: r = sc.render; r.use_border = True; r.use_crop_to_border = True; r.border_min_x, r.border_max_y, r.border_max_x, r.border_min_y = crop[0], 1-crop[1], crop[2], 1-crop[3]
print('built %.1f s' % (time.time()-t0)); shoot(out+'.exr'); im = FN.load(out+'.exr'); print('peak', [round(float(x), 2) for x in np.percentile(im.max(2), (5, 50, 90, 99))]); FN.save(out+'.jpg', FN.finish2(im, 0, bloom=.06, thr=1.6, halo=.02, grain_amt=.012, vig=.25, ca=.5)); print('total %.1f s' % (time.time()-t0))

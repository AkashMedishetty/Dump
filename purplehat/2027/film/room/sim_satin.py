"""Cloth for r08_dress: a satin sheet lies over solid letters, pulled tight like a vacuum, then somebody whips it away. Writes sim/satin.npz (points per frame, in cm).
python sim_satin.py <out.npz>        one unit here is 10 cm; Blender's own cloth solver"""
import sys, os, math, time; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(H)]
import bpy, numpy as np
from phe3d.core import *
from room.dress_words import words
def main(out, settle_=46, pull=30):
    reset(); sc = bpy.context.scene; sc.render.fps = 24; sc.frame_start, sc.frame_end = 1, settle_+pull; sc.gravity = (0, 0, -98.1*2.6); T0 = time.time(); L_ = words(.1, None)
    fl = rbox('floor', 60, 60, 1, .01, None, loc=(0, 0, -.5)); tg = L_+[fl]
    for o in tg: o.modifiers.new('c', 'COLLISION'); c = o.collision; c.thickness_outer = .02; c.thickness_inner = .1; c.cloth_friction = 1.5; c.damping = .3
    w_, h_, s = 6.4, 9.6, .046; nx, ny = int(w_/s), int(h_/s); X, Y = np.meshgrid(np.linspace(-w_/2, w_/2, nx), np.linspace(-h_/2, h_/2, ny)); g = np.random.default_rng(2); Z = .62+.05*np.sin(X*1.7+Y*.6)+.04*np.sin(Y*2.3-X); q = np.arange(nx*ny).reshape(ny, nx); F = np.stack([q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1]], -1).reshape(-1, 4); o = mesh_obj('satin', np.stack([X, Y, Z], -1).reshape(-1, 3), F, None); vg = o.vertex_groups.new(name='hold'); P = np.stack([X, Y], -1).reshape(-1, 2); d = np.hypot(P[:, 0]-w_/2, P[:, 1]-h_/2); vg.add([int(i) for i in np.nonzero(d < .55)[0]], 1., 'REPLACE')
    m = o.modifiers.new('cloth', 'CLOTH'); s_ = m.settings; s_.quality = 9; s_.mass = .12; s_.air_damping = 1.2; s_.tension_stiffness = s_.compression_stiffness = 22; s_.shear_stiffness = 9; s_.bending_stiffness = .06; s_.tension_damping = s_.compression_damping = 6; s_.bending_damping = .3; s_.vertex_group_mass = 'hold'; s_.pin_stiffness = 1.; k = m.collision_settings; k.collision_quality = 4; k.distance_min = .02; k.use_self_collision = False; m.point_cache.frame_start, m.point_cache.frame_end = 1, settle_+pull
    hk = o.modifiers.new('hook', 'HOOK'); e = bpy.data.objects.new('hook', None); sc.collection.objects.link(e); e.location = (w_/2, h_/2, 0); bpy.context.view_layer.update(); hk.object = e; hk.vertex_group = 'hold'; hk.matrix_inverse = e.matrix_world.inverted(); o.modifiers.move(1, 0)
    for f in range(1, settle_+pull+1):
        a = max(0, min(1, f/14)); u = max(0, (f-settle_)/pull); z = -.58*a*a*(3-2*a); e.location = (w_/2+9.*u**1.5, h_/2+13.*u**1.5, z+9.*u**1.25); e.keyframe_insert('location', frame=f)
    S = []
    for f in range(1, settle_+pull+1):
        sc.frame_set(f); ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = ev.to_mesh(); a = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', a); ev.to_mesh_clear(); S.append(a.reshape(-1, 3)*10)
        if f == settle_: sc.gravity = (0, 0, -98.1)
        if f % 10 == 0: print(f, '%.0f s' % (time.time()-T0), S[-1].min(0).round(1), S[-1].max(0).round(1), flush=True)
    np.savez(out, P=np.array(S[settle_-3:], np.float32), n=np.array([ny, nx]), uv=np.stack([X, Y], -1).reshape(-1, 2).astype(np.float32)*10)
if __name__ == '__main__': main(sys.argv[1])

"""The stage: indigo wool behind every question, electric-blue velvet behind every answer."""
import math, numpy as np, bpy
from mathutils import Vector
from phe3d.core import *
from .props import nz

def drape(name, mat, side, dist, w=14., h=9., z0=-4., pleat=.34, depth=.17, nx=1500, nzv=26, seed=1):
    """Heavy stage cloth on a pipe: full, irregular folds that open slightly toward the floor. side: 'y+','x-','x+','y-'."""
    r = np.random.default_rng(seed); u = np.linspace(-w/2, w/2, nx); warp = np.interp(u, np.linspace(-w/2, w/2, 60), np.cumsum(r.uniform(.55, 1.45, 60))); warp *= w/pleat/warp[-1]
    amp = np.interp(u, np.linspace(-w/2, w/2, 48), r.uniform(.65, 1.25, 48)); V = []
    for j in range(nzv+1):
        t = j/nzv; z = z0+h*(1-t); ph = 2*np.pi*warp+.5*np.sin(1.3*z+u*.8)*t; s = np.sin(ph); f = np.sign(s)*np.abs(s)**.72*.85+.22*np.sin(2*ph+.7)+.10*np.sin(3.1*ph+z*.7)
        d = depth*amp*(.82+.28*t)*f; uu = u+.05*np.cos(ph)*amp*(.7+.3*t)
        if side == 'y+': P = np.stack([uu, dist+d, np.full_like(u, z)], 1)
        elif side == 'y-': P = np.stack([-uu, -dist-d, np.full_like(u, z)], 1)
        elif side == 'x-': P = np.stack([-dist-d, uu, np.full_like(u, z)], 1)
        else: P = np.stack([dist+d, -uu, np.full_like(u, z)], 1)
        V += list(P)
    F = [(j*nx+i, j*nx+i+1, (j+1)*nx+i+1, (j+1)*nx+i) for j in range(nzv) for i in range(nx-1)]
    return mesh_obj(name, V, F, mat)

def velvet(name, hex_, tint, sheen=.9, rough=.85, nap=.35):
    """Stage velvet: dark face-on, alive at the edges of each fold, with brushed patches in the pile."""
    m = principled(name, hex_, rough=rough, sheen=sheen, sheen_tint=tint, spec=.15); nt, N, K, b = nz(m)
    if m.get('done'): return m
    tc = N('ShaderNodeTexCoord'); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.1; n.inputs['Detail'].default_value = 8; n.inputs['Roughness'].default_value = .62; K(tc.outputs['Object'], n.inputs['Vector'])
    mr = N('ShaderNodeMapRange'); mr.inputs[1].default_value = .3; mr.inputs[2].default_value = .7; mr.inputs[3].default_value = sheen*(1-nap); mr.inputs[4].default_value = sheen; K(n.outputs[0], mr.inputs[0]); K(mr.outputs[0], b.inputs['Sheen Weight'])
    f = N('ShaderNodeTexNoise'); f.inputs['Scale'].default_value = 420; f.inputs['Detail'].default_value = 2; K(tc.outputs['Object'], f.inputs['Vector']); bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = .25; bp.inputs['Distance'].default_value = .002; K(f.outputs[0], bp.inputs['Height']); K(bp.outputs[0], b.inputs['Normal'])
    m['done'] = 1; return m

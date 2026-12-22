"""The stage: indigo wool behind every question, electric-blue velvet behind every answer."""
import math, numpy as np, bpy
from mathutils import Vector
from phe3d.core import *
from .props import nz, only_through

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

def panel(name, c, half_w, half_h, n, hex_, power, only=True):
    """A flat glowing card facing along n."""
    n = Vector(n).normalized(); u = Vector((-n.y, n.x, 0)).normalized()*half_w; v = Vector((0, 0, half_h)); c = Vector(c); o = mesh_obj(name, [tuple(c-u-v), tuple(c+u-v), tuple(c+u+v), tuple(c-u+v)], [(0, 1, 2, 3)], emission(name, hex_, power)); return only_through(o) if only else o

def rope(name, x, y, z0, z1, r, mat, lean=0., strands=3, pitch=None, seg=10):
    """Three-strand fly rope: real twisted strands, so it catches light like rope even when it is a blur."""
    pitch = pitch or r*7; n = int((z1-z0)/pitch*10); V = []; F = []
    for s_ in range(strands):
        b = len(V)
        for i in range(n+1):
            t = i/n; z = z0+(z1-z0)*t; a = 2*math.pi*((z-z0)/pitch+s_/strands); cx = x+lean*(z-z0)+r*.54*math.cos(a); cy = y+r*.54*math.sin(a)
            for k in range(seg): q = 2*math.pi*k/seg; V.append((cx+r*.56*math.cos(q), cy+r*.56*math.sin(q), z))
        F += [(b+i*seg+k, b+i*seg+(k+1) % seg, b+(i+1)*seg+(k+1) % seg, b+(i+1)*seg+k) for i in range(n) for k in range(seg)]
    return mesh_obj(name, V, F, mat)

def flight_case(name, w, d, h, loc, rot, M):
    """Black laminate, aluminium edges, ball corners, a recessed butterfly latch and a handle."""
    g = empty(name, loc); g.rotation_euler = rot; rbox(name+'b', w, d, h, .006, M['case'], loc=(0, 0, h/2), parent=g); t = .030; e = .0016
    for sx in (-1, 1):
        for sy in (-1, 1): rbox(name+'v', t, t, h, .004, M['alu'], loc=(sx*(w/2-t/2+e), sy*(d/2-t/2+e), h/2), parent=g)
        for sz in (0, 1): rbox(name+'y', t, d, t, .004, M['alu'], loc=(sx*(w/2-t/2+e), 0, t/2+sz*(h-t)+(e if sz else -e)), parent=g)
    for sy in (-1, 1):
        for sz in (0, 1): rbox(name+'x', w, t, t, .004, M['alu'], loc=(0, sy*(d/2-t/2+e), t/2+sz*(h-t)+(e if sz else -e)), parent=g)
        rbox(name+'lid', w, .012, .022, .003, M['alu'], loc=(0, sy*(d/2+.001), h*.68), parent=g)
        for sx in (-.28, .28): rbox(name+'latch', .105, .010, .105, .006, M['alu2'], loc=(sx*w, sy*(d/2+.003), h*.68), parent=g); rbox(name+'wing', .052, .014, .018, .004, M['alu'], loc=(sx*w, sy*(d/2+.009), h*.68), parent=g)
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (0, 1): ball(name+'c', .031, M['alu'], (sx*(w/2-.014), sy*(d/2-.014), .014+sz*(h-.028)), 32, parent=g)
    return g

def ladder(name, loc, rot, w, h, M, step=.28):
    g = empty(name, loc); g.rotation_euler = rot
    for s_ in (-1, 1): rbox(name+'r', .026, .062, h, .006, M['alu'], loc=(s_*w/2, 0, h/2), parent=g)
    for i in range(int(h/step)): rbox(name+'s', w, .034, .030, .008, M['alu'], loc=(0, 0, .22+i*step), parent=g)
    return g

def wings(M, seed=5):
    """What stands behind every question: the working side of a theatre, dark, side-lit, out of focus. Nothing bright behind the hook."""
    r = np.random.default_rng(seed); X = [-.70, -.615, -.545, -.43, .43, .52]
    for i, x in enumerate(X): rope(f'line{i}', x+r.uniform(-.012, .012), 2.05+r.uniform(-.25, .35), -3.2, 3.5, r.uniform(.0085, .012), M['rope'], lean=r.uniform(-.006, .006))
    flight_case('fc1', 1.05, .62, .78, (-.98, 2.35, -1.62), (0, 0, .24), M); flight_case('fc2', .74, .55, .42, (-1.06, 2.40, -.84), (0, 0, -.10), M); ladder('lad', (-.36, 2.72, -3.2), (.10, .035, .05), .42, 5.4, M)

"""The Send button swallows the room. Everything in it is one cloth that is drawn into one point: what is near goes first (the telephone, the blanket), the door, the window and the sky behind it last. It is the room itself that moves, not its picture, so the light stays on it and its folds are real.
Seen from the lens, a thing that stands r beside the button is at (r^p - S^p)^(1/p) once S has been swallowed, has turned on the way, and has come as near as the button is. The farther away it is, the later S begins to grow for it."""
import math, numpy as np, bpy
from ten.nextroom import moves as M
from ten.nextroom.lights import ramp, smooth
from mathutils import Matrix
T0, SPIN, PW, LATE = 32.5, .62, 1.28, 3.2
def size(t, g=0.): return 1.15*(np.exp((.375-.055*g)*np.maximum(t-T0-LATE*g, 0))-1)          # g: how far away, 0 (the telephone) to about 1.95 (the walls), which take more time
_l, _a, _m = M.bed(42.); ZB = float(np.linalg.norm(_l-M.BTN)); N = (_l-M.BTN)/ZB; E1 = np.cross((0, 0, 1.), N); E1 /= np.linalg.norm(E1); E2 = np.cross(N, E1)
def pull(P, t):
    """Where the points P of the room are at frame t, and which of them are gone."""
    if t <= T0: return P.copy(), np.zeros(len(P), bool)
    v = P-_l; z = -(v@N); x, y = v@E1, v@E2; zc = np.maximum(z, 2.5); r = np.hypot(x, y)/zc*ZB+1e-5; k = np.clip((z-1)/8, 0, 1); k = k*k*(3-2*k); s = np.minimum(size(t, np.log1p(np.clip(z-ZB-4, 0, 6*ZB)/ZB))*k, r); q = np.maximum(r**PW-s**PW, 0)**(1/PW); f = q/r; c = np.clip(1-f, 0, 1); ph = SPIN*np.log((r+.03*s)/(q+.03*s+1e-4)); th = np.arctan2(y, x); lr = np.log(r); Z = ZB+(z-ZB)*f**1.15
    fold = np.sin(8*th+2.0*np.sin(2*th+.7)+1.1*lr)+.60*np.sin(17*th+1.3*np.sin(3*th)-1.7*lr+1); Z = Z-.085*q*c**1.3*fold*Z/ZB; X, Y = (x*np.cos(ph)-y*np.sin(ph))/zc*f*Z, (x*np.sin(ph)+y*np.cos(ph))/zc*f*Z; O = _l+X[:, None]*E1+Y[:, None]*E2-Z[:, None]*N; O[z <= 2.5] = P[z <= 2.5]; return O, (s >= r) & (z > 2.5)
def fine(V, F, UV, W, k=.036, lo=.10, rounds=9):
    """Triangles, split until none of their edges is longer than k times its distance from the button."""
    R = W[:3, :3]; o = W[:3, 3]; V = np.asarray(V, float); F = np.asarray(F, int)
    for _ in range(rounds):
        P = V@R.T+o; E = np.sort(np.stack([F, np.roll(F, -1, 1)], -1).reshape(-1, 2), 1); U, inv = np.unique(E, axis=0, return_inverse=True); inv = inv.reshape(-1, 3); a, b = P[U[:, 0]], P[U[:, 1]]; l = np.linalg.norm(a-b, axis=1); m_ = (a+b)/2-_l; z = np.maximum(-(m_@N), 3.); r_ = np.hypot(m_@E1, m_@E2)/z*ZB; d = np.linalg.norm(m_+_l-M.BTN, axis=1); cut = l > np.maximum(lo, k*np.maximum(d-l*.5, .3*d)*np.clip(r_/42., 1, 4)**1.4)                  # coarser where the lens does not look
        if not cut.any() or len(F) > 420000: break
        idx = np.full(len(U), -1); idx[cut] = len(V)+np.arange(cut.sum()); V = np.vstack([V, (V[U[cut, 0]]+V[U[cut, 1]])/2]); UV = None if UV is None else np.vstack([UV, (UV[U[cut, 0]]+UV[U[cut, 1]])/2]); m = idx[inv]; n = (m >= 0).sum(1); G = [F[n == 0]]
        for r_ in range(3):                                                                  # turn every triangle so that its cut edges come first
            f, e = np.roll(F, -r_, 1), np.roll(m, -r_, 1); s = (n == 1) & (e[:, 0] >= 0); A, B, C = f[s].T; x = e[s, 0]; G += [np.stack([A, x, C], 1), np.stack([x, B, C], 1)]; s = (n == 2) & (e[:, 0] >= 0) & (e[:, 1] >= 0); A, B, C = f[s].T; x, y = e[s, 0], e[s, 1]; G += [np.stack([x, B, y], 1), np.stack([A, x, y], 1), np.stack([A, y, C], 1)]
        s = n == 3; A, B, C = F[s].T; x, y, z = m[s].T; G += [np.stack([A, x, z], 1), np.stack([x, B, y], 1), np.stack([z, y, C], 1), np.stack([x, y, z], 1)]; F = np.vstack(G)
    return V, F, UV
def seen(P): v = P-_l; z = np.maximum(-(v@N), 3.); return (v@E1)/z*ZB, (v@E2)/z*ZB, -(v@N)
def sheet(a=1.55, b=1.28, c_=1.34):
    """How much of the room is drawn in: a little more than the picture shows (in cm beside the button, at its distance). What is left behind its edge is nothing."""
    f = _m/36.; c = _a-_l; z = -(c@N); X, Y = (c@E1)/z*ZB, (c@E2)/z*ZB; hh = .5/f*ZB; hw = hh*9/16; return X-hw*a, X+hw*a, Y-hh*b, Y+hh*c_
class Room:
    """Every mesh of the room, made of small triangles. at(f) puts all of it where it is at frame f and leaves away what is gone."""
    def __init__(self, FR, t_of, skip=()):
        self.t, self.things, mats, sc = t_of, [], set(), bpy.context.scene; O = [q for q in bpy.data.objects if q.type == 'MESH' and not q.hide_render and not any(q.name.startswith(s) for s in skip)]; WS = {o.name: {} for o in O}
        for f in FR: sc.frame_set(f); [WS[o.name].__setitem__(f, np.array(o.matrix_world)) for o in O]
        for o in O:
            me = o.data; W = WS[o.name][FR[len(FR)//2]]; me.calc_loop_triangles(); nt = len(me.loop_triangles)
            if nt == 0: continue
            L = np.empty(nt*3, int); me.loop_triangles.foreach_get('loops', L); lv = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', lv); pi = np.empty(nt, int); me.loop_triangles.foreach_get('polygon_index', pi); sm = np.empty(len(me.polygons), bool); me.polygons.foreach_get('use_smooth', sm); co = np.empty(len(me.vertices)*3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); F = lv[L].reshape(-1, 3); uv = None
            if me.uv_layers: u = np.empty(len(me.loops)*2); me.uv_layers[0].data.foreach_get('uv', u); u = u.reshape(-1, 2); uv = np.zeros((len(co), 2)); uv[lv] = u
            if not sm.all():                                                                 # flat faces: each its own piece, so that it can bend without losing its edge
                key = pi[:, None]*len(co)+F; U, inv = np.unique(key, return_inverse=True); F = inv.reshape(-1, 3); v0 = U % len(co); co = co[v0]; uv = None if uv is None else uv[v0]
            c_ = co@W[:3, :3].T+W[:3, 3]
            if ((_l-c_)@N).max() < -8: o.hide_render = True; continue                         # behind you
            if not sm.any() and len(me.polygons) >= 6: a, b, c = c_[F[:, 0]], c_[F[:, 1]], c_[F[:, 2]]; F = F[(np.cross(b-a, c-a)*(_l-a)).sum(1) > 0]      # of a box only the sides one can see
            if not len(F): o.hide_render = True; continue
            if min(z_.min() for z_ in [seen(c_)[2]]) > 90 and len(co) < 4000:                 # what one never saw does not come in at the end either
                X, Y, z = seen(np.vstack([c_[F].mean(1), c_])); X0, X9, Y0, Y9 = sheet(1.10, 1.10, 1.10); B_ = (X.min() < X9) & (X.max() > X0) & (Y.min() < Y9) & (Y.max() > Y0)
                if not B_: o.hide_render = True; continue
            V, G, uv = fine(co, F, uv, W); mats |= {m for m in me.materials if m}; o.parent = None; o.animation_data_clear(); o.matrix_world = Matrix(); still = all(np.abs(q-W).max() < 1e-6 for q in WS[o.name].values()); cut = None
            if still: Q = V@W[:3, :3].T+W[:3, 3]; Q0 = Q.copy(); X, Y, z = seen(Q); x0, x1, y0, y1 = sheet(); X1, Y1 = np.clip(X, x0, x1), np.clip(Y, y0, y1); off = (X1 != X) | (Y1 != Y); Q[off] += (((X1-X)*np.maximum(z, 3.)/ZB)[:, None]*E1+((Y1-Y)*np.maximum(z, 3.)/ZB)[:, None]*E2)[off]; cut = (off[G].all(1), Q.astype(np.float32), z[G].min(1) < 90, np.where((z < 90)[:, None], Q, Q0).astype(np.float32))
            self.things.append((o, V.astype(np.float32), G.astype(np.int32), uv, WS[o.name], list(me.materials), cut))
        for m in mats:                                                                       # the grain of the wood must travel with the wood
            nt = m.node_tree; a = None
            for l in [l for l in nt.links if l.from_node.type == 'TEX_COORD' and l.from_socket.name in ('Object', 'Generated')]:
                if a is None: a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'rest'
                s = l.to_socket; nt.links.remove(l); nt.links.new(a.outputs['Vector'], s)
        print('the room: %d triangles' % sum(len(q[2]) for q in self.things), flush=True)
    def at(self, f):
        t = self.t(f); n_all = 0
        for o, V, F, uv, W, mats, cut in self.things:
            w = (lambda g: cut[1 if t >= 41 else 3]) if cut else (lambda g: V@W[g][:3, :3].T+W[g][:3, 3]); P, gone = pull(w(f), t); P0, g0 = pull((w(f)*3+w(f-1))/4, t-.25); P1, _ = pull((w(f)*3+w(f+1))/4, t+.25); keep = ~(g0[F].all(1)); keep &= True if not cut else ~cut[0] if t >= 41 else ~(cut[0] & cut[2]); G = F[keep]; used = np.zeros(len(V), bool); used[G.reshape(-1)] = True; old = o.data
            if not len(G): o.hide_render = True; continue
            new = np.cumsum(used)-1; G = new[G]; m = bpy.data.meshes.new('in'); m.vertices.add(int(used.sum())); m.vertices.foreach_set('co', P[used].astype(np.float32).ravel()); m.loops.add(G.size); m.loops.foreach_set('vertex_index', G.astype(np.int32).ravel()); m.polygons.add(len(G)); m.polygons.foreach_set('loop_start', np.arange(0, G.size, 3, dtype=np.int32)); m.polygons.foreach_set('use_smooth', np.ones(len(G), bool)); [m.materials.append(q) for q in mats]
            if uv is not None: m.uv_layers.new(name='uv').data.foreach_set('uv', uv[used][G.ravel()].astype(np.float32).ravel())
            m.attributes.new('rest', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', V[used].astype(np.float32).ravel()); m.attributes.new('velocity', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', ((P1-P0)[used]*2*24).astype(np.float32).ravel()); m.update(calc_edges=True); o.data = m; n_all += len(G)
            if old.users == 0: bpy.data.meshes.remove(old)
        bpy.context.view_layer.update(); return n_all

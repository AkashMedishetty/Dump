"""The parts of "Handed back.": what stands in the hall after a party, and how each thing leaves. 1 unit = 1 cm. The hall, truss, lamps, tiles, chairs and cases come from "All set."."""
from ten.allset.things import *
from ten.handled.things import vtube, glass
def obj(me, FR, fn, parent=None, name='o'):
    """An instance of a mesh that follows fn(f) -> matrix, or None while it is not there. Not built at all if it is never seen in these frames."""
    M = [fn(f) for f in FR]
    if all(m is None for m in M): return None
    o = link(bpy.data.objects.new(name, me), parent); last = next(m for m in M if m is not None); L_ = []
    for m in M: last = m if m is not None else last; L_.append(last)
    bake(o, FR, L_, None if all(m is not None for m in M) else [m is not None for m in M]); return o
def T3(x, y, z): return Matrix.Translation((x, y, z))
def Rz(a): return Matrix.Rotation(math.radians(a), 4, 'Z')
def Rx(a): return Matrix.Rotation(math.radians(a), 4, 'X')
def Ry(a): return Matrix.Rotation(math.radians(a), 4, 'Y')
def go(t, t0, v=26., acc=16.):
    """How far something has rolled t0 after it was let go: it gathers speed over acc frames, then keeps v cm a frame."""
    d = max(0., t-t0); return v*d*d/(2*acc) if d < acc else v*(d-acc/2)
def cloth_mesh(R=86., h=75.):
    """The white cloth of a round table, to the floor, in folds."""
    cl = principled('b-cloth', '#F7F8FB', rough=.85, spec=.15, sheen=.3); n, m = 240, 12; a = np.linspace(0, 2*math.pi, n+1)[:-1]; V = [(0, 0, h)]; prof = [(R*.6, h, 0), (R*.95, h, 0), (R*.995, h-.6, 0), (R+.4, h-3, .15)]+[(R+1+7*u, h-3-(h-3.8)*u, .15+u*.95) for u in np.linspace(.1, 1, m)]
    for r, z, k in prof: w = r+k*3.6*np.sin(a*24+.8*np.sin(a*5))+k*1.4*np.sin(a*11+1); V += list(zip(w*np.cos(a), w*np.sin(a), np.full(n, z)))
    return link_out(mesh_obj('cloth', V, [(0, 1+i, 1+(i+1) % n) for i in range(n)]+[(1+j*n+i, 1+(j+1)*n+i, 1+(j+1)*n+(i+1) % n, 1+j*n+(i+1) % n) for j in range(len(prof)-1) for i in range(n)], cl, True))
def dress_mesh(h=75.):
    """What stands on it: a lamp and glasses."""
    br, gl, em = brass(), principled('b-glass', '#DCE6F5', rough=.05, spec=.8, metal=.6), nolight(emission('b-lamp', '#FFC670', 5.)); P = [(*tube_part((0, 0, h), (0, 0, h+1.2), 7, 32), 0), (*tube_part((0, 0, h+1.2), (0, 0, h+1.21), 7, 32, .1), 0), (*tube_part((0, 0, h+1), (0, 0, h+24), .8, 14), 0), (*ball_part((0, 0, h+30), 8.5, (1, 1, 1), 16, 24), 2)]
    for i in range(8): q = 2*math.pi*(i+.3)/8; c = ((50+9*hash1(i, 2))*math.cos(q), (50+9*hash1(i, 2))*math.sin(q)); P += [(*tube_part((*c, h), (*c, h+.6), 3.2, 16), 1), (*tube_part((*c, h), (*c, h+9), .4, 8), 1), (*tube_part((*c, h+9), (*c, h+18), 2.2, 16, 3.6), 1)]
    return link_out(merged('dress', P, [br, gl, em]))
def top_mesh(R=86.):
    """The table under the cloth: a round walnut top with an aluminium rim, lying around the origin, its legs folded against it."""
    wd = walnut('b-top', '#8A5530', '#4A2814', 0); al = alu('a-edge', '#D3D8E2', .28, 0, .4); a = np.linspace(0, 2*math.pi, 97)[:-1]; n = 96; ring_ = lambda r, z: [(r*math.cos(q), r*math.sin(q), z) for q in a]
    V = ring_(R-1, 1.6)+ring_(R-1, -1.6)+ring_(R-1, 1.9)+ring_(R, 1.5)+ring_(R, -1.5)+ring_(R-1, -1.9); F = [tuple(range(n)), tuple(range(2*n-1, n-1, -1))]+[(k*n+i, (k+1)*n+i, (k+1)*n+(i+1) % n, k*n+(i+1) % n) for k in (2, 3, 4) for i in range(n)]; o = mesh_obj('top', V, F, [wd, al], False); o.data.polygons.foreach_set('material_index', [0, 0]+[1]*(3*n)); st = chrome(); q = [(*tube_part((-40, s*34, -4.5), (40, s*34, -4.5), 1.6, 14), 0) for s in (-1, 1)]+[(*tube_part((s*38, -34, -4.5), (s*38, 34, -4.5), 1.4, 14), 0) for s in (-1, 1)]; m = merged('legs', q, [st]); return o.data, m.data, (bpy.data.objects.remove(o), bpy.data.objects.remove(m))
def legs_mesh(h=75.):
    st = chrome(); P = []
    for sx in (-1, 1):
        for sy in (-1, 1): P.append((*tube_part((sx*38, sy*34, h-3), (sx*52, sy*44, .5), 1.6, 14), 0))
    return link_out(merged('legs', P, [st]))
def streamer(P, r, turns, w, mat, name='streamer', n=260, phase=0., lay=False):
    """A paper streamer that curls round its own path P."""
    P = np.asarray(P, float); u = np.linspace(0, 1, n); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; d /= d[-1]; C = np.stack([np.interp(u, d, P[:, i]) for i in range(3)], 1); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; up = np.array([0, 0, 1.]) if abs(T[:, 2]).mean() < .8 else np.array([0, 1., 0]); A_ = np.cross(T, up); A_ /= np.maximum(np.linalg.norm(A_, axis=1), 1e-6)[:, None]; B_ = np.cross(A_, T); th = 2*math.pi*turns*u+phase; O = np.cos(th)[:, None]*A_+np.sin(th)[:, None]*B_; X = C+r*O; V = np.vstack([X-T*w/2, X+T*w/2]); o = mesh_obj(name, V, [(i, i+1, n+i+1, n+i) for i in range(n-1)], mat, True); return o
def coupe():
    """A champagne glass of real glass, 17 cm, a last sip in it."""
    g = principled('b-crystal', '#FFFFFF', rough=.0, trans=1., ior=1.45, spec=.5); wn = principled('b-wine', '#F2C35A', rough=.02, trans=.4, ior=1.33, spec=.5, emit=.35); a = lathe('glass', [(0, 0), (3.3, 0), (3.4, .15), (3.2, .3), (.8, .8), (.38, 1.6), (.34, 9.), (.6, 9.8), (2.6, 11.4), (3.5, 13.6), (3.55, 17.), (3.42, 17.05), (3.36, 13.7), (2.5, 11.6), (.4, 10.2), (0, 10.1)], g, 64); b = lathe('wine', [(0, 10.15), (.4, 10.25), (2.45, 11.62), (2.9, 12.4), (0, 12.4)], wn, 48); r = (a.data, b.data); bpy.data.objects.remove(a); bpy.data.objects.remove(b); return r
def napkin_shapes(FR, edge, land, t0, t1):
    """A linen napkin: it hangs over the table's edge, slips, sails down like a leaf, and lies. edge: the point where it hangs; land: the middle of where it lies. Returns the points for every frame."""
    n = 34; S = 40.; u, v = np.meshgrid(np.linspace(-.5, .5, n), np.linspace(-.5, .5, n), indexing='ij'); g = np.random.default_rng(3); W = sum(a*np.sin(kx*u+ky*v+p) for a, kx, ky, p in [(1/(1+i*.4), *g.normal(0, 7+i*1.6, 2), g.uniform(0, 6.3)) for i in range(9)]); W /= np.abs(W).max(); out = []
    s = v*S; hang = np.stack([u*S*(1-.18*np.clip(-v, 0, 1)*2)+1.6*np.sin(u*22)*np.clip(-v, 0, .5), np.where(s > 0, s, -1.5*np.sin(np.clip(-s/2.4, 0, math.pi/2))-.6*np.sin(u*22+1)*np.clip(-v, 0, .5)*3), np.where(s > 0, .7+.5*np.abs(W), -np.maximum(-s-2.2, 0)*1.+.4)], -1)
    lie = np.stack([u*S*.94+1.3*W, v*S*.90+1.2*np.roll(W, 5, 0), .5+2.3*np.abs(W)**.8+3.6*np.exp(-((u-.18)/.10)**2-((v+.05)/.35)**2)], -1)
    for f in FR:
        t = f if f < 540 else f-600; q = clamp((t-t0)/(t1-t0)); slip = in2(clamp((t-(t0-14))/14.)); fall = q; X = hang+[0, -9*slip, -2.5*slip*0]
        if q <= 0: P = X+np.array(edge); P[..., 1] += 0
        else:
            ph = q*2*math.pi*1.25; cup = 5.*math.cos(ph)*np.sin(math.pi*min(1, q*1.05)); fly = np.stack([u*S*.96, v*S*.96, cup*(4*u*u-.3)+2.2*np.sin(6*v+ph*1.4+4*u)], -1); a = math.radians(30*math.sin(ph)*(1-q)); b = math.radians(-70*(1-smooth(q*2.2))+13*math.cos(ph)*(1-q)); ca, sa, cb, sb = math.cos(a), math.sin(a), math.cos(b), math.sin(b); fly = fly @ np.array([[ca, 0, -sa], [0, 1, 0], [sa, 0, ca]]) @ np.array([[1, 0, 0], [0, cb, sb], [0, -sb, cb]]); c = np.array(edge)*(1-smooth(q))+np.array(land)*smooth(q); c = np.array([c[0]+17*math.sin(ph)*(1-q), c[1], edge[2]-6+(land[2]-edge[2]+6)*(q**1.35)]); k = smooth(ramp(q, .80, 1.)); k0 = smooth(ramp(q, 0, .16)); P = ((X+np.array(edge))*(1-k0)+(fly+c)*k0)*(1-k)+(lie+np.array(land))*k; P[..., 2] = np.maximum(P[..., 2], land[2]+.35)
        out.append(P.reshape(-1, 3))
    F = [(i*n+j, (i+1)*n+j, (i+1)*n+j+1, i*n+j+1) for i in range(n-1) for j in range(n-1)]; return out, F
def carpet(FR, x, w, y0, y1, front, mat):
    """A runner from y0 (far) to y1 (near). front(f): where the roll stands; everything beyond it is wound up. Returns the object."""
    T_, core = 1.0, 5.; ns = 200; nw = 12; wd = np.linspace(-w/2, w/2, nw)
    def shape(yf):
        done = max(0., y0-yf); r0 = math.sqrt(core**2+T_*done/math.pi) if done > 1 else 0.; flat = np.linspace(y1, yf, 60); P = [np.stack([flat, np.full(60, T_)], 1)]
        if r0: turns = min((r0-core)/T_, 40.)*1.; th = np.linspace(0, 2*math.pi*max(turns, .05), ns-60); r = r0-T_*th/(2*math.pi)-T_*.5; P.append(np.stack([yf-r*np.sin(th)*-1, r0-r*np.cos(th)+T_*.5], 1))
        else: P.append(np.repeat([[yf, T_]], ns-60, 0))
        Q = np.vstack(P); return np.stack([np.repeat(wd[None], ns, 0)+x, np.repeat(Q[:, :1], nw, 1), np.repeat(Q[:, 1:], nw, 1)], -1).reshape(-1, 3)
    S = [shape(front(f)) for f in FR]; o = mesh_obj('carpet', S[0], [(i*nw+j, (i+1)*nw+j, (i+1)*nw+j+1, i*nw+j+1) for i in range(ns-1) for j in range(nw-1)], mat, True); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = T_*.85; m.offset = 0; shape_anim(o, FR, S); return o
def mark_loops(W):
    """The outlines of the mark as closed loops, W wide, its middle at 0."""
    out = []
    for V, F, kind in flat_mark(W, 0, 0):
        E_ = {}
        for f in F:
            for a, b in zip(f, f[1:]+f[:1]): E_[a, b] = 1
        nx = {a: b for a, b in E_ if (b, a) not in E_}
        while nx:
            a0, b = nx.popitem(); L_ = [a0]
            while b != a0: L_.append(b); b = nx.pop(b)
            out.append(np.array([V[i][:2] for i in L_]))
    return out

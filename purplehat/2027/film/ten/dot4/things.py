"""Vessels, blue drops, the crowns they throw up, and the waves in every vessel (a wave equation, solved over two loops so that the end runs into the beginning)."""
from ten.kit import *
from ten.dot4.score import *
import numba, hashlib
G_ = 980.; SHUT = .22
_g = np.random.default_rng(11)
SPOT = {k: (float(_g.uniform(-.22, .22)), float(_g.uniform(-.22, .22))) for k in range(len(HIT))}
def level(i): return VESSELS[i][2]*(.62 if VESSELS[i][0] in ('bowl', 'katori') else .70)
def profile(kind, R, h):
    """Outer wall from the foot up, rolled lip, inner wall down."""
    if kind in ('bowl', 'katori'): a = np.linspace(0, 1, 22); r = R*(.40+.60*np.sin(a*math.pi/2)**.8); z = h*(1-np.cos(a*math.pi/2))**.9; out = [(0, .25), (R*.36, .25), (R*.38, 0), (R*.40, 0)]+list(zip(r, z))[1:]
    elif kind == 'pot': out = [(0, .2), (R*.86, .1), (R*.94, .5), (R*.985, 1.4), (R, 3.), (R, h-1.1), (R*.99, h-.7), (R*1.02, h-.25), (R*1.10, h)]
    elif kind == 'tumbler': out = [(0, .5), (R*.70, .5), (R*.72, 0), (R*.76, .1), (R*.80, h*.18), (R*.95, h*.85), (R*.985, h)]
    elif kind == 'bucket': out = [(0, .8), (R*.70, .8), (R*.71, 0), (R*.745, 0), (R*.745, .9), (R*.79, h*.2), (R*.875, h*.55), (R*.885, h*.56), (R*.885, h*.58), (R*.88, h*.59), (R*.985, h-.4), (R*1.01, h-.2)]
    else: a = np.linspace(0, 1, 26); r = R*np.interp(a, (0, .05, .2, .42, .62, .78, .86, .94, 1), (.55, .62, 1.12, 1.32, 1.15, .78, .72, .86, 1.0)); out = [(0, .2)]+list(zip(r, a*h))
    x, z = out[-1]; lip = [(x+.28*math.cos(t), z+.28*math.sin(t)) for t in np.linspace(-.6, math.pi+.3, 9)]; inn = [(max(p-.28, 0) if p else 0, q+(.3 if p < R*.7 and q < 1.2 else .02)) for p, q in out[::-1]]; return out+lip+inn
def radius_at(i, z):
    k, R, h = VESSELS[i][:3]; P = [(r, q) for r, q in profile(k, R, h)]; m = len(P)//2; o = [p for p in P[:m] if p[0] > R*.3]; o.sort(key=lambda p: p[1]); return float(np.interp(z, [p[1] for p in o], [p[0] for p in o]))-.26
# ------------------------------------------------------------------ waves
NG, NR, NS = 90, 34, 80
@numba.njit(cache=True)
def _wave(ev, R, frames, sub, c, damp, n):
    dx = 2.2*R/n; dt = 1/24./sub; k = (c*dt/dx)**2; u = np.zeros((n, n), np.float32); p = np.zeros((n, n), np.float32); out = np.zeros((frames, n, n), np.float32); d = math.exp(-damp*dt); m = np.zeros((n, n), np.uint8)
    for i in range(n):
        for j in range(n): m[i, j] = ((i-n/2+.5)*dx)**2+((j-n/2+.5)*dx)**2 < R*R
    e = 0
    for s in range(2*frames*sub):
        t = s/sub
        while e < len(ev) and ev[e, 0] <= t:
            for i in range(n):
                for j in range(n):
                    if m[i, j]:
                        q = (((i-n/2+.5)*dx-ev[e, 1])**2+((j-n/2+.5)*dx-ev[e, 2])**2)/(ev[e, 3]*ev[e, 3]); w = ev[e, 4]*(1-q)*math.exp(-q)
                        u[i, j] -= w; p[i, j] -= w
            e += 1
        q = np.zeros((n, n), np.float32)
        for i in range(1, n-1):
            for j in range(1, n-1):
                if m[i, j]:
                    a = u[i, j]; l = 0.
                    if m[i+1, j]: l += u[i+1, j]-a
                    if m[i-1, j]: l += u[i-1, j]-a
                    if m[i, j+1]: l += u[i, j+1]-a
                    if m[i, j-1]: l += u[i, j-1]-a
                    q[i, j] = a+(a-p[i, j])*d+k*l
        p, u = u, q
        if s % sub == sub-1 and s//sub+1 >= frames and s//sub+1 < 2*frames: out[s//sub+1-frames] = u
    out[0] = out[0] if frames < 2 else out[0]
    return out
def polar_grid(R): r = R*np.linspace(0, 1, NR+1)[1:]; a = 2*math.pi*np.arange(NS)/NS; V = np.vstack([[0, 0]]+[np.stack([q*np.cos(a), q*np.sin(a)], 1) for q in r]); F = [(0, 1+i, 1+(i+1) % NS) for i in range(NS)]+[(1+k*NS+i, 1+(k+1)*NS+i, 1+(k+1)*NS+(i+1) % NS, 1+k*NS+(i+1) % NS) for k in range(NR-1) for i in range(NS)]; return V, F
def waves():
    """Heights of the liquid in every vessel for every frame of the loop, from a file once they are solved."""
    key = hashlib.md5((repr(VESSELS)+repr(HIT)+repr(SPOT)+'v7').encode()).hexdigest()[:10]; p = '/opt/phe/cache/monsoon-%s.npz' % key
    if os.path.exists(p): Z = np.load(p); return {int(k): Z[k] for k in Z.files}
    from scipy.ndimage import map_coordinates
    D = {}
    for i, (kind, R, h, *_) in enumerate(VESSELS):
        if kind in ('tin', 'dayan', 'bayan'): continue
        Rw = radius_at(i, level(i)); E = sorted((f+END*k, SPOT[j][0]*Rw, SPOT[j][1]*Rw, a*.95, a*.62) for j, (f, v, a) in enumerate(HIT) if v == i for k in (0, 1)); U = _wave(np.array(E, float), Rw, END, 26, 42.+1.2*Rw if Rw > 6 else 36., 2.1, NG); V, _ = polar_grid(Rw*.985); dx = 2.2*Rw/NG; q = (V/dx+NG/2-.5).T; D[i] = np.stack([map_coordinates(U[f], q, order=1) for f in range(END)]).astype(np.float32)
    t = p+'.%d.npz' % os.getpid(); np.savez(t, **{str(k): v for k, v in D.items()}); os.replace(t, p); return D
# ------------------------------------------------------------------ a drop and its crown
VH = 430.                                                                                 # cm/s when it lands
def fall(t):
    """Height above the surface t frames before the hit."""
    s = t/24.; return VH*s-.5*G_*s*s
def ring_mesh(P):
    """A closed ring: P (sections, points round the section, 3)."""
    m, n, _ = P.shape; return P.reshape(-1, 3), [(i*n+j, ((i+1) % m)*n+j, ((i+1) % m)*n+(j+1) % n, i*n+(j+1) % n) for i in range(m) for j in range(n)]
NF, NP = 220, 30
def crown(t, a, seed, hard=False):
    """The wall of liquid t frames after the hit: it runs out, rises on its own ballistic path, frays into fingers, and falls."""
    g = np.random.default_rng(seed); n = int(g.integers(12, 16)); ph = 2*math.pi*np.arange(NF)/NF; w = ph+.10*np.sin(2*ph+seed)+.06*np.sin(5*ph+2*seed); amp = 1+.24*np.interp(ph, np.linspace(0, 2*math.pi, 9), (lambda q: np.r_[q, q[:1]])(g.normal(0, 1, 8)))
    T = 8.6 if not hard else 6.; u = max(t, .02); H_ = a*(2.35 if not hard else .85)*max(0., 1-((u-T/2)/(T/2))**2); Rb = a*(.90+(.50 if not hard else 1.25)*math.sqrt(u/3.)); fr = smooth(ramp(u, 1., 4.5)); f = (.5+.5*np.cos(n*w))**(1.4+3.2*fr); top = H_*(.62+.10*fr+(.12+.42*fr)*f*amp); lean = a*(.18+.09*u)*(1 if not hard else 1.6); th = a*.13*(1-.5*ramp(u, 3, 8.6))
    s = np.r_[np.linspace(0, 1, NP//2), np.linspace(1, 0, NP//2)]; side = np.r_[np.ones(NP//2), -np.ones(NP//2)]; bead = (.45+.95*f)*(.5+.5*fr)
    z = top[:, None]*s[None]; r = Rb+lean*(s[None]**1.7)+side[None]*(th*(1-.75*s[None])+a*.10*bead[:, None]*np.exp(-((s[None]-.94)/.07)**2)); r = r+side[None]*a*.35*np.exp(-s[None]*9)
    z = z-.35*a*(s[None] < .01)
    return np.stack([r*np.cos(ph)[:, None], r*np.sin(ph)[:, None], z], 2)
def jet(t, a, seed):
    """After the crown the hole closes and throws up a column with a bead on it."""
    u = clamp((t-6.5)/10.5); H_ = a*3.4*4*u*(1-u)+.01; n, m = 30, 28; s = np.linspace(0, 1, n); r = a*(.30*(1-s)**1.2+.55*np.exp(-s*8)+.085); hb = min(.42*a, H_*.5); q = np.clip((s*H_-(H_-2*hb))/(2*hb), 0, 1); r = np.where(s*H_ > H_-2*hb, np.maximum(r*(1-q)**.5, .40*a*np.sqrt(np.clip(1-(2*q-1)**2, 0, 1))), r); r[-1] = .001; ph = 2*math.pi*np.arange(m)/m; k = .10*a*np.sin(s*3+seed)
    return np.stack([r[:, None]*np.cos(ph)+k[:, None], r[:, None]*np.sin(ph), np.repeat((s*H_)[:, None], m, 1)-.3], 2).reshape(-1, 3), [(i*m+j, i*m+(j+1) % m, (i+1)*m+(j+1) % m, (i+1)*m+j) for i in range(n-1) for j in range(m)]
def splash(j, FR, mat, pos, hard=False, tilt=None):
    """Everything about hit j near the frames FR: the falling drop, the crown, the beads that fly off, the jet."""
    h0, v, a = HIT[j]
    for h in (h0-END, h0, h0+END):
        if h-9 > FR[-1] or h+20 < FR[0]: continue
        c = Vector(pos); d = [f-h for f in FR]; o = ball('drop', a, mat, seg=72); M = []
        for t in d: z = a*.86+fall(-t) if t < 0 else a*.86-t*a*1.3; q = 1+.05*math.sin(t*1.7+j); M.append((c+Vector((0, 0, z)), q))
        for ax, V in enumerate(zip(*[tuple(p) for p, _ in M])): pass
        e = empty('at'); bake(e, FR, [Matrix.Translation(p) for p, _ in M]); o.parent = e; o.scale = (1, 1, 1.0); bake_vis(o, FR, [-9 < t < .7 for t in d])
        if max(d) > 0 and min(d) < 9.4:
            P0, F = ring_mesh(crown(1., a, j, hard)); k = mesh_obj('crown', P0, F, mat, True); k.location = c; S = [ring_mesh(crown(clamp(t, .05, 8.55), a, j, hard))[0] for t in d]; len(FR) > 1 and shape_anim(k, FR, S); bake_vis(k, FR, [.2 < t < (8.5 if not hard else 5.9) for t in d])
        if not hard and max(d) > 6.5 and min(d) < 17.5:
            P0, F = jet(9, a, j); k = mesh_obj('jet', P0, F, mat, True); k.location = c; len(FR) > 1 and shape_anim(k, FR, [jet(clamp(t, 6.6, 16.9), a, j)[0] for t in d]); bake_vis(k, FR, [6.7 < t < 16.9 for t in d])
        g = np.random.default_rng(j+500); n = 16 if not hard else 22
        for i in range(n):
            t0 = g.uniform(.8, 3.4); an = 2*math.pi*(i+g.uniform(-.3, .3))/n; vr = g.uniform(26, 62)*(1 if not hard else 1.9)*(a/4.)**.5; vz = g.uniform(75, 175)*(1 if not hard else .8)*(a/4.)**.5; r0 = a*1.35; s = a*g.uniform(.05, .15); T = 48*vz/G_+2.2*(1 if not hard else .6)
            if t0 > max(d) or t0+T < min(d): continue
            b = ball('bead', s, mat, seg=20); B = []
            for t in d: q = max(t-t0, 0)/24.; B.append(Matrix.Translation(c+Vector(((r0+vr*q)*math.cos(an), (r0+vr*q)*math.sin(an), a*.7+vz*q-.5*G_*q*q))))
            bake(b, FR, B, [t0 < t < t0+T for t in d])

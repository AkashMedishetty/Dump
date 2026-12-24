"""The high heel: a pointed pump in electric-blue patent leather on a slim heel."""
from ten.floor.last import *
from reels.kit import flat_mark
MATS = ('leather', 'lining', 'edge', 'under', 'insole', 'heel', 'tip', 'ink', 'thread')
XB = 17.6
def last(q=1.):
    K = lambda *a: list(a)
    return Last(25.6, wl=K((0, 0), (.012, .95), (.05, 1.8), (.12, 2.3), (.22, 2.35), (.36, 2.15), (.5, 2.65), (.60, 3.4), (.67, 3.65), (.76, 3.3), (.86, 2.25), (.94, 1.15), (.985, .55), (1, 0)), wm=K((0, 0), (.012, .95), (.05, 1.8), (.12, 2.3), (.22, 2.25), (.36, 1.85), (.5, 2.3), (.60, 3.2), (.67, 3.5), (.76, 3.15), (.86, 2.15), (.94, 1.15), (.985, .55), (1, 0)),
        c=K((0, 0), (.4, .1), (.7, .0), (1, .45)), zf=K((0, .30), (.6, .28), (1, .34)), ht=K((0, 13.), (.2, 12.), (.4, 9.), (.55, 6.2), (.66, 4.6), (.74, 3.75), (.82, 3.1), (.90, 2.45), (.96, 1.85), (1, 1.1)), n=K((0, 2.5), (.4, 2.3), (.7, 2.1), (1, 2.2)),
        collar=((0, 6.0), (.04, 5.8), (.10, 5.0), (.2, 4.0), (.32, 3.35), (.45, 2.95), (.55, 2.75), (.7, 2.75)), gap=((.5, 3.1), (.6, 3.08), (.68, 2.72), (.765, 2.1)), corner=.60, end=.765, back=lambda x, z: np.exp(-(x/2.6)**2)*(-.30*np.exp(-((z-2.6)/1.4)**2)+.42*sm(z, 3.4, 6.2)), x0=.4, N=int(440*q), R=int(80*q))
def steep(x): return np.radians(35)*sm(x, 18.8, 11.5)*(1-.55*sm(x, 7.5, 2.0))
def build(q=1.):
    k = Kit(MATS); s = last(q); L = s.L
    for sd in (1, -1):
        S = s.side[sd]; A = S['A']; x, t = S['P'][..., 0], A/np.maximum(S['E'], .1)[:, None]; f = sum(a*np.exp(-((x-x0-1.1*(1-t)**2)/.3)**2) for x0, a in ((17.0, .8), (17.9, -1), (18.8, .7), (16.1, -.6)))*sm(t, .95, .6); O = skin(k, s, sd, .04+.05*np.exp(-((A-.13)/.10)**2), .11, 'leather', 'lining', .06*f, None, 8, 'leather'); stitches(k, lines(O, S['N'], A, .30, (s.X[:, None] < s.end-.02) & (t < .9)), 'thread', .17, .017, .7, .004)
    top, bot = lambda x: .36+0*x, lambda x: 0*x+.0
    prof = [(-.4, 0.), (-.06, 0.), (.02, .10), (.045, .5), (.02, .9), (-.05, 1.), (-.4, 1.)]; wall(k, s, prof, top, bot, ['under']+['edge']*5); bottom(k, s, -.05, bot, lambda x, y: 0*x, 'under', 200, 40); bed(k, s, lambda X, v: .42+.5*np.abs(v)**3*sm(X, 12, 6), 'insole', .08)
    put_mark(k, flat_mark(1.), 2.7, lambda a, b: np.array([4.6-b, -a, .46]), 'ink'); D = k.done(('leather',)); V, C = D['V'], D['C']; W = curved(V+C*1e-3, steep); V = curved(V, steep); D['C'] = (W-V)*1e3; z0 = V[:, 2]
    # the heel, from the seat down to the ground
    P, N = outline(s, n=160); m = P[:, 0] < 5.2; i = np.nonzero(m)[0]; Q = np.vstack([P[i[i >= 159]], P[i[i < 159]]]); a, b = Q[-1], Q[0]; tt = np.linspace(0, 1, 16)[1:-1, None]; fr = a+(b-a)*tt; fr[:, 0] -= .9*np.sin(np.pi*tt[:, 0]); Q = np.vstack([Q, fr])*[1, .97]; T0 = curved(np.c_[Q, np.full(len(Q), .02)], steep); cx = T0[:, 0].min()+1.75; an = np.arctan2(T0[:, 1], T0[:, 0]-cx); h = 34; Vh = np.empty((len(Q), h, 3))
    for j in range(h):
        u = j/(h-1); tip = np.stack([cx-.15+.52*np.cos(an), .48*np.sin(an), 0*an], 1); e = (1-u)**3.2*.80+.20*(1-u)**1.0*.9; r = tip[:, :2]+(T0[:, :2]-[cx-.15, 0])*e*(1-.0)+0; Vh[:, j, :2] = r-[0, 0] if u > 0 else T0[:, :2]; Vh[:, j, 2] = T0[:, 2]*(1-u)+.55*u if u < 1 else .55
    b0 = len(V); nn = len(Q); F = grid(nn, h, wrap=True); add = [(Vh.reshape(-1, 3), F[:, ::1], 'heel')]; an2 = np.linspace(0, 2*math.pi, 28, endpoint=False); pr = [(.0, 0.), (.50, 0.), (.55, .05), (.56, .5), (.5, .56), (0, .56)]; Vt = np.array([(cx-.15+r*np.cos(a), .93*r*np.sin(a), z) for a in an2 for r, z in pr]); add.append((Vt, grid(28, len(pr), wrap=True), 'tip'))
    for v, f, mt in add:
        n = len(V); V = np.vstack([V, v]); D['F'] = np.vstack([D['F'], f+n]); D['M'] = np.r_[D['M'], np.full(len(f), MATS.index(mt))]
        for key, w in (('UV', 2), ('C', 3)): D[key] = np.vstack([D[key], np.zeros((len(v), w))])
        D['W'] = np.r_[D['W'], np.zeros(len(v))]; D['A'] = np.r_[D['A'], np.full(len(v), -9.)]
    D['V'] = V; return D

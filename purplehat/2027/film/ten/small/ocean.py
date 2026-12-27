"""A sea from its spectrum, for a lens that moves: the skin of the water is a fan of points in front of the lens, fine where it is near, coarse far away, and every point asks the same sea for its height."""
from ten.small.world import *
class Sea:
    def __init__(s, L=150., wind=24., way=1.9, seed=9, amp=2.7, chop=1.0, n=1024, small=.42):
        g = np.random.default_rng(seed); k = 2*np.pi*np.fft.fftfreq(n, L/n); s.KX, s.KY = np.meshgrid(k, k, indexing='ij'); s.K = np.hypot(s.KX, s.KY); s.K[0, 0] = 1e-6; Lw = wind*wind/9.81; c = (s.KX*np.cos(way)+s.KY*np.sin(way))/s.K; P = np.exp(-1/(s.K*Lw)**2)/s.K**4*(np.abs(c)**2*.85+.15)*np.exp(-(s.K*.035)**2); P[0, 0] = 0; P[c < 0] *= .25; s.h0 = (g.normal(size=(n, n))+1j*g.normal(size=(n, n)))*np.sqrt(P/2); s.w = np.sqrt(9.81*s.K); s.L, s.amp, s.chop, s.n, s.small, s.T = L, amp, chop, n, small, None; s.k0 = 1/np.fft.ifft2(s.h0*1.+np.conj(np.roll(np.roll(s.h0[::-1, ::-1], 1, 0), 1, 1))).real.std()
    def at(s, t):
        if s.T == t: return s
        s.T = t; H = (s.h0*np.exp(1j*s.w*t)+np.conj(np.roll(np.roll(s.h0[::-1, ::-1], 1, 0), 1, 1))*np.exp(-1j*s.w*t))*s.k0; F = lambda q: np.float32(np.fft.ifft2(q).real); a = s.amp*s.chop; s.Z = F(H); s.DX, s.DY = F(1j*s.KX/s.K*H)*a, F(1j*s.KY/s.K*H)*a; xx, yy, xy = F(-s.KX*s.KX/s.K*H)*a, F(-s.KY*s.KY/s.K*H)*a, F(-s.KX*s.KY/s.K*H)*a; s.J = (1-xx)*(1-yy)-xy*xy; return s
    def look(s, A, x, y): n = s.n; u, v = (x/s.L % 1)*n, (y/s.L % 1)*n; i, j = np.floor(u).astype(np.int32), np.floor(v).astype(np.int32); a, b = u-i, v-j; i, j = i % n, j % n; i1, j1 = (i+1) % n, (j+1) % n; return (A[i, j]*(1-a)+A[i1, j]*a)*(1-b)+(A[i, j1]*(1-a)+A[i1, j1]*a)*b
def fan(nr=1050, na=760, r0=.35, r1=3400., wide=62.):
    r = r0*(r1/r0)**(np.linspace(0, 1, nr)); a = np.radians(np.linspace(-wide, wide, na)); R, A = np.meshgrid(r, a, indexing='ij'); q = np.arange(nr*na).reshape(nr, na); return R, A, np.stack([q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1]], -1).reshape(-1, 4)

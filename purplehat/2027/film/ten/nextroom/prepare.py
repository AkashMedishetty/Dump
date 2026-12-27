"""Pictures the sets load, made here so that they need no download: the roti whose brown spots are the continents, seen exactly as the earth is seen at frame 456 (colour and height). Writes to CACHE. python ten/nextroom/prepare.py"""
import os, sys, numpy as np, cv2; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
from ten.nextroom.lights import *
CACHE = os.environ.get('NR_CACHE', '/opt/phe/cache/nextroom/'); SPAN = 1.10                                              # the picture reaches from -SPAN to SPAN roti radii
sst = lambda x, a, b: (lambda u: u*u*(3-2*u))(np.clip((x-a)/(b-a), 0, 1))
def rgb8(h): return np.float32([int(h[i:i+2], 16) for i in (1, 3, 5)])/255
def seen(n):
    """The land as it lies in the picture of the earth: x to the right, y up, in radii of its disc."""
    e = eye0(1080, 1920); R = e.f/np.sqrt(HOME['D']**2-1); g = (np.arange(n)+.5)/n*2*SPAN-SPAN; X, Y = np.meshgrid(g, -g); d = (X*R/e.f)[..., None]*e.R[0]+(Y*R/e.f)[..., None]*e.R[1]-e.R[2]; d /= np.linalg.norm(d, axis=2, keepdims=True); b = d@e.C; q = b*b-(e.C@e.C-1); t = -b-np.sqrt(np.maximum(q, 0)); N = e.C+d*t[..., None]; la, lo = np.arcsin(np.clip(N[..., 2], -1, 1)), np.arctan2(N[..., 1], N[..., 0]); L = land(); h, w = L.shape
    return cv2.remap(L, ((lo/np.pi+1)/2*w-.5).astype(np.float32), ((.5-la/np.pi)*h-.5).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)*(q > 0), X.astype(np.float32), Y.astype(np.float32)
def roti(n=2048, world=True):
    """world: the brown lies where the land is; otherwise anywhere, as on every roti."""
    from scipy.spatial import cKDTree
    L, X, Y = seen(n)
    if not world: q0 = fbm(np.stack([X*1.9+40, Y*1.9, 0*X], -1).astype(np.float32), 4); L = sst(q0, .05, .55)*.9
    r = np.hypot(X, Y); P = np.stack([X+(0 if world else 9), Y, 0*X], -1).astype(np.float32); g = np.random.default_rng(3); f = lambda s, o=5, k=.55, z=0.: fbm(P*np.float32([s, s, 1])+np.float32([z, z*1.7, z*.3]), o, k); n1, n2, n3, n4 = f(2.2, 5), f(7., 5, .6, 11), f(26., 4, .6, 23), f(90., 3, .6, 37); q = n/(2*SPAN)
    edge = L+n2*.10+n3*.10; soil = sst(cv2.GaussianBlur(edge.astype(np.float32), (0, 0), .006*q), .38, .66)*(r < 1); wide = cv2.GaussianBlur(np.float32(L), (0, 0), .035*q)
    C = g.uniform(-1, 1, (26000, 2)); C = C[np.hypot(*C.T) < .985]; j = lambda M: M[np.clip(((SPAN-C[:, 1])*q).astype(int), 0, n-1), np.clip(((C[:, 0]+SPAN)*q).astype(int), 0, n-1)]; dens = .010+.135*j(cv2.GaussianBlur(np.float32(L), (0, 0), .010*q))**1.5*np.clip(j(n1)*1.5+.75, .15, 2.2); keep = g.random(len(C)) < dens; C = C[keep]; rad = np.clip(.0135*(1-g.random(len(C)))**-.50, 0, .075)*np.where(j(L) > .6, 1.1, .62); order = np.argsort(-rad); C, rad = C[order], rad[order]; T = cKDTree(C); ok = np.ones(len(C), bool)
    for i in range(len(C)):
        if ok[i]: near = [k for k in T.query_ball_point(C[i], rad[i]*1.05) if k > i]; ok[near] = False
    C, rad = C[ok], rad[ok]; T = cKDTree(C); S = np.zeros((n, n), np.float32); m = r < 1.02; Q = np.stack([X[m], Y[m]], 1)+np.stack([n3[m]+.6*n2[m], f(24., 4, .55, 61)[m]-.6*n2[m]], 1)*.0058; dd, ii = T.query(Q, k=5, workers=-1); S[m] = np.max(1-dd/(rad[ii]*(1+.30*n2[m][:, None])), axis=1); heat = np.zeros((n, n), np.float32); heat[m] = (rad[ii[:, 0]]/.03).astype(np.float32)
    G = lambda a, s_: cv2.GaussianBlur(np.float32(a), (0, 0), s_*q); S = np.where(heat < .30, 0, S); spot, core, char = G(sst(S, .0, .55), .0022), G(sst(S, .30, 1.0)*np.clip(heat*.85+n2*.30-.10, 0, 1), .0018), G(sst(S+n3*.16, .50, 1.0)*np.clip(heat*1.1-.85+n1*.35, 0, 1), .0012)
    A = rgb8('#E9CF9C')+(rgb8('#F4E4BF')-rgb8('#E9CF9C'))*np.clip(.5+n1*.55+n3*.10, 0, 1)[..., None]
    def over(c, k): return A*(1-k[..., None])+rgb8(c)*k[..., None]
    A = over('#FBF3E0', np.clip((n2*.5+n1*.4+n4*.16)-.18, 0, .55)*(1-soil)); A = over('#DDB06A', np.clip(wide*.55*(.7+.5*n1), 0, .6)); A = over('#CC9048', soil*np.clip(.60+n2*.30+n3*.08, .18, .92)); A = over('#A5622B', soil*np.clip(n2*.9+n1*.5-.05, 0, .62)); A = over('#9C5926', spot*(.50+.28*soil)); A = over('#64351A', core*.80); A = over('#2A170E', np.clip(char*.95, 0, .9)); A = over('#CC9A58', sst(r, .955, .995)*np.clip(.35+n2*.4, 0, .7)); A = A*(1+.022*n4+.030*n3)[..., None]
    H_ = .55*spot+.35*core+.22*n3*.5+.10*n4+.55*np.clip(n2, -1, 1)*.35+.35*soil*.4; H_ = (H_-H_[m].min())/(H_[m].max()-H_[m].min()); return np.clip(A, 0, 1), np.float32(H_), soil
BED = dict(x0=-20., x1=130., y0=-324., y1=-122., z=47.)                                    # the mattress, in the room (cm)
KNEE = dict(at=(23.5, -199.0), turn=38.3, long=25., wide=7.0, high=15.5)                   # what lies under the blanket and holds the telephone up
def blanket(open_=False):
    """An unmade bed: a heavy blanket in long folds, each steep on one side and soft on the other, more of them where it is held up and where it was thrown back. open_: somebody has just got up; the upper left corner is turned over."""
    B, g = BED, np.random.default_rng(21); a = np.linspace(-24, 174 if open_ else 150, 283 if open_ else 250); b = np.linspace(10, 176, 238) if open_ else np.linspace(-26, 176, 290); U, V = np.meshgrid(a, b); K = np.array(KNEE['at'])-(B['x0'], B['y0']+22); th = np.radians(KNEE['turn']); H = np.zeros_like(U)                                # U across the bed, V from the pillows to the feet
    def add(P, w, h, side):                                                                  # one fold along the points P
        nonlocal H
        n = len(P); D, S, T_ = np.full(U.shape, 1e9), np.zeros(U.shape), np.zeros(U.shape)
        for k in range(n-1): p, q = P[k], P[k+1]; e = q-p; l = np.hypot(*e); u = np.clip(((U-p[0])*e[0]+(V-p[1])*e[1])/l**2, 0, 1); dx, dy = U-p[0]-u*e[0], V-p[1]-u*e[1]; d = np.hypot(dx, dy); m = d < D; D[m] = d[m]; S[m] = (e[0]*dy-e[1]*dx)[m]; T_[m] = ((k+u)/(n-1))[m]
        ww = w*np.where(S*side > 0, .55, 1.65); f = h*np.exp(-(D/ww)**1.7)*np.clip(np.sin(np.pi*np.clip(T_*.94+.03, 0, 1)), 0, 1)**.55; H = (H**3+f**3)**(1/3.)
    def line_(c, t, l, bend, n=12): s_ = np.linspace(-.5, .5, n); q = t+bend*(s_*2); d = np.stack([np.cos(q), np.sin(q)], 1)*l/n; return c+np.cumsum(d, 0)-d.sum(0)/2
    for i in range(15): c = np.array([g.uniform(-5, 140), g.uniform(4, 172)]); add(line_(c, g.normal(.55, .55), g.uniform(60, 130), g.normal(0, .45)), g.uniform(8, 15), g.uniform(6.0, 12.), g.choice((-1, 1)))
    for i in range(34): c = np.array([g.uniform(-12, 146), g.uniform(-4, 176)]); add(line_(c, g.normal(.6, .75), g.uniform(22, 74), g.normal(0, .7)), g.uniform(4.0, 7.5), g.uniform(3.0, 6.5), g.choice((-1, 1)))
    for i in range(18): t = th+np.pi*(i % 2)+g.normal(0, .42); c = K+np.array([np.cos(t), np.sin(t)])*(KNEE['long']+g.uniform(6, 26)); add(line_(c, t+g.normal(0, .2), g.uniform(24, 56), g.normal(0, .5)), g.uniform(3.0, 5.0), g.uniform(3.0, 6.0), g.choice((-1, 1)))                     # the folds that run from the place that is held up
    for i in range(16): c = np.array([g.uniform(-6, 146), g.uniform(-14, 26)]); add(line_(c, g.normal(.0, .35), g.uniform(30, 90), g.normal(0, .5)), g.uniform(4.0, 8.0), g.uniform(5.0, 10.), g.choice((-1, 1)))
    P3 = np.stack([U*.09, V*.07, U*0+2], -1).astype(np.float32); H = H*(.85+.25*fbm(P3*.8, 2, .5))+.55*np.abs(fbm(P3, 4, .5))+.10*fbm(P3*4.5, 3, .5); u, v = (U-K[0])*np.cos(th)+(V-K[1])*np.sin(th), -(U-K[0])*np.sin(th)+(V-K[1])*np.cos(th); H = H if open_ else H*(1-.96*np.exp(-(u/18)**4-((v+13)/15)**4))-1.3*np.exp(-(u/7)**4-((v+11)/8)**4)+KNEE['high']*np.exp(-(np.abs(u)/KNEE['long'])**3-np.where(v > 0, v/(KNEE['wide']*2.0), -v/KNEE['wide'])**2.0)
    H = cv2.GaussianBlur(H.astype(np.float32), (0, 0), 1.7); X, Y, Z = U.copy(), V.copy(), H+1.2
    for W_, L_, sgn in ((X, 150., 0), (Y, 180., 1)):                                         # over the edges of the mattress it hangs down
        for lo in (True, False):
            o = -W_ if lo else W_-L_; m = o > -5; q = np.clip((o+5)/9., 0, 1.6); r_ = 5.7; W_[m] = ((-1 if lo else 1)*(np.where(q < 1, r_*np.sin(q*np.pi/2), r_)-5)+(0 if lo else L_))[m]; Z = np.where(m, Z-np.where(q < 1, r_*(1-np.cos(np.minimum(q, 1)*np.pi/2)), r_+(o-4)), Z)
            W_[m] += ((-1 if lo else 1)*(.22*H*np.clip(q-.6, 0, 1)))[m]
    if open_:                                                                                # the corner: over a soft edge and then flat on the rest, its lower side up
        from scipy.interpolate import griddata
        p0, n_, R = np.array([46., 10.]), np.array([.655, .756]), 2.4; d = -((U-p0[0])*n_[0]+(V-p0[1])*n_[1]); m = d > 0; f = np.minimum(d/R, np.pi); along = np.where(d < np.pi*R, -R*np.sin(f), d-np.pi*R); NX, NY = U+(d+along)*n_[0], V+(d+along)*n_[1]; top = griddata(np.stack([X[~m], Y[~m]], 1), Z[~m], (NX, NY), method='linear'); top = np.where(np.isnan(top), griddata(np.stack([X[~m], Y[~m]], 1), Z[~m], (NX, NY), method='nearest'), top); o = np.maximum(-NX, 0); top = top-np.maximum(o-3, 0); NX = np.where(o > 0, -np.minimum(o, 5.6), NX); X, Y, Z = np.where(m, NX, X), np.where(m, NY, Y), np.where(m, top+R*(1-np.cos(f))*(.55+.45*np.exp(-np.maximum(d-8, 0)/14.))+.35*H*np.clip(d/20, 0, 1), Z)
    np.savez_compressed(CACHE+('blanket-open.npz' if open_ else 'blanket.npz'), P=np.stack([X+B['x0'], Y+B['y0']+22, Z+B['z']], -1).astype(np.float32), uv=np.stack([U, V], -1).astype(np.float32)); print('blanket', X.shape, 'highest', Z.max()+B['z'])
def tile(n=768):
    """One cement tile of the kitchen floor: a flower, and a quarter of a ring in every corner."""
    g = (np.arange(n)+.5)/n*2-1; X, Y = np.meshgrid(g, -g); r, t = np.hypot(X, Y), np.arctan2(Y, X); s = lambda d, w=.006: np.clip(.5-d/w, 0, 1); cr, bl, oc, nv = rgb8('#E9DFC8'), rgb8('#2C5CC4'), rgb8('#D39A3E'), rgb8('#1A2A5E'); A = np.ones((n, n, 3), np.float32)*cr
    def on_(c, k): return A*(1-k[..., None])+c*k[..., None]
    c = np.minimum.reduce([np.hypot(X-a, Y-b) for a in (-1, 1) for b in (-1, 1)]); A = on_(bl, s(np.abs(c-.60)-.075)); A = on_(nv, s(np.abs(c-.40)-.018)); A = on_(oc, s(c-.20)); A = on_(cr, s(c-.10)); pet = .60*np.abs(np.cos(2*t))**.55+.02; A = on_(nv, s(r-pet-.03)); A = on_(bl, s(r-pet)); A = on_(cr, s(r-pet*.62)*s(.30-r)); A = on_(oc, s(r-.17)); A = on_(cr, s(r-.075)); A = on_(oc, s(np.abs(np.abs(X)+np.abs(Y)-.99)-.012)*(c > .70)*(r > .62)); return A
def quilt(n=2048, W=24.):
    """A razai: white cotton with a blue rosette printed by hand in every lozenge, stitched along the diagonals, so that every lozenge is a small cushion. 24 x 24 cm that repeat. Returns colour and height."""
    g = np.random.default_rng(8); x = (np.arange(n)+.5)/n*W; U, V = np.meshgrid(x, x[::-1]); fx_ = np.fft.fftfreq(n, W/n); FX, FY = np.meshgrid(fx_, fx_); R = np.hypot(FX, FY)
    def noise_(lo, hi, seed): z = np.fft.fft2(np.random.default_rng(seed).normal(size=(n, n))); z = np.real(np.fft.ifft2(z*np.exp(-(R/hi)**2)*(1-np.exp(-(R/lo)**2)))); return (z/z.std()).astype(np.float32)
    w1, w2 = .10*noise_(.02, .25, 1), .10*noise_(.02, .25, 2); a, b = (U+V)/6+w1/6, (U-V)/6+w2/6; da, db = np.abs((a+.5) % 1-.5)*6/2**.5, np.abs((b+.5) % 1-.5)*6/2**.5; d = np.minimum(da, db)              # cm to the next seam
    along = np.where(da < db, U-V, U+V)/2**.5; dash = (np.sin(2*np.pi*along/(24/2**.5/24)) > -.25); hgt = 1-np.exp(-(d/.95)**1.1); hgt = hgt+.050*noise_(.25, 1.3, 3)*np.exp(-d/.9)+.012*noise_(1, 6, 4); hgt = hgt-.16*np.exp(-(d/.085)**2)*dash                       # cushions, small creases along the seams, the stitches
    A = np.ones((n, n, 3), np.float32)*rgb8('#E3E9F6'); worn = noise_(.6, 9, 5); on = lambda c, k: A*(1-k[..., None])+rgb8(c)*k[..., None]; s = lambda q, w=.035: np.clip(.5-q/w, 0, 1); blue, navy, gold_ = '#2350C6', '#16296E', '#CF9434'
    for i in range(8):
        for j in range(8):
            if (i+j) % 2 == 0: continue
            cx, cy = 3*i+g.normal(0, .06), 3*j+g.normal(0, .06); tu = g.normal(0, .06); X, Y = (U-cx+W/2) % W-W/2, (V-cy+W/2) % W-W/2; box = (np.abs(X) < 1.9) & (np.abs(Y) < 1.9)
            if not box.any(): continue
            X, Y = X*np.cos(tu)-Y*np.sin(tu), X*np.sin(tu)+Y*np.cos(tu); X, Y = X/.84, Y/.84; q, t = np.hypot(X, Y), np.arctan2(Y, X); ink = np.clip(1.15-.40*np.maximum(worn-.9, 0), 0, 1)*box; c8 = np.abs(np.cos(4*t)); c8b = np.abs(np.sin(4*t)); dots = np.min([np.hypot(X-1.16*np.cos(a), Y-1.16*np.sin(a)) for a in np.arange(16)*np.pi/8], 0)
            A = on(navy, s(q-(.20+.66*c8b**2.2))*ink); A = on(blue, s(q-(.26+.62*c8**1.1))*ink); A = on('#E3E9F6', s(q-(.16+.40*c8**2.2))*(1-s(q-.20))*.95*ink); A = on(gold_, s(q-.15)*ink); A = on(blue, s(dots-.062)*ink)
    kn = np.hypot((np.abs((a+.5) % 1-.5)*6/2**.5), (np.abs((b+.5) % 1-.5)*6/2**.5)); A = on(navy, s(kn-.13)*.9); A = A*(1-.10*np.exp(-(d/.10)**2))[..., None]; return np.clip(A, 0, 1), np.clip((hgt+.3)/1.6, 0, 1)
def main(force=False):
    os.makedirs(CACHE, exist_ok=True)
    for k, w_ in (('roti', True), ('roti2', False)):
        if force or not all(os.path.exists(CACHE+k+e) for e in ('.png', '-h.png')): A, H_, s = roti(world=w_); cv2.imwrite(CACHE+k+'.png', np.uint8(A*255+.5)[..., ::-1]); cv2.imwrite(CACHE+k+'-h.png', np.uint16(np.clip(H_, 0, 1)*65535)); print(k, 'painted')
    if force or not os.path.exists(CACHE+'tile.png'): cv2.imwrite(CACHE+'tile.png', np.uint8(tile()*255+.5)[..., ::-1])
    if force or not os.path.exists(CACHE+'quilt-h.png'): A, H_ = quilt(); cv2.imwrite(CACHE+'quilt.png', np.uint8(A*255+.5)[..., ::-1]); cv2.imwrite(CACHE+'quilt-h.png', np.uint16(H_*65535)); print('quilt painted')
    if force or not os.path.exists(CACHE+'blanket.npz'): blanket()
    if force or not os.path.exists(CACHE+'blanket-open.npz'): blanket(True)
    from ten.nextroom import ui; ui.main(force)
if __name__ == '__main__': main('-f' in sys.argv)

"""408-504: all of them at once. They lash out, catch each other, wind into a knot and drag each other in; papers fly, the lens runs round the table."""
from ten.committee.things import *
from ten.committee.c02_rao import file_, AT, TURN
BOUNCES = (4, 2)
def papers(FR, n=34):
    """Sheets of paper thrown up by the quarrel: they shoot up, flutter, sail away."""
    g = np.random.default_rng(12); P = [paper('c-sheet%d' % k, h, l, rough=.8) for k, (h, l) in enumerate((('#FFFFFF', '#F1F3F8'), ('#2563EB', '#1C55EE')))]; ink = principled('c-line', '#8FA0C8', rough=.8)
    for k in range(n):
        w, h = 10.5, 14.8; nx = 7; t0 = 409+g.uniform(0, 52); a = g.uniform(0, 6.28); v = np.array([math.cos(a)*g.uniform(14, 70), math.sin(a)*g.uniform(14, 70), g.uniform(110, 215)]); p0 = np.array([MID[0]+math.cos(a)*g.uniform(4, 24), MID[1]+math.sin(a)*g.uniform(4, 24), 2.]); cu = g.uniform(-.09, .09); V = [(x, y, cu*x*x*.6) for y in (-h/2, h/2) for x in np.linspace(-w/2, w/2, nx)]; F_ = [(i, i+1, nx+i+1, nx+i) for i in range(nx-1)]
        o = mesh_obj('sheet', V, F_, P[1 if k % 5 == 0 else 0], True); ax = Vector(g.normal(0, 1, 3)).normalized(); sp = g.uniform(3, 9); ph = g.uniform(0, 6); M, vis = [], []
        for f in FR:
            t = (min(f, 506+0*f)-t0)/24; u = max(t, 0); dr = 1-math.exp(-u*2.4); z = p0[2]+v[2]*dr/2.4*1.6-42*u; s = math.sin(u*5+ph); M.append(Matrix.Translation((p0[0]+v[0]*dr*1.5+9*s*u, p0[1]+v[1]*dr*1.5+7*math.cos(u*4.3+ph)*u, max(z, .1+.02*k))) @ Matrix.Rotation(ph+sp*u*math.exp(-u*.3), 4, ax)); vis.append(t > 0)
        bake(o, FR, M, vis)
def orbit(f): return math.radians(-64+400*(ramp(f, 405, 507)**1.05))
def build(F):
    FR = list(F); cam = begin(30); room(FR); stand_(FR); papers(FR)
    def fn(f):
        a = orbit(f); D = mix(98., 74., smooth(ramp(f, 408, 470)))-6*sum(math.exp(-(f-h)/3.) for h in (408, 432, 456, 480) if f >= h); z = 30+13*math.sin((f-408)*.075+.6)-10*smooth(ramp(f, 480, 504)); H = mix(134, 96, smooth(ramp(f, 410, 474))); c = Vector((MID[0], MID[1], 0))
        return dict(loc=(c.x+D*math.cos(a), c.y+D*math.sin(a), z), at=(c.x, c.y, mix(15, 21, smooth(ramp(f, 420, 470)))), roll=9*math.sin((f-408)*.11)*(1-smooth(ramp(f, 488, 504))), lens=D*36/H, fstop=6.3, focus=(c.x+14*math.cos(a), c.y+14*math.sin(a), 28))
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.12, vig=.17, contrast=1.11, sat=1.03)

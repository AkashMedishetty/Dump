"""The row: brass rail, blue lanyards, white passes, electric-blue wall in the sun."""
from ten.kit import *
from ten import film
from ten.passes import edit as Ed
from remember.things import weave
from ten.wall.things import plaster_
from reels.kit import link_out
from ten.passes.edit import *                                                      # last, so that W, H, R and N mean the pass
RAIL = 62.; LONG = RAIL-H/2+.9                                                      # height of the rail above the middle of a pass; length of the lanyard
VAR = ((1, .0, 1.), (-1, .5, .85), (1, .9, 1.15), (-1, 1.4, 1.))                     # which way it swings, phase, how much
def variation(f): return min(N-1, max(0, int(f//STEP)))
def swing(i, t, v):
    """Pass number i (0 the one we come from, 1 the one we go to) at time t: turn about the vertical, sideways swing, tilt (radians)."""
    s, ph, k = VAR[v]; hit = 7. if i == 1 else 3.+1.2*abs(i); u = t-hit; calm = 1-smooth(ramp(t, 30, 37)) if i == 1 else 1.
    if i == 0: calm *= smooth(ramp(t, 4, 11))
    if u <= 0:
        a = .55*math.sin(t*.10+i*2.1+ph); return .05*a*calm, .012*a*calm, 0.
    e = math.exp(-u/8.5); return calm*k*s*.62*e*math.cos(u*.42), calm*k*s*.085*e*math.sin(u*.36+.5), calm*.05*e*math.sin(u*.5)
def pose(i, t, v):
    """World matrix of pass i: it hangs from the rail on its lanyard, its face looks towards -y."""
    y, r, x = swing(i, t, v); return Matrix.Translation((i*GAP, 0, RAIL)) @ Matrix.Rotation(r, 4, 'Y') @ Matrix.Rotation(x, 4, 'X') @ Matrix.Translation((0, 0, -RAIL)) @ Matrix.Rotation(y, 4, 'Z')
def lens(t, v):
    """Where the lens is: position, aim, roll. At the ends a window fills the picture (two per cent more than that)."""
    s = VAR[v][0]; D0 = WIN[1]*.98/2*50/18; D1 = 43.; out = quint(ramp(t, 0, 15)); go = quint(ramp(t, 1, 17)); ins = ramp(t, 35, 48); ins = ins*ins*ins*(ins*(6*ins-15)+10); d = mix(mix(D0, D1, out), D0, ins)-1.4*smooth(ramp(t, 14, 36))*(1-ins); x = GAP*go; b = (1-ins)*out; swayx = .5*math.sin(t*.09)*b; z = WIN_Y*(1-b)+(-.30)*b
    side = s*(5.5*math.sin(math.pi*ramp(t, 0, 17))+1.4*b); return dict(loc=(x+side+swayx, -d, z+1.2*b), at=(x+.25*swayx, 0, z), roll=s*2.4*math.sin(math.pi*ramp(t, 1, 18))*1., lens=50., fstop=11., focus=(x, 0, z))
def card_():
    P = rounded(W, H, R, 14); n = len(P); q = [(x, y-H/2) for x, y in P]; slot = [(a, b+H/2-1.05) for a, b in rounded(2.6, .62, .30, 10)]; wh = principled('pa-card', '#FFFFFF', rough=.30, coat=.55, coat_rough=.10, spec=.45); ed = principled('pa-edge', '#EDEFF4', rough=.6)
    o = cut_sheet('card', q, [slot], .09, [wh, ed], 1); return link_out(o)
def build(F):
    FR = list(F); v = variation((min(FR)+max(FR))/2); A = v*STEP; T_ = lambda f: f-A; cam = begin(50); s_ = daylight(az=-132, el=39, power=6.0, hex_='#FFF0DC', sky_hex='#7FA6FF', sky=.52, angle=.5); w, l = gobo(s_, (GAP*.6, 0, 6), 210, (3, 4), (46., 40.), 3.2, 40, 5+v, 46, (0, 0), 700); W0 = w.matrix_world.copy(); M = [W0 @ Matrix.Translation((.10*T_(f)+4*v, -.05*T_(f), 0)) for f in FR]; bake(w, FR, M); l and bake(l, FR, M)
    wl = plaster_('pa-wall', '#2A68F8', '#1C55E2', .30, up=.55, spec=.25); K = 6.; p = mesh_obj('wall', [(-900*K, 0, -900*K), (900*K, 0, -900*K), (900*K, 0, 900*K), (-900*K, 0, 900*K)], [(0, 1, 2, 3)], wl, False); p.scale = (1/K,)*3; p.location = (0, 13., 0); br = anodised('pa-brass', '#D9A85A', rough=.2, wear=.10, scale=.4, metal=1., streak=(1, 1, 1), bump=.01); r = tube('rail', [(-200, 0, RAIL+.9), (240, 0, RAIL+.9)], .9, br, 40, 4); me = card_(); st = weave('pa-rib', '#1C55EE', .16); hook = anodised('pa-hook', '#D8DCE6', rough=.2, wear=.1, scale=.4, metal=1., streak=(1, 1, 1), bump=.01)
    for i in range(-5, 8):
        root = empty('pass'); c = link(bpy.data.objects.new('card', me), root); bake(root, FR, [pose(i, T_(f), v) for f in FR]); z1 = H/2-1.05
        for s in (-1, 1): P = np.array([(s*(.55+.25*u), .05+.10*s, z1+2.2+u*(RAIL-z1-2.2)) for u in np.linspace(0, 1, 24)]); n = len(P); q = mesh_obj('strap', [(x-.62, y, z) for x, y, z in P]+[(x+.62, y, z) for x, y, z in P], [(k, n+k, n+k+1, k+1) for k in range(n-1)], st, False, root); m = q.modifiers.new('s', 'SOLIDIFY'); m.thickness = .10; uvs(q, np.vstack([np.c_[np.zeros(n), P[:, 2]], np.c_[np.full(n, 1.24), P[:, 2]]]))
        rbox('clamp', 2.0, .5, 1.1, .12, hook, loc=(0, .05, z1+2.1), parent=root); tube('loop', [tuple(a) for a in bez((0, -.25, z1+1.7), (.42, -.38, z1+1.1), (.40, -.30, z1+.1), (0, .04, z1-.25), (-.36, .34, z1+.2), (-.30, .30, z1+1.2), (0, -.05, z1+1.7), n=8)], .13, hook, 14, 3, root)
    area('soft', (GAP-40, -70, 30), (GAP*.6, 0, 0), 60, 26000., '#EAF1FF'); Cam(cam, lambda f: lens(T_(f), v), FR); return None, lambda f: dict(bloom=.06, vig=.10, contrast=1.06, sat=1.03)

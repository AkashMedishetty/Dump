"""288-336: clip in. The snap hook of a blue lanyard comes down on a badge, its little gate gives way, springs shut: click. The ribbon goes tight and the badge flies up with it."""
from ten.kit import *
A = START['i06_clip']; BOUNCES = (4, 2); SNAP = 18; BW, BH, BT = 10.6, 14.6, .24; SL = BH-1.55                                   # when it shuts; the badge; middle of its slot
def badge(name='Zoya', role='Speaker'):
    """A badge with a real slot, standing on z = 0, face towards -y."""
    root = empty('badge'); P = np.array(rounded(BW, BH, 1.05, 14)); slot = np.array([(x, y+SL-.37) for x, y in rounded(2.7, .74, .36, 12)])[::-1]; w = principled('i-badge', '#F9F9F6', rough=.34, coat=.6, coat_rough=.10, spec=.4); ind = coat('i-head', '#0E0A5E', .36, .05, spec=.4); cut_sheet('body', P, [slot], BT, [w, w], 1, root)
    y0 = BH-3.4; H = np.array([(-BW/2+.01, y0), (BW/2-.01, y0)]+[(x*.998, z) for x, z in rounded(BW, BH-.01, 1.05, 14) if z >= y0]); o = cut_sheet('head', H, [slot], .012, [ind, ind], 1, root); o.location = (0, -.012, 0); ink = principled('i-print', '#1B0850', rough=.6, spec=.2)
    for s, sz, y, f in ((name, 3.0, 6.0, 'AnekLatin-ExpandedSemiBold'), (role, 1.0, 4.45, 'AnekLatin-ExpandedMedium')): t = text(s, sz/TYPE_K, ink, (0, -.006, y), (math.pi/2, 0, 0), f, 0., 'CENTER', root); t.data.align_y = 'TOP_BASELINE'
    for V, F, kind in flat_mark(2.9, 0, 1.75): mesh_obj('mark', [(x, -.006, y) for x, y in V], [tuple(q) for q in F], ink if kind == 'stroke' else principled('i-dot', '#1C55EE', rough=.5), False, root)
    return root
def hook():
    """A swivel snap hook in the y-z plane: hook, gate, swivel, clamp, ribbon. Origin: where the badge hangs in it."""
    root = empty('hook'); ch = chrome('i-chrome', '#E3E6EC', .06); P = bez((0, 0, 2.75), (0, .10, 2.3), (0, .62, 1.75), (0, .78, .95), (0, .62, .15), (0, .16, -.22), (0, -.34, -.10), (0, -.60, .28), (0, -.64, .52), n=16); tube('jaw', P, .19, ch, 28, 8, root); g = empty('gate', (0, -.12, 2.06), root); tube('gate', [(0, 0, 0), (0, -.24, -.50), (0, -.46, -1.02), (0, -.50, -1.50)], .125, ch, 24, 6, g); turned_('pin', [(0, -.26), (.12, -.26), (.12, .26), (0, .26)], ch, 20, root, (0, -.12, 2.06), 'x')
    turned_('swivel', [(0, 2.6), (.36, 2.6), (.46, 2.72), (.46, 3.1), (.30, 3.2), (.30, 3.42), (.42, 3.5), (.42, 3.62), (0, 3.62)], ch, 56, root); rbox('clamp', 2.3, .62, 1.25, .14, ch, loc=(0, 0, 4.2), parent=root); st = weave('i-rib', '#1C55EE', .16); V, F = [], []; n = 80
    for i in range(n): z = 4.7+i*.6; q = .10*math.sin(z*.25); V += [(-1.0, -.05+q, z), (1.0, -.05+q, z)]; F += [(2*i, 2*i+1, 2*i+3, 2*i+2)] if i < n-1 else []
    r = mesh_obj('ribbon', V, F, st, True, root); m = r.modifiers.new('s', 'SOLIDIFY'); m.thickness = .10; a = np.array(V); uvs(r, a[:, [0, 2]]); wm = principled('i-ribw', '#FFFFFF', rough=.6)
    for j in range(5):
        for V_, F_, kind in flat_mark(1.35, 0, 0): q = np.array(V_); mesh_obj('m', [(y, -.19, 7.5+j*4.6+x) for x, y in q], [tuple(p)[::-1] for p in F_], wm, False, root)
    return root, g
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(60); s_ = daylight(az=226, el=34, power=5.4, hex_='#FFE3BC', angle=.5); gobo(s_, (0., 16., 12.), 110, (2, 3), (24., 24.), 1.5, 30, 7, 15, (3, 2), 320); mesh_obj('wall', [(-400, 17., -300), (400, 17., -300), (400, 17., 300), (-400, 17., 300)], [(0, 1, 2, 3)], paper('l-bluecard', '#1F5BEA', '#1A50D6', scale=.35), False)
    bd = badge(); hk, gate = hook(); z0 = SL+.37+.05                                          # the strip above the slot lies in the hook
    global WHERE; WHERE = dict(hook=(hk, (0, 0, 0)))
    pull = lambda t: 26.*in3(ramp(t, 31, 47))+1.0*math.sin(math.pi*ramp(t, 22, 28))*.6
    M, G, B_ = [], [], []
    for f in FR:
        t = T_(f); d = 1-smooth(ramp(t, -4, 15)); snap_ = math.exp(-(t-SNAP)/1.6)*math.cos((t-SNAP)*2.2) if t >= SNAP else 0; sw = 5.5*math.exp(-(t-SNAP)/11.)*math.sin((t-SNAP)*.42) if t > SNAP else 0; dz = 7.5*d-.34*ramp(t, 12, SNAP)+.34*ramp(t, SNAP, SNAP+1)+.12*snap_+pull(t); M.append(Matrix.Translation((0, 1.6*d*0+(-.95)*(1-smooth(ramp(t, 11, SNAP))), z0+dz)) @ Matrix.Rotation(math.radians(-16*(1-smooth(ramp(t, 8, SNAP)))+.35*sw), 4, 'X'))
        op = 34*smooth(ramp(t, 9, 13.5))*(1-ramp(t, SNAP-.6, SNAP+.4))+3.*snap_; G.append(Matrix.Translation((0, -.12, 2.06)) @ Matrix.Rotation(math.radians(op), 4, 'X')); B_.append(Matrix.Translation((0, 0, pull(t)+z0)) @ Matrix.Rotation(math.radians(-1.0*sw), 4, 'X') @ Matrix.Rotation(math.radians(.8*sw), 4, 'Y') @ Matrix.Translation((0, -BT/2, -z0)))
    bake(hk, FR, M); bake(gate, FR, G); bake(bd, FR, B_); area('strip', (-22, -18, 22), (0, 0, z0), 5, 4200., '#FFFFFF', 34); area('gold', (18, 6, 26), (0, 0, z0), 9, 3600., '#FFB55E'); area('low', (4, -30, -8), (0, 0, z0), 26, 2400., '#8FB2FF')
    zc = z0; pc = path_cam([(-3, (-9.5, -9., zc+4.), (0, -.2, zc+2.2), 14., 60, 11., (0, 0, zc+.2)), (8, (-9.2, -7.6, zc+.8), (0, -.1, zc+.0), 8., 60, 11., (0, 0, zc+.2)), (SNAP, (-8.4, -7.2, zc-.6), (0, 0, zc-1.05), 2., 62, 11., (0, 0, zc+.2)), (24, (-9.6, -11.5, zc-2.2), (0, 0, zc-2.8), -2., 52, 10., (0, 0, zc-1.4)), (32, (-8.0, -30., zc-8.), (0, 0, zc-9.6), -5., 44, 8., (0, 0, zc-8.)), (42, (-4., -38., zc-6.), (0, 0, zc-3.), 3., 38, 7., (0, 0, zc+2.)), (51, (-1., -38., zc+2.), (0, 0, zc+12.), 9., 34, 7., (0, 0, zc+14.))]); Cam(cam, lambda f: pc(T_(f)), FR); return None, lambda f: dict(bloom=.09, vig=.15, contrast=1.09, sat=1.02)

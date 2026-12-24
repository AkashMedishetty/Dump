"""The plaque of "Please touch.": white enamel in front, blue lacquer with the inlaid mark on its back, a brass frame, and letters that can come off. It hangs in the x-z plane, its face towards -y at y = 0. 1 unit = 1 cm."""
from ten.kit import *
from ten.touch.hand import *
CW, CH, CT = 14.8, 13.4, .9; WALL = 2.6; PX = 61.; SZ = 3.12; X0 = -5.95; ROW = (2.45, -.90, -4.25); RIM = -CH/2+.30; DEP = .24
D0 = 1920/PX/2*50/18                                                                     # from here a centimetre is 61 pixels
def outline(w, h, r, n=10): return [(x, y-h/2) for x, y in rounded(w, h, r, n)]
def enamel(name='t-enamel', hex_='#FBFBFA'): return coat(name, hex_, .34, .05, spec=.4)
def lacquer(): return principled('t-lacquer', '#1748DC', rough=.22, coat=1., coat_rough=.03, spec=.5)
def goldish(rough=.2): return brass('t-brass%d' % int(rough*100), '#E3B25C', rough)
def frame_(w, h, r, prof, mat, parent=None, n=12):
    """A rounded frame: prof = [(how far outside the outline, y), ...] goes round the plate."""
    R = [np.array([(x, y, z) for x, z in outline(w+2*d, h+2*d, max(r+d, .05), n)]) for d, y in prof]; m, k = len(R[0]), len(R); return mesh_obj('frame', np.vstack(R), [(i*m+j, i*m+(j+1) % m, (i+1) % k*m+(j+1) % m, (i+1) % k*m+j) for i in range(k) for j in range(m)], mat, True, parent)
def plaque(mark=True, hole=False):
    """Returns the root, which turns about its upright middle."""
    root = empty('plaque'); w = enamel(); bl = lacquer(); P = np.array(outline(CW, CH, .6)); f = cut_sheet('front', P, [], CT*.5, [w, w], 1, root); b = cut_sheet('back', P, [], CT*.5, [bl, bl], 1, root); b.location = (0, CT*.5, 0); q = frame_(CW, CH, .6, [(-.12, -.22), (-.05, -.30), (.10, -.30), (.18, -.22), (.18, CT+.10), (.10, CT+.18), (-.05, CT+.18), (-.12, CT+.10)], goldish(.16), root); return root
def letters(lines=("Please", "do not", "touch."), rows=ROW, parent=None, mat=None, sz=SZ):
    """{(line, number): (object, x of its left edge, y of its foot, width)}, standing on the plaque."""
    m = mat or principled('t-ink', '#1B0850', rough=.42, spec=.4, coat=.3, coat_rough=.2); L = {}
    for j, (s, y) in enumerate(zip(lines, rows)):
        i = 0
        for ch, o, x, w in solid(s, sz, m, DEP, .02): o.parent = parent; L[j, i] = (o, X0+x-w/2, y, w); i += 1
    return L
FACE = Matrix.Rotation(math.pi/2, 4, 'X')
def at_plaque(x, y, z=0., w=0., rz=0., rx=0., ry=0., sz=SZ):
    """A letter on the face: left foot at x, y; z cm off the face; turned about its own middle (degrees)."""
    r = math.radians; return FACE @ Matrix.Translation((x+w/2, y+sz*.24, z+DEP+.02)) @ Matrix.Rotation(r(rz), 4, 'Z') @ Matrix.Rotation(r(rx), 4, 'X') @ Matrix.Rotation(r(ry), 4, 'Y') @ Matrix.Translation((-w/2, -sz*.24, 0))
def crooked(i):
    """The words that have been put back by hand never stand quite straight: dx, dy, degrees."""
    return ((0, .02, -2.2), (.03, -.05, 1.6), (-.02, .06, 2.6), (.02, -.04, -1.8), (.04, .05, 3.4))[i]
def sunny(at_=(1., WALL, -1.), shift=(4, 3), power=5.2, az=232, el=36, bars=(2, 3), pitch=(21., 23.), leaves=26, spread=15, dist=95):
    s_ = daylight(az=az, el=el, power=power, hex_='#FFEBD0', angle=.5, sky=.42); gobo(s_, at_, dist, bars, pitch, 1.3, leaves, 5, spread, shift, 320); q = area('strip', (at_[0]-30, at_[1]-46, at_[2]+34), at_, 16, 16000., '#FFF4E2', 70); q2 = area('low', (at_[0]+6, at_[1]-40, at_[2]-42), at_, 40, 7000., '#8FB2FF'); return s_
def wall(y=WALL, mat=None): return mesh_obj('wall', [(-260, y, -260), (260, y, -260), (260, y, 260), (-260, y, 260)], [(0, 1, 2, 3)], mat or coat('t-wall', '#1F5BEA', .62, .16), False)

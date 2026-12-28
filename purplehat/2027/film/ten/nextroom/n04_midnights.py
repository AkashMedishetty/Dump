"""168-228. Five others at the same moment, a beat each: the telephone does not move, the world turns over behind it."""
from ten.nextroom.five import *
import ten.nextroom.five as five
A4 = START['n04_midnights']; BOUNCES = (6, 4); N4 = 12; ROOMS = (auto, hospital, tea, truck, train)
def turnover(t):
    """How many places have gone by: a turn of 4 frames before every beat ends on the beat, and swings a little beyond."""
    p = 0.
    for k in range(1, 5): u = ramp(t, 12*k-3.2, 12*k+1.2); p += smooth(u)+.045*math.sin(max(0., t-12*k-1.2)*1.5)*math.exp(-max(0., t-12*k-1.2)/2.)*(t > 12*k+1.2)
    return p
def build(F):
    FR = list(F); T_ = lambda f: f-A4; cam = begin(35); world('#18264F', '#05070E', .14); crisp(); now = {k for f in FR for k in (math.floor(turnover(T_(f))+1e-6), math.ceil(turnover(T_(f))-1e-6)) if 0 <= k < 5}; Rs = {}
    for k in now: r = empty('room%d' % k, (0, 0, 0)); ROOMS[k](r, FR, T_); bake(r, FR, [Matrix.Rotation(math.radians(72.*(k-turnover(T_(f)))), 4, 'X') for f in FR]); Rs[k] = r
    root, mt = phone(CACHE+'theirs-0.png', k=1.5); root.matrix_world = Matrix.Rotation(math.radians(83), 4, 'X') @ Matrix.Translation((0, 0, -.82)); im = [bpy.data.images.load(CACHE+'theirs-%d.png' % i) for i in range(5)]; tx = mt.node_tree.nodes[mt['tex']]
    def every(o):
        for c in o.children: yield c; yield from every(c)
    def each(f):
        p = turnover(T_(f)); tx.image = im[int(clamp(round(p), 0, 4))]
        for k, r in Rs.items(): off = abs(k-p) > .86; [setattr(c, 'hide_render', off or (abs(k-p) > .30 and c.name.split('.')[0] in ('clamp', 'jaw', 'hold', 'arm')) or (p-k > .17 and c.name.split('.')[0] in ('desk', 'top')) or (p-k > .12 and c.name.split('.')[0] in ('pages', 'cover'))) for c in every(r)]   # a table that leaves would pass between us and the telephone
    def fn(f):                                                                                # at the end the lens dives into the blue between two lines of the last message
        t = T_(f); u = ramp(t, 51, 59.6); d = mix(35.5, 32.5, t/60.)*math.exp(-4.35*u**1.7); v = smooth(ramp(t, 51, 58)); return dict(loc=(0., -d, mix(2.4, 1.08, v)), at=(0, 0, mix(1.2, 1.08, v)), lens=35, fstop=11., focus=(0, 0, 0), roll=0.)
    Cam(cam, fn, FR); return each, lambda f: dict(bloom=.02, vig=.12, contrast=1.10, sat=1.05, ink=.010)

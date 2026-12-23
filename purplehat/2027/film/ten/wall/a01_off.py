"""0-75. The plain white wall in the evening, cool and quiet, the title in relief. The projector snaps on, its light runs round the letters like a fast sun, then they sink into the wall.
570-720 ends here too: a08_dark uses evening()."""
from ten.wall.things import *
A = START['a01_off']; ON = 30
DUSK_D = (-.80, .46, -.42)
def evening(F, lvl, sky=None):
    """The light of the first frame. lvl(f): how much of it is there."""
    world('#1E5BFF', None, 1.); sky_level(F, lambda f: (.92*lvl(f) if sky is None else sky(f))); s = sun('dusk', DUSK_D, 1., '#FFEBB8', .8); vary(s.data, 'energy', F, lambda f: 5.4*lvl(f)); return s
OPEN_ = dict(loc=(0., -1010., 742.), at=(0., 0., 742.), roll=0., lens=35., fstop=11.)
def letter_pose(o, x, z, y=0.): return Matrix.Translation((x, y-TD/2-.4, z)) @ UP
def sweep_(t):
    """Where the projector stands: low on the left, then over the top and down on the right."""
    u = quint(ramp(t, 31, 60)); a = math.radians(mix(208, -28, u)); r = mix(760, 640, math.sin(math.pi*u)); return (r*math.cos(a)*1.05, -mix(250, 330, u), 800+r*math.sin(a)*.95)
def build(F):
    FR = list(F); cam = begin(35); M = plasters(); whole(M); ground(); L = title(M[0])
    B9 = START['a09_same']; lv = lambda f: 1. if f < ON else 0. if f < B9 else .0+1.*smooth(ramp(f, B9+7, B9+24))
    evening(FR, lv, lambda f: .92 if f < ON else mix(.92, .95, ramp(f, ON, ON+2)) if f < B9 else .10+.82*smooth(ramp(f, B9+1, B9+14)))
    p = spot('projector', (0, -900, 200), (0, 0, 800), 1., '#FFF8EC', 95, 2.5, .3); vary(p.data, 'energy', FR, lambda f: 0. if f < ON or f >= B9 else 5.2e7*(1+.5*math.exp(-(f-ON)/2.2))); Ms = []
    for f in FR: q = Vector(sweep_(f)); Ms.append(Matrix.Translation(q) @ (Vector((20*math.sin(f*.01), 0, 760))-q).to_track_quat('-Z', 'Y').to_matrix().to_4x4())
    bake(p, FR, Ms)
    for j, i, o, x, z, w in L:
        n = i+j*3; bake(o, FR, [letter_pose(o, x, z, (TD+3)*(quint(ramp(f, 50+n*1.0, 60+n*1.0)) if f < B9 else 0)-2.2*math.sin(math.pi*ramp(f, 46+n, 51+n))) for f in FR], [f < 61+n or f >= B9 for f in FR])
    global WHERE; WHERE = dict(w=(L[6][2], (0, 0, TD/2)), l=(L[9][2], (L[9][5], 0, TD/2)))
    pc = path_cam([(-3, OPEN_['loc'], OPEN_['at'], 0., 35, 11.), (28, OPEN_['loc'], OPEN_['at'], 0., 35, 11.), (44, (-70., -905., 770.), (6., 0., 775.), -1.5, 35, 11.), (60, (-215., -640., 745.), (28., 0., 742.), -4.5, 31, 11.), pose(75, P75), (79, (-306., -300., 622.), (84., 0., 540.), -6.4, 27, 11.)])
    pe = path_cam([(-3, (26., -985., 700.), (4., 0., 700.), 1.2, 35, 11.), (0, (26., -985., 702.), (4., 0., 702.), 1.2, 35, 11.), (30, OPEN_['loc'], OPEN_['at'], 0., 35, 11.), (48, OPEN_['loc'], OPEN_['at'], 0., 35, 11.)])
    Cam(cam, lambda f: pc(f) if f < B9 else pe(f-B9), FR); return None, lambda f: dict(bloom=.07, vig=.15, contrast=1.10, clean=.8, ev=.0)

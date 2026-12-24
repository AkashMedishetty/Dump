"""288-512: the sun goes on, the word falls apart, the lens passes over the rock. In it, as old as the rock, the PhE mark is cut; water runs through it, stroke after stroke, and fills the three pools. Evening, night: the water keeps the light of the sky. Then the lens drops down to the rock, and it is the hour before sunrise again."""
from ten.formation.rock import *
from ten.film import END
from ten.formation import f01_rock as R1, f02_shadow as R2
A = START['f04_mark']; BOUNCES = (3, 2); RUN = 326; YM = -150.; DOWN = 488          # water starts; the middle of the picture against the mark; the lens drops
def where(f):
    if f < 330: return R2.where(f)
    a0, e0 = R2.where(330); u = ramp(f, 330, 462); return a0+(352-a0)*smooth(u), e0+(-3.-e0)*smooth(u)
NOON = dict(DAY, sun=5.4, sunhex='#FFECD2'); MOOD = [(330, DAY), (350, NOON), (400, MORN), (438, EVE), (462, dict(NIGHT, sun=2., sunhex='#FFA050')), (478, NIGHT), (488, NIGHT), (511, DAWN)]
def build(F):
    FR = list(F); lo, hi = min(FR), max(FR); cam = begin(32); daytime(FR, lambda f: hours(f, MOOD), lambda f: where(f) if f < 490 else R1.SUN_(f-END), .5); gm = granite('g-ground'); done = []; gc = granite('g-mark', wet=wet_rim(done)); nt = gc.node_tree; bake_value(nt, done[0].outputs[0].path_from_id('default_value'), FR, [smooth(ramp(f, RUN+4, RUN+52)) for f in FR]); land(gm, gc)
    mo = sun('moon', -to_sun(58, 27), 1., '#6FA6FF', 1.); mo.visible_glossy = False; bake_value(mo.data, 'energy', FR, [1.5*smooth(ramp(f, 436, 466))*(1-smooth(ramp(f, 490, 506))) for f in FR])
    water(FR, lambda f: f-RUN, lambda f: .03*ramp(f, RUN, RUN+30)+.97*smooth(ramp(f, 402, 450)))
    m = granite('g-loose', streak=.5, crack=0); scatter(m, [(-760, 520, 84), (-640, 640, 40), (690, 560, 110), (800, 700, 52), (-790, -560, 120), (-640, -690, 46), (720, -640, 92), (590, -760, 40), (-300, 980, 70), (330, 1090, 58), (-820, -1240, 90), (840, -1180, 130), (1300, 300, 160), (1500, -500, 90), (1900, 400, 210), (2350, -300, 120), (2500, 600, 90), (1750, 900, 140), (2900, 100, 60)], 17)
    g = np.random.default_rng(6); st = principled('g-grass', '#A98647', rough=.8, spec=.1); grass([(x, y, -1) for x, y in ((-700, 470), (610, 500), (-720, -480), (650, -560), (-560, 760), (540, 800), (-420, -820), (380, -900), (120, 560), (-150, -520), (800, 60), (-810, 40))], st, h=(14, 38), n=46)
    if lo < 340: R2.field(); R2.surround(False)
    if hi > DOWN: R1.rocks(); R1.rake(FR, lambda f: ramp(f, 498, 511))
    CX, CY = C_DATE; v0 = {k: None for k in 'x'}; top = 2750.
    pc = path_cam([(270, (CX, CY-150, 2690), (CX, CY-150, 0), 0., 32, 11.), (300, (CX-120, CY-150, 2850), (CX-130, CY-150, 0), 0., 32, 11.), (318, (1700, YM, 3050), (1660, YM, 0), 3., 32, 11.), (340, (40, YM, 2790), (0, YM, 0), 0., 32, 11.), (400, (0, YM, 2730), (0, YM, 0), 0., 32, 11.), (484, (0, YM, 2600), (0, YM, 0), 0., 32, 11.), (492, (-10, 260, 1900), (0, 700, 0), 0., 30, 11.), (500, (-40, 860, 330), (0, 2300, 330), 0., 26, 11.), (507, (-60, 1038, 14.), (0, 3300, 540), 0., 24, 11.), (512, tuple(R1.PC(0)['loc']), tuple(R1.PC(0)['at']), 0., 24, 11.)])
    k0 = R1.PC(0); DF = float((Vector(k0['focus'])-Vector(k0['loc'])).dot((Vector(k0['at'])-Vector(k0['loc'])).normalized()))
    def fn(f):
        k = pc(f); d = (Vector(k['at'])-Vector(k['loc'])).normalized(); w = smooth((-d.z-.35)/.5); u = Vector((0, 0, 1))*(1-w)+Vector((0, 1, 0))*w; k['up'] = tuple((u-d*u.dot(d)).normalized()); k['focus'] = float(mix((Vector(k['at'])-Vector(k['loc'])).length if f < 500 else 900., DF, smooth(ramp(f, 499, 507)))); return k
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.08+.14*smooth(ramp(f, 420, 460))*(1-ramp(f, 490, 510)), thr=1.05, vig=.14, contrast=1.12, sat=1.05, ev=.45*smooth(ramp(f, 436, 470))+.5*smooth(ramp(f, 490, 510)))

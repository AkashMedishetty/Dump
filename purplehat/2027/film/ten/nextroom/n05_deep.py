"""228-276. Under the sea. Our light runs in the cable on the ground, the jellyfish close on the beat; the light jumps into one of them, and it shoots up like a rocket."""
from ten.nextroom.deep import *
A5 = START['n05_deep']; BOUNCES = (6, 3); JUMP = 25.; LOST = 42.5
def on_beat(t, ph=0.): u = ((t+ph) % 12)/12.; return float(math.sin(min(u*3.2, 1)*math.pi/2)**2*(1-smooth(ramp(u, .3, .95))))
def runs(f): t = f-A5; return 60.+16.*t
Y5 = 60.+16.*JUMP
def hero(f):
    t = f-A5; u = max(0., t-JUMP-3.); return np.array([float(course(Y5)), Y5, 58.+3.*math.sin(t*.12)-5.*smooth(ramp(t, JUMP, JUMP+3))+3.1*u**2.05])
def shut(f): t = f-A5; return on_beat(t) if t < JUMP-1 else mix(.0, 1., smooth(ramp(t, JUMP, JUMP+3))) if t < JUMP+3 else 1.-.55*smooth(ramp(t, JUMP+3, JUMP+8))+.45*on_beat(t*3.)
_e = path_ = None
def eye(f):
    """The lens: low over the cable, then it stops, looks up after the one that leaves and is drawn up with it, until it is too fast: it leaves the picture at the top, and in shot 06 comes in at the bottom."""
    t = f-A5; y = np.interp(t, (-3, 0, 10, 20, 27, 34, 51), (-60, -20, 120, 250, 318, 350, 365)); x = float(course(y))+24.*(1-ramp(t, 12, 26)); hz = hero(min(f, A5+LOST))[2]; z = 34.+8*ramp(t, 8, 24)+max(0., (hz-150.))*smooth(ramp(t, 32, 42))+9.*max(0., t-LOST); return np.array([x, y, z])
def look_(f): t = f-A5; h = hero(min(f, A5+LOST)); h = h-np.array([0., 0., .9*max(0., t-LOST)**1.7]); a = np.array([float(course(eye(f)[1]+150)), eye(f)[1]+150, 26.]); u = smooth(ramp(t, 9, 23)); return a+(h+np.array([0, 0, -10.])-a)*u
def build(F):
    FR = list(F); T_ = lambda f: f-A5; cam = begin(24); world('#0A1A44', '#010208', .10); crisp(); sand(); cable(FR, lambda f: runs(f) if T_(f) < JUMP else Y5+18.*(T_(f)-JUMP)*0); jelly(FR, 'hero', 21., hero, shut, '#D6E4FF', 2, 5.2, lambda f: (.30*(1-smooth(ramp(T_(f), JUMP, JUMP+7))), .10*(1-smooth(ramp(T_(f), JUMP, JUMP+7)))))
    for i, (x, y, z, R, ph) in enumerate(((-96, 250, 92, 23, 0), (88, 330, 118, 30, 0), (-60, 560, 150, 40, 0), (150, 640, 170, 46, 0), (-190, 480, 190, 34, 0), (30, 820, 210, 52, 0), (-20, 60, 96, 13, 0), (-150, 880, 372, 40, 0), (70, 1010, 430, 46, 0), (-10, 760, 330, 24, 0))): jelly(FR, 'j%d' % i, R, lambda f, x=x, y=y, z=z, i=i: np.array([x+4*math.sin(T_(f)*.05+i), y, z+7.*on_beat(T_(f)-3)+.25*T_(f)]), lambda f, ph=ph: on_beat(T_(f), ph), ('#BFD4FF', '#A9C6FF', '#CFDDFF')[i % 3], 5+i, 4.4, (.34+.16*math.sin(i*2.3), .14*math.cos(i*1.7)))
    snow(FR, ((-260, 260), (-40, 900), (4, 330)), 1100); l = area('rov', (-460, 330, 150), (60, 430, 60), 8, 1.5e7, '#E6EFFF', 8); l.visible_camera = False; l2 = area('rov2', (420, 60, 120), (0, 360, 60), 8, 2.2e6, '#5C8CFF', 8); l2.visible_camera = False
    h = bpy.data.lights.new('spark', 'POINT'); h.color = lin('#FFD9A0'); h.shadow_soft_size = 3.; o = bpy.data.objects.new('spark', h); bpy.context.collection.objects.link(o); bake(o, FR, [Matrix.Translation(tuple(hero(f)+np.array([0, 0, 4.]))) for f in FR]); bake_value(h, 'energy', FR, [0. if T_(f) < JUMP else 260000.*min(1., (T_(f)-JUMP)*.6) for f in FR]); o.visible_camera = False; b = bpy.data.lights.new('run', 'POINT'); b.color = lin('#6FA4FF'); b.shadow_soft_size = 2.; q = bpy.data.objects.new('run', b); bpy.context.collection.objects.link(q); bake(q, FR, [Matrix.Translation((float(course(min(runs(f), Y5))), min(runs(f), Y5)-8, 15.)) for f in FR]); bake_value(b, 'energy', FR, [90000.*(1-ramp(T_(f), JUMP, JUMP+3)) for f in FR]); q.visible_camera = False
    core = ball('kern', 3.4, glow('d-kern', '#FFE7C0', FR, lambda f: 0. if T_(f) < JUMP else 60.*min(1., (T_(f)-JUMP)*.6)), seg=32); bake(core, FR, [Matrix.Translation(tuple(hero(f)+np.array([0, 0, 5.]))) @ Matrix.Scale(.01 if T_(f) < JUMP else 1., 4) for f in FR])
    Cam(cam, lambda f: dict(loc=tuple(eye(f)), at=tuple(look_(f)), lens=24, fstop=8., focus=tuple(look_(f)), roll=0.), FR); return None, lambda f: dict(bloom=.02, vig=.12, contrast=1.10, sat=1.04, ink=.010)

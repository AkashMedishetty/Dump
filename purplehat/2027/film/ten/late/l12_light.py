"""828-888. The stars that went into the hole come back as snow. Very far away one lamp that somebody has left on. We go towards it, faster and faster."""
from ten.late.door import *
A = START['l12_light']; T_ = lambda f: f-A
def pose(f): t = T_(f); y = float(spline(t, [(-4, -64.), (0, -63.), (18, -52.), (40, -26.), (60, -7.5), (66, -4.6)])); u = ramp(t, 0, 60); return dict(loc=(.10-.05*u, y, .62-.22*u), at=(.12, 0, 1.45-.15*u), lens=34., fstop=11., focus=(0, 0, 1.2), roll=1.2*math.sin(t*.09))
def only(light, thing):
    """This light falls on this thing and on nothing else."""
    c = bpy.data.collections.new('only'); c.objects.link(thing); light.light_linking.receiver_collection = c
def build(F):
    FR = list(F); cam = begin(34); cam.data.clip_start = .02; cam.data.clip_end = 400; world('#030610', '#010204', .10); h = House(inside=False, near=False); lo, hi = h.box; h.lo.location = ((lo[0]+hi[0])/2, lo[1]+.06, lo[2]+.05); h.lamp.energy = 170.; bake(h.h, FR, [Matrix.Translation((-DW/2, .10, 0))]*len(FR)); sun('moon', Vector((.30, .80, -.50)), .05, '#9DB9FF', .6); sn = Snowfall(5200, (7., 9., 5.), 12, (.004, .011)); g = area('glim', (.9, -7., 3.4), (.0, -13., 0.), 1., 60., '#FFD9A6'); g.visible_camera = False; Cam(cam, pose, FR); k = bpy.data.lights.new('eye', 'POINT'); k.shadow_soft_size = .3; k.color = lin('#BFD0FF')[:3]; o = link(bpy.data.objects.new('eye', k)); k.energy = 24.; only(o, sn.c); bake(o, FR, [Matrix.Translation(Vector(pose(f)['loc'])+Vector((-.8, 1.2, 1.6))) for f in FR])
    return (lambda f: sn.lay(f, cam.matrix_world.translation, .5)), lambda f: dict(haze=0., bloom=.05, halo=.02, vig=.10, contrast=1.1, ink=.006, ev=.3)

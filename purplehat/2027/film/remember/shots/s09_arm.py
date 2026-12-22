"""284-342. One gold edge in the dark. A forearm. The hairs rise in a wave from the elbow to the wrist, where a woven blue band says: Remember this."""
from remember.world import *
from remember.arm import *
FRONT = lambda f: float(keys(f, [(290, -16), (300, -11.5, smooth), (316, 1.5, lambda t: t), (326, 10, out3)]))
def build(F):
    fine = bpy.context.scene.render.resolution_percentage >= 60; arm = Arm(skin=mat_skin(), hair=mat_hair(), step=.026 if fine else .038); bd = band(); a, b, c = light(bd); e0 = [o.data.energy for o in (a, b, c)]; cam_ = camera(lens=85); cam_.data.clip_start = .5
    fillo = next(o for o in bpy.data.objects if o.name.startswith('fill')); f0_ = fillo.data.energy
    def each(f):
        fr = FRONT(f); fl = .16*settle(f, 318, .9, 5.)*(f >= 318); arm.set(lambda y, an, l: np.clip((fr-y+.5*l)/3.0, 0, 1)**1.4*(1+fl), .012*math.sin(f*1.7)*ramp(f, 300, 312))
        k = smooth(ramp(f, 283, 296)); a.data.energy = e0[0]*(.02+.98*k)*(1+.05*math.sin(f*.31)); b.data.energy = e0[1]*smooth(ramp(f, 292, 312)); fillo.data.energy = f0_*smooth(ramp(f, 290, 316)); c.data.energy = e0[2]*(.05+.95*smooth(ramp(f, 304, 316)))
    K = [(284, (-5.4, -9.4, 19, -3.7, -8.6, .4, 46)), (300, (-4.6, -7.4, 22, -3.0, -6.6, .4, 40)), (316, (-1.0, -2.2, 34, -.5, -1.6, 0, 22)), (342, (.1, -1.1, 36.5, 0, -1.0, 0, 15))]
    def cam(f):
        v = spline(f, K); g = math.radians(v[6]); near = ramp(f, 298, 314); return dict(loc=tuple(v[:3]), at=tuple(v[3:6]), up=(math.sin(g), math.cos(g), 0), lens=85, fstop=.30, focus=float(mix(v[2]-.5, v[2]-2.15, smooth(near))))
    Cam(cam_, cam, F); return each, lambda f: dict(bloom=.10, thr=.9, halo=.05, vig=.25, lilac=0.)

"""54-84. Through the glass: the blue is one point of the Send button, the button and "Ma" are towers of red, green and blue light, and we fall between them."""
from ten.nextroom.city import *
A2 = 54; BOUNCES = (4, 3)
def lens_(cam, FR):
    def fn(f): l, down, mm = way(f-A2); a = math.radians(down); up = (0, math.sin(a), math.cos(a)); d = Vector((0, math.cos(a), -math.sin(a))); L_ = Vector(l); return dict(loc=tuple(L_), at=tuple(L_+d*20), up=up, lens=mm, fstop=16., focus=60., roll=0.)
    Cam(cam, fn, FR)
def daystar(k=1.):
    """One hard light over the city, low, from behind on the left; the shadows run ahead of us."""
    s = sun('star', (.62, .62, -.46), 9.*k, '#FFF4E4', .35); return s
def build(F):
    FR = list(F); cam = begin(24); world('#0E1B4A', '#02040A', .12); t1 = FR[-1]-A2; t0 = FR[0]-A2; crisp_(); near = (lambda x, y: (np.abs(x) < 170)) if t0 > 20 else (lambda x, y: x == x); towers(near); avenue(FR); board(FR, 236., V3) if t1 > 4 else None; daystar(); lens_(cam, FR); return None, lambda f: dict(bloom=.02, vig=.12*ramp(f-A2, 0, 4), contrast=1.10, sat=1.04, ink=.010, ev=-1.15*(1-ramp(f-A2, 0, 4)))
def crisp_(): bpy.context.scene.render.motion_blur_shutter = .28

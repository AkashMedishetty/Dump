"""558-618. All of it at once, at night, everything on. The lens comes to rest exactly where the film began. Then every lamp goes out, and for one beat there is nothing."""
from room.night import *
A = START['r12_all']
def cam_all(t):
    """From just behind the ribbon up to the pose of the first line."""
    e = quint(ramp(t, -36, 40)) if False else smooth(ramp(t, -12, 44)); k = frame((0, 0, 0), 90., 21., 460., .615, lens=26); l0, a0 = np.array([0., -560., 128.]), np.array([0., -100., 118.]); l1, a1 = np.array(k['loc']), np.array(k['at']); return dict(loc=tuple(l0+(l1-l0)*e), at=tuple(a0+(a1-a0)*e), lens=40+(26-40)*smooth(ramp(t, -12, 26)), fstop=mix(1.2, 5.6, e), focus=mix(560., 700., e), roll=2.2*math.sin(math.pi*ramp(t, -8, 40)))
def build(F):
    off = lambda t, r: (1.-ramp(t, 47.5+.35*r, 50+.35*r))*(.9+.1*math.exp(-((t % 12)/4.))); w, each0 = night_hall(F, A, off)
    def each(f): each0(f)
    w.camera(lambda f: cam_all(f-A), F); return each, grade(w, bloom=.12, thr=1.0, haze=.0)

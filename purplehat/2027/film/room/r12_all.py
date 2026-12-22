"""558-618. All of it at once. From above, the rows stand exactly as they were drawn; the lens dives through the lamps to the last row. On the stage a hand of light conducts, closes, and every lamp goes out. For one beat there is nothing."""
from room.night import *
A = START['r12_all']
def cam_all(t):
    e = smooth(ramp(t, -5, 28)); e2 = smooth(ramp(t, 1, 30)); s = ramp(t, 22, 60); l0, l1 = np.array([0., 470., 806.]), np.array(HERO['loc']); y = l0[1]+(l1[1]-l0[1])*e; z = l0[2]+(l1[2]-l0[2])*e; return pose((0., y+26*s, z), mix(86., HERO['dip'], e2), mix(18., HERO['lens'], e), 4., mix(760., 1050., e), 3.5*math.sin(math.pi*ramp(t, -5, 28)))
def build(F):
    off = lambda t, r: (1.-ramp(t, 47.6+.30*r, 49.6+.30*r))*(.93+.07*math.exp(-((t % 12)/4.))); con = lambda t: 1.-smooth(ramp(t, 40, 47)) ; w, each = night_hall(F, A, off, con, wave=lambda t: (9*math.sin((t-6)*math.pi/12)*(1-ramp(t, 34, 42)), 4*math.sin(t*.2))); w.camera(lambda f: cam_all(f-A), F); return each, grade(w, bloom=.14, thr=1.0, fade=.02)

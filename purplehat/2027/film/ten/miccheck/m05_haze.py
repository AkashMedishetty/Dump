"""240-270: "Check," haze rolls in, forty moving lights wake up and sweep. 270-300: "check." A heavy marigold garland drops round the microphone's neck and swings."""
from ten.miccheck.things import *
A = START['m05_haze']; BOUNCES = (3, 1); TREE = False; G = 38
def aim_(f, i, n, y):
    t = f-A; w = smooth(ramp(t, 3, 13)); u = (i-(n-1)/2)/n; r = {-420: 0, 120: 1, 640: 2, 1080: 3}[int(y)]; s = math.sin((t-8)*.075+i*.55+r*1.3); return 90*(1 if u > 0 else -1)*(1-.0*w)+30*math.sin(r+t*.04), mix(4, (18+26*s if y > 0 else 12+20*s)*(1 if u > 0 else 1), w)
def on(f, g): t = f-A; h = 2+g*1.25; return 0. if t < h else (.75+.55*math.exp(-(t-h)/3.))
def drop(f):
    t = f-A; 
    if t < G: return (62*(1-((t-27)/11.)**2) if t > 27 else 62., 1., 0., 0.)
    k = t-G; return (1.6*math.exp(-k/2.5)*math.cos(k*1.5), math.exp(-k/2.2)*.8, .30*math.exp(-k/22.)*math.sin(k*.42), -.20*math.exp(-k/20.)*math.sin(k*.42+.5))
def build(F):
    FR = list(F); T_ = lambda f: f-A; bpy.context.scene.cycles.transparent_max_bounces = 40; cam = begin(24); H = Hall('blue', FR, front=False, wash=lambda f: mix(1., .62, smooth(ramp(T_(f), 0, 14))), cone=1.); Mic(parent=H.root); strewn(H, FR=FR); truss_lights(H, FR, aim_, on, k=.55); fog(H, FR, lambda f: smooth(ramp(T_(f), 0, 22)))
    if T_(FR[len(FR)//2]) >= 30: garland(H, FR, drop)
    pc = path_cam([(-3, (-34, -150, 84), (-20, 0, 196), 0., 21, 5.6, (0, 0, 150)), (14, (-30, -138, 78), (-19, 0, 206), 2., 20, 5.6, (0, 0, 150)), (29.4, (-26, -120, 74), (-17, 0, 208), 4., 20, 5.6, (0, 0, 150))]) if T_(FR[len(FR)//2]) < 30 else path_cam([(29.6, (-20, -100, 164), (-11, 0, 150), -3., 32, 4., (0, -8, 146)), (38, (-18, -92, 152), (-10, 0, 140), -1., 32, 4., (0, -8, 136)), (62, (-14, -80, 140), (-9, 0, 134), 1., 32, 4., (0, -8, 130))]); Cam(cam, lambda f: pc(T_(f)), FR)
    return None, lambda f: dict(bloom=.18, thr=1.1, vig=.16, contrast=1.07, ink=.03)

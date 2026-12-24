"""234-338: stillness, dust in the sun. Then the radio: is anybody there? Nobody moves. A ring of flowers sinks down its aerial, and its own knob turns to zero."""
from ten.dasara.things import *
BOUNCES = (4, 2); CALL = ((247, 270), (279, 295)); OFF = 312
def on(f): return max([clamp((f-a+1)/1.5)*(1-clamp((f-b)/2.)) for a, b in CALL])
def led(f): return on(f)*(.55+.45*math.sin(f*1.9+math.sin(f*.7)*2)) if f < OFF else 0.
def disp(f): return (.35+.65*on(f) if 246 <= f < OFF else 0.)*(1-ramp(f, OFF-1, OFF+1))
def knob(f): return -150*(1-smooth(ramp(f, 303, OFF))) if f < OFF else 3.*math.exp(-(f-OFF)/2.)
def height(f): return 15.4-.05*max(0, f-250)*0-5.0*smooth(ramp(f, 291, 306))*1.+.18*math.sin(max(f-306, 0)*1.1)*math.exp(-max(f-306, 0)/3.)
def build(F):
    FR = list(F); cam = begin(45); morning((0, 0, 0), FR=FR, sway=lambda f: 1.2*math.sin(f*.06)); case(FR, lambda f: 100., lambda f: 1.); T = tools(FR, led=led, disp=disp, turn=knob); K = flowers_on(FR); ring_on_aerial(FR, K, height, tilt=lambda f: 9+5*math.sin(f*.5)*smooth(ramp(f, 291, 296))*(1-ramp(f, 306, 312)))
    bake(T['walkie'], FR, [Matrix.Translation((WT[0]+.045*on(f)*math.sin(f*2.6), WT[1], .03*on(f)*math.sin(f*3.1))) for f in FR]); motes(FR, ((-14, 30), (-30, 24), (2, 32)))
    w = Vector((WT[0], WT[1], 0)); pc = shots([(233, tuple(w+Vector((-15., -46., 25.))), tuple(w+Vector((-1.5, 0, 5.0))), -3., 46, 8., tuple(w+Vector((0, -1.8, 6))), None), (246, tuple(w+Vector((-10., -45., 19.))), tuple(w+Vector((-.6, 0, 4.8))), 0., 48, 8., tuple(w+Vector((0, -1.8, 6))), smooth), (292, tuple(w+Vector((-5., -42., 17.))), tuple(w+Vector((0, 0, 5.0))), 0., 47, 8., tuple(w+Vector((0, -1.5, 8))), None), (304, tuple(w+Vector((-4., -32., 23.))), tuple(w+Vector((0, 0, 4.6))), 1., 42, 8., tuple(w+Vector((-.6, -.6, 9))), smooth), (341, tuple(w+Vector((-2., -30., 23.))), tuple(w+Vector((0, 0, 4.6))), 0., 43, 8., tuple(w+Vector((-.6, -.6, 9))), None)])
    Cam(cam, pc, FR); return None, lambda f: dict(bloom=.10, vig=.16, contrast=1.09, sat=1.02)

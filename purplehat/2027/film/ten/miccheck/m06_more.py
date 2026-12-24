"""300-440: a shot every two beats. Bubbles, velvet, a mirror ball, two hundred chairs, a carpet, sparks, a banner. The microphone does nothing."""
from ten.miccheck.things import *
BOUNCES = (4, 2); TREE = False
def which(F): f = sorted(F)[len(F)//2]; return next((s, a) for s, a, b in CUTS if a <= f < b)
def snap(t, d, k):
    """A chair that lies on its back jumps up, opens and stands; the wave runs out from the microphone."""
    s = t-(d-330)/105.-1.2*hash1(k); u = ramp(s, 1, 6); w = ramp(s, 2.5, 7); return (1-out3(w), 0, 0) if False else dict(q=1-back(w, 1.2) if w < 1 else 0., tip=1-out3(u), hop=26*math.sin(math.pi*ramp(s, 1, 8)))
def build(F):
    FR = list(F); s, A = which(FR); T_ = lambda f: f-A; bpy.context.scene.cycles.transparent_max_bounces = 40; cam = begin(24); w = s.split('_')[1]; al = lambda f, i, n, y: (90*(1 if i > n/2 else -1)+25*math.sin(i+f*.05), 20+24*math.sin((f-240)*.07+i*.6+y*.01)); lit = lambda f, g: .8; gr = dict(bloom=.15, thr=1.1, vig=.15, contrast=1.07, ink=.03)
    kw = dict(bubbles=dict(wash=lambda f: 1.05, front=False), curtain=dict(front=False, wash=lambda f: 1.2, fill=3.2, rim=.4), ball=dict(front=False, wash=lambda f: .55, fill=.6), chairs=dict(wash=lambda f: 1.1, rim=.12), carpet=dict(front=False, wash=lambda f: 1.15), sparks=dict(front=False, wash=lambda f: .8, fill=.6), banner=dict(front=False, wash=lambda f: .95))[w]; H = Hall('blue', FR, **kw); mi = Mic(parent=H.root); ga = garland(H, [FR[0]], lambda f: (0, 0, 0, 0)); turn = math.pi if w == 'chairs' else 0.; mi.neck.rotation_euler = (0, 0, turn); ga.rotation_euler = (0, 0, turn); strewn(H, FR=FR); rows = ((120, 10), (640, 10))
    if w == 'bubbles':
        truss_lights(H, FR, al, lit, rows=rows, k=.5); pipes(H, FR, lambda *a: 1., lambda f: -200); cards(H); bubbles(H, FR, lambda f: T_(f)*1.5+20, [(-46, -62, 128, 12.5), (-78, -20, 176, 14), (34, -72, 176, 9.), (-22, 30, 205, 12), (52, 10, 118, 11), (-64, 40, 236, 13), (20, 60, 236, 11), (76, 60, 204, 13)], 34)
        K = [(-3, (-24, -172, 142), (-14, 0, 162), -3., 25, 4.5, (0, -20, 150)), (22, (6, -158, 150), (0, 0, 168), 3., 25, 4.5, (0, -20, 150))]
    if w == 'curtain':
        truss_lights(H, FR, lambda *a: (0, 6), lit, rows=((130, 10), (900, 10)), k=.5); pipes(H, FR, lambda *a: 1., lambda f: -100+T_(f)*36); cards(H); curtain(H, FR, lambda f: ramp(T_(f), 2, 15)); l = area('gold', (0, 520, 40), (0, 640, 420), 500, 2.2e6, '#FFA63A', 60); l.visible_glossy = False
        K = [(-3, (-20, -210, 96), (-10, 0, 196), 0., 21, 5.6, (0, 0, 150)), (22, (-12, -160, 104), (-6, 0, 204), 0., 21, 5.6, (0, 0, 150))]
    if w == 'ball':
        pipes(H, FR, lambda *a: 1., lambda f: -200); cards(H); truss_lights(H, FR, al, lit, rows=((560, 10),), k=.35); pl = lambda f: (-52., 60., 236+420*(1-back(ramp(T_(f), 0, 9), 1.1))); mirror_ball(H, FR, pl, lambda f: 40+T_(f)*3.2, lit=lambda f: ramp(T_(f), 2, 9)); [setattr(area('bspot', (x, -300, 560), (-52, 60, 236), 40, 2.4e6, hx), 'visible_glossy', True) for x, hx in ((-380, '#FFFFFF'), (330, '#FFB452'))]
        K = [(-3, (30, -190, 108), (-14, 0, 196), -4., 23, 5.6, (-10, 0, 170)), (22, (10, -176, 100), (-20, 0, 192), 2., 23, 5.6, (-10, 0, 170))]
    if w == 'chairs':
        chairs(H, FR, lambda f, d, k: tuple(snap(T_(f), d, k)[n] for n in ('q', 'tip', 'hop'))); truss_lights(H, FR, al, lit, rows=((-420, 10), (-1100, 10)), k=.4)
        K = [(-3, (-40, 128, 226), (6, -200, 132), 3., 22, 5.6, (0, -200, 100)), (22, (-10, 140, 250), (0, -200, 126), -1., 22, 5.6, (0, -200, 100))]
    if w == 'carpet':
        l = area('aisle', (0, -900, 620), (0, -620, 0), 420, 3.6e6, '#DCE8FF', 900); l.visible_glossy = False
        pipes(H, FR, lambda *a: 1., lambda f: -200); cards(H); truss_lights(H, FR, al, lit, rows=((-420, 10), (560, 10)), k=.35); chairs(H, [FR[0]], lambda f, d, k: (0, 0, 0), rows=10, half=4); L_ = laid_end(); x = lambda f: L_*(.35+.65*(1-(1-ramp(T_(f), 0, 18))**1.5)); carpet(H, FR, x)
        K = [(-3, (-40, -1300, 74), (0, -700, 66), -6., 22, 8., (0, -1050, 20)), (6, (-36, -790, 62), (0, -260, 72), -4., 22, 8., (0, -560, 30)), (14, (-32, -320, 50), (0, 0, 104), -2., 22, 8., (0, -90, 40)), (22, (-28, -225, 44), (0, 0, 112), 0., 22, 8., (0, -20, 80))]
    if w == 'sparks':
        pipes(H, FR, lambda *a: 1., lambda f: -200); cards(H); carpet(H, [FR[0]], lambda f: laid_end()); sparks(H, FR, lambda f: (T_(f)+1.)*1.35, xs=(-112., 112.), y=20.); truss_lights(H, FR, al, lit, rows=((640, 10),), k=.4)
        K = [(-3, (0, -300, 70), (0, 0, 176), 0., 22, 5.6, (0, 0, 130)), (22, (0, -250, 84), (0, 0, 176), 0., 22, 5.6, (0, 0, 130))]; gr.update(bloom=.22)
    if w == 'banner':
        carpet(H, [FR[0]], lambda f: laid_end()); truss_lights(H, FR, al, lit, rows=((120, 10), (900, 10)), k=.4); sparks(H, FR, lambda f: 60+T_(f)*1.35, xs=(-170., 170.), y=120.); in_air(H, FR, lambda f: T_(f)*1.6, 2200, box=(-600, 600, -260, 320, 0, 700)); l = area('ban', (-200, -200, 640), (0, 330, 480), 200, 2.6e6, '#FFFFFF'); l.visible_glossy = False
        def dn(f): t = T_(f); u = ramp(t, 0, 8); return (max(.02, u*u), (.55*u if t < 8 else .55*math.exp(-(t-8)/5.)*math.cos((t-8)*.75)))
        banner(H, FR, dn); K = [(-3, (-26, -200, 122), (-8, 0, 206), -3., 21, 5.6, (0, 40, 180)), (22, (-4, -176, 112), (0, 0, 208), 0., 21, 5.6, (0, 40, 180))]
    pc = path_cam(K); Cam(cam, lambda f: pc(T_(f)), FR); return None, lambda f: gr

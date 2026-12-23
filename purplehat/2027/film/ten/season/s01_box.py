"""0-52: a white box in low sun, "Lanyards 2027". The lid lifts a little, falls shut, lifts again: a clip looks out, left, right. 494-520: the lens is in the dark of the box; the lid goes up, light falls in, the lens backs out over the edge and stands where the film begins."""
from ten.season.things import *
from ten.season import s02_climb as NEXT
BOUNCES = (4, 2)
def lid(t):
    """How far the lid is open, degrees. The same at 0 and at 520."""
    if t < 0: return mix(5, 25, smooth(ramp(t, -30, -23)))-18*smooth(ramp(t, -8, 0))-2*0
    a = 7+3.5*math.sin(t*1.1)*ramp(t, 0, 3)*(1-ramp(t, 9, 10)) if t < 10 else 0.
    if t >= 10: d = t-10; a = 7*(1-in2(ramp(t, 10, 13)))+1.6*math.exp(-max(0, t-13)/2.)*abs(math.sin(max(0, t-13)*1.0)); a += 22*back(ramp(t, 17, 25), 1.4)+.9*math.sin(t*.7)*ramp(t, 26, 28); a -= 19*in2(ramp(t, 44, 48))
    return a
def peek(t):
    """How far the clip is out (0..1) and where it looks (degrees)."""
    return back(ramp(t, 19, 28), 1.5)*(1-in2(ramp(t, 42, 47))), 48*(-smooth(ramp(t, 29, 32))+2*smooth(ramp(t, 35, 38))-smooth(ramp(t, 41, 44)))
def build(F):
    FR = list(F); T_ = lambda f: f-520 if f >= 300 else f; cam = begin(50); room(FR); b, hinge = box(); b.location = (*BOXAT, 0); M = []; jl = [[], []]
    for f in FR:
        t = T_(f); sh = 0 if t < 26 else .8*math.sin(t*1.57)*(ramp(t, 45, 47)); M.append(Matrix.Translation((*BOXAT, 0)) @ Matrix.Rotation(math.radians(sh*.8+NEXT.fall(t)*0), 4, 'Y'))
    e = Vector((BOXAT[0], BOXAT[1]-BY/2, 0)); bake(b, FR, [m if T_(f) < 50 else Matrix.Translation(e) @ Matrix.Rotation(math.radians(NEXT.fall(f)), 4, 'X') @ Matrix.Translation((0, BY/2, 0)) for f, m in zip(FR, M)]); bake(hinge, FR, [Matrix.Translation((0, BY/2+.5, BZ+.6)) @ Matrix.Rotation(math.radians(-lid(T_(f))), 4, 'X') for f in FR]); heap(b, 64, 4, 23.)
    # the one that looks out
    g = 1.35; m_ = 34; cm = link(bpy.data.objects.new('clip', clip_mesh()), b); Q, MC = [], []
    for f in FR:
        t = T_(f); u, look = peek(t) if t > 0 else (0., 0.); x = 11.; yf = -BY/2; z1 = 27+u*14.5; tip = Vector((x+math.sin(math.radians(look))*6*u, yf-8.5*u+4*(1-u), z1)); P = bez((x-9, 8, 17), (x-3, -4, 23), (x, yf+9, 25+4*u), (x, yf+2.0, 30+8.5*u), tuple(tip), n=14); P, _ = along(P, 1.); P = np.stack([np.interp(np.linspace(0, len(P)-1, m_), np.arange(len(P)), P[:, i]) for i in range(3)], 1); T = unit(np.gradient(P, axis=0)); S = unit(np.cross(T, np.array([0, .2, 1.])+0*T)); S = unit(S*0+np.array([1, 0, 0.])-T*T[:, :1]); a = math.radians(look)*np.linspace(0, 1, m_)[:, None]**3; N_ = np.cross(S, T); S2 = S*np.cos(a)+N_*np.sin(a); N2 = N_*np.cos(a)-S*np.sin(a); gp = (g*(1-np.linspace(0, 1, m_)**2)+.15)[:, None]; Q.append(np.stack([bands(P-S2*gp, S2, N2, 2.3, .14) if 0 else bands((P-S2*gp)[None], S2[None], N2[None], 2.3, .14)[0], bands((P+S2*gp+N2*.12)[None], S2[None], N2[None], 2.3, .14)[0]]))
        d = Vector((math.sin(math.radians(look))*.9, -1.0, -.10+.25*math.sin(t*.35))).normalized(); zc = d; xc = Vector((0, 0, 1)).cross(zc).normalized()*-1; yc = zc.cross(xc); R_ = Matrix((xc, yc, zc)).transposed().to_4x4(); MC.append(Matrix.Translation(Vector(P[-1])) @ R_)
    o = ribbons_mesh('looker', Q[0], [0, 0], ribbon_mat(), 2.3, b); shape_anim(o, FR, [q.reshape(-1, 3) for q in Q]); s = o.modifiers.new('t', 'SOLIDIFY'); s.thickness = .12; bake(cm, FR, MC)
    area('fill', (260, -480, 330), (0, 0, 130), 260, 300000., '#A9C4FF').visible_glossy = False; area('rim', (330, 210, 300), (0, -150, 20), 120, 420000., '#FFD9A6').visible_glossy = False
    if min(FR) >= 300: q_ = area('in', (0, BOXAT[1]-14, 34), (0, BOXAT[1]+16, 18), 50, 5200., '#FFF1DC', 8); q_.visible_camera = q_.visible_glossy = False          # the light that falls in under the lid
    y = BOXAT[1]; P0 = (20, y-232, 40); K = path_cam([(-28, (0, y+6, 28.6), (0, y+40, 23), 0., 22, 11., (0, y+20, 22)), (-19, (0, y-2, 29.6), (0, y+34, 24), 0., 22, 11., (0, y+16, 22)), (-13, (1, y-24, 38), (0, y+14, 24), 2., 24, 11., (0, y, 24)), (-7, (10, y-112, 50), (0, y-6, 20), 3., 36, 11., (0, y-20, 22)), (0, P0, (0, y-20, 4), 0., 50, 11., (0, y-21, 22)), (3, (19, y-230, 39.6), (0, y-20, 4.2), 0., 50, 11., (0, y-21, 22)), (20, (17, y-214, 39), (1, y-20, 6), -.4, 50, 11., (4, y-24, 28)), (32, (20, y-122, 45), (9, y-22, 27), .6, 50, 11., (11, y-30, 39)), (42, (15, y-116, 44), (9, y-22, 27), -.4, 50, 11., (11, y-30, 39)), (50, (3, -356, 34), (0, -222, 15), 0., 35, 8., (0, -240, 15)), (TIP+1, (0, -370, 15), (0, -236, 12), -2., 32, 8., (0, -255, 10))])
    Cam(cam, lambda f: K(T_(f)), FR); return None, lambda f: dict(ev=-.08, bloom=.08, vig=.13, contrast=1.07, sat=1.03)

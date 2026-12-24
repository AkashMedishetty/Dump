"""348-396 July. A blue hall in the afternoon sun. Hundreds of white chairs lie on their backs; in one move they stand up: the digits."""
from ten.year27.things import *
A = START['y07_chairs']; K_ = 1.62; EL = 52.
def chair():
    """A moulded white shell on four slim legs. Feet on z = 0, it looks towards -y, 46 wide, 80 high."""
    prof = [(-23, 44.5), (-22, 46.2), (-14, 45.4), (-4, 44), (6, 43.4), (14, 44.2), (18.5, 48), (21, 55), (23, 64), (25, 73), (26.5, 79), (27, 80.5)]; hw = [19, 20.5, 22, 22.8, 23, 22.8, 22.4, 22, 21.6, 20.6, 18.5, 15.5]; n = 9; V, F = [], []
    for i, ((y, z), w) in enumerate(zip(prof, hw)):
        for j in range(n): u = (j/(n-1)-.5)*2; c = abs(u)**2.6; q = ramp(i, 5, 8); V.append((u*w, y-5.5*c*q+0*c, z+4.2*c*(1-q)*(1 if i > 1 else .4)))
    F = [(i*n+j, i*n+j+1, (i+1)*n+j+1, (i+1)*n+j) for i in range(len(prof)-1) for j in range(n-1)]; w_ = principled('y-shell', '#FAFAF8', rough=.32, spec=.5); lg = principled('y-legs', '#E9EDF6', rough=.35, metal=.0, spec=.6); o = mesh_obj('shell', V, F, w_, True); m = o.modifiers.new('t', 'SOLIDIFY'); m.thickness = 1.1; m = o.modifiers.new('s', 'SUBSURF'); m.render_levels = m.levels = 1; me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); parts = [(np.array([v.co[:] for v in me.vertices]), [tuple(p.vertices) for p in me.polygons], 0)]
    for sx in (-1, 1):
        for a, b in (((sx*15, -13, 44), (sx*21, -21, 0)), ((sx*15, 12, 43), (sx*21, 23, 0))): v, f = tube_part(a, b, 1.25, 10, .9); parts.append((v, f, 1))
    return link_out(merged('chair', parts, [w_, lg], True))
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(50); e = math.radians(EL); L = Lens(K_, 50, (0, -math.cos(e), math.sin(e)), at=(0, 0, 30), fstop=11., size=.8); s_ = daylight(az=200, el=36, power=5.6, hex_='#FFE7C4', angle=.5); gobo(s_, (0, 0, 0), 2600, (4, 4), (820., 820.), 26., 0, 5, 100, (0, 700), 9000.)
    m, k = fresh('y-hall', '#1F5BEA', rough=.24, spec=.35)                                       # sealed floor: a satin gleam, faint marks
    b, N, K__, M_, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; K__(rng(noise(P, .012, 6, .62), .35, .65, .16, .36), b.inputs['Roughness']); K__(mix_(rng(noise(P, .006, 5, .6), .35, .65, 0, 1, True), '#1B52DA', '#2160F0'), b.inputs['Base Color']); mesh_obj('floor', [(-4000, -3000, 0), (4000, -3000, 0), (4000, 5000, 0), (-4000, 5000, 0)], [(0, 1, 2, 3)], m, False)
    me = chair(); g = np.random.default_rng(2)
    # seats in straight rows on the floor; a seat belongs when its middle, seen from the lens, lies in a digit
    xs, ys = np.arange(-900, 900, 47.5), np.arange(-1200, 1200, 61.); X, Y = np.meshgrid(xs, ys); Pp = np.stack([X.ravel(), Y.ravel()], 1); c = np.array(L.at+L.n*L.D); d = np.c_[Pp, np.full(len(Pp), 40.)]-c; t_ = -(d@np.array(L.n)); px = np.stack([(d@np.array(L.r))/t_*L.D/K_, (d@np.array(L.u))/t_*L.D/K_], 1); ok = dist(px) > 4; Pp, px = Pp[ok], px[ok]
    for i, (x, y) in enumerate(Pp):
        o = link(bpy.data.objects.new('ch', me)); t0 = -3+7.*(px[i, 1]+460)/860*-1+7+g.uniform(-.8, .8); jr = g.normal(0, 1.6); M = []
        for f in FR:
            t = T_(f); u = ramp(t, t0, t0+7); a = -90*(1-in2(u)) if u < 1 else 8.*math.exp(-(t-t0-7)/2.6)*math.sin((t-t0-7)*1.15); hop = 7*math.exp(-max(0, t-t0-7)/2.)*abs(math.sin((t-t0-7)*.9)) if u >= 1 else 0; bow = 0.
            for b0, am in ((24, 5.), (36, 5.)): dd = t-b0-(px[i, 0]+430)/200; bow += am*math.exp(-dd/3.)*math.sin(dd*1.1) if dd > 0 else 0      # on the beats a nod runs through the rows
            piv = 23. if a+bow < 0 else -21.; M.append(Matrix.Translation((x, y+piv, 1.4*0+hop*.3)) @ Matrix.Rotation(math.radians(jr), 4, 'Z') @ Matrix.Rotation(math.radians(-(a+bow)), 4, 'X') @ Matrix.Translation((0, -piv, 0)))
        bake(o, FR, M)
    print('chairs', len(Pp)); area('fill', (-900, -1200, 1300), (0, 0, 0), 900, 9e6, '#8FB2FF'); L.go(cam, FR); return None, lambda f: dict(bloom=.06, vig=.14, contrast=1.08, sat=1.02)

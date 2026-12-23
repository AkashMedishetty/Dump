"""234-312: company lunch. Noon: the cloth runs out over thirty metres, and on every beat the next two places are laid. The lens races along between the plates and ducks under a jug that pours."""
from ten.company.things import *
A = START['c04_lunch']; BOUNCES = (4, 2); DY = 52.; XP = 24.5; N_ = 26; LAY = lambda k: 6.5*(k-2); JUG = 8.5*DY                              # places every DY cm; LAY: when a pair lands
def build(F):
    FR = list(F); T_ = lambda f: f-A; bpy.context.scene.render.motion_blur_shutter = 0.20; cam = begin(28); deep_rays(7, 7); s = daylight(az=246, el=44, power=5.0, hex_='#FFF4E4', sky_hex='#8FB2FF', sky=.52, angle=.5); gobo(s, (0, 520, 20), 420, (2, 5), (170., 270.), 7., 40, 5, 60, (0, 0), 0)
    ln = linen('c-linen4', crease=52., wrinkle=1.2); o = long_cloth(100., -160, 1750, 36., ln); bl = coat('c-wall4', '#1F5BEA', .7, .06, spec=.2); mesh_obj('left', [(-330, -300, -76), (-330, 2100, -76), (-330, 2100, 2400), (-330, -300, 2400)], [(0, 1, 2, 3)], bl, False); mesh_obj('right', [(330, -300, -76), (330, -300, 2400), (330, 2100, 2400), (330, 2100, -76)], [(0, 1, 2, 3)], bl, False); mesh_obj('end', [(-330, 2100, -76), (330, 2100, -76), (330, 2100, 2400), (-330, 2100, 2400)], [(0, 1, 2, 3)], bl, False)
    for w_ in ('left', 'right', 'end'): bpy.data.objects[w_].visible_shadow = False
    mesh_obj('floor', [(-330, -300, -76), (330, -300, -76), (330, 2100, -76), (-330, 2100, -76)], [(0, 1, 2, 3)], walnut('c-floor4', axis=1, s=.4), False)
    pl, sp, nap, wn = plate_(14.), plate_(8.4), napkin_('#1F5BEA'), napkin_('#FFFFFF'); fk, kn, sn = silver('fork'), silver('knife'), silver('spoon'); rl = [roll_(k) for k in (1, 2, 3)]; ch = chair((0, 0, -500), 0); parts_ = [c for c in ch.children]
    for k in range(N_):
        for sd in (-1, 1):
            y = k*DY+(4 if sd > 0 else -4); x = sd*XP; t0 = LAY(k)+(0 if sd < 0 else 2.); face = Matrix.Rotation(math.radians(90*sd), 4, 'Z'); r = lambda i: hash1(k*2+(sd > 0), i)-.5
            drop = lambda dt, T=5.5, h=34.: h*(1-ramp(dt, -T, 0)**2) if dt < 0 else 1.5*math.exp(-dt/2.2)*abs(math.sin(dt*1.35))
            def item(me, off, delay, rot=0., h=46., slide=0., wob=9., z=0.):
                M = []
                for f in FR: dt = T_(f)-t0-delay; zz = drop(dt, h=h) if not slide else 0; sl = slide*(1-out3(ramp(dt, -7, 0))) if slide else 0; tl = (wob*math.exp(-dt/2.4)*math.cos(dt*1.8) if dt > 0 else 14*(1-ramp(dt, -7, 0))) if not slide else 0; M.append(Matrix.Translation((x, y, .02)) @ face @ Matrix.Translation((off[0], off[1]-sl, z+zz)) @ Matrix.Rotation(math.radians(rot+(26*(1-ramp(dt, -7, 0)) if not slide else 0)), 4, 'Z') @ Matrix.Rotation(math.radians(tl*.35), 4, 'X'))
                o = put(me); bake(o, FR, M, [T_(f) > t0+delay-8 for f in FR]); return o
            item(pl, (0, 0), 0); item(nap if k % 2 else wn, (0, 0), 3., 4*r(1), 40., z=.56, wob=0)
            item(fk, (-17.4, 0), 1., 2*r(2), slide=60.); item(kn, (17.2, 0), 1.5, 2*r(3), slide=60.); item(sn, (20.2, 0), 2., 2*r(4), slide=60.)
            item(sp, (-24, 13.), 1., 0, 40.); item(rl[(k+(sd > 0)) % 3], (-24, 13.), 4.5, 60*r(5), 50., z=.4, wob=0)
            gx, gy = 13.5, 8.5
            if k > 14 : continue
            M = [Matrix.Translation((x, y, .02)) @ face @ Matrix.Translation((gx, gy, drop(T_(f)-t0-1.5, h=40))) for f in FR]; g = tumbler(rot=r(6), name='glass'); bake(g, FR, M, [T_(f) > t0-6.5 for f in FR]); th = throw(s); p = (Matrix.Translation((x, y, .02)) @ face) @ Vector((gx, gy, 0)); th.location = p; th.scale = (1, 1, 1); bake_vis(th, FR, [T_(f) > t0 for f in FR])
        if k < 20:
            for sd in (-1, 1):
                for c in parts_: q = put(c.data); q.matrix_basis = Matrix.Translation((sd*82, k*DY, -76)) @ Matrix.Rotation(math.radians(90*sd), 4, 'Z') @ c.matrix_basis
    # what stands along the middle: jugs, boards with loaves, branches in blue bowls
    J = jug_(); J.rotation_euler = (0, 0, 2.2); J.location = (-9, 3.6*DY, 0); [setattr(put(J.data, Matrix.Translation((x, y, 0)) @ Matrix.Rotation(a, 4, 'Z')), 'name', 'jug') for x, y, a in ((-15, 9.9*DY, .7), (12, 14.6*DY, 3.), (-10, 17.5*DY, 1.))]; bd = walnut('c-board', axis=1)
    for x_, y, a in ((-9, 1.6*DY, .16), (-13, 5.6*DY, -.2), (15, 11.8*DY, .12), (-13, 13.4*DY, 0), (12, 16.6*DY, .1)):
        b = rbox('board', 17, 36, 1.8, .6, bd, loc=(x_, y, .92)); b.rotation_euler = (0, 0, a)
        for i, (dx, dy, dz) in enumerate(((-3.4, -9, 0), (3.2, -2, 0), (-2.6, 5, 0), (3.4, 11, 0), (.2, -3, 4.2))): put(rl[i % 3], Matrix.Translation((x_+dx, y+dy, 1.8+dz)) @ Matrix.Rotation(1.2*i+a, 4, 'Z') @ Matrix.Scale(1.12, 4))
    # the jug that pours: over our heads, from the right into a glass on the left
    jp = jug_(); w = water_mat(); tl = lambda t: 24+50*smooth(ramp(t, 26, 38)); HX, HZ = 19., 30.; base = lambda t: Matrix.Translation((HX, JUG, HZ+6*(1-smooth(ramp(t, 20, 34))))) @ Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Rotation(math.radians(tl(t)), 4, 'Y') @ Matrix.Translation((-7.8, 0, -23)); bake(jp, FR, [base(T_(f)) for f in FR]); gx, gz = -11.5, 8.
    def way(f): t = T_(f); q = np.linspace(0, 1, 30); x0 = HX-.3; e = max(.03, ramp(t, 33, 39)); q = q*e; return np.stack([x0+(gx-x0)*q, np.full(30, JUG), HZ+(gz-HZ)*(q*q*.92+.08*q)], 1)
    st = stream(FR, way, 1.0, w); bake_vis(st, FR, [T_(f) >= 33 for f in FR]); tumbler((gx, JUG, .02), water=6.9); throw(s, (gx, JUG, .02))
    window_card((-120, JUG-150, 160), (0, JUG, 20), 120, 150, 5.); area('front', (0, 300, 300), (0, 420, 0), 300, 1.6e6, '#EAF1FF').visible_glossy = False
    global WHERE; WHERE = dict(jug=(jp, (0, 0, 20)))
    c = path_cam([(-3, (0, -70., 52.), (0, 30., 0.), 0., 28, 14., (0, 60., 0)), (6, (0, -10., 30.), (0, 110., 0.), 0., 28, 14., (0, 90., 0)), (16, (1., 80., 18.), (0, 210., 3.), -4., 28, 14., (0, 180., 4)), (32, (0., 210., 15.), (0, 350., 4.), 3., 28, 14., (0, 310., 6)), (46, (1., 325., 14.), (1., 470., 10.), -2., 28, 14., (0, 430., 10)), (58, (3., 408., 9.5), (3., 540., 15.), 3., 28, 14., (0, 500., 14)), (68, (1., 484., 8.5), (4., 630., 13.), 1., 28, 14., (0, 580., 12)), (81, (0., 590., 14.), (0, 760., 10.), -4., 28, 14., (0, 700., 10))])
    Cam(cam, lambda f: c(T_(f)), FR); return None, lambda f: dict(bloom=.08+.25*(1-ramp(T_(f), 0, 9)), vig=.10, contrast=1.10, sat=1.04, ev=1.5*(1-ramp(T_(f), -2, 9))**2)

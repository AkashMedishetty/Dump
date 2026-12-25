"""204-228. A drop of sweat runs down its back."""
from ten.twomm.things import *
A = START['b05_sweat']
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(70); daylight(az=-70., el=30., power=1.2, hex_='#CFE0FF', sky_hex='#2A5CFF', sky=.16, angle=2.); bl = coat('q-blue', '#1C55EE', .22, .04, spec=.5); o = seat(one(), 7); mesh_obj('end', [(-400, 420, -100), (400, 420, -100), (400, 420, 400), (-400, 420, 400)], [(0, 1, 2, 3)], emission('q-dark', '#0B1F7A', .55), False); d = lathe('moon', [(0, 0), (92, 0), (92, 1)], emission('q-moon2', '#2A66FF', 2.6), 200, None, (26, 400, 96)); d.rotation_euler = (math.pi/2, 0, 0)
    l = area('key', (-60, -90, 150), (0, 0, 70), 26, 9e4, '#FFFFFF'); l.visible_camera = False; l = area('rim', (70, 60, 120), (0, 0, 70), 30, 6e4, '#9DBDFF'); l.visible_camera = False
    from remember.hero import A1, A2
    u_ = (A2-A1)/np.linalg.norm(A2-A1); mid = A1+(A2-A1)*.62; n_ = Vector((0, -u_[1], u_[0])); n_ = n_ if (FLIP @ n_).y < 0 else -n_; up = (FLIP @ Vector((0, u_[0], u_[1]))).normalized(); nn = (FLIP @ n_).normalized(); c = FLIP @ Vector((0, mid[0], mid[1])); face = lambda x, s: c+Vector((x, 0, 0))+up*s+nn*(1.05-2.2*(1-(x/23.)**2)*-1*0+0)
    w = principled('q-water', '#FFFFFF', rough=.0, trans=1., ior=1.333, spec=.5); me = ball('drop', 1., w, seg=64); me.visible_shadow = False; V = np.array([v.co for v in me.data.vertices]); k = np.clip(V[:, 2], 0, 1); V[:, 0] *= 1-.62*k**1.2; V[:, 1] *= 1-.62*k**1.2; V[:, 2] = np.where(V[:, 2] > 0, V[:, 2]*2.0, V[:, 2]); me.data.vertices.foreach_set('co', V.ravel().astype(np.float32)); X = 5.; M = []; dg = bpy.context.evaluated_depsgraph_get(); bpy.context.view_layer.update()
    def hit(x, s):
        p = c+Vector((x, 0, 0))+up*s+nn*12; r = bpy.context.scene.ray_cast(bpy.context.evaluated_depsgraph_get(), p, -nn, distance=30.); return r[1] if r[0] else face(x, s)
    me.hide_set(True); S = [7.2, 6., 4., 2., 0., -2., -4., -6., -7.4]; H = [hit(X, s) for s in S]; me.hide_set(False)
    def way(t): return 6.6-1.2*smooth(ramp(t, 0, 6))-10.6*in2(ramp(t, 8, 24))
    B = Matrix((( (up.cross(nn)).x, nn.x, up.x, 0), ((up.cross(nn)).y, nn.y, up.y, 0), ((up.cross(nn)).z, nn.z, up.z, 0), (0, 0, 0, 1)))
    for f in FR: s = way(T_(f)); p = Vector([np.interp(-s, [-q for q in S], [h[i] for h in H]) for i in range(3)]); M.append(Matrix.Translation(p+nn*.10) @ B @ Matrix.Diagonal((1.05, .70, 1.05*(1+.5*ramp(T_(f), 8, 20)), 1)))
    bake(me, FR, M)
    def fn(f): t = T_(f); s = way(t); y = mix(5.4, -2.6, smooth(ramp(t, 6, 24))); p = c+up*y; return dict(loc=tuple(p+Vector((X-7, 0, 0))+nn*36+Vector((mix(-9, 3, ramp(t, 0, 24)), 0, 4.))), at=tuple(p+Vector((X-1.2, 0, 0))), lens=70., fstop=7., focus=tuple(p+Vector((X, 0, 0))), roll=mix(-5, 2, ramp(t, 0, 24)))
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.16, vig=.18, contrast=1.10, sat=1.06)

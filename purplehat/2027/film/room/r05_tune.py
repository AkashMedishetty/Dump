"""210-258. A loudspeaker lies on its back, its flat blue cone covered in white sand. On the hit the sand jumps and comes down as the words; on every beat after that the words jump and land again."""
from room.kit import *
A = START['r05_tune']; Z = 9.; R = 21.; NG = 26000
def build(F):
    w = World('white', (), ring=False, lit=(4, 6), at_u=.5, win=(260, 46, 540), pitch=360.); C = w.C; g = np.random.default_rng(4); FR = list(F)
    k0 = frame((0, 0, Z), 90., 50., 118., .445, lens=50)
    cone = turned('cone', [(0, .0), (R-1.2, .0), (R-.2, .10), (R, -.4), (0, -.5)], twill('r-cone', '#1450D8', '#3F80FF', .34), 128, 2); ph = lathe('surround', [(R-.3, 0)]+[(R+1.75-1.75*math.cos(a), 1.25*math.sin(a)) for a in np.linspace(0, math.pi, 22)]+[(R+4.0, 0), (R+4.0, -.3)], rubber(), 160)
    fr = turned('frame', [(R+3.3, -.15), (R+3.3, .32), (R+7.6, .32), (R+7.9, 0), (R+7.9, -1.6), (R+6.8, -2.2), (R+1., -9.)], alu('r-frame', '#D5D8DF', .28, 2, .6), 160, 1); fr.location = (0, 0, Z)
    bolt = merged('bolt', [(np.array([[1.05*math.cos(math.radians(60*i)), 1.05*math.sin(math.radians(60*i)), z] for z in (0, .62) for i in range(6)]), [(i, (i+1) % 6, 6+(i+1) % 6, 6+i) for i in range(6)]+[tuple(range(6, 12))], 0)], [chrome()], False); mod = bolt.modifiers.new('b', 'BEVEL'); mod.width = .09; mod.segments = 3; me = bolt.data
    for i in range(8): o = bolt if i == 0 else link(bpy.data.objects.new('bolt', me)); o.location = ((R+5.7)*math.cos(math.radians(22.5+45*i)), (R+5.7)*math.sin(math.radians(22.5+45*i)), Z+.32); o.rotation_euler = (0, 0, i*.7); (o.modifiers.new('b', 'BEVEL') if i else mod).width = .09
    T_ = lambda f: f-A
    def thump(t): return sum(settle(t, 12*j, 1.9, 2.6, a) for j, a in enumerate((1.3, .8, .8, .8)) if t >= 12*j)
    H = [Matrix.Translation((0, 0, Z+thump(T_(f)))) for f in FR]; bake(cone, FR, H); bake(ph, FR, [Matrix.Translation((0, 0, Z)) @ Matrix.Diagonal((1, 1, 1+.35*thump(T_(f)), 1)) for f in FR])
    q = ink_points(ink_mask(['We', 'tune it.'], 184, .432, lead=.98), int(NG*.93), 2); P1 = floor_points(k0, q, Z)[:, :2]; n = len(P1); st = 1500; a = g.uniform(0, 2*math.pi, n+st); r = (R-1.6)*np.sqrt(g.random(n+st)); P0 = np.stack([r*np.cos(a), r*np.sin(a)], 1); P1 = np.vstack([P1, P0[n:]+g.normal(0, 1.4, (st, 2))]); rr = np.hypot(*P1.T); P1 = P1*np.minimum(1, (R-1.4)/np.maximum(rr, 1e-6))[:, None]; n += st; rad = g.uniform(.055, .105, n)*np.where(g.random(n) < .06, 1.35, 1.)
    base = np.array([(-1, 0, 1.618), (1, 0, 1.618), (-1, 0, -1.618), (1, 0, -1.618), (0, 1.618, 1), (0, 1.618, -1), (0, -1.618, 1), (0, -1.618, -1), (1.618, 1, 0), (-1.618, 1, 0), (1.618, -1, 0), (-1.618, -1, 0)])/1.902; ico = np.array([(0, 1, 4), (0, 4, 9), (9, 4, 5), (4, 8, 5), (4, 1, 8), (8, 1, 10), (8, 10, 3), (5, 8, 3), (5, 3, 2), (2, 3, 7), (7, 3, 10), (7, 10, 6), (7, 6, 11), (11, 6, 0), (0, 6, 1), (6, 10, 1), (9, 11, 0), (9, 2, 11), (9, 5, 2), (7, 11, 2)]); S = base[None]*(1+g.uniform(-.28, .28, (n, 12, 1)))*rad[:, None, None]; e = g.uniform(0, 2*math.pi, (n, 2)); c1, s1, c2, s2 = np.cos(e[:, 0]), np.sin(e[:, 0]), np.cos(e[:, 1]), np.sin(e[:, 1]); S = np.stack([S[..., 0]*c1[:, None]-S[..., 1]*s1[:, None], S[..., 0]*s1[:, None]+S[..., 1]*c1[:, None], S[..., 2]], -1); S = np.stack([S[..., 0], S[..., 1]*c2[:, None]-S[..., 2]*s2[:, None], S[..., 1]*s2[:, None]+S[..., 2]*c2[:, None]], -1); lift = rad*.75+np.where(g.random(n) < .35, g.uniform(.05, .16, n), 0)
    d0 = g.uniform(0, 1.6, n); T0 = g.uniform(7., 11., n); wob = [g.normal(0, 1, (n, 2)) for _ in range(4)]; Tk = [None]+[g.uniform(2.6, 4.6, n)*(1-.12*np.hypot(*P1.T)/R) for _ in range(3)]
    def at_(t):
        u = np.clip((t-d0)/T0, 0, 1); xy = P0+(P1-P0)*u[:, None]; z = 1.25*(T0**2)*u*(1-u)/2
        for j in (1, 2, 3):
            v = np.clip((t-12*j)/Tk[j], 0, 1); z = z+1.45*(Tk[j]**2)*v*(1-v)/2; xy = xy+wob[j]*(.55*np.sin(math.pi*v)*(v < 1))[:, None]
        z = np.where((t-d0 >= 0) & (z < 1e-4), thump(t), np.maximum(z, thump(t)*0)); return np.c_[xy, Z+z+lift]
    col = g.random(n); me = bpy.data.meshes.new('sand'); I = (ico[None]+12*np.arange(n)[:, None, None]).reshape(-1, 3); V = lambda t: (at_(t)[:, None]+S).reshape(-1, 3); me.from_pydata(V(T_(FR[0])).tolist(), [], I.tolist()); me.update(); at = me.attributes.new('tone', 'FLOAT', 'POINT'); at.data.foreach_set('value', np.repeat(col, 12).astype(np.float32))
    m, kk = fresh('r-sand', '#F5F3EE', rough=.45, spec=.5); b, N, K_, M, rng, noise, mix_, mapping, attr, *_ = kk; an = N('ShaderNodeAttribute'); an.attribute_name = 'tone'; rp = N('ShaderNodeValToRGB'); K_(an.outputs['Fac'], rp.inputs[0]); [setattr(rp.color_ramp.elements[i], k, v) for i, k, v in ((0, 'position', 0.), (0, 'color', (*lin('#CFD6E6'), 1)), (1, 'position', .22), (1, 'color', (*lin('#FAF9F6'), 1)))]; K_(rp.outputs[0], b.inputs['Base Color']); me.materials.append(m); o = link(bpy.data.objects.new('sand', me)); shape_anim(o, FR, [V(T_(f)) for f in FR])
    def cam(f):
        t = T_(f); e = out3(ramp(t, -2, 14)); s = ramp(t, 10, 48); j = .25*thump(t); return dict(frame((0, 0, Z), 90.+16*(1-e), 50.-20*(1-e), 118.-34*(1-e)-3.5*s, .445, lens=50), roll=-7*(1-e)+.35*j, fstop=.30, focus=(0, -1.5, Z))
    w.camera(cam, F); return None, grade(w)

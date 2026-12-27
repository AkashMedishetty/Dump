"""The delivery rider: leaning into the bend, through a puddle, an electric-blue box on the back."""
from ten.small.people import *
from ten.small.stuff import *
def rider(root=None, who='Delivery_Male_01', crank=-24.):
    B, ped = bicycle(crank=crank); keep = {}
    def fn(a):
        X = (1, 0, 0)                                                                         # facing -y, the left hand is at +x
        for b, d in (('Bip01 Spine', 20), ('Bip01 Spine1', 14), ('Bip01 Spine2', 12), ('Bip01 Neck', -12), ('Bip01 Head', -30)):
            if b in a.pose.bones: bend(a, b, X, d)
        p = boneat(a, 'Bip01 Pelvis').to_translation(); keep['p'] = p; T = lambda q: Vector((q[1], p.y-(q[0]-.215), p.z+q[2]-1.045))
        for s, y in (('L', 1), ('R', -1)):
            reach(a, 'Bip01 %s UpperArm' % s, 'Bip01 %s Forearm' % s, 'Bip01 %s Hand' % s, T((.815, y*.262, 1.035)), (y*.9, .2, -.5)); aim_bone(a, 'Bip01 %s Hand' % s, 'Bip01 %s Finger2' % s, (-y*.10, -1., -.32)); q = ped[1 if y > 0 else 0]; reach(a, 'Bip01 %s Thigh' % s, 'Bip01 %s Calf' % s, 'Bip01 %s Foot' % s, T((q[0]-.10, q[1]+y*.01, q[2]+.095)), (y*.25, -1., .15)); aim_bone(a, 'Bip01 %s Foot' % s, 'Bip01 %s Toe0' % s, (y*.08, -1., -.42))
    def post(V, a): p = keep['p']; return np.stack([.215-(V[:, 1]-p.y), V[:, 0], V[:, 2]-p.z+1.045], 1)
    o = person(who, 'm_run_fast_01', 8, key='-rider%d' % crank, fn=fn, post=post, ground=False); o.parent = B; z = freeze(who, 'm_run_fast_01', 8, '-rider%d' % crank); P, D = z['P'][0], z['D'][0]; pv = P['Bip01 Pelvis']; S = lambda q: Vector((.215-(q[1]-pv[1]), q[0], q[2]-pv[2]+1.045)); nk, sp = S(P['Bip01 Neck']), S(P['Bip01 Spine']); hd = S(P['Bip01 Head']); u = (nk-sp).normalized(); bk = Vector((-u.z, 0, u.x)).normalized()
    # the box
    bx = empty('box', tuple(sp.lerp(nk, .60)+bk*.335), B); bx.rotation_euler = (0, math.atan2(u.x, u.z), 0); blue = principled('box', '#0E58F2', rough=.42, coat=.7, coat_rough=.12, bump=(420, .25, .0006)); dk = principled('seam', '#08246E', rough=.6); rf = principled('reflex', '#DDE3EA', rough=.25, metal=.4, emit=.35); rbox('case', .42, .42, .44, .030, blue, 5, (0, 0, .02), bx); rbox('lid', .43, .43, .030, .012, dk, 4, (0, 0, .215), bx); [rbox('strip', .004, .30, .030, .0018, rf, 2, (-.2115, 0, h), bx) for h in (-.10,)]; [rbox('strip2', .30, .004, .030, .0018, rf, 2, (0, s*.2115, -.10), bx) for s in (-1, 1)]
    # helmet: a shell with five long slots
    n, m_ = 260, 100; a, e = np.meshgrid(np.arange(n)*2*math.pi/n, np.linspace(0, 1, m_), indexing='ij'); el = e*math.pi*.53; V = np.stack([.134*np.sin(el)*np.cos(a)*(1-.10*np.cos(a)), .100*np.sin(el)*np.sin(a), .104*np.cos(el)+.012*np.sin(el)**6*np.cos(a)], -1); i = np.arange(n*m_).reshape(n, m_); j = np.roll(i, -1, 0); Q = np.stack([i[:, :-1], j[:, :-1], j[:, 1:], i[:, 1:]], -1).reshape(-1, 4); C = V.reshape(-1, 3)[Q].mean(1); slot = (np.abs(((C[:, 1]/.100)*2.6+.5) % 1-.5) < .17+.03*np.cos(C[:, 0]*22)) & (C[:, 2] > .036) & (np.abs(C[:, 0]) < .112) & (np.abs(C[:, 0]-.01) > .014); he = np_mesh('helmet', V.reshape(-1, 3), Q[~slot], principled('helmet', '#AEB6C2', rough=.3, coat=1., coat_rough=.05), smooth=True); sd = he.modifiers.new('s', 'SOLIDIFY'); sd.thickness = .020; sd.offset = -1; he.parent = B; hq = Matrix(D['Bip01 Head'].tolist()); he.location = tuple(hd+Vector((.030, 0, .098))); he.rotation_euler = (0, math.radians(16), 0); [tube('chin', [tuple(hd+Vector((.03+x, s*.088, .10))), tuple(hd+Vector((.062, s*.070, .02))), tuple(hd+Vector((.078, 0, -.034)))], .0045, principled('straps', '#0B0C10', rough=.8), 8, 2, B) for s in (-1, 1) for x in (-.05, .035)]
    if root: B.parent = root
    return B, dict(front=Vector((1.02, 0, 0)), rear=Vector((0, 0, 0)), head=hd, box=bx)

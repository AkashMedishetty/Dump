"""Where the 27 hide in the year. add(shot, FR, module) is called by ten/small/run.py after a set of ten/small has been built, puts the ducks in and returns what has to be done for every picture (or None).
storm 1, sea 3 (the big one and two behind it), street 5 (one of them blue), crossbar 1, caps 2, orbit 1, flowers 2, snow 1, corridor 1, snap 3 (the big one turns to dust), black hole 2 (the big one goes last), midnight 3, from above 2."""
from ten.late.flock import *
YES = '#FFC20A'; BLUE = '#1650F5'
def cam_at(f):
    """The lens at any frame of the shot, also at one that is not among the pictures being rendered: it asks the way of the camera, not its keys. (Asked for the keys, every piece of a shot put the ducks somewhere else.)"""
    from line import kit; import remember.rig as rig; from mathutils import Quaternion
    k = kit.Cam.last(f); loc, d = Vector(k['loc']), Vector(k['at'])-Vector(k['loc']); q = (rig.facing(d, k['up']) if 'up' in k else d.to_track_quat('-Z', 'Y')) @ Quaternion((0, 0, 1), math.radians(k.get('roll', 0))); return Matrix.LocRotScale(loc, q, Vector((1, 1, 1))), k['lens']
def ray(f, u, v):
    """From the lens at frame f through a point of the picture (1080 x 1920)."""
    M, k = cam_at(f); d = M.to_3x3() @ Vector(((u-540)/1920*36/k, -(v-960)/1920*36/k, -1.)); return M.translation.copy(), d
def far(f, u, v, dist): o, d = ray(f, u, v); return o+d*dist
def floor(f, u, v, z=0.): o, d = ray(f, u, v); return o+d*((z-o.z)/d.z)
def to(at, eye): d = Vector(tuple(eye)[:2])-Vector(tuple(at)[:2]); return math.degrees(math.atan2(d.x, -d.y))     # the turn with which a duck looks at a place
def tumble(o, FR, A, p, v, a, w): bake(o, FR, [Matrix.LocRotScale(Vector(p)+Vector(v)*(f-A), Matrix.Rotation(w*(f-A), 3, Vector(a).normalized()).to_quaternion() @ o.rotation_euler.to_quaternion(), o.scale) for f in FR])          # A: the first frame of the shot, never of the piece
def bob(o, FR, k=.03, every=24, ph=0):
    """Small, dry hops on the beat."""
    M = Matrix.LocRotScale(o.location, o.rotation_euler.to_quaternion(), Vector((1, 1, 1))); h = o.scale.x; L = []
    for f in FR: u = ((f+ph) % every)/7.; z, q = (4*u*(1-u)*k, 1+.08*math.sin(2*math.pi*u)) if u < 1 else (0., 1.); L.append(Matrix.Translation((0, 0, z)) @ M @ Matrix.Diagonal((h/math.sqrt(q), h/math.sqrt(q), h*q, 1)))
    bake(o, FR, L)
def board(o, tas='#0E58F2'): from ten.small.s06_caps import cap, tassel; r = cap(tas); tassel(r, np.random.default_rng(3), tas); r.parent = o; r.location = tuple(hat(o)+Vector((0, .02, -.02))); r.rotation_euler = (math.radians(-7), math.radians(8), math.radians(25)); r.scale = (2.7,)*3
def visor():
    """A glass helmet one can see: clear in the middle, a thin bright rim, a soft patch of sun."""
    m = principled('visor', '#FFFFFF', rough=.01); nt = m.node_tree; nt.nodes.clear(); N, K = nt.nodes.new, nt.links.new; o, a, b, x, f, w, e, p, s, z = (N('ShaderNode'+k) for k in ('OutputMaterial', 'BsdfTransparent', 'BsdfGlossy', 'MixShader', 'Fresnel', 'LayerWeight', 'Emission', 'Math', 'Math', 'AddShader')); a.inputs[0].default_value = (.95, .98, 1., 1); b.inputs['Roughness'].default_value = .16; f.inputs[0].default_value = 1.5; w.inputs[0].default_value = .5; p.operation, s.operation = 'POWER', 'MULTIPLY'; K(w.outputs['Facing'], p.inputs[0]); p.inputs[1].default_value = 5.; K(p.outputs[0], s.inputs[0]); s.inputs[1].default_value = .55; e.inputs[0].default_value = (*lin('#A9CCFF'), 1); K(s.outputs[0], e.inputs[1]); K(f.outputs[0], x.inputs[0]); K(a.outputs[0], x.inputs[1]); K(b.outputs[0], x.inputs[2]); K(x.outputs[0], z.inputs[0]); K(e.outputs[0], z.inputs[1]); K(z.outputs[0], o.inputs[0]); return m
def shine(thing):
    """The light of the Earth on this one thing: no black hole where its neck is."""
    l = bpy.data.lights.new('earthshine', 'SUN'); l.energy = 1.1; l.angle = .9; l.color = lin('#C9DEFF')[:3]; o = link(bpy.data.objects.new('earthshine', l)); o.rotation_euler = Vector((-.55, .80, -.12)).to_track_quat('-Z', 'Y').to_euler(); c = bpy.data.collections.new('earthshine'); [c.objects.link(q) for q in [thing]+list(thing.children_recursive) if q.type == 'MESH']; o.light_linking.receiver_collection = c
def add(shot, FR, S=None):
    A = {s: a for s, a, b in __import__('ten.small.edit', fromlist=['CUTS']).CUTS}.get(shot, 0); FR = list(FR); keep = bpy.context.scene.frame_current
    if shot == 's02_storm': o = little('duck', (-.25, 1.15, 15.35), -24, 1.15, parent=bpy.data.objects['ship'])          # in the crow's nest
    elif shot == 's03_duck':
        from ten.small.gale import DUCK, FREEZE, POP, AIR, D
        m = dye(YES); m = m.copy(); haze(m, AIR, D, 25., .93)
        q = [far(f, u, 1250, d) for f, u, d in ((246, 190, 600.), (264, 880, 560.))]
        for (x, y), h, t0, a in (((q[0].x-DUCK[0], q[0].y-DUCK[1]), 150., POP+5, to(q[0], cam_at(246)[0].translation)+12), ((q[1].x-DUCK[0], q[1].y-DUCK[1]), 120., POP+9, to(q[1], cam_at(264)[0].translation)-10)):
            o = little('rubber_duck', (0, 0, 0), a, h); o.material_slots[0].material = m; L = []
            for f in FR: t = min(f, FREEZE)-t0; u = 0. if t <= 0 else 1.+.16*math.sin(min(t, 13)*.42)*math.exp(-t/9.) if t > 7 else (1-(1-t/7.)**2.2)*1.10; L.append(Matrix.Translation((DUCK[0]+x, DUCK[1]+y, -h*1.05*(1-u)-h*.16)) @ Matrix.Rotation(math.radians(a), 4, 'Z') @ Matrix.Rotation(math.radians(-8*(1-min(u, 1.))+3), 4, 'X') @ Matrix.Scale(h, 4))
            bake(o, FR, L)
    elif shot in ('s05_work', 's05_ride'):
        o = little('duck', (.300, 2.300, .968), 34, .105)                                      # on the handlebar; when the wheel meets the water it hops, and hangs in the air like the drops
        if shot == 's05_ride':
            from ten.small.s05_work import lead, T_, STOP, R0; X = lambda a: Matrix.Rotation(math.radians(a), 4, 'X'); D = Matrix.LocRotScale(o.location, o.rotation_euler.to_quaternion(), o.scale); L = []
            for f in FR: t = T_(f); u = max(0., min(1., (t-(STOP-2.2))/2.2)); u = u*(2-u); r = -13+1.2*math.sin(t*1.9); L.append(Matrix.Translation((0, lead(t), 0)) @ (Matrix.Translation(R0) @ Matrix.Rotation(math.radians(-90), 4, 'Z') @ X(r) @ X(13) @ Matrix.Rotation(math.radians(90), 4, 'Z') @ Matrix.Translation(-R0)) @ Matrix.Translation((0, .018*(1-u), -.0165*(1-u)+(.0018*math.sin(t*2.7) if t < STOP-2.2 else 0))) @ D)
            bake(o, FR, L)
        if shot == 's05_work':
            bob(little('duck', (3.02, 7.66, .463), to((3.02, 7.66), (.912, 6.371)), .15), FR, .02, 12); bob(little('duck', (-1.18, 13.34, 0), to((-1.18, 13.34), (.827, 10.27)), .24), FR, .05, 12, 5)
            for x, y, h, c, v, p in ((-1.35, 22.45, .34, YES, .016, 0), (*floor(486, 775, 1262)[:2], .34, BLUE, -.014, 6)): o = little('duck', (x, y, .006), 90 if v > 0 else -90, h, hex_=c); L = [Matrix.Translation((x+v*(f-486), y, (-40 if f < 470 else 0)+.006+.05*abs(math.sin((f+p)*math.pi/6.)))) @ Matrix.Rotation(o.rotation_euler.z, 4, 'Z') @ Matrix.Rotation(.12*math.sin((f+p)*math.pi/6.), 4, 'Y') @ Matrix.Scale(h, 4) for f in FR]; bake(o, FR, L)
    elif shot == 's06_ball': bob(little('duck', (-.42, -2.06, 2.497), 180-8, .20), FR, .05, 12)
    elif shot == 's06_caps':
        for u, v, d, w in ((735, 1010, 2.15, .035), (250, 560, 3.0, -.028)): o = little('duck', tuple(far(A+18, u, v, d)), 25, .30, (20, -30)); board(o, '#E8B021' if w < 0 else '#0E58F2'); tumble(o, FR, A-2, o.location.copy(), (0, 0, .0022), (.4, .8, .3), w)
    elif shot == 's06_moon':
        p = far(A+20, 335, 700, 19.5); o = little('duck', tuple(p), 30, 1.35, (6, -24)); g = ball('vis', .400, visor(), tuple(hat(o)+Vector((0, -.035, -.235))), 64, o); g.visible_shadow = False; r = ball('ring', .335, principled('ringw', '#EEF1F6', rough=.35), tuple(hat(o)+Vector((0, -.02, -.52))), 40, o); r.scale = (1, 1, .16); bpy.context.view_layer.update(); q = bpy.data.objects['ship'].matrix_world @ Vector((-1.83, 1.94, .66)); c = [Vector(q).lerp(p, k)+Vector((0, 0, -.9*math.sin(math.pi*k)+.35*math.sin(2*math.pi*k))) for k in np.linspace(0, 1, 26)]; tube('line', [tuple(x) for x in c], .022, principled('linew', '#DDE2EA', rough=.6), 8, 2); tumble(o, FR, A-2, p, (0, 0, 0), (.2, 1., .1), .006); shine(o)
    elif shot == 's07_love': [little('duck', p, 180+a, h, (0, s)) for p, a, h, s in (((-.52, -.80, .012), 7, .185, 9), ((-.345, -.765, .012), -9, .165, -10))]
    elif shot == 's08_loss': little('duck', (.13, -.40, .018), to((.13, -.40), (-.55, .1)), .175, (-8, 0))
    elif shot == 's09_panic': little('duck', (-.40, 8.62, 0), 4, .235)
    elif shot == 's10_snap':
        for f, u, v, h in ((A+16, 250, 1655, .24), (A+44, 850, 1650, .26)): p = floor(f, u, v); little('duck', tuple(p), to(p, cam_at(f)[0].translation), h, (-10, 0))
    elif shot == 's11_hole': o = little('duck', (0, 0, 0), 0, 1.); r = empty('duckr'); o.parent = r; o.location = (0, 0, -.5); S.falls(r, FR, 22, 38, -.70, -1.15, 3.2, 1.25)
    elif shot == 's13_bang': [bob(little('duck', p, to(p, (-.07, -.37)), h), FR, .10, 12, ph) for p, h, ph in (((-.60, 4.55, 0), .30, 0), ((.72, 3.75, 0), .30, 4), ((.20, 3.05, 0), .27, 8))]
    elif shot == 's14_end': [little('duck', p, a, 2.5) for p, a in (((14.2, -29.4, .02), 40), ((-15.5, 31., .02), 200))]
    else: return None
    bpy.context.scene.frame_set(keep)

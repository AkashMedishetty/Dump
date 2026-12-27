"""84-168. Low over the board of the telephone: chips that are called Ma in every language, gold roads, light in the wires. Ahead the ground curls up, closes over us and is a tunnel, and in it fly the greetings of the whole world. At the end of the tunnel is the screen of a telephone."""
from ten.nextroom.n02_pixels import *
N3 = 25; SPAWN = [(i, 46.+(i*2.55), (-25+(i*137.5) % 230)) for i in range(N3)]                 # which greeting, when it is level with us, at which angle
def cards(FR):
    """The greetings fly the way we fly, only slower: they come out of the dark ahead, are read, swing aside and are gone. All of them are blue or dark blue, so that nothing flashes."""
    g3 = np.random.default_rng(17)
    for i, t0, ang in SPAWN:
        st = 'n' if i % 3 == 0 else 'b'; asp = bubble(i, st)[1]; h = min(2.7+.9*g3.random(), 12.5/asp); w = h*asp; root = card(i, h, st, .40); a = math.radians(ang); most = 13.6-w/2*abs(math.cos(a))-h/2*abs(math.sin(a)); r0, r1 = min(5.2+1.6*g3.random(), most), max(4.6, most); rel = 3.4+1.4*g3.random(); sway = g3.uniform(0, 6)
        def pose(f):
            t = f-A2; d = -rel*(t-t0); y = way(t)[0][1]+d; near = float(1-sm(np.array((d-4)/26.))); k = float(sm(np.array((y-V1-40)/160.))); rr = (r0+(r1-r0)*near)*(1+.25*(1-k)); a2 = a+.08*math.sin(t*.09+sway); return Matrix.Translation((rr*math.cos(a2), y, R_+rr*math.sin(a2))) @ Matrix.Rotation(.05*math.sin(t*.13+sway), 4, 'Y')
        bake(root, FR, [pose(f) for f in FR])
        nt = bpy.data.materials['c-card%d%s' % (i, st)].node_tree; e = next(q for q in nt.nodes if q.type == 'BSDF_PRINCIPLED').inputs['Emission Strength']; bake_value(nt, e.path_from_id('default_value'), FR, [.40*(.30+.70*float(sm(np.array((-rel*(f-A2-t0)-3.)/15.)))) for f in FR])             # close to the lens it is dimmer, or it flashes
def build(F):
    FR = list(F); cam = begin(24); world('#0E1B4A', '#02040A', .10); crisp_(); y0, y1 = way(FR[0]-A2)[0][1], way(FR[-1]-A2)[0][1]; (towers(lambda x, y: (y > y0-20) & (np.abs(x) < 170)), avenue(FR)) if y0 < 300 else None; board(FR, 236., V3); daystar(.0001+max(0., 1-float(sm(np.array((y0-560)/200.))))) if y0 < 760 else None; cards(FR)
    l = bpy.data.lights.new('head', 'POINT'); l.color = lin('#FFF3E2'); l.shadow_soft_size = .25; o = bpy.data.objects.new('head', l); bpy.context.collection.objects.link(o); bake(o, FR, [Matrix.Translation(tuple(way(f-A2)[0]+np.array([-9., -17., 9.]))) for f in FR]); bake_value(l, 'energy', FR, [float(58000*sm(np.array((way(f-A2)[0][1]-600)/200.))) for f in FR]); o.visible_camera = False
    y9, _, mm = way(114.); y9 = y9[1]+40.                                                   # the light at the end: somebody else's telephone, on the last frame exactly as large and in the same place as in shot 04
    if y1 > 900: k9 = (15.46/(36/35*35.5))*(36/mm*40.)/15.46; root, mt = phone(CACHE+'theirs-0.png', k=1.5); root.matrix_world = Matrix.Translation((0, y9, R_-1.2/36.5*36/mm*40.)) @ Matrix.Scale(k9, 4) @ Matrix.Rotation(math.radians(83), 4, 'X') @ Matrix.Translation((0, 0, -.82))
    lens_(cam, FR); return None, lambda f: dict(bloom=.02, vig=.12, contrast=1.10, sat=1.04, ink=.010)

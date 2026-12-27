"""84-168. Low over the board of the telephone: chips that are called Ma in every language, gold roads, light in the wires. Ahead the ground curls up, closes over us and is a tunnel, and in it fly the greetings of the whole world. At the end of the tunnel is the screen of a telephone."""
from ten.nextroom.n02_pixels import *
g3 = np.random.default_rng(17); N3 = 25; SPAWN = [(i, 46.+(i*2.55), (-25+(i*137.5) % 230)) for i in range(N3)]                 # which greeting, when it is level with us, at which angle
def cards(FR):
    """The greetings fly the way we fly, only slower: they come out of the dark ahead, are read, and are gone."""
    for i, t0, ang in SPAWN:
        h = 3.0+1.2*g3.random(); root = card(i, h, i % 3 == 1); a = math.radians(ang); r = 7.4+2.6*g3.random(); rel = 3.4+1.6*g3.random(); sway = g3.uniform(0, 6)
        def pose(f):
            t = f-A2; y = way(t)[0][1]-rel*(t-t0); k = float(sm(np.array((y-V1-40)/160.))); rr = r*(.75+.25*k); a2 = a+.10*math.sin(t*.09+sway); return Matrix.Translation((rr*math.cos(a2)*1.02, y, R_+rr*math.sin(a2)*1.05)) @ Matrix.Rotation(.06*math.sin(t*.13+sway), 4, 'Y')
        bake(root, FR, [pose(f) for f in FR])
def build(F):
    FR = list(F); cam = begin(24); world('#0E1B4A', '#02040A', .10); crisp_(); y0, y1 = way(FR[0]-A2)[0][1], way(FR[-1]-A2)[0][1]; towers(lambda x, y: (y > y0-20) & (np.abs(x-FALL[0]) < 170)) if y0 < 300 else None; board(FR, max(236., y0-30), min(V3, y1+520)); daystar(.0001+max(0., 1-float(sm(np.array((y0-560)/200.))))) if y0 < 760 else None; cards(FR)
    l = bpy.data.lights.new('head', 'POINT'); l.color = lin('#FFF3E2'); l.shadow_soft_size = .25; o = bpy.data.objects.new('head', l); bpy.context.collection.objects.link(o); bake(o, FR, [Matrix.Translation(tuple(way(f-A2)[0]+np.array([-5.5, 2., 5.5]))) for f in FR]); bake_value(l, 'energy', FR, [float(26000*sm(np.array((way(f-A2)[0][1]-600)/200.))) for f in FR]); o.visible_camera = False
    lens_(cam, FR); return None, lambda f: dict(bloom=.02, vig=.12, contrast=1.10, sat=1.04, ink=.010)

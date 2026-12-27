"""0-54. In bed, a minute before midnight. The message is typed, the button goes in, and the room is swallowed by it (swallow.py). Under the door on the right: a line of warm light."""
from ten.nextroom.flat import *
import ten.nextroom.moves as mv, ten.nextroom.ui as ui, ten.nextroom.fx as fx, ten.nextroom.swallow as swallow
A = START['n01_send']; BOUNCES = (6, 3)
def burst_(f, a, d=7.): return math.exp(-(f-a)/d)*min(1., (f-a)*.7) if f >= a else 0.
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(34); world('#22386F', '#0B1226', .16); bed_floor(); walls(); root, mt = bedroom(FR, 1.9, ui.shot(T_(FR[0]))); door(); under_door(1.25); [setattr(o, 'hide_render', True) for o in bpy.data.objects if o.name.startswith('cut') or (o.name.startswith('wall') and o.data.materials[0].name.startswith('f-wall-k'))]; go = lambda f: 1-ramp(T_(f), 50, 52); O = set(bpy.data.objects); outside(FR, T_, go); O = [o for o in bpy.data.objects if o not in O]
    CE = ceilings(('b',)); crisp(); night(FR, lambda f: (.10+.90*go(f)), lambda f: burst_(T_(f), 24)*1.1+burst_(T_(f), 33)*.9+burst_(T_(f), 42)*1.1*go(f), lambda f: (burst_(T_(f), 28)+burst_(T_(f), 38)*1.1+burst_(T_(f), 45)*1.2)*go(f))
    im = {n: bpy.data.images.load(CACHE+n+'.png') for n in {ui.shot(T_(f)) for f in FR}}; tx = mt.node_tree.nodes[mt['tex']]; V = R = None; w_ = bpy.context.scene.world.node_tree.nodes['Background'].inputs[1]
    if T_(FR[-1]) > 19:                                                                     # from the moment one sees the room: what is behind the lens is not there, so the light is the same before and after
        bpy.context.view_layer.update(); R = swallow.Room(FR, T_, ('motor', 'wing', 'rod', 'ringb', 'cut', 'ceiling')); L = bpy.data.objects.new('sucked', bpy.data.lights.new('sucked', 'POINT')); bpy.context.collection.objects.link(L); L.location = tuple(mv.BTN+swallow.N*5); L.data.color = lin('#3F7BFF'); L.data.shadow_soft_size = .5; bake_value(L.data, 'energy', FR, [float(3600*smooth(ramp(T_(f), 34, 44))**1.5*(1+3.*ramp(T_(f), 44, 50))) for f in FR]); L.visible_camera = False; L.visible_glossy = False
        for o in bpy.data.objects:
            if o.name.startswith('screenlight'): dim(o, FR, lambda f: 1-ramp(T_(f), 34, 39))
        V = backdrop()
    def each(f):
        t = T_(f); tx.image = im[ui.shot(t)]
        if R: R.at(f); V(fx.void(t, 540, 960)*ramp(t, 36, 41)); w_.default_value = .16+.22*ramp(t, 41, 46); [setattr(o, 'hide_render', t >= 41) for o in CE]
    def fn(f): l, a, m = mv.bed(T_(f)); return dict(loc=tuple(l), at=tuple(a), lens=m, fstop=float(mix(16., 9., smooth(ramp(T_(f), 14, 30)))), focus=tuple(mv.on_glass(640, 1400)), roll=0.)
    Cam(cam, fn, FR); return each, lambda f: dict(bloom=.02, vig=.14, contrast=1.10, sat=1.05, ink=.010)
def backdrop():
    """The picture behind everything, as the lens sees it (it gives no light)."""
    nt = bpy.context.scene.world.node_tree; N, K_ = nt.nodes.new, nt.links.new; im = bpy.data.images.new('void', 540, 960, float_buffer=True); im.colorspace_settings.name = 'Linear Rec.709'; t = N('ShaderNodeTexImage'); t.image = im; t.extension = 'EXTEND'; tc = N('ShaderNodeTexCoord'); K_(tc.outputs['Window'], t.inputs[0]); bg = N('ShaderNodeBackground'); K_(t.outputs[0], bg.inputs[0]); lp = N('ShaderNodeLightPath'); mx = N('ShaderNodeMixShader'); out = next(n for n in nt.nodes if n.type == 'OUTPUT_WORLD'); old = out.inputs[0].links[0].from_socket; K_(lp.outputs['Is Camera Ray'], mx.inputs[0]); K_(old, mx.inputs[1]); K_(bg.outputs[0], mx.inputs[2]); K_(mx.outputs[0], out.inputs[0])
    def put(P): im.pixels.foreach_set(np.concatenate([P[::-1], np.ones((*P.shape[:2], 1), np.float32)], -1).astype(np.float32).ravel()); im.update()
    return put

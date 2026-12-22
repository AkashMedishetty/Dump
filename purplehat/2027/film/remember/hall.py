"""The hall and its light. High key: hard morning sun through tall windows, white floor, electric-blue walls. Whatever is white reads as white,
so the brand colours come out as their own hex values and never drift to violet. 1 unit = 1 cm."""
import bpy, math, numpy as np
from mathutils import Matrix, Vector, Quaternion
from phe3d.core import *
from kill_the_lights.plate import node_kit
from remember.floor import *

def nodes(m): return next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
def coat(name, hex_, rough=.34, orange=.10, wear=.0, metal=0., spec=.5, scale=1.):
    """Powder coat or satin paint: a trace of orange peel, finger marks in the roughness."""
    m = principled(name, hex_, rough=rough, spec=spec, metal=metal)
    if m.get('done'): return m
    b = nodes(m); N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = node_kit(m); P = N('ShaderNodeTexCoord').outputs['Object']; s = scale
    K_(rng(M('ADD', M('MULTIPLY', noise(P, .10*s, 6, .6), .6), M('MULTIPLY', noise(P, .9*s, 5, .7), .4)), .38, .64, max(.06, rough-.08), rough+.12), b.inputs['Roughness']); K_(bump(noise(P, 7.*s, 3, .5), orange, .03), b.inputs['Normal']); m['done'] = 1; return m
SUNLIT = '#1A4DBC'                                                                          # the brand's Electric Blue as paint for the white hall: the sun there lifts it to #2563EB in the picture
SEAT = '#4F8BFF'                                                                            # the dot colour the brand uses on dark; the blue hall is the dark version of the mark
def mats(blue=False):
    return dict(white=coat('m-white', '#F4F5F9', .33), indigo=coat('m-indigo', INDIGO, .36, .08), seat=coat('m-seat', SEAT if blue else SUNLIT, .7, .08, spec=.03), blue=coat('m-blue', BLUE, .30, .08), foot=principled('m-foot', '#15161C', rough=.6), word=principled('m-word', '#FFFFFF', rough=.55, spec=.3), ink=principled('m-ink', '#1B0850', rough=.7, spec=.10), steel=anodised('m-steel', '#C9CCD6', rough=.26, wear=.12, scale=.5, metal=1., streak=(1, 9, 1), bump=.02))

def white_floor(name='white-floor', hex_='#F2F3F6', low='#EBEDF1'):
    """Painted hall floor, white: roller lap marks, satin patches, hairline scuffs, a little grit."""
    m = principled(name, hex_, rough=.42, spec=.4)
    if m.get('done'): return m
    b = nodes(m); N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = node_kit(m); P = N('ShaderNodeTexCoord').outputs['Object']; big = noise(P, .006, 6, .6); roll = noise(mapping(P, (1, .06, 1)), .11, 4, .6); fine = noise(P, .9, 4, .65); grit = noise(P, 5.5, 3, .6); scuff = noise(mapping(P, (1, .08, 1)), .06, 8, .74, 1.4)
    c = mix_(rng(M('ADD', M('MULTIPLY', big, .5), M('MULTIPLY', roll, .5)), .38, .62, 0, 1, True), low, hex_); c = mix_(rng(scuff, .665, .72, 0, .55, True), c, '#B9BECB'); K_(c, b.inputs['Base Color'])
    K_(M('ADD', rng(M('ADD', M('MULTIPLY', big, .5), M('MULTIPLY', fine, .5)), .35, .65, .28, .50), M('MULTIPLY', rng(scuff, .60, .66, 0, 1, True), .12)), b.inputs['Roughness']); K_(bump(M('ADD', M('MULTIPLY', fine, .5), M('MULTIPLY', grit, .5)), .14, .05), b.inputs['Normal']); m['done'] = 1; return m

def plaster(name, hex_, low=None):
    m = principled(name, hex_, rough=.72, spec=.25)
    if m.get('done'): return m
    b = nodes(m); N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = node_kit(m); P = N('ShaderNodeNewGeometry').outputs['Position']; big = noise(P, .004, 6, .6); roll = noise(mapping(P, (1, 1, .05)), .06, 5, .6); K_(mix_(rng(M('ADD', M('MULTIPLY', big, .55), M('MULTIPLY', roll, .45)), .38, .62, 0, 1, True), low or hex_, hex_), b.inputs['Base Color']); K_(bump(noise(P, .55, 6, .62), .22, .12), b.inputs['Normal']); m['done'] = 1; return m

def matte_floor(name='blue-floor', hex_=BLUE, low='#2059E0'):
    """The same floor in electric blue: dead matte, or low sun turns it pale."""
    m = principled(name, hex_, rough=.68, spec=.055)
    if m.get('done'): return m
    m['paint'] = hex_
    b = nodes(m); N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = node_kit(m); P = N('ShaderNodeTexCoord').outputs['Object']; big = noise(P, .006, 6, .6); roll = noise(mapping(P, (1, .06, 1)), .11, 4, .6); fine = noise(P, .9, 4, .65); grit = noise(P, 5.5, 3, .6); scuff = noise(mapping(P, (1, .08, 1)), .06, 8, .74, 1.4)
    c = mix_(rng(M('ADD', M('MULTIPLY', big, .5), M('MULTIPLY', roll, .5)), .38, .62, 0, 1, True), low, hex_); c = mix_(rng(scuff, .67, .73, 0, .35, True), c, '#5B8DF7'); K_(quiet(m, c, '#6F87B8'), b.inputs['Base Color'])
    K_(rng(M('ADD', M('MULTIPLY', big, .5), M('MULTIPLY', fine, .5)), .35, .65, .52, .72), b.inputs['Roughness']); K_(bump(M('ADD', M('MULTIPLY', fine, .5), M('MULTIPLY', grit, .5)), .16, .05), b.inputs['Normal']); m['done'] = 1; return m
def quiet(m, col, bounce, k=.62):
    """What the lens sees is the true colour; what the surface throws on to white things is greyer, the way a colourist would cool it down."""
    m['bounce'], m['quiet'] = bounce, k; nt = m.node_tree; N, K_ = nt.nodes.new, nt.links.new; lp = N('ShaderNodeLightPath'); mu = N('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = k; K_(lp.outputs['Is Diffuse Ray'], mu.inputs[0]); x = N('ShaderNodeMix'); x.data_type = 'RGBA'; K_(mu.outputs[0], x.inputs['Factor']); K_(col, x.inputs[6]) if not isinstance(col, str) else setattr(x.inputs[6], 'default_value', (*lin(col), 1)); x.inputs[7].default_value = (*lin(bounce), 1); return x.outputs[2]

def thrift():
    """Speed, not looks: grain, scuffs and finger marks are worked out only where the lens looks straight at a surface. Light that has bounced sees the plain paint."""
    n = 0
    for m in bpy.data.materials:
        nt = m.node_tree
        if nt is None or m.get('thrift') or not any(x.type in ('TEX_NOISE', 'TEX_VORONOI') for x in nt.nodes): continue
        P = [x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED']; O = next((x for x in nt.nodes if x.type == 'OUTPUT_MATERIAL' and x.is_active_output), None)
        if len(P) != 1 or O is None or not O.inputs['Surface'].links or O.inputs['Surface'].links[0].from_node != P[0]: continue
        p, N, K_ = P[0], nt.nodes.new, nt.links.new; q = N('ShaderNodeBsdfPrincipled'); lp = N('ShaderNodeLightPath'); mx = N('ShaderNodeMixShader')
        for i, j in zip(p.inputs, q.inputs):
            if hasattr(i, 'default_value') and not i.name.endswith(('Normal', 'Tangent')): j.default_value = i.default_value
        if m.get('bounce'): c = lin(m['paint']); b = lin(m['bounce']); f = N('ShaderNodeMix'); f.data_type = 'RGBA'; f.inputs[6].default_value = (*c, 1); f.inputs[7].default_value = (*[x+(y-x)*m['quiet'] for x, y in zip(c, b)], 1); K_(lp.outputs['Is Diffuse Ray'], f.inputs['Factor']); K_(f.outputs[2], q.inputs['Base Color'])
        K_(lp.outputs['Is Camera Ray'], mx.inputs[0]); K_(q.outputs[0], mx.inputs[1]); K_(p.outputs[0], mx.inputs[2]); K_(mx.outputs[0], O.inputs['Surface']); m['thrift'] = 1; n += 1
    return n

class Hall:
    """One hall, two colours. The windows are real holes in the back wall, so light patches, bars and the view all agree."""
    def __init__(s, colour='blue', back=620., lit=(0, -70), az=66., el=27., power=9., sky=.30, win=(178, 46, 540), pitch=296., at_u=.52, wall_h=690., glass=2.6, soft=.5, sun_hex=None, sky_hex=('#E4ECFB', '#C9D6F0'), fill=1., bars=(1, 3), walls=True, room=True, half=1180., front=-1500., roof=False):
        blue = colour == 'blue'; s.colour, s.M = colour, mats(blue); s.floor = rbox('floor', 5200, 5200, 4, .1, matte_floor() if blue else white_floor(), loc=(0, 0, -2)); s.cam = camera(lens=50); s.cam.data.clip_start = .5; s.cam.data.clip_end = 9000
        a, e = math.radians(az), math.radians(el); to = Vector((math.cos(e)*math.cos(a), math.cos(e)*math.sin(a), math.sin(e))); s.dir = -to; s.key = sun('sun', s.dir, power, sun_hex or ('#FFF6E8' if blue else '#FFFDF9'), soft); world(*sky_hex, sky); s.obs = []
        if fill: s.fill = area('fill', (-260, -900, 420), (0, 0, 40), 700, fill*(6.5e6 if blue else 3.2e6), '#FFFFFF')
        if not walls: return
        mw = plaster('wall-'+colour, *((BLUE, '#1F56DA') if blue else ('#F3F4F7', '#E9ECF1'))); tr = coat('trim-'+colour, BLUE if blue else '#F7F8FB', .4); w, z0, z1 = win; t = (back-lit[1])/to.y; xc = lit[0]+to.x*t+(.5-at_u)*w; B = lambda x0, x1, za, zb, m=mw, d=34., y=back: s.obs.append(rbox('w', x1-x0, d, zb-za, .5, m, seg=2, loc=((x0+x1)/2, y+d/2, (za+zb)/2)))
        n = 8; xs = [xc+k*pitch for k in range(-n, n+1)]; B(xs[0]-900, xs[-1]+900, 0, z0); B(xs[0]-900, xs[-1]+900, z1, wall_h); B(xs[0]-900, xs[0]-w/2, z0, z1); B(xs[-1]+w/2, xs[-1]+900, z0, z1)
        for p, q in zip(xs[:-1], xs[1:]): B(p+w/2, q-w/2, z0, z1)
        for x in xs:
            B(x-w/2-7, x+w/2+7, z0-5, z0+1.5, tr, 10., back-8)
            for i in range(bars[0]): u = x-w/2+w*(i+1)/(bars[0]+1); B(u-2.6, u+2.6, z0, z1, tr, 6., back+12)
            for i in range(bars[1]): v = z0+(z1-z0)*(i+1)/(bars[1]+1); B(x-w/2, x+w/2, v-2.6, v+2.6, tr, 6., back+12)
        B(-3000, 3000, 0, 15, tr, 2.4, back-2.4); g = mesh_obj('out', [(-4000, back+400, -200), (4000, back+400, -200), (4000, back+400, 1600), (-4000, back+400, 1600)], [(0, 1, 2, 3)], emission('out', '#FFFCF5', glass)); g.visible_diffuse = g.visible_shadow = False
        if room: s.room(mw, tr, back, half, front, wall_h, pitch, xs)
        if roof: r = mesh_obj('roof', [(-4000, back+17, wall_h), (4000, back+17, wall_h), (4000, back+17, 4000), (-4000, back+17, 4000)], [(0, 1, 2, 3)], mw); r.visible_camera = r.visible_diffuse = r.visible_glossy = False   # no sun over the top: the far wall stays deep
    def room(s, mw, tr, back, half, front, h, pitch, xs):
        """Side walls with pilasters and tall doors, a front wall, a ceiling on deep beams with round lamps. Only the lens and mirrors see them, so the light in the hall stays exactly as set."""
        out = []; add = lambda o: (out.append(o), o)[1]; box = lambda w, d, z, x, y, zz, m=mw, b=.6: add(rbox('room', w, d, z, b, m, seg=2, loc=(x, y, zz))); L_ = back-front; cy = (back+front)/2
        for sx in (-1, 1):
            box(20, L_, h+50, sx*(half+10), cy, h/2+25); box(2.4, L_, 15, sx*(half-1.2), cy, 7.5, tr)
            for k in range(int(L_//pitch)+1): box(16, 46, h+46, sx*(half-8), back-150-k*pitch, h/2+23)
            for dy in (-1, 1):                                                                 # a pair of hall doors with push bars
                y = back-150-2.5*pitch+dy*56; box(5, 108, 262, sx*(half-3), y, 131, mw, .8); add(tube('bar', [(sx*(half-9), y-40, 104), (sx*(half-9), y+40, 104)], 1.7, s.M['steel'], 20, 4))
            box(9, 236, 12, sx*(half-4.5), back-150-2.5*pitch, 271, tr)
        box(2*half, 20, h+50, 0, front-10, h/2+25); box(2*half, 20, 60, 0, back+10, h+24); box(2*half, 2.4, 15, 0, front+1.2, 7.5, tr)
        for k in range(int(2*half//pitch)+1): box(46, 16, h+46, xs[0]+pitch/2+round((-half-xs[0])/pitch)*pitch+k*pitch, front+8, h/2+23)
        add(rbox('ceil', 2*half, L_, 6, .1, mw, seg=1, loc=(0, cy, h+48)))
        lamp = emission('lamp', '#FFFDF6', 1.6)
        for x in xs:
            if abs(x-pitch/2) < half: box(20, L_, 46, x-pitch/2, cy, h+22)
            if abs(x) < half:
                for k in range(3): y = back-330-k*2*pitch; add(tube('flex', [(x, y, h+44), (x, y, h-58)], .8, s.M['foot'], 10, 2)); add(lathe('shade', [(0, 26), (5, 25), (9, 21), (26, 6), (31, 0), (30.4, 0), (25, 5.2), (8.6, 20), (0, 22)], s.M['white'] if s.colour == 'blue' else tr, 72, loc=(x, y, h-84))); add(lathe('bulb', [(0, 0), (24, 0), (24, .4), (0, .4)], lamp, 48, loc=(x, y, h-82)))
        for o in out:
            for q in [o]+list(o.children): q.visible_diffuse = q.visible_shadow = q.visible_transmission = False
    def view(s, loc, at_, lens, fstop=None, focus=None, roll=0.): look(s.cam, loc, at_, roll, lens, fstop, focus)
def road(lines, size, mat, x, y, stretch=1., lead=1.12, face='AnekLatin-ExpandedSemiBold', al='LEFT', rot=0., z=.06, dot=None):
    """Floor lettering, first line farthest away, stretched along the way you look like a road marking. Returns the objects."""
    out = []; root = empty('road', (x, y, 0)); root.rotation_euler = (0, 0, rot)
    for i, w in enumerate(lines):
        t = text(w, size, mat, (0, -i*size*lead*stretch, z), align=al, face=face, parent=root); t.scale = (1, stretch, 1); bpy.context.view_layer.update(); out.append(t)
        if dot and i == len(lines)-1: W_ = t.dimensions.x; x1 = W_ if al == 'LEFT' else W_/2; r = size*.105; d = lathe('dot', [(0, z), (r, z), (r, 0)], dot, 48, parent=root); d.location = (x1+r*1.75, -i*size*lead*stretch-size*stretch*.262+r*stretch*.35, 0); d.scale = (1, stretch, 1); out.append(d)
    return root, out

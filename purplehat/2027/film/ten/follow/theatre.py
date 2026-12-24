"""The small theatre behind the portal: eight rows of blue tip-up seats, letters on the row ends, walnut ribs, a screen that counts down. Row C, seat 14."""
from ten.follow.world import *
SP, HALF, SW = 56., 72., 23.                                                              # seat pitch, half the aisle, half a seat
NROW = len(ROWS)
def fabric(name='f-wool', a='#1C55EE', b_='#123FC4'):
    m, k = fresh(name, a, rough=.9, spec=.12, sheen=.7, sheen_tint='#7FA6FF')
    if not k: return m
    b, N, K_, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; w = noise(P, 2.4, 3, .7); q = noise(P, .06, 4, .6); K_(mix_(rng(M('ADD', M('MULTIPLY', w, .5), M('MULTIPLY', q, .5)), .36, .64, 0, 1, True), b_, a), b.inputs['Base Color']); K_(bump(w, .5, .12), b.inputs['Normal']); return m
def seat_parts():
    """Meshes of one seat with the back's foot at y = 0, facing +y: back, shell, cushion (turns about its rear edge)."""
    wl = fabric(); sh = coat('f-seatshell', '#F3F5FA', .35, .05, spec=.45); out = {}
    b = rbox('back', 47, 9, 62, 4.2, wl, 7, loc=(0, 0, 0)); [v.co.__setitem__(slice(None), (v.co.x, v.co.y+1.6*(v.co.x/23.5)**2, v.co.z)) for v in b.data.vertices]; out['back'] = b.data; c = rbox('shell', 48.5, 3, 78, 1.4, sh, 5); out['shell'] = c.data; q = rbox('cush', 45, 45, 11, 4.6, wl, 7); [v.co.__setitem__(slice(None), (v.co.x, v.co.y+25., v.co.z+.9*(1-(v.co.x/22.5)**2)*(v.co.z > 0))) for v in q.data.vertices]; out['cush'] = q.data; u = rbox('pan', 42, 40, 2.4, 1., sh, 4); [v.co.__setitem__(slice(None), (v.co.x, v.co.y+24., v.co.z-6.)) for v in u.data.vertices]; out['pan'] = u.data
    a = rbox('arm', 5.4, 40, 3.4, 1.5, walnut('f-walnutarm', axis=1), 5); out['arm'] = a.data; p = rbox('side', 3.2, 34, 56, 1.4, sh, 4); out['side'] = p.data
    for o in (b, c, q, u, a, p): bpy.data.objects.remove(o)
    return out
def theatre(F, ours=True, level=lambda f: 1.):
    """level(f): house lights, 1 to 0."""
    z = ZC; X0, X1, Y0, Y1, TP = AX-620, AX+620, PORT+20, 6300., z+560; wn = oak('f-rib', '#8A5630', '#55331A', 2, .36); nv = principled('f-navy', '#14257E', rough=.8); st = alu_()
    cp, k = fresh('f-carpet', '#1B3FBF', rough=.95, spec=.05, sheen=.5, sheen_tint='#5E8BFF')
    if k: b, N, K_, M, rng, noise, mix_, mapping, attr, bump, fl = k; P = N('ShaderNodeNewGeometry').outputs['Position']; tf = noise(P, 1.8, 3, .7); K_(mix_(rng(M('ADD', M('MULTIPLY', tf, .6), M('MULTIPLY', noise(P, .02, 4, .6), .4)), .36, .66, 0, 1, True), '#122E9C', '#2350D6'), b.inputs['Base Color']); K_(bump(tf, .6, .5), b.inputs['Normal'])
    quad(X0, X1, Y0-20, Y1, z, cp, 'carpet'); boxes([(X0-10, X0, Y0, Y1, z, TP), (X1, X1+10, Y0, Y1, z, TP), (X0, X1, Y0, Y1, TP, TP+10)], nv, 'box')
    boxes([(sx*612+AX-8, sx*612+AX+8, y, y+7, z, TP) for sx in (-1, 1) for y in np.arange(Y0+6, Y1, 24.)], wn, 'ribs'); boxes([(X0, X1, y, y+26, TP-26, TP-2) for y in np.arange(Y0+80, Y1, 190.)], nv, 'beams')
    boxes([(X0, X1, Y0-1, Y0+1.5, z+264, TP), (X0, AX-103, Y0-1, Y0+1.5, z, z+264), (AX+103, X1, Y0-1, Y0+1.5, z, z+264)], wn, 'backwall')
    # seats
    S = seat_parts(); cols = [HALF+SW+4+i*SP for i in range(9)]
    for r in range(NROW):
        y = ROW0+r*RP+(330 if r > 5 else 0)
        for sx in (-1, 1):
            for i, c in enumerate(cols):
                x = AX+sx*c; hero = ours and ROWS[r] == 'C' and sx > 0 and i == 0; op = (lambda f: 4+80*(1-back(ramp(f, 396, 403), 1.4))) if hero else (lambda f: 84+4*hash1(i, r))
                for n_, loc, rx in (('back', (x, y, z+75), .07), ('shell', (x, y-5.4, z+66), .07)): o = link(bpy.data.objects.new(n_, S[n_])); o.location = loc; o.rotation_euler = (rx, 0, 0)
                for n_ in ('cush', 'pan'): o = link(bpy.data.objects.new(n_, S[n_])); bake(o, F, [Matrix.Translation((x, y+7, z+39)) @ Matrix.Rotation(math.radians(op(f)), 4, 'X') for f in F])
                o = link(bpy.data.objects.new('arm', S['arm'])); o.location = (x+SP/2, y+17, z+63); 
                if i < 5: o = link(bpy.data.objects.new('side', S['side'])); o.location = (x+SP/2, y+15, z+34)
            x = AX+sx*(cols[0]-SP/2-.8); rbox('end', 4.6, 56, 92, 2., coat('f-end', '#F6F7FB', .32, .05, spec=.45), loc=(x, y+13, z+46)); rbox('endarm', 6.4, 46, 3.6, 1.6, walnut('f-walnutarm', axis=1), loc=(x+sx*.4, y+16, z+64)) if False else None
            t = text(ROWS[r], 30/TYPE_K, emission('f-letter', '#2563EB', 1.6), (x-sx*2.45, y+13, z+62), (math.pi/2, 0, -sx*math.pi/2), 'AnekLatin-ExpandedExtraBold', .25)
            e = boxes([(x-sx*2.2-3, x-sx*2.2+3, y-10, y+36, z+3.2, z+4.4)], emission('f-step', '#DCE8FF', 5.), 'aisle light'); e.visible_diffuse = False; a = area('al', (x-sx*5, y+13, z+5), (x-sx*40, y+13, z), 8, 2.6e3, '#CFE0FF', 40); a.visible_glossy = False
    # stage and screen
    boxes([(X0, X1, 5560, 6300, z, z+70)], coat('f-stage', '#F4F6FB', .3, .05), 'stage'); scr = emission('f-screen', '#1F5BEA', 1.7); boxes([(AX-400, AX+400, 6050, 6060, z+110, z+500)], scr, 'screen'); a = area('sc', (AX, 6030, z+300), (AX, 4800, z+60), 760, 1., '#3F7BFF', 360); a.visible_glossy = False; bake_value(a.data, 'energy', F, [2.6e6*(.5+.5*level(f)) for f in F])
    wt = emission('f-count', '#FFFFFF', 3.2)
    for s_, a, b in (('0:43', 340, 372), ('0:42', 372, 396), ('0:41', 396, 420), ('0:40', 420, 624)):
        if a <= max(F) and b > min(F): o = text(s_, 210/TYPE_K, wt, (AX, 6046, z+305), (math.pi/2, 0, 0), 'AnekLatin-ExpandedExtraBold', .5); o.rotation_euler = (math.pi/2, 0, 0); bake_vis(o, F, [a <= f < b for f in F])
    # house lights: warm, from the beams
    for y in (4480, 4860, 5250):
        for x in (AX-300, AX+300): a = area('house', (x, y, TP-34), (AX+(x-AX)*.6, y+30, z), 200, 1., '#FFDDB0', 260); a.visible_glossy = False; bake_value(a.data, 'energy', F, [.95e6*level(f) for f in F])
    for sx in (-1, 1): e = boxes([(AX+sx*598-2, AX+sx*598+2, Y0+20, Y1, z+300, z+303)], glow('f-cove%d' % sx, '#FFD9A0', F, lambda f: .4+7.*level(f)), 'cove'); e.visible_diffuse = False
    k = area('key', (AX-150, 5150, z+420), (AX+90, 4820, z+60), 90, 1., '#FFE9CC'); k.visible_glossy = False; bake_value(k.data, 'energy', F, [.95e6*level(f)+.12e6 for f in F]); r = area('rim', (AX+60, 4300, z+380), (AX+70, 4830, z+50), 120, 1., '#6E9BFF'); r.visible_glossy = False; bake_value(r.data, 'energy', F, [9e5 for f in F])

"""The entrance hall: white polished stone, a blue wall with white doors that all look the same, a glass roof, round columns, tall windows with the morning in them. The film begins and ends here."""
from ten.follow.things import *
DOORS, WIN, WX0, WX1 = 1250., -1050., -2600., 3300.; COL = [(x, y) for x in (-990, -370, 370, 990, 2050, 2700) for y in (560,)]+[(-1500, -520), (-760, -520), (1290, -190), (2050, -520), (2700, -520)]
def hall(FR, sun_k=None, az=304., el=42.):
    """sun_k(f): how much of the morning is there, 1 = all of it. Returns the sun."""
    s = daylight(az=az, el=el, power=5.0, hex_='#FFE8CB', angle=.45); skies(Vector(s['dir'])); H = 760.; wh = coat('o-wall', '#F5F7FB', .5, .05, spec=.35); bl = coat('o-door', BLUE_, .30, .05, spec=.5); br = brass(); cn = coat('o-col', '#F7F8FB', .34, .05, spec=.45)
    quad(WX0-600, WX1+600, WIN-1500, DOORS+60, 0, terrazzo())
    B, D, G, J = [], [], [], []; w, p = 118., 215.; xs = [WX0+160+p*i for i in range(int((WX1-WX0-200)/p))]                          # doors in white reveals, a fanlight over each
    last = WX0
    for x in xs: B += [(last, x-w/2, DOORS, DOORS+40, 0, 470)]; last = x+w/2; B += [(x-w/2, x+w/2, DOORS, DOORS+40, 312, 330)]; D += [(x-w/2+1, x-.6, DOORS+22, DOORS+28, 1, 311), (x+.6, x+w/2-1, DOORS+22, DOORS+28, 1, 311)]; D += [(x+a, x+b, DOORS+19, DOORS+23, z0, z1) for a, b in ((-52, -8), (8, 52)) for z0, z1 in ((22, 118), (136, 292))]; J += [x]
    B += [(last, WX1, DOORS, DOORS+40, 0, 470), (WX0, WX1, DOORS, DOORS+40, 470, 520), (WX0, WX1, DOORS-10, DOORS, 0, 14), (WX0, WX1, DOORS-16, DOORS, 520, 534)]; B += [(x-7, x+7, DOORS, DOORS+30, 534, H) for x in np.arange(WX0, WX1, p/1.)]
    boxes(B, coat('o-dwall', '#1F5BEA', .46, .05, spec=.35), 'doorwall'); boxes(D, coat('o-doorw', '#F8F9FC', .28, .05, spec=.5), 'doors'); [tube('pull', [(x+a, DOORS+13, 88), (x+a, DOORS+13, 146)], 1.5, br, 14, 4) for x in J if abs(x) < 1300 or True for a in (-5.5, 5.5)]
    W = [(x-34, x+34, WIN-26, WIN, 0, H) for x in np.arange(WX0, WX1+1, 620.)]+[(WX0, WX1, WIN-20, WIN-6, z-4, z+4) for z in (250, 500)]+[(x-3.5, x+3.5, WIN-20, WIN-6, 0, H) for x in np.arange(WX0+155, WX1, 620.)]+[(WX0, WX1, WIN-30, WIN, 0, 34)]; boxes(W, wh, 'windows')
    R = [(x-15, x+15, WIN-30, DOORS+40, H, H+64) for x in np.arange(WX0, WX1+1, 620.)]+[(WX0, WX1, y-12, y+12, H+50, H+84) for y in np.arange(WIN, DOORS, 460.)]; boxes(R, wh, 'beams')
    mesh_obj('end', [(WX1, WIN, 0), (WX1, DOORS, 0), (WX1, DOORS, H+80), (WX1, WIN, H+80)], [(0, 1, 2, 3)], coat('o-end', '#1F5BEA', .5, .05), False); mesh_obj('end', [(WX0, WIN, 0), (WX0, DOORS, 0), (WX0, DOORS, H+80), (WX0, WIN, H+80)], [(0, 1, 2, 3)], wh, False)
    for i, (ch, a) in enumerate((('A', 90), ('B', -90), ('C', 0))):                        # the old way of telling people where to go
        z = 520-i*165; t = text(ch, 150/TYPE_K, wh, (WX1-3, 330, z-52), (math.pi/2, 0, -math.pi/2), 'AnekLatin-ExpandedExtraBold', 1.); t.data.align_y = 'TOP_BASELINE'; arrow((WX1-3, 40, z), 62., a, wh)
    for x, y in COL: turned_('col', [(58, 0), (58, 9), (55, 12), (47, 13), (45, 16), (44.5, H)], cn, 72, None, (x, y, 0)); turned_('band', [(45.3, 118), (45.3, 131)], bl, 72, None, (x, y, 0))
    a = area('fillh', (400, 200, 700), (400, 200, 0), 1500, 1.2e6, '#DCE8FF', 1300); a.visible_glossy = False
    return s, a

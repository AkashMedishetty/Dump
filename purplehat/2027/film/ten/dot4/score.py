"""Who is hit when. Shared by picture and sound. A vessel: kind, radius of its mouth, height, place on the roof."""
OFF, END = 1, 312                                                                          # the first drop lands one frame after the film begins
VESSELS = [('bowl', 17., 9.5, 0, 0), ('pot', 13., 13.5, 33, 14), ('bowl', 8., 5.5, -25, -5), ('bowl', 13., 8., -31, 19), ('tumbler', 4.2, 11.5, 23, -9), ('bucket', 15.5, 25., 24, 48), ('dayan', 7.6, 25., -8, 37), ('bayan', 11.5, 24., -33, 47), ('tin', 0, 0, 78, 30), ('lota', 6., 12., 9, 25),
    ('katori', 5.4, 4.6, -17, 13), ('katori', 5.4, 4.6, 15, -21), ('tumbler', 4.2, 11.5, -39, -2), ('bowl', 10.5, 7., 44, -9), ('pot', 10., 11., -56, 8), ('katori', 5.4, 4.6, 31, -24), ('bowl', 9., 6., -45, -20), ('bucket', 15.5, 25., -68, 42), ('katori', 5.4, 4.6, -29, -23), ('pot', 15., 15., 57, 58), ('bowl', 15., 9., -72, -14), ('tumbler', 4.2, 11.5, 52, 11), ('katori', 5.4, 4.6, -9, -30), ('bowl', 11., 7., 62, -30), ('tumbler', 4.2, 11.5, -50, 28), ('bowl', 8., 5.5, 2, 64), ('katori', 5.4, 4.6, 48, -38), ('pot', 11., 11., -20, 76), ('lota', 6., 12., -62, 68), ('bowl', 13., 8., 26, 86)]
_w = lambda v: 20. if v[0] == 'tin' else v[1]*dict(lota=1.34, dayan=1.18, bayan=1.18).get(v[0], 1.12)
def _apart(V):
    """Nobody stands on anybody: they push each other away, the first one stays."""
    V = [list(v) for v in V]
    for _ in range(400):
        for i in range(len(V)):
            for j in range(i):
                a, b = V[i], V[j]; dx, dy = a[3]-b[3], a[4]-b[4]; d = (dx*dx+dy*dy)**.5; g = _w(a)+_w(b)+1.2-d
                if g > 0: k = g/d*(1. if j == 0 else .5); a[3] += dx*k; a[4] += dy*k; b[3] -= 0 if j == 0 else dx*k; b[4] -= 0 if j == 0 else dy*k
    return [(v[0], v[1], v[2], round(v[3], 1), round(v[4], 1)) for v in V]
VESSELS = _apart(VESSELS)
NOTE = {0: 'A4', 1: 'E4', 2: 'E5', 3: 'C5', 4: 'A5', 9: 'G5', 10: 'C6', 11: 'E6', 12: 'D6', 13: 'D5', 14: 'G4', 15: 'G6', 16: 'A5', 18: 'D6', 19: 'C4', 20: 'A4', 21: 'E6', 22: 'A6', 23: 'C5', 24: 'G6', 25: 'E5', 26: 'C6', 27: 'D4', 28: 'D5', 29: 'G4'}
STEP = 3.25
def hits():
    """(frame, vessel, radius of the drop)"""
    L = []; big = {0: 4.1, 1: 4.2, 3: 4., 5: 4.5, 17: 4.5, 7: 4., 6: 3.4, 8: 4.2, 13: 3.6, 19: 4.2, 20: 4.2, 23: 3.6, 29: 3.8, 14: 3.4}
    def h(bar, step, *v): L.extend((round(OFF+52*bar+STEP*step, 2) % END, i, min(big.get(i, 2.5), 1.7 if VESSELS[i][0] == 'tumbler' else 2.1 if VESSELS[i][0] == 'katori' else 9.)) for i in v)
    h(0, 0, 0); h(0, 8, 1); h(0, 14, 2)
    h(1, 0, 3); h(1, 4, 0); h(1, 5, 20); h(1, 6, 4); h(1, 11, 16); h(1, 8, 13); h(1, 10, 10); h(1, 12, 1); h(1, 14, 11); h(1, 15, 2)
    for b in (2, 3, 4):
        h(b, 0, 5, 0, 20); h(b, 6, 5); h(b, 10, 17); h(b, 4, 8, 23); h(b, 12, 8); [h(b, s, 6) for s in (3, 7, 14)]; [h(b, s, 7) for s in (0, 8, 11)]
        M = {2: ((0, 3), (2, 10), (3, 4), (5, 2), (6, 9), (8, 1), (9, 11), (10, 12), (12, 13), (13, 15), (14, 21), (15, 16)), 3: ((0, 13), (1, 22), (2, 4), (4, 0), (5, 18), (6, 3), (7, 24), (8, 9), (9, 2), (10, 1), (11, 15), (12, 16), (13, 10), (14, 26), (15, 12)), 4: ((0, 1), (2, 11), (3, 16), (4, 25), (6, 0), (7, 4), (8, 3), (10, 10), (11, 21), (12, 9), (14, 13))}[b]
        [h(b, s, v) for s, v in M]; [h(b, s, v) for s, v in ((1, 27), (5, 29), (9, 19), (13, 14), (8, 28))]
    h(5, 0, 5, 0); h(5, 4, 3); h(5, 6, 2); h(5, 8, 1); h(5, 12, 10)
    return sorted(set(L))
HIT = hits()

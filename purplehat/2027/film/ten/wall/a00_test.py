from ten.wall.things import *
import os
def build(F):
    cam = begin(35); M = plasters(); whole(M); ground(); L = title(M[0]); [setattr(o, 'matrix_basis', Matrix.Translation((x, -TD/2, z)) @ UP) for j, i, o, x, z, w in L]
    v = os.environ.get('V', '0')
    if v == '0': world('#2B62F0', '#0E2FA8', .55); spot('p', (-700, -900, 120), (0, 0, 800), 9e7, '#FFF1DC', 70)
    if v == '1': daylight(az=205, el=38, power=5.6, hex_='#FFF0DA', sky_hex='#2462FF', sky=1.)
    if v == '2': world('#3E74FF', '#1436B4', .75); sun('k', (-.9, .42, -.5), 2.2, '#FFE2B8', .6)
    K = dict(a=((0, -1003, 745), (0, 0, 745), 35), b=((-240, -900, 420), (10, 0, 620), 35), c=((130, -420, 250), (-20, 40, 440), 32))[os.environ.get('C', 'a')]
    Cam(cam, lambda f: dict(loc=K[0], at=K[1], lens=K[2], fstop=8.), list(F)); return None, lambda f: dict(bloom=.07, vig=.13, contrast=1.08, clean=float(os.environ.get('CL', 1)))

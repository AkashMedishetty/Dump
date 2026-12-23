"""420-480. All 300 are back. Row by row they drop on to their chairs."""
from ten.onbreak.b01_gone import *
A = START['b08_full']; K = 4.1
def when(r, c): return 3+1.25*(ROWS-1-r)+.35*abs(c-(COLS-1)/2)*.6+1.6*hash1(r*31+c, 2)
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(27); hall(FR); me = [cup_mesh(level=v, seg=48) for v in (5.2, 4.6, 3.8)]
    for r in range(ROWS):
        for c in range(COLS):
            x, y = place(r, c); t0 = when(r, c); o = link(bpy.data.objects.new('g', me[(r*7+c) % 3])); yw = math.pi/2*(1 if hash1(r+c*17, 5) > .5 else -1)+.7*(hash1(r*3+c, 4)-.5); M = []
            for f in FR: t = T_(f); u = clamp((t0-t)/7.); d = t-t0; z = 45.8+210*u*u+(7*abs(math.sin(d*.72))*math.exp(-d/3.) if d > 0 else 0); tl = 7*math.exp(-d/3.5)*math.sin(d*1.1+c) if d > 0 else 0; M.append(Matrix.Translation((x, y+1, z)) @ Matrix.Rotation(yw, 4, 'Z') @ Matrix.Rotation(math.radians(tl), 4, 'Y') @ Matrix.Scale(K, 4))
            bake(o, FR, M, [T_(f) > t0-7.5 for f in FR])
    E = END_POSE; Cam(cam, lambda f: dict(loc=(0, -400+.7*T_(f), 330), at=E['at'], lens=E['lens'], fstop=E['fstop'], focus=(0, 300., 60.), roll=0.), FR); return None, lambda f: dict(bloom=.10, vig=.16, contrast=1.08, sat=1.04)

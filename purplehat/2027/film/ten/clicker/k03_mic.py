"""156-240. Second witness: microphone 2. Hears everything. Except when it matters."""
from ten.clicker.things import *
A = START['k03_mic']; S = 27.; HANG = 46
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(70); corner(S, False, 5); table_stand(12.); led = lambda f: 18.*(1-smooth(ramp(T_(f), HANG-2, HANG))); m = stage_mic(FR, led)
    def pose_(f):
        t = T_(f); nod = 5*math.sin(clamp((t-8)/18)*math.pi*4)*(1-ramp(t, 8, 30)) if t > 8 else 0; d = t-HANG; hang = 0 if d <= 0 else 58*(1-math.exp(-d/2.8)*(math.cos(d*.85)+.3*math.sin(d*.85))); turn = 14*smooth(ramp(t, HANG+6, HANG+16))
        return Matrix.Translation((0, 0, 12.6)) @ Matrix.Rotation(math.radians(-20+turn), 4, 'Z') @ Matrix.Rotation(math.radians(-9-nod+hang*.0), 4, 'Y') @ Matrix.Rotation(math.radians(10+nod+hang), 4, 'X') @ Matrix.Translation((0, 0, 14.5))
    bake(m, FR, [pose_(f) for f in FR]); clip = lathe('clip', [(1.5, -1.6), (1.72, -1.6), (1.72, 1.6), (1.5, 1.6)], principled('k-clip', '#1C55EE', rough=.35, coat=.4), 64); bake(clip, FR, [pose_(f) @ Matrix.Translation((0, 0, -14.5)) for f in FR])
    shoulder(cam, FR, A, S, mid=.72, size=2.15, side=-5., x=.5, y=.40, lens=70., snaps=((28, 1.38, .0, .16), (HANG+3, 1/1.30, .0, -.20)), fstop=3., seed=3.4, sway=1., up=.05); return None, lambda f: dict(bloom=.12, vig=.16, contrast=1.10, sat=1.03)

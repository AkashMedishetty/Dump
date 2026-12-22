"""0-66. An empty hall in the morning. The sun swings in, blurred, and snaps into focus on the beat: the light on the floor says it. Then the lens falls into the full stop."""
from room.hallight import *
A = START['r01_room']; LINES = ['Give us', 'an empty', 'room.']; PX = 172; Y0 = .555
def build(F):
    w, each = empty_hall(F, [(ink_mask(LINES, PX, Y0, .0833, lead=1.04, al='l'), -9, 99)], lambda t: (15*(1-out5(ramp(t, -4, 14))), .5+7.5*(1-out3(ramp(t, -4, 13))), .35+.65*ramp(t, -4, 10)), A)
    f_ = ImageFont.truetype(TTF % 'ExpandedSemiBold', PX); dx = .0833+(f_.getlength(LINES[2])-PX*.13)/1080; dot, _ = on_floor(K0, dx, Y0+(2*1.04*PX-PX*.085)/1920)
    def cam(f):
        t = f-A; e = out3(ramp(t, -5, 18)); q = in2(ramp(t, 51.5, 65.)); k = frame((0, 0, 0), 90.-8*(1-e), 21.+27*(1-e), 460.-130*(1-e)-17*smooth(ramp(t, 4, 60)), .615, lens=26); l, a = np.array(k['loc']), np.array(k['at']); to_ = dot+np.array([0, -3.4, 5.2]); return dict(k, loc=tuple(l+(to_-l)*q), at=tuple(a+(dot-a)*smooth(ramp(t, 50, 62))), roll=-5*(1-e)+10*q, fstop=2.8, focus=float(np.linalg.norm(l+(to_-l)*q-dot)))
    w.camera(cam, F); return each, grade(w, haze=.12)

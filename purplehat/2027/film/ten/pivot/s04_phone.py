"""144-204. The phone on the step, beside the cushion that fell down. The keynote does not come."""
from ten.pivot.things import *
from line.props import phone
A = START['s04_phone']; PIC = '/opt/phe/work/ten/pivot/ui.png'
def ui(path=PIC):
    """The lock screen: 9:41, a message from the keynote speaker."""
    if os.path.exists(path): return path
    from PIL import Image, ImageDraw, ImageFont; W, H = 1080, 2340; im = Image.new('RGB', (W, H)); d = ImageDraw.Draw(im); T = lambda n, s: ImageFont.truetype('/opt/phe/ttf/%s.ttf' % n, s)
    for y in range(H): k = y/H; d.line([(0, y), (W, y)], fill=tuple(int(a*(1-k)+b*k) for a, b in zip((32, 92, 240), (18, 48, 190))))
    d.text((W/2, 420), '9:41', font=T(BIG, 250), fill='white', anchor='mm'); d.text((W/2, 600), 'Wednesday', font=T(MED, 62), fill=(220, 230, 255), anchor='mm'); d.rounded_rectangle((60, 860, W-60, 1330), 70, fill=(246, 248, 253)); d.ellipse((110, 915, 230, 1035), fill=(42, 13, 110)); d.text((170, 975), 'K', font=T(BIG, 70), fill='white', anchor='mm'); d.text((270, 938), 'Keynote speaker', font=T(SEMI, 58), fill=(20, 14, 60), anchor='lm'); d.text((270, 1012), 'now', font=T(MED, 44), fill=(110, 118, 150), anchor='lm'); d.text((114, 1140), 'Flight cancelled.', font=T(SEMI, 76), fill=(20, 14, 60), anchor='lm'); d.text((114, 1240), 'So sorry.', font=T(SEMI, 76), fill=(20, 14, 60), anchor='lm'); os.makedirs(os.path.dirname(path), exist_ok=True); t = path[:-4]+'.%d.png' % os.getpid(); im.save(t); os.replace(t, path); return path
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(50); s_ = daylight(az=-150, el=34, power=6.0, hex_='#FFE6C0', sky_hex='#7FA6FF', sky=.46, angle=.5); gobo(s_, (0, 4, 0), 150, (2, 3), (36., 34.), 2.2, 34, 9, 18, (3, 0), 320); st = principled('p-step', '#F4F5F8', rough=.38, coat=.2, coat_rough=.15, spec=.4); br = brass_()
    rbox('step', 400, 58, 16, .5, st, loc=(0, 8, -8)); rbox('riser', 400, 40, 17, .5, st, loc=(0, 56, 8)); rbox('nose', 400, 1.5, .5, .15, br, loc=(0, 37, 16.6)); rbox('nose', 400, 1.5, .5, .15, br, loc=(0, -20.3, -.05)); rbox('step', 400, 60, 16, .5, st, loc=(0, -50, -24.5))
    ve, w = velvet('p-velvet', '#1238D8', '#8FB2FF'), principled('p-welt', '#8FB4FF', rough=.6, spec=.2); c = cushion(ve, w); c.matrix_world = Matrix.Translation((25, 19, 7.)) @ Matrix.Rotation(math.radians(24), 4, 'Z') @ Matrix.Rotation(math.radians(9), 4, 'Y'); p, m = phone(ui(), k=1.35); M = []
    for f in FR: t = T_(f); on = (4 <= t < 14) or (20 <= t < 30); q = math.sin(t*2.6)*(1 if on else 0); M.append(Matrix.Translation((-4.+.10*q, -4.+.02*t*on, .02)) @ Matrix.Rotation(math.radians(14+.9*q+(.10*t)), 4, 'Z'))
    bake(p, FR, M); pc = path_cam([(-3, (-16., -44., 38.), (-2., -2., 1.), 5., 46, 4.), (16, (-9., -30., 34.), (-3.6, -2.4, 1.), 7., 50, 4.), (62, (-6., -22., 28.), (-3.8, -1.6, 1.), 10., 54, 4.)]); Cam(cam, lambda f: {**pc(T_(f)), 'focus': (-4., -2., .9)}, FR); area('soft', (-40, -30, 60), (0, 0, 0), 60, 24000., '#EAF1FF'); return None, lambda f: dict(bloom=.10, vig=.16, contrast=1.08, sat=1.04)

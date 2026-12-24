"""python walls.py <outdir>   two pictures that stand far behind the table: a blue wall with the light of a window on it, and the sky round the sun. Drawn, then blurred as a lens would."""
import sys, numpy as np, cv2
def hexc(h): return np.float32([int(h[i:i+2], 16) for i in (1, 3, 5)])/255
def leaves(M, seed, n, box, k=1.):
    g = np.random.default_rng(seed)
    for i in range(n): c = (int(g.uniform(box[0], box[1])), int(g.uniform(box[2], box[3]))); cv2.ellipse(M, c, (int(g.uniform(50, 90)*k), int(g.uniform(14, 24)*k)), float(g.uniform(20, 70)), 0, 360, 0., -1, cv2.LINE_AA)
def wall():
    H, W = 1200, 2400; L = np.zeros((H, W), np.float32)
    for x0 in (260, 1330):
        for i in range(2):
            for j in range(3): x, y = x0+i*250, 150+j*270; cv2.fillPoly(L, [np.int32([(x+j*55, y), (x+225+j*55, y+40), (x+225+(j+1)*55-8, y+285), (x+(j+1)*55-8, y+245)])], 1., cv2.LINE_AA)
    leaves(L, 3, 26, (260, 760), ) if False else leaves(L, 3, 30, (250, 900, 120, 700)); leaves(L, 8, 24, (1500, 2000, 100, 560)); L = cv2.GaussianBlur(L, (0, 0), 9)[..., None]; y = np.linspace(0, 1, H)[:, None, None]; base = hexc('#1A52E2')*(1.06-.30*y); return base*(1-.8*L)+hexc('#5C92FF')*.8*L
def sky():
    """What stands above the table: a tall window in a blue wall, the sun in it, leaves outside, the ceiling. 3200 px for 1800 cm; the sun at (1600, 1240)."""
    H, W = 3200, 3200; Y, X = np.mgrid[:H, :W].astype(np.float32); d = np.hypot(X-1600, Y-1240)/1600; q = [(0, '#FFFBF0'), (.03, '#FFF6DF'), (.09, '#F1F4FA'), (.20, '#B4CEFF'), (.5, '#6FA0FF')]; out = np.stack([np.interp(d, [a for a, _ in q], [hexc(c)[i] for _, c in q]) for i in range(3)], -1).astype(np.float32); g = np.random.default_rng(2); L = np.ones((H, W), np.float32)
    for x0, y0, sx in ((1250, 800, 1), (2010, 900, -1), (1230, 1560, 1), (2010, 1500, -1)):
        for i in range(15): u = g.uniform(0, 1); cv2.ellipse(L, (int(x0+sx*u*230), int(y0+u*150+g.normal(0, 60))), (int(g.uniform(36, 60)), int(g.uniform(11, 18))), float(sx*g.uniform(0, 80)), 0, 360, 0., -1, cv2.LINE_AA)
    L = cv2.GaussianBlur(L, (0, 0), 7)[..., None]; out = out*L+hexc('#2A66E8')*(1-L)
    wl = hexc('#1C58EA')*np.ones((H, W, 3), np.float32); beam = np.zeros((H, W), np.float32)          # the wall, with a patch of light and leaf shadows beside the window
    for i in range(2):
        for j in range(2): x, y = 700+i*210, 900+j*300; cv2.fillPoly(beam, [np.int32([(x+j*50, y), (x+185+j*50, y+34), (x+230+j*50, y+304), (x+45+j*50, y+270)])], 1., cv2.LINE_AA)
    leaves(beam, 5, 16, (720, 1120, 900, 1400), .8); beam = cv2.GaussianBlur(beam, (0, 0), 9)[..., None]; wl = wl*(1-.7*beam)+hexc('#6FA0FF')*.7*beam; ce = cv2.GaussianBlur((Y < 560-.05*(X-1600)).astype(np.float32), (0, 0), 6)[..., None]; wl = wl*(1-ce)+hexc('#E9EFFC')*ce
    M = np.zeros((H, W), np.float32); fr = np.zeros((H, W), np.float32); cv2.rectangle(fr, (1190, 690), (2050, 1890), 1., -1)
    for i in range(3):
        for j in range(3): cv2.rectangle(M, (1230+i*266, 730+j*380), (1230+i*266+238, 730+j*380+350), 1., -1)
    M, fr = (cv2.GaussianBlur(a, (0, 0), 5)[..., None] for a in (M, fr)); A = wl*(1-fr)+hexc('#DCE7FF')*fr; A = A*(1-M)+out*M; k = np.exp(-(d/.16)**2)[..., None]; return A*(1-.55*k)+hexc('#FFF8E8')*.55*k
if __name__ == '__main__':
    for n, f in (('wall', wall), ('sky', sky)): cv2.imwrite('%s/%s.png' % (sys.argv[1], n), np.uint8(np.clip(f(), 0, 1)*255+.5)[..., ::-1])

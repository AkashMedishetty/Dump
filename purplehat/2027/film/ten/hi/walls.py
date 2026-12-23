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
    H, W = 1600, 1600; Y, X = np.mgrid[:H, :W].astype(np.float32); d = np.hypot(X-800, Y-620)/800; q = [(0, '#FFF9EA'), (.035, '#FFF1D2'), (.08, '#D8E4FB'), (.17, '#7FABFF'), (.34, '#3A78F8'), (.6, '#1F5BEA'), (1.6, '#1A4FDC')]; A = np.stack([np.interp(d, [a for a, _ in q], [hexc(c)[i] for _, c in q]) for i in range(3)], -1).astype(np.float32); L = np.ones((H, W), np.float32); g = np.random.default_rng(2); cv2.line(L, (300, 0), (420, 1600), 0., 22, cv2.LINE_AA) if False else None
    for x0, y0, sx in ((330, 330, 1), (1290, 420, -1)):
        for i in range(34): u = g.uniform(0, 1); cv2.ellipse(L, (int(x0+sx*u*230), int(y0+u*120+g.normal(0, 60))), (int(g.uniform(26, 44)), int(g.uniform(8, 13))), float(sx*g.uniform(0, 80)), 0, 360, 0., -1, cv2.LINE_AA)
    L = cv2.GaussianBlur(L, (0, 0), 5)[..., None]; return A*L+hexc('#1746C4')*(1-L)
if __name__ == '__main__':
    for n, f in (('wall', wall), ('sky', sky)): cv2.imwrite('%s/%s.png' % (sys.argv[1], n), np.uint8(np.clip(f(), 0, 1)*255+.5)[..., ::-1])

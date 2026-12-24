"""python art.py <outdir>    the workshop wall, the stamp with the mark, the postmark, the front of the envelope."""
import sys, os, json, numpy as np, cv2; from PIL import Image, ImageDraw, ImageFont; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(os.path.dirname(H))]
F = lambda f, s: ImageFont.truetype('/opt/phe/ttf/AnekLatin-%s.ttf' % f, s)
def mark(w, SS=3):
    """The PhE as a mask, w pixels wide."""
    from reels.kit import flat_mark
    P = flat_mark(float(w*SS)); a = np.vstack([np.array(V) for V, _, _ in P]); x0, y0 = a.min(0); x1, y1 = a.max(0); m = np.zeros((int(y1-y0)+3, int(x1-x0)+3), np.uint8)
    for V, Fc, _ in P:
        V = np.array(V)-[x0, y0]
        for t in Fc: cv2.fillPoly(m, [np.int32(np.round(np.c_[V[list(t), 0], (y1-y0)-V[list(t), 1]]))], 255)
    return cv2.resize(m, (m.shape[1]//SS, m.shape[0]//SS), interpolation=cv2.INTER_AREA)
def stamp():
    W, Hh = 1800, 1500; g = np.random.default_rng(1); A = np.ones((Hh, W, 3), np.float32)*.985; b = 86; blue = np.float32([.110, .333, .933]); A[b:-b, b:-b] = blue*(1+.03*cv2.GaussianBlur(g.normal(0, 1, (Hh-2*b, W-2*b)).astype(np.float32), (0, 0), 1.5)*1.5)[..., None]; m = mark(1240); y, x = (Hh-m.shape[0])//2-40, (W-m.shape[1])//2; a = (m/255.)[..., None]; A[y:y+m.shape[0], x:x+m.shape[1]] = A[y:y+m.shape[0], x:x+m.shape[1]]*(1-a)+a
    im = Image.fromarray(np.uint8(np.clip(A, 0, 1)*255)); d = ImageDraw.Draw(im); d.text((W-b-60, Hh-b-52), 'Hyderabad', font=F('ExpandedSemiBold', 86), fill='white', anchor='rs'); d.text((b+60, Hh-b-52), '2028', font=F('ExpandedSemiBold', 86), fill='white', anchor='ls'); return np.asarray(im)
def postmark():
    """Ink only: white where there is ink."""
    S = 1800; im = Image.new('L', (S*2, S), 0); d = ImageDraw.Draw(im); c = S//2
    for r, w in ((820, 34), (560, 20)): d.ellipse((c-r, c-r, c+r, c+r), outline=255, width=w)
    d.text((c, c-90), '03.12.27', font=F('ExpandedExtraBold', 190), fill=255, anchor='mm'); d.text((c, c+130), '12.00', font=F('ExpandedSemiBold', 130), fill=255, anchor='mm'); f = F('ExpandedSemiBold', 132)
    for s, a0, sg in (('PURPLEHAT EVENTS', -90, 1), ('HYDERABAD', 90, -1)):
        L = [f.getlength(q) for q in s]; T = sum(L)+22*len(s); a = -T/2
        for q, l in zip(s, L):
            t = Image.new('L', (260, 260), 0); ImageDraw.Draw(t).text((130, 130), q, font=f, fill=255, anchor='mm'); an = a0+sg*math_deg((a+l/2)/692); t = t.rotate(-(an-a0) if sg > 0 else -(an-a0), resample=Image.BICUBIC); im.paste(255, (int(c+692*np.cos(np.radians(an))-130), int(c+692*np.sin(np.radians(an))-130)), t); a += l+22
    X = np.arange(S*.93, S*2-60)
    for k in range(5): y = c-420+210*k; P = np.stack([X, y+46*np.sin((X-X[0])/118)], 1); d.line([tuple(p) for p in P], fill=255, width=34)
    m = np.asarray(im, np.float32)/255; g = np.random.default_rng(4); n = cv2.GaussianBlur(g.normal(0, 1, m.shape).astype(np.float32), (0, 0), 5); n2 = cv2.GaussianBlur(g.normal(0, 1, m.shape).astype(np.float32), (0, 0), 60); w = np.clip(.95+.5*n/n.std()*.35+.35*n2/n2.std(), 0, 1); return np.uint8(cv2.GaussianBlur(m, (0, 0), 2)*w*235)
def math_deg(a): return a*180/np.pi
def wall():
    H_, W = 1200, 2400; L = np.zeros((H_, W), np.float32); g = np.random.default_rng(3)
    for x0 in (260, 1330):
        for i in range(2):
            for j in range(3): x, y = x0+i*250, 150+j*270; cv2.fillPoly(L, [np.int32([(x+j*55, y), (x+225+j*55, y+40), (x+225+(j+1)*55-8, y+285), (x+(j+1)*55-8, y+245)])], 1., cv2.LINE_AA)
    L = cv2.GaussianBlur(L, (0, 0), 12)[..., None]; h = lambda s: np.float32([int(s[i:i+2], 16) for i in (1, 3, 5)])/255; y = np.linspace(0, 1, H_)[:, None, None]; return h('#174CD8')*(1.08-.32*y)*(1-.8*L)+h('#5C92FF')*.8*L
if __name__ == '__main__':
    o = sys.argv[1]+'/'; cv2.imwrite(o+'wall.png', np.uint8(np.clip(wall(), 0, 1)*255)[..., ::-1]); cv2.imwrite(o+'stamp.png', stamp()[..., ::-1]); cv2.imwrite(o+'post.png', postmark())

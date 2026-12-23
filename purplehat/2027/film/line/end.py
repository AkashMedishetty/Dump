"""Frames 620..759, without the words. The hall collapses into one line, like an old television. On electric blue the line writes the mark (type/type.html).
Then the blue closes to a circle and lands as the picture beside our name in the phone: the film stands on its first frame again.
picture(f, last, page, first): last = frame 619, page = frame 12 of the film (the empty message, no cursor), first = frame 0. 0..255 arrays of the same size."""
import numpy as np, cv2
BLUE = np.array([37., 99, 235]); A, END = 620, 760; AV = (137.3, 266.6, 64.4)                                # the round picture in the header: x, y, radius at 1080 wide
def sm(u): u = np.clip(u, 0, 1); return u*u*(3-2*u)
def disc(h, w, x, y, r): Y, X = np.mgrid[:h, :w]; return np.clip(r-np.hypot(X+.5-x, Y+.5-y)+.5, 0, 1)[..., None].astype(np.float32)
def picture(f, last, page, first):
    t = f-A; h, w = page.shape[:2]; q = w/1080; O = np.empty((h, w, 3), np.float32); O[:] = BLUE
    if t < 8:                                                                                    # the picture folds: first flat, then short, then it is the point where the pen starts
        u = np.clip((t+1)/4.5, 0, 1); sy = max(.0042, (1-u)**2.2); v = np.clip((t-3.5)/3.5, 0, 1); sx = max(.012, 1.06-.06*np.cos(u*3.1)-1.0*v**.7*1.0); H, W = max(2, int(h*sy)), max(2, int(w*min(sx, 1.0)))
        if t < 7:
            P = cv2.resize(last, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32); g = sm(u*1.15); P = P*(1-g)+255*g; cy = h/2+(800*q-h/2)*sm(v); y0 = int(cy-H/2); cx = w/2+(243*q-w/2)*sm(v); x0 = int(np.clip(cx-W/2, 0, w-W)); O[y0:y0+H, x0:x0+W] = P
            G = cv2.GaussianBlur(np.pad(np.ones((H, W), np.float32), ((y0, h-H-y0), (x0, w-W-x0))), (0, 0), 14*q)[..., None]*g*.55; O = O+(255-O)*G*(O.min(2, keepdims=True) < 250)
    if t >= 100:                                                                                 # the blue closes to the round picture
        u = np.clip((t-100)/12, 0, 1); e = 1-(1-u)**3.2; R0 = 1320.; r = (R0+(AV[2]-R0)*e)*q; k = sm(u); x, y = (540+(AV[0]-540)*k)*q, (800+(AV[1]-800)*k)*q; z = 1+.05*(1-sm((t-100)/13)); M = np.float32([[z, 0, (1-z)*w/2], [0, z, (1-z)*h/2]]); G = disc(h, w, AV[0]*q, AV[1]*q, 76*q); P = page*(1-G)+page[int(700*q), int(540*q)]*G; P = cv2.warpAffine(P.astype(np.float32), M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32); D = disc(h, w, x, y, r); O = P*(1-D)+BLUE*D
        if t >= 113: O = (first if t >= 132 else page).astype(np.float32).copy()
    return np.clip(O, 0, 255)
